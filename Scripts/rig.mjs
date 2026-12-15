// Bake the original İzmir Kurye mesh builders offline. No JS at runtime.
import fs from 'node:fs'
const source=process.cwd()+'/lite/public'
const {T,Batch,color,tau}=await import(source+'/js/kit.js')
const read=k=>fs.readFileSync(source+'/js/'+k+'.js','utf8')
const people=read("people")
 .replace('0x352926','0x726863').replace('0xa98c73','0xeedccc')
 .replace('0x281e1a','0x38261e').replace('z+.006,.005','z+.007,.004')
 .replace('const h=near?.0039','const h=near?.0027')
 .replace('if(female)oval(2',`oval(2,0xf8f4de,d*.032+.001,top-(female?.104:.109),female?.114:.124,.0014,.0014,.0014);
      if(style===0){
       const q=b.p.length/3;
       for(let i=0;i<18;i++){
        let p=t=>[d*.033+.026*cos(t),top-.11+.018*sin(t),.128-.006*d*cos(t)];
        b.rod(0x32251c,p(i*tau/18),p((i+1)*tau/18),.0018,.0018,5);
       }
       b.rod(0x32251c,[d*.058,top-.11,.121],[d*.077,top-.104,.019],.002);
       b.rod(0x32251c,[0,top-.106,.135],[d*.009,top-.106,.134],.0018);
       bind(q,2);
      }
      if(female)oval(2`)
const models={heads:JSON.parse(fs.readFileSync('Source/Sokak/heads.json'))}
const {body,pose,walk,sit,fall}=Function('T','Batch','color','tau','models','clamp',
 people.slice(people.indexOf('const bones'),people.indexOf('let atlas;'))+
 people.slice(people.indexOf('function body('),people.indexOf('export function actors'))+
 'return {body,pose,walk,sit,fall}')(T,Batch,color,tau,models,(v,a,b)=>Math.min(b,Math.max(a,v)))
for(let id=0;id<4;id++){
 const g=body(id,true,false),{position:p,color:c,uv,joints:j}=g.attributes
 const v=[],tint=new T.Color([0xe4c393,0xb93736,0x276886,0x206858][id])
 for(let i=0;i<p.count;i++){
  const col=new T.Color().fromBufferAttribute(c,i)
  if(uv.getX(i)>.5){
   col.multiply(tint).multiplyScalar(.94+.055*Math.cos(96*p.getY(i)+Math.sin(40*p.getX(i))))
   if(id===1&&Math.cos(83*p.getY(i))>.7)col.lerp(new T.Color(0xffddc4),.78)
  }
  v.push([p.getZ(i),p.getX(i),p.getY(i),col.r,col.g,col.b,j.getX(i),j.getY(i),j.getZ(i)])
 }
 fs.writeFileSync('work/v2/skin'+id+'.json',JSON.stringify({v,i:[...g.index.array]}))
}
const frames=[]
for(let clip=0;clip<4;clip++)for(let f=0;f<=30;f++){
 const t=f/30,a=t*tau
 const bones=pose([walk,0,0,sit][clip],t)
 if(clip===1||clip===2){
  const rot=(x,y,z,rx,ry,rz)=>new T.Matrix4().makeTranslation(x,y,z)
    .multiply(new T.Matrix4().makeRotationFromEuler(new T.Euler(rx,ry,rz)))
    .multiply(new T.Matrix4().makeTranslation(-x,-y,-z))
  bones[2].multiply(rot(0,1.51,0,.04*Math.sin(a*2),.32*Math.cos(a),.06*Math.sin(a)))
  if(clip===2){
   bones[11]=rot(.205,1.405,0,-.80,0,.23)
   bones[12]=bones[11].clone().multiply(rot(.205,1.105,0,-2.42,0,-.12))
  }
 }
 frames.push(bones.map(b=>b.elements))
}
// Rise over the planted feet. The trunk inclines before the hips extend.
const pivot=(x,y,z,r)=>new T.Matrix4().makeTranslation(x,y,z)
 .multiply(new T.Matrix4().makeRotationX(r)).multiply(new T.Matrix4().makeTranslation(-x,-y,-z))
for(let f=0;f<=30;f++){
 const t=f/30,k=1-t*t*(3-2*t),lean=.49*Math.sin(t*Math.PI)+.23*k
 const hip=-1.24*k,bend=1.84*k
 const lift=.435*(Math.cos(hip)-1)+.401*(Math.cos(hip+bend)-1)
 const z=.435*Math.sin(hip)+.401*Math.sin(hip+bend)
 const pelvis=new T.Matrix4().makeTranslation(0,lift,z)
 const back=pelvis.clone().multiply(pivot(0,.94,0,lean))
 const list=[pelvis,back,back.clone().multiply(pivot(0,1.51,0,-lean*.54))]
 for(const s of [-1,1]){
  const thigh=pelvis.clone().multiply(pivot(s*.096,.94,0,hip))
  const calf=thigh.clone().multiply(pivot(s*.096,.505,0,bend))
  const arm=back.clone().multiply(pivot(s*.205,1.405,0,-.73*k-lean))
  list.push(thigh,calf,calf.clone().multiply(pivot(s*.096,.104,0,-hip-bend)),arm,arm.clone().multiply(pivot(s*.205,1.105,0,-.6*k)))
 }
 list.push(new T.Matrix4())
 frames.push(list.map(b=>b.elements))
}
// Short service walk with level right forearm and cup.
for(let f=0;f<=30;f++){
 let b=pose(walk,f/30)
 const root=b[0]
 b[11]=root.clone().multiply(pivot(.205,1.405,0,-.19))
 b[12]=b[11].clone().multiply(pivot(.205,1.105,0,-1.38))
 b[13]=root.clone().multiply(new T.Matrix4().makeTranslation(.15,1.164,.398))
 frames.push(b.map(a=>a.elements))
}
fs.writeFileSync('work/v2/poses.json',JSON.stringify(frames))
