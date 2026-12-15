"""Assign real serialized materials. Iterating a UE Array of structs returns copies."""
import unreal as u
A=u.EditorAssetLibrary
paths={**{f'V6/Cocuk{i}':'V6/CocukKumas' for i in range(2)},
       **{f'Fab/V5/Cocuk{i}':'V6/CocukKumas' for i in range(2)},
       **{f'Fab/V5/Yaya{i}':'Fab/V4/Yakin' for i in range(4)},
       'Fab/V5/KuryeV5':'Sokak/Kumas'}
for name,target in paths.items():
 ob=A.load_asset('/Game/'+name)
 m=A.load_asset('/Game/'+target)
 assert m and ob
 old=ob.get_editor_property('materials')
 assert len(old)==1
 new=u.SkeletalMaterial()
 new.set_editor_property('material_interface',m)
 new.set_editor_property('material_slot_name',old[0].get_editor_property('material_slot_name'))
 ob.set_editor_property('materials',[new])
 assert ob.get_editor_property('materials')[0].get_editor_property('material_interface')==m
 assert A.save_loaded_asset(ob,False)
 u.log('BOUND '+name+' '+target)
