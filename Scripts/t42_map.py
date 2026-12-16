"""Top-down projection of the measured geometry and collision boxes. Requires NumPy and Pillow."""
from pathlib import Path
import csv
import json
import math
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from t42_test import read_scene, geometry

p = argparse.ArgumentParser()
p.add_argument('log',type=Path)
p.add_argument('folder',type=Path)
p.add_argument('title')
p.add_argument('--procedural',type=Path)
p.add_argument('--web',action='store_true')
p.add_argument('--meshes',type=Path,default=Path('Saved/T42'))
a = p.parse_args()
rows = read_scene(a.log)
summary = json.loads((a.folder/'ozet.json').read_text())
ghost = [r for r in csv.DictReader((a.folder/'temas.csv').open()) if int(r['hayalet'])]
red = {r['kutu'] for r in ghost}
ink, dark, blue, alert = '#13343d','#35494b','#036baf','#dc222e'
paper = '#fbf9f2'


def font(size,bold=False):
    try:
        return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',size)
    except OSError:
        return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)


def footprint(row):
    i,tag,*v=row
    x,y,z,rx,ry,rz,deg=map(float,v)
    c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg))
    return [(x+c*u-s*v,y+s*u+c*v) for u,v in ((-rx,-ry),(rx,-ry),(rx,ry),(-rx,ry))]


def box_layer(draw,project,overview=False):
    for b in sorted(rows['B'],key=lambda b:b[0] in red):
        pts=[project(x,y) for x,y in footprint(b)]
        if not overview and (max(x for x,y in pts)<0 or min(x for x,y in pts)>W):
            continue
        bad=b[0] in red
        draw.line(pts+[pts[0]],fill=alert if bad else blue,width=(5 if bad else 2) if not overview else (4 if bad else 1))
    for h in ghost:
        x,y=project(float(h['x']),float(h['y']))
        r=4 if overview else 6
        draw.ellipse((x-r,y-r,x+r,y+r),fill=alert,outline='white',width=1)


def transform(t):
    a,b,c,x,y,z,w,i,j,k=map(float,t)
    m=np.array([[1-2*y*y-2*z*z,2*(x*y+w*z),2*(x*z-w*y)],
                [2*(x*y-w*z),1-2*x*x-2*z*z,2*(y*z+w*x)],
                [2*(x*z+w*y),2*(y*z-w*x),1-2*x*x-2*y*y]],dtype='f')
    return np.array([i,j,k],dtype='f')[:,None]*m,np.array([a,b,c],dtype='f')


# A continuous strip is split into four equal-scale panels for print.
scale=.085
W,H=round(11300*scale),round(18500*scale)
def xy(x,y):return (int((x+2100)*scale),int((6700-y)*scale))
strip=Image.new('RGB',(W,4*H),'#a4d7dc')
d=ImageDraw.Draw(strip)
r=[(int(y),float(x),float(k),int(g)) for y,x,k,g in rows['R']]
# Interpolate the ground bands at image resolution. Sharply turning
# pier segments use the original 2 m samples rather than smoothed roads.
for upper, lower in zip([(6500,*r[0][1:])]+r, r+[(-67100,*r[-1][1:])]):
    y,x,k,g=upper
    v,u,h,_=lower
    def band(left,right,color):
        d.polygon([xy(left[0],y),xy(right[0],y),xy(right[1],v),xy(left[1],v)],fill=color)
    def road(t):return (x+t,u+t)
    def coast(t):return (k+t,h+t)
    band((-2100,-2100),coast(0),'#e7ddcb')
    band(road(-260),road(782 if y>-23500 else 535),'#acb2b1')
    if y>-23500:
        band(road(1005),coast(-1200),'#acce90')
        band(coast(-895),coast(-562),'#acce90')
    elif g:band(road(1500),coast(-1400),'#acce90')
    band(coast(-1200 if y>-23500 else -900),coast(-895 if y>-23500 else -600),'#c59e88')
