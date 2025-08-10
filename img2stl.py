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
base_thickness_m = 0.05
displacement_strength = -0.2

# --- CLEAN SCENE ---
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# --- LOAD IMAGE ---
img = bpy.data.images.load(image_path)
# Texture
tex = bpy.data.textures.new("DisplaceTexture", type='IMAGE')
tex.image = img

# --- CREATE DISPLACED PLANE ---
#bpy.ops.mesh.primitive_cube_add(size=1, scale=(1,img.size[1]/img.size[0],base_thickness_m))
bpy.ops.mesh.primitive_cube_add(size=1)
cube = bpy.context.object
cube.scale = (1, img.size[1] / img.size[0], base_thickness_m)
cube.name = "DisplacementShape"

# Subdivide
#bpy.ops.object.mode_set(mode='EDIT')
#bm = bmesh.from_edit_mesh(plane.data)
#bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=subdivisions, use_grid_fill=True)
#bmesh.update_edit_mesh(plane.data)
#bpy.ops.object.mode_set(mode='OBJECT')

# Modifier
subdivisionSurfaceMod = cube.modifiers.new(name="Subdivision", type='SUBSURF')
subdivisionSurfaceMod.subdivision_type = 'SIMPLE'
subdivisionSurfaceMod.levels = 6
subdivisionSurfaceMod.render_levels = 11

disp_mod = cube.modifiers.new("Displace", type='DISPLACE')
disp_mod.texture = tex
disp_mod.direction = 'Z'
disp_mod.mid_level = 0.0
disp_mod.strength = displacement_strength

# vertex group for top surface
# Make sure we have an active object
bpy.ops.object.mode_set(mode='OBJECT')
vg = cube.vertex_groups.new(name="TopSurface")
mesh = cube.data
top_z = max(v.co.z for v in mesh.vertices)
top_verts = [v.index for v in mesh.vertices if abs(v.co.z - top_z) < 1e-6]
vg.add(top_verts, 1.0, 'ADD')

disp_mod.vertex_group = vg.name

# --- EXPORT STL ---
export_path = args.output
bpy.ops.wm.stl_export(filepath=export_path)
bpy.ops.wm.save_as_mainfile(filepath="temp.blend")

print(f"Exported to: {export_path}")

