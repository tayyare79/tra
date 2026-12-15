from pathlib import Path
R=Path(__file__).resolve().parents[1]
src=(R/'Scripts/street_mesh.py').read_text().split("exec((R/'Scripts/palm.py')")[0]
exec(src.replace("folder=S/'Sokak'","folder=S/'V2'").replace("sorted((R/'work/geo').glob('*.json'))","[R/'work/geo'/f'{name}.json' for name in ['Surucu','Sasi']]"))
