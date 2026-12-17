"""t41 ortak dokuları. CC0 ambientCG ve Poly Haven kaynaklarından dört 1K doku üretir.
Kaynak arşiv depoda yoktur: ambientCG ve Poly Haven'dan 1K-JPG indirilen klasörler
(T41_VARLIK ortam değişkeni; künyeler LISANSLAR.md). Çıktı: Source/Textures/t41_*.png
  t41_asfalt  RGB   Road012B renk
  t41_siva    RGB   damaged_plaster renk
  t41_hasar   RGBA  2x2 atlas: [0,0] AsphaltDamageSet001, [1,0] AsphaltDamageSet002, [0,1] ManholeCover009, [1,1] ChewingGum001
  t41_maske   RGBA  R sıva dökülmesi (PaintedPlaster009), G pas (Rust007), B akıntı (Leaking006 + 010A), A toz (SurfaceImperfections017)
python3 Scripts/t41_doku.py  (Pillow, NumPy)
"""
from pathlib import Path
import numpy as np, random, os
from PIL import Image, ImageFilter
R=Path(__file__).resolve().parents[1]
V=Path(os.environ.get('T41_VARLIK',R.parent/'t41-fable-gercekcilik/varliklar'))
O=R/'Source/Textures'
def ac(kaynak,ad,harita,mod='RGB'):
 d=V/kaynak/ad
 f=next(iter(sorted(d.glob(f'*{harita}*.jpg'))+sorted(d.glob(f'textures/*{harita}*.jpg'))))
 return Image.open(f).convert(mod)
def norm(a,lo=1,hi=99):
 l,h=np.percentile(a,[lo,hi]);return np.clip((a-l)/(h-l),0,1)
ac('ambientcg','Road012B','Color').resize((1024,1024),Image.LANCZOS).save(O/'t41_asfalt.png',compress_level=9)
ac('polyhaven','damaged_plaster','Diffuse').resize((1024,1024),Image.LANCZOS).save(O/'t41_siva.png',compress_level=9)
# Hasar atlası. Renk kenarlara taşırılır ki mip zincirinde açık hale oluşmasın.
atlas=Image.new('RGBA',(1024,1024))
for (i,j),ad in {(0,0):'AsphaltDamageSet001',(1,0):'AsphaltDamageSet002',(0,1):'ManholeCover009',(1,1):'ChewingGum001'}.items():
 c=ac('ambientcg',ad,'Color').resize((512,512),Image.LANCZOS)
 a=ac('ambientcg',ad,'Opacity','L').resize((512,512),Image.LANCZOS)
 if ad=='ChewingGum001':
  # Eski sakız koyu gri lekedir; açık renk yerine sabit koyu ton.
  g=np.asarray(a,np.float32)/255
  c=Image.fromarray(np.dstack([38+30*g,37+29*g,36+27*g]).astype(np.uint8))
 if ad.startswith('AsphaltDamage'):
  # Kenarı daralt: fotoğraftaki çevre asfalt tonu oyundakiyle karışmasın.
  a=a.filter(ImageFilter.GaussianBlur(1.2)).point(lambda v:max(0,min(255,int((v-96)*2.4))))
 c.putalpha(a);atlas.paste(c,(i*512,j*512))
atlas.save(O/'t41_hasar.png',compress_level=9)
# Maske
d=np.asarray(ac('ambientcg','PaintedPlaster009','Displacement','L').resize((1024,1024),Image.LANCZOS),np.float32)
arka=np.asarray(Image.fromarray(d.astype(np.uint8)).filter(ImageFilter.GaussianBlur(40)),np.float32)
blob=norm(arka-d,50,99.5)                       # dökülmüş öbekler
bulut=norm(np.asarray(Image.fromarray(d.astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)),np.float32),2,98)
rr=np.clip(.62*blob+.38*(1-bulut),0,1)
pas=np.asarray(ac('ambientcg','Rust007','Color','L').resize((1024,1024),Image.LANCZOS),np.float32)
gg=norm(-pas,2,98)
z=random.Random(41)
akinti=np.zeros((1024,1024),np.float32)
kaynaklar=[ac('ambientcg','Leaking006','Opacity','L'),ac('ambientcg','Leaking010A','Opacity','L')]
for n in range(26):
 s=kaynaklar[n%2]
 w=z.randint(40,130);h=z.randint(260,760)
 if n%2:s=s.crop((440,0,700,1024))
 else:s=s.crop(s.getbbox())
 s=np.asarray(s.resize((w,h),Image.LANCZOS),np.float32)/255*z.uniform(.45,1)
 x=z.randrange(1024);y=z.randrange(1024)
 ys=(np.arange(h)+y)%1024;xs=(np.arange(w)+x)%1024
 akinti[np.ix_(ys,xs)]=np.maximum(akinti[np.ix_(ys,xs)],s)
toz=np.asarray(ac('ambientcg','SurfaceImperfections017','Color','L').resize((1024,1024),Image.LANCZOS),np.float32)
aa=norm(toz,3,99.7)
Image.fromarray((np.dstack([rr,gg,np.clip(akinti,0,1),aa])*255).astype(np.uint8),'RGBA').save(O/'t41_maske.png',compress_level=9)
for f in sorted(O.glob('t41_*.png')):print(f.name,Image.open(f).size,Image.open(f).mode,f.stat().st_size)
