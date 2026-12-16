"""Rebuild the F2 station, keeping only the lettering on a non-shadowing part."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
src=(R/'Scripts/t38_simge.py').read_text()
exec(src[:src.index('def gates():')].replace('work/t38-f2/simge','work/t38-f3/gar').replace('mkdir(exist_ok=True)','mkdir(exist_ok=True,parents=True)'))
lettering=yaz
signs=[]
def yaz(*args):signs.append(args)
gar()
assert len(signs)==1 and ''.join(signs[0][0].split())=='ALSANCAKGARI'
lettering(*signs[0])
bake('GarYazi')
print('F3 GAR',signs)
# Keep the apartment entrance and its intercom, not the same painted street
# number on hundreds of addresses. No changes to the original F2 source.
part=src[src.index('for j in range(10,14):'):src.index(' bake(\'Dukkan\'+str(j))',src.index('for j in range(10,14):'))]
assert part.count("  yaz('17',.19,1.09,2.1,.19,'Gemi')")==1
exec(part.replace('range(10,14)','[10]').replace("  yaz('17',.19,1.09,2.1,.19,'Gemi')","  for i in range(3):box(.19,1.09,2.038+i*.063,.022,.218,.025,'Sac')"))
bake('Dukkan10')
