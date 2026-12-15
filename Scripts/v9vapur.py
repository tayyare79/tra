"""Extract the existing passenger catamaran, leaving the original pier intact."""
import bpy, bmesh
from pathlib import Path

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(root/'Source/V2/IskeleYeni.fbx'))
boat, = bpy.context.selected_objects
bpy.context.view_layer.objects.active = boat
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
mesh = bmesh.new()
mesh.from_mesh(boat.data)
bmesh.ops.delete(mesh, geom=[v for v in mesh.verts if v.co.x < 100], context='VERTS')
for v in mesh.verts:
    v.co.x -= 110
    v.co.y -= 154
    assert abs(v.co.x) < 6.1 and abs(v.co.y) < 19
assert len(mesh.faces) > 100
mesh.to_mesh(boat.data)
mesh.free()
boat.name = 'KorfezVapuru'
bpy.ops.export_scene.fbx(filepath=str(root/'Source/V9/KorfezVapuru.fbx'), use_selection=True,
                         bake_anim=False, mesh_smooth_type='FACE', path_mode='STRIP',
                         use_triangles=True, colors_type='SRGB')
