import os,json,math
def get(name):return json.load(open('Source/Maps/'+name+'.json'))
d=get('izmir')
a=get('izmir_detay')
def p(t):
 x,y=t[0]-359.8,t[1]+1423.1
 return [round((-21.4*x-6.6*y)/math.hypot(21.4,6.6),4),round((21.4*y-6.6*x)/math.hypot(21.4,6.6),4)]
b=[]
for v in d['binalar']:
 pts=list(map(p,v['xy']))
 if pts[0]==pts[-1]: pts.pop()
 if len(pts)<3:continue
 if any(-95<x<-5 and -65<y<235 for x,y in pts):
  b.append(dict(xy=pts,levels=v['kat'],h=v['yukseklik'],ad=v['ad']))
r=next(v for v in d['yollar'] if v['id']==762695316)
road=list(map(p,r['xy'][9:21]))
coast=[p(t) for q in d['sahil'] for t in q if 15<p(t)[0]<125 and -250<p(t)[1]<350]
opp=[list(map(p,j['xy'])) for j in a['opposite']]
print(len(b),road,coast[:18],sum(map(len,opp)))
json.dump(dict(buildings=b,road=road,coast=coast,opposite=opp),open('Source/Maps/Alsancak.json','w'))
