from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
exec((R/'Scripts/terrace.py').read_text().split("for s in [-1,1]:")[0])
src=(R/'Scripts/kordon.py').read_text()
exec(src[:src.index("mat('Parke'")])
for k,h in dict(Lacivert='142b4b',Bordo='722536',Branda='304447',Kumas='c9bda4',Ahsap='946138',Cam='283a48').items():mat(k,h)
s=src[src.index('# awnings'):src.index("flush('TenteKafe')")]
s=s.replace('  for f in range(3):','  if t==5:continue\n  for f in range(3):')
s=s.replace("box(x-.025,y,2.22,.048,L,1.85,'Kumas')","box(x-.025,y,2.22,.048,L,1.85,'Kumas')")
exec(s)
for j in range(5):
 y=9.07+3.098*(j+.5)
 x=road(16.815)-5.23
 for n in [-1,1]:
  pole(x+.071,y+n*1.475,.126,2.97,.024,'Krom')
  box(x+.092,y+n*1.475,1.23,.04,.091,.24,'Lacivert')
 for z in [1.464,2.873,2.924]:
  box(x+.046,y,z,.047,3.016,.031,'Lacivert')
 for n in range(11):
  rod((x+.045,y-1.32+n*.262,2.798),(x+.065,y-1.32+n*.262,2.798),.013,'Krom')
bake('KordonTente')
