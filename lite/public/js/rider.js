import {CameraArm} from './camera.js';
import {model,physical} from './assets.js';
import {T,Batch,night,solid,plane,canvas,texture,tau} from './kit.js';
const ink=0x20262b,tire=0x12171c,coral=0xff7048,cream=0xfff0d4,steel=0xa2aca9,navy=0x274252;

function rounded(b,col,x,y,z,w,h,d,r){
  const g=new T.BoxGeometry(w,h,d,6,6,6),p=g.attributes.position;
  const v=new T.Vector3(),n=new T.Vector3(),limit=new T.Vector3(w/2-r,h/2-r,d/2-r);
  for(let i=0;i<p.count;i++){
    v.fromBufferAttribute(p,i);n.copy(v).clamp(limit.clone().negate(),limit);
    v.sub(n).normalize().multiplyScalar(r).add(n);
    p.setXYZ(i,v.x,v.y,v.z);
  }
  g.computeVertexNormals();b.add(g,col,x,y,z,1,1,1);
}

export function courier(scene){
  const group=new T.Group(),bike=new T.Group(),b=new Batch(),wheels=[];
  scene.add(group);group.add(bike);
  const paint=physical({vertexColors:true,roughness:.45,metalness:.07,side:T.DoubleSide});
  for(const {geo,material} of model('scooter',[.738,1.43,2.07])){
    const mat=physical({map:material.map,color:0xff9164,roughness:.29,metalness:.24,side:T.DoubleSide});
    const m=new T.Mesh(geo,mat);m.castShadow=m.receiveShadow=true;bike.add(m);
  }
  for(const z of [-.702,.715]){
    const w=new Batch();
    w.cyl(ink,0,0,0,.171,.141,.171,28,0,0,Math.PI/2);
    for(let i=0;i<7;i++)w.box(steel,0,0,0,.15,.31,.019,i*Math.PI/7);
    w.cyl(steel,0,0,0,.052,.18,.052,16,0,0,Math.PI/2);
    const m=w.mesh(paint);m.position.set(0,.275,z);bike.add(m);wheels.push(m);
  }
  b.box(ink,0,.495,-.951,.23,.3,.045,-.32);
  b.box(cream,0,.48,-.99,.22,.126,.017,-.32);
  b.oval(ink,0,.902,-.27,.24,.095,.43);
  b.rod(steel,[.18,.31,-.37],[.211,.38,-.975],.069,.083);
  b.rod(ink,[-.42,1.12,.43],[.42,1.12,.43],.029);
  b.oval(tire,0,.988,-.15,.238,.141,.245);
  for(const d of [-1,1]){
    b.rod(steel,[d*.28,1.14,.49],[d*.443,1.41,.58],.014);
    b.oval(ink,d*.443,1.41,.59,.091,.072,.035);
    b.oval(steel,d*.443,1.41,.57,.079,.056,.026);
    b.oval(0xffb042,d*.242,.748,-.91,.067,.046,.055);
    const knee=[d*.212,.754,.24],boot=[d*.208,.43,.093];
    b.rod(navy,[d*.136,.984,-.2],knee,.129,.104,12);
    b.oval(navy,...knee,.11,.11,.11);
    b.rod(navy,knee,boot,.107,.071,12);
    b.oval(ink,...boot,.086,.089,.176);
    b.oval(cream,d*.208,.369,.093,.089,.035,.172);
    const elbow=[d*.352,1.157,.155],hand=[d*.386,1.121,.425];
    b.rod(navy,[d*.21,1.392,-.01],elbow,.111,.087,12);
    b.oval(navy,...elbow,.09,.09,.09);
    b.rod(navy,elbow,hand,.089,.068,12);
    b.rod(cream,[d*.36,1.15,.23],[d*.37,1.14,.277],.089);
    b.oval(tire,...hand,.082,.081,.114);
  }
  b.oval(navy,0,1.248,-.082,.284,.372,.214,.24);
  b.oval(ink,0,1.516,.018,.177,.131,.136);
  b.oval(cream,0,1.735,.066,.217,.236,.237);
  b.oval(0x192a34,0,1.738,.13,.225,.155,.21);
  b.oval(coral,0,1.838,.057,.221,.133,.237);
  b.oval(ink,0,1.696,-.146,.13,.047,.035);
  // Insulated pack, reinforced lid, reflective tape and a hand-drawn parcel mark.
  rounded(b,ink,0,1.267,-.444,.614,.633,.474,.068);
  rounded(b,coral,0,1.265,-.46,.593,.594,.474,.057);
  rounded(b,ink,0,1.524,-.451,.622,.097,.515,.039);
  rounded(b,coral,0,1.563,-.451,.629,.076,.523,.036);
  b.box(cream,0,1.071,-.701,.552,.041,.01);
  for(const d of [-1,1]){
    b.box(ink,.242*d,1.258,-.704,.026,.437,.015);
    b.box(cream,.3*d,1.071,-.452,.011,.041,.411);
    b.box(steel,.242*d,1.396,-.72,.045,.056,.018);
  }
  bike.add(b.mesh(paint));
  const ctx=canvas(256,256);ctx.strokeStyle='#fff6dc';ctx.lineWidth=14;ctx.lineJoin='round';
  ctx.beginPath();ctx.moveTo(127,18);ctx.lineTo(229,72);ctx.lineTo(229,181);ctx.lineTo(127,238);
  ctx.lineTo(27,181);ctx.lineTo(27,72);ctx.closePath();ctx.lineTo(128,128);ctx.lineTo(229,72);ctx.moveTo(128,128);ctx.lineTo(128,238);
  ctx.moveTo(77,45);ctx.lineTo(178,100);ctx.lineTo(178,145);ctx.stroke();
  const mark=plane(.274,.274,texture(ctx));mark.position.set(0,1.296,-.714);mark.rotation.y=Math.PI;bike.add(mark);
  const rear=new T.Mesh(new T.SphereGeometry(1,12,8),new T.MeshBasicMaterial({color:0xff4733}));
  rear.position.set(0,.737,-.993);rear.scale.set(.162,.069,.058);bike.add(rear);
  const shadow=canvas(128,128),rad=shadow.createRadialGradient(64,64,0,64,64,64);
  rad.addColorStop(0,'#111315db');rad.addColorStop(.55,'#11131582');rad.addColorStop(1,'#11131500');
  shadow.fillStyle=rad;shadow.fillRect(0,0,128,128);
  const contact=plane(1.65,3.45,texture(shadow));contact.rotation.x=-Math.PI/2;contact.position.y=.024;group.add(contact);
  const head=new T.SpotLight(0xffebbb,0,23,.42,.61,1.35);head.position.set(0,1.1,.83);head.target.position.set(0,.04,7);
  group.add(head,head.target);
  let roll=0;
  return (a,dt,drift,brake)=>{
    roll+=(a.roll-roll)*(1-Math.exp(-dt*13));
    group.position.set(a.position.x,a.base+(a.lift||0),a.position.y);group.rotation.y=Math.PI/2-a.angle;
    bike.rotation.z=roll;bike.rotation.y=-a.slip*.28;
    for(const w of wheels)w.rotation.x=a.metres/.316;
    rear.material.color.set(brake||drift?0xff9474:0xef3726);head.intensity=night.value*88;
  };
}

