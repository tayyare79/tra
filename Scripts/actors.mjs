// Bake the original İzmir Kurye mesh builders offline. No JS at runtime.
import fs from 'node:fs'
const source=process.cwd()+'/lite/public'
const {T,Batch,color,tau}=await import(source+'/js/kit.js')
const read=k=>fs.readFileSync(source+'/js/'+k+'.js','utf8')
const people=read('people'),rider=read('rider')
const models={heads:JSON.parse(fs.readFileSync('Source/Sokak/heads.json'))}
const {body,pose,walk,sit,fall}=Function('T','Batch','color','tau','models','clamp',
 people.slice(people.indexOf('const bones'),people.indexOf('let atlas;'))+
 people.slice(people.indexOf('function body('),people.indexOf('export function actors'))+
 'return {body,pose,walk,sit,fall}')(T,Batch,color,tau,models,(v,a,b)=>Math.min(b,Math.max(a,v)))
function save(name,g,m,shirt){
 const {position:p,color:c,uv,joints:j}=g.attributes
 const v=[],tint=new T.Color(shirt)
 for(let i=0;i<p.count;i++){
  const pt=new T.Vector3().fromBufferAttribute(p,i)
  if(m){
   const target=pt.clone().applyMatrix4(m[j.getY(i)])
   pt.applyMatrix4(m[j.getX(i)]).lerp(target,j.getZ(i))
  }
  const col=new T.Color().fromBufferAttribute(c,i)
  if(m&&uv.getX(i)>.5)col.multiply(tint)
  v.push([pt.z,pt.x,pt.y,col.r,col.g,col.b].map(x=>+x.toFixed(5)))
 }
 fs.writeFileSync('work/geo/'+name+'.json',JSON.stringify({v,i:[...g.index.array]}))
}
if(!process.argv.includes('--split'))for(let id=0;id<4;id++){
 const shirt=[0xe5d5bb,0xc94a31,0x276886,0x2f5049][id]
 save('Masa'+id,body(id,true,true),pose(sit,.22*id),shirt)
 const geo=body(id,true,false)
 for(let f=0;f<10;f++)save('Adim'+id+'_'+f,geo,pose(walk,f/10),shirt)
 save('Yerde'+id,geo,pose(fall,1),shirt)
}
const split=process.argv.includes('--split')
const bike=new Batch(),person=split?new Batch():bike
let b=bike
const sourceParts=rider.slice(rider.indexOf('const ink'),rider.indexOf('export function courier'))+
 rider.slice(rider.indexOf('  b.box(ink,0,.495'),rider.indexOf('  bike.add(b.mesh(paint))'))
// Keep the wheels, seat and mirrors fixed while the rider and box rise.
const splitParts=sourceParts.replace('const knee=', 'b=person;const knee=')
 .replace('b.oval(tire,...hand,.082,.081,.114);','$&b=bike;')
 .replace('b.oval(navy,0,1.248','b=person;$&')
Function('T','b','person','bike',splitParts)(T,b,person,bike)
const dark=0x141b24,metal=0x858f98,red=0xb83022
for(const z of [-.702,.715]){
 b.add(new T.TorusGeometry(.213,.074,12,44),dark,0,.286,z,1,1,1,0,Math.PI/2)
 b.cyl(metal,0,.286,z,.156,.137,.156,32,0,0,Math.PI/2)
 b.cyl(dark,0,.286,z,.136,.14,.136,32,0,0,Math.PI/2)
 for(let i=0;i<6;i++)b.box(metal,0,.286,z,.151,.295,.018,i*.524)
 b.cyl(metal,0,.286,z,.05,.207,.05,24,0,0,Math.PI/2)
 for(let s of [-1,1])b.rod(metal,[s*.105,.29,z],[s*.12,.71,z*.71],.027)
}
b.oval(red,0,.676,-.398,.25,.212,.576)
b.oval(dark,0,.505,-.198,.194,.155,.42)
b.box(dark,0,.356,.238,.392,.085,.58)
b.oval(red,0,.737,.524,.29,.46,.115,-.22)
b.oval(red,0,1.113,.52,.231,.105,.136)
b.oval(0xfff6cc,0,1.117,.61,.127,.083,.071)
b.oval(0xff1710,0,.738,-.954,.153,.054,.038)
b.oval(0x2986cf,-.09,.48,-1.016,.018,.055,.005)
b=person
for(let i=0;i<6;i++){
 const xyz=n=>[.118*Math.sin(n*Math.PI/3),1.29+.118*Math.cos(n*Math.PI/3),-.711]
 b.rod(0xffefd1,xyz(i),xyz(i+1),.009)
 if(i%2)b.rod(0xffefd1,xyz(i),[0,1.29,-.711],.009)
}
if(split){
 save('Surucu',person.geometry())
 save('Sasi',bike.geometry())
}else save('Kurye',b.geometry())
