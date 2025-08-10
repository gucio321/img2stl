#!/usr/bin/env python3
import argparse
import bpy
import bmesh
import os

# --- CONFIGURATION ---
parser = argparse.ArgumentParser(prog="img2stl")
parser.add_argument("-i", "--input", type=str, required=True, help="Path to the input image file")
parser.add_argument("-o", "--output", type=str, required=True, help="Path to save the output STL file")
args = parser.parse_args()
image_path = os.path.abspath(os.getcwd()) + "/" + args.input
base_thickness_mm = 4.0
max_displacement_mm = 3.0
total_height = base_thickness_mm + max_displacement_mm
plane_size = 50.0
subdivisions = 500

# --- CLEAN SCENE ---
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# --- LOAD IMAGE ---
img = bpy.data.images.load(image_path)

# --- CREATE DISPLACED PLANE ---
bpy.ops.mesh.primitive_plane_add(size=plane_size, location=(0, 0, base_thickness_mm))
plane = bpy.context.object
plane.name = "DisplacementShape"

# Subdivide
bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(plane.data)
bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=subdivisions, use_grid_fill=True)
bmesh.update_edit_mesh(plane.data)
bpy.ops.object.mode_set(mode='OBJECT')

# Texture
tex = bpy.data.textures.new("DisplaceTexture", type='IMAGE')
tex.image = img

# Modifier
disp_mod = plane.modifiers.new("Displace", type='DISPLACE')
disp_mod.texture = tex
disp_mod.texture_coords = 'UV'
disp_mod.strength = -max_displacement_mm
disp_mod.mid_level = 1.0

# UV unwrap
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.001)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.modifier_apply(modifier="Displace")

# --- CREATE SOLID CUBE ---
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, total_height/2))
solid_cube = bpy.context.object
solid_cube.name = "SolidBlock"
solid_cube.scale = (plane_size, plane_size, total_height)
bpy.ops.object.transform_apply(scale=True)

# --- BOOLEAN SUBTRACTION ---
# Use displacement mesh to trim the cube top
bool_mod = solid_cube.modifiers.new(name="Engraving", type='BOOLEAN')
bool_mod.operation = 'DIFFERENCE'
bool_mod.object = plane

# Apply Boolean
bpy.context.view_layer.objects.active = solid_cube
bpy.ops.object.modifier_apply(modifier="Engraving")

# Delete displacement cutter mesh
bpy.data.objects.remove(plane, do_unlink=True)

# --- EXPORT STL ---
export_path = args.output
bpy.ops.wm.stl_export(filepath=export_path)

print(f"Exported to: {export_path}")

