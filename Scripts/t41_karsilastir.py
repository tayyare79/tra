"""t41 önce ve sonra karelerini yan yana birleştirir.
Girdi renders/t41/ham/once-<ad>.png ve sonra-<ad>.png (Scripts/t41-cek.sh).
Çıktı renders/t41/once-sonra-<ad>.png, kıvrım yakın planları kivrim-once-sonra-<ad>.png,
şantiyeler santiye-<ad>.png ve temas tabloları. Pillow gerekir.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1]
H=R/'renders/t41/ham';O=R/'renders/t41'
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',34)
kucuk=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',24)
ACIKLAMA={
 'liman-serit':'Liman kıvrımı ve bisiklet şeridi','kulturpark-kapisi':'Montrö Kapısı önü','eylul':'9 Eylül halkası','otopark-genel':'Güney kavis ve otopark',
 'ara-bulvar':'1479 + 1472 ara sokak','gar':'Alsancak Garı önü (ana cadde)','kibris-sehitleri':'Kıbrıs Şehitleri','sokak':'Arka sokak cephesi',
 'lozan-ust':'Lozan düğümü kuşbakışı','cumhuriyet':'Cumhuriyet Meydanı (değişmedi)','katlar':'Kordon arkası cepheler',
 'k-liman':'Liman kıvrımı','k-bisiklet':'Bisiklet şeridi','k-montro':'Montrö halkası','k-eylul':'9 Eylül halkası','k-guney':'Güney kavis','k-gar':'Gar önü refüj','k-kibris':'Kıbrıs Şehitleri kavşağı',
 'santiye-gar':'Şantiye 1 | Gar kuzeyi, cephe iskelesi','santiye-1469':'Şantiye 2 | 1469 Sokak, tadilat','santiye-enver':'Şantiye 3 | Enver Dündar, restorasyon',
 'santiye-1479':'Şantiye 4 | 1479 + 1472, kaldırım yenileme','santiye-1476':'Şantiye 5 | 1476/1, altyapı kazısı'}
def yazi(d,xy,s,f,renk=(255,255,255)):
 x,y=xy;d.rectangle([x-10,y-6,x+d.textlength(s,font=f)+10,y+f.size+8],fill=(0,0,0))
 d.text((x,y),s,font=f,fill=renk)
def cift(ad):
 a=H/f'once-{ad}.png';b=H/f'sonra-{ad}.png'
 if not a.exists() or not b.exists():return None
 w,h=1600,900
 kare=Image.new('RGB',(w*2+12,h),(18,18,18))
 for i,(f,et) in enumerate([(a,'ÖNCE'),(b,'SONRA')]):
  im=Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS)
  kare.paste(im,(i*(w+12),0))
  yazi(ImageDraw.Draw(kare),(i*(w+12)+24,22),et,font,(255,214,74) if i else (255,255,255))
 taban=ad[:-2] if ad.endswith('-b') else ad
 yazi(ImageDraw.Draw(kare),(24,h-48),ACIKLAMA.get(taban,ad)+(' (ikinci açı)' if ad.endswith('-b') else ''),kucuk)
 return kare
adlar=sorted({f.name[6:-4] for f in H.glob('sonra-*.png')})
yazilan=[]
for ad in adlar:
 k=cift(ad)
 if not k:continue
 hedef=O/(('kivrim-once-sonra-'+ad[2:]) if ad.startswith('k-') else ('santiye-'+ad[8:]) if ad.startswith('santiye-') else 'once-sonra-'+ad)
 k.save(str(hedef)+'.png',optimize=True);yazilan.append(hedef.name)
# Temas tabloları: inceleme için küçük özetler.
def tablo(ad,secim,sutun=2):
 ks=[Image.open(O/(n+'.png')).resize((1606,450),Image.LANCZOS)for n in secim if (O/(n+'.png')).exists()]
 if not ks:return
 satir=-(-len(ks)//sutun)
 t=Image.new('RGB',(sutun*1606+(sutun-1)*8,satir*458-8),(18,18,18))
 for i,k in enumerate(ks):t.paste(k,((i%sutun)*1614,(i//sutun)*458))
 t.save(O/ad,quality=88)
tablo('ozet-kivrim.jpg',[n for n in yazilan if n.startswith('kivrim-')])
tablo('ozet-once-sonra.jpg',[n for n in yazilan if n.startswith('once-sonra-')])
tablo('ozet-santiye.jpg',[n for n in yazilan if n.startswith('santiye-')])
print(len(yazilan),'çift',sorted(yazilan))