export class Chase{
  constructor(cam,g,a){
    this.arm=new CameraArm(g);this.cam=cam;this.g=g;this.yaw=a.angle;this.mode=0;this.back=6;this.yaw-=.185;this.height=3.25;
  }
  update(a,dt,t){
    const {x,y}=a.position,fast=a.speed/14;
    const cinema=a.demo&&this.mode===0;
    const stop=a.plan.sequence[0];
    const approach=stop?.front?clamp(1-(a.remaining-7)/28,0,1):0;
    const storefront=stop?.front?turn(Math.atan2(stop.front.y-y,stop.front.x-x)-a.angle):0;
    const bias=cinema?(.35*Math.sin(t*.26)-.18)*(1-approach)+approach*storefront*.78:!a.started?-.185:0;
    let target=a.angle+bias;
    if(a.edge&&a.path[0]&&a.edge.len-a.progress<8)target+=turn(a.path[0].angle-a.angle)*.28*(1-(a.edge.len-a.progress)/8);
    this.yaw+=turn(target-this.yaw)*(1-Math.exp(-dt*5.9));
    const u=Math.cos(this.yaw),v=Math.sin(this.yaw);
    const range=[5.96,8.9,3.62][this.mode]+fast*.85+(cinema?.97+.9*Math.cos(t*.23):0);
    const height=[2.87,6.55,1.87][this.mode]+(cinema?1.18+Math.sin(t*.21)*1.16:0);
    this.height+=(height-this.height)*(1-Math.exp(-dt*5));
    const back=this.arm.limit(a.position,u,v,range,this.height,a.traffic);
    this.back=Math.min(back,this.back+(back-this.back)*(1-Math.exp(-dt*4)));
    const close=1-this.back/range,cam=this.cam;
    cam.position.set(x-u*this.back,this.height+(1.61-this.height)*close,y-v*this.back);
    if(this.back<1.46)cam.position.set(x,2.26,y);
    cam.lookAt(x+u*2.7,1.24+close*.55,y+v*2.7);
    cam.fov+=([57,54,65][this.mode]+fast*7-cam.fov)*(1-Math.exp(-dt*3));cam.updateProjectionMatrix();
  }
}
