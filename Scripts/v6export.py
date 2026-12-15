from pathlib import Path
exec(Path(__file__).with_name('v4export.py').read_text().split("c='CitySampleCrowd")[0].replace('work/v4','work/v6'))
for i,pat in enumerate(['Realistic*','Free_Rigged*']):
 for f in content.glob('Fab/'+pat+'/*Diffuse.uasset'):
  export(f.relative_to(content).as_posix()[:-7],str(i)+f.stem)
for x in ['Modeller/SaatKulesi','Sokak/Yali','Sokak/Konak','Modeller/KordonZemin','Sokak/Palmiye','Fab/V5/Ot0','Fab/V5/Ot1','Fab/V5/Ot2']:
 ob=u.load_asset('/Game/'+x)
 u.log('DIM '+x+' '+str(ob.get_bounds()))