d.rectangle([xy(6700,-11450),xy(8900,-14350)],fill='#dfd2b9')
overview=Image.new('RGB',(2740,2460),'#e8e5d9')
od=ImageDraw.Draw(overview)
def ov(x,y):return int((x+119000)*.019),int((25000-y)*.019)
# Project the triangles in the bike's height band, including procedural fences.
# Dense CitySample bodywork is rendered using its actual projected vertices.
for mesh,path,t in geometry(rows,a.meshes,a.web,a.procedural):
    if mesh in ('Sirtlar','KorfezEvleri','KiyiDetay','KordonZemin'):continue
    m,o=transform(t)
    tris=np.memmap(path,dtype='f',mode='r').reshape(-1,3,3)
    if mesh.startswith('SM_') and len(tris)>20000:
        pts=tris.reshape(-1,3)[::17]@m+o
        pts=pts[(pts[:,2]>24)&(pts[:,2]<155)]
        d.point([xy(x,y)for x,y in pts[::3,:2].tolist()],fill='#565856')
        continue
    for k in range(0,len(tris),75000):
        v=tris[k:k+75000]@m+o
        v=v[(v[:,:,2].max(1)>24)&(v[:,:,2].min(1)<160)]
        if mesh=='Procedural':
            for u in v[:,:,:2].tolist():od.polygon([ov(*q)for q in u],fill='#989d92')
        v=v[(v[:,:,0].max(1)>-2100)&(v[:,:,0].min(1)<9200)&(v[:,:,1].min(1)<6700)&(v[:,:,1].max(1)>-67300)]
        color='#527344' if mesh in ('Palmiye','Cinar') else dark
        for u in v[:,:,:2].tolist():d.polygon([xy(*q)for q in u],fill=color)
box_layer(d,xy)
box_layer(od,ov,True)
od.rectangle((0,0,2740,74),fill=ink)
od.text((30,15),a.title+'   /   '+str(len(rows['B']))+' kutu   /   Tüm şehir',font=font(34,True),fill='white')
overview.save(a.folder/'sehir.png')
out=Image.new('RGB',(4*(W+38)+36,H+360),paper)
draw=ImageDraw.Draw(out)
draw.text((36,24),'Kordon   /   '+a.title,font=font(60,True),fill=ink)
draw.text((out.width-36,31),f"{summary['hayalet']} hayalet temas     {summary['takilma']} takılma     {summary['sinir_asimi']} sınır aşımı",anchor='ra',font=font(48,True),fill=alert if ghost else '#106345')
draw.text((36,110),f"100 boyuna ve 367 enine hat     /     {summary['adim']:,} süpürme adımı     /     {summary['temas']:,} temas".replace(',','.'),font=font(33),fill=ink)
for j,name in enumerate(['Alsancak ve iskele','İskele ve Gündoğdu','Cumhuriyet Meydanı','Bulvar ve Konak']):
    left=36+(W+38)*j
    draw.text((left,185),f'{j+1:02}   {name}',font=font(34,True),fill=ink)
    out.paste(strip.crop((0,H*j,W,H*(j+1))),(left,240))
    draw.line((left+20,H+206,left+20+1000*scale,H+206),fill=ink,width=6)
    draw.text((left+125,H+189),'10 m',font=font(26,True),fill=ink)
for i,(color,desc) in enumerate([(dark,'Görünür geometri'),(blue,'Çarpışma kutusu'),(alert,'Hayalet kutu ve temas'),('#acce90','Çim'),('#acb2b1','Yol'),('#a4d7dc','Deniz')]):
    x=[36,620,1200,2020,2340,2650][i]
    draw.rectangle((x,H+283,x+38,H+321),fill=color)
    draw.text((x+58,H+282),desc,font=font(34),fill=ink)
draw.text((out.width-36,H+288),'© OpenStreetMap katkıda bulunanları · ODbL 1.0',anchor='ra',font=font(26),fill=ink)
out.save(a.folder/'harita.png')
