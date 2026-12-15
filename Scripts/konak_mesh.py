import bpy,os,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for name in ['yali','konak']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(root/'work'/(name+'.glb')))
 ob=max(bpy.context.selected_objects,key=lambda a:len(a.data.polygons))
 bpy.context.view_layer.objects.active=ob
 if len(bpy.context.selected_objects)>1:bpy.ops.object.join()
 ob.name='S_'+name.title()
 bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 print(ob.name,ob.dimensions,[m.name for m in ob.data.materials])
 col=ob.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='CORNER')
 def lin(i):
  x=int(i,16)/255
  return ((x+.055)/1.055)**2.4 if x>.04045 else x/12.92
 colors=[tuple(lin(m.name[i:i+2]) for i in (0,2,4))+(1,) for m in ob.data.materials]
 for poly in ob.data.polygons:
  for k in poly.loop_indices:col.data[k].color=colors[poly.material_index]
 ob.data.materials.clear()
 ob.data.materials.append(bpy.data.materials.new('M_Yasam'))
 ob.data.color_attributes.active_color=col
 ob.data.color_attributes.render_color_index=0
 bpy.ops.export_scene.fbx(filepath=str(root/'Source/Sokak'/(name.title()+'.fbx')),use_selection=True,bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP',use_triangles=True,colors_type='SRGB')
