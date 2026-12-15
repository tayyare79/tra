"""Only valid source meshes needed outside Unreal. Motion export lives in v5ik.py."""
from pathlib import Path
exec(Path(__file__).with_name('v4export.py').read_text().split("c='CitySampleCrowd")[0].replace('work/v4','work/v5'))
export('German*/**/SK_GermanShepherd_01')
for i,sub in enumerate(['Realistic*','Free_Rigged*']):
 export('Fab/'+sub+'/fbx_Clean','Kid'+str(i)+'fbx_Clean')
