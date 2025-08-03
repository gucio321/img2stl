#!/usr/bin/env python3
import bpy
import bmesh
import os

# --- CONFIGURATION ---
parser = argparse.ArgumentParser(prog="img2stl")
parser.add_argument("-i", "--image", type=str, required=True, help="Path to the input image file")
parser.add_argument("-o", "--output", type=str, required=True, help="Path to save the output STL file")
args = parser.parse_args()
print(args)
os.exit(0)
image_path = "/absolute/path/to/your/image.png"  # Change this!
max_displacement_mm = 2.0                        # Max depth for black
plane_size = 100.0                               # Size of the plane in mm
subdivisions = 500                               # Subdivision resolution

# --- CLEAN SCENE ---
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# --- LOAD IMAGE ---
img = bpy.data.images.load(image_path)

# --- CREATE PLANE ---
bpy.ops.mesh.primitive_plane_add(size=plane_size, location=(0, 0, 0))
plane = bpy.context.object
plane.name = "EngravedPlane"

# Subdivide plane
bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(plane.data)
bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=subdivisions, use_grid_fill=True)
bmesh.update_edit_mesh(plane.data)
bpy.ops.object.mode_set(mode='OBJECT')

# --- ADD DISPLACEMENT MODIFIER ---
# Create a grayscale texture from the image
tex = bpy.data.textures.new("DisplaceTexture", type='IMAGE')
tex.image = img

# Create displacement modifier
disp_mod = plane.modifiers.new("Displace", type='DISPLACE')
disp_mod.texture = tex
disp_mod.texture_coords = 'UV'
disp_mod.strength = -max_displacement_mm  # Negative to go "down"
disp_mod.mid_level = 1.0  # So white = 0 displacement, black = -strength

# Add UV map to project image
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.001)
bpy.ops.object.mode_set(mode='OBJECT')

# Apply the modifier
bpy.context.view_layer.objects.active = plane
bpy.ops.object.modifier_apply(modifier="Displace")

# --- EXPORT AS STL ---
export_path = bpy.path.abspath("//engraved_output.stl")
bpy.ops.export_mesh.stl(filepath=export_path, use_selection=True)

print(f"Exported to: {export_path}")

