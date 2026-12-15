// From the project root: node verify.mjs
import {registerHooks} from 'node:module';
import {readFileSync,readdirSync} from 'node:fs';
import {runInThisContext} from 'node:vm';
import assert from 'node:assert/strict';


import RAPIER from './public/vendor/rapier.mjs';
await RAPIER.init();globalThis.RAPIER=RAPIER;
const root=new URL('./public/',import.meta.url);
const read=path=>readFileSync(new URL(path,root),'utf8');
for(const path of ['js/route.js','js/driving.js','js/physics.js','js/dispatch.js'])
  runInThisContext(read(path),{filename:path});
const data=JSON.parse(read('data/izmir.json')),detail=JSON.parse(read('data/izmir_detay.json')),g=prepare(data,detail);
const imports=JSON.parse(read('index.html').match(/<script type="importmap">([^<]+)/)[1]).imports;
registerHooks({resolve(name,context,next){
  return imports[name]?{shortCircuit:true,url:new URL(imports[name],root).href}:next(name,context);
}});
// Rapier embeds a base64 WASM binary. Inspect decoded strings on vendor updates.
const encoded=read('vendor/rapier.mjs').match(/[A-Za-z0-9+/]{80000,}={0,2}/);
assert(encoded,'Rapier WASM kaynağı bulunamadı');
const wasm=Buffer.from(encoded[0],'base64');
assert(WebAssembly.validate(wasm));
assert(!/[/]Users[/]|[/]home[/]|[A-Z]:\\Users\\/i.test(wasm.toString('latin1')));
assert.deepEqual(JSON.parse(read('assets/simgeler/optional.json')),[]);
const {Chase}=await import('./public/js/rider.js'),{T}=await import('./public/js/kit.js');
const {stationing}=await import('./public/js/kordon.js');
stationing(g);
assert(Math.abs(g.kordon352Bakis.x-359.676)<.01&&Math.abs(g.kordon352Bakis.y+1423.138)<.01);
const models=readdirSync(new URL('assets/',root),{recursive:true}).filter(n=>n.endsWith('.glb'));
assert.deepEqual(models.filter(f=>f.startsWith('simgeler/')).sort(),
  ['gar','hisar','konak','pasaport','saat','yali'].map(n=>'simgeler/'+n+'.glb'));
for(const name of models){
  const bytes=readFileSync(new URL('assets/'+name,root));
  const obj=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)));
  assert(obj.extensionsRequired.includes('EXT_meshopt_compression'),name);
  assert((obj.images||[]).every(x=>['image/webp','image/ktx2'].includes(x.mimeType)),name);
}
const edges=g.live.flatMap(n=>n.out);
for(const e of edges)assert(g.clear(e.from,e.to));
for(const s of data.dukkanlar){
  const f=s.front;assert(f&&s.host);
  assert(projection(f,s.host.xy[f.i-1],s.host.xy[f.i]).d<1e-5);
  assert(f.width>0);
  if(s.inside)assert(inside(...s.xy,s.host.xy));
}
const demo=new Ride(g,true);
const camera=new T.PerspectiveCamera(),chase=new Chase(camera,g,demo);
let frames=0,shortened=0;
function nearCar(cam,c){
  if(cam.y>vehicleHeight(c)+.1)return false;
  const x=cam.x-c.x,z=cam.z-c.y,u=Math.cos(c.yaw),v=Math.sin(c.yaw);
  return Math.abs(x*u+z*v)<c.len*.5+.08&&Math.abs(z*u-x*v)<c.w*.5+.08;
}
const ordered=demo.plan.sequence.filter(s=>s.front);
for(const s of ordered)assert(data.dukkanlar.some(q=>q.inside&&q.front===s.front&&q.ad===s.name));
for(let i=0;i<18000&&!demo.ended;i++){
  demo.update(1/60);
  chase.update(demo,1/60,demo.elapsed);frames++;
  const pos=camera.position,eye={x:pos.x,y:pos.z};
  if(chase.back<5.9)shortened++;
  for(const c of demo.traffic.local)assert(!nearCar(pos,c),'kamera araç içinde '+demo.elapsed);
  for(const b of g.blocks.query(nearby(eye,0)))assert(!inside(eye.x,eye.y,b.xy),'kamera duvar içinde');
  const p=demo.position;
  assert(!inside(p.x,p.y,g.sea));
  for(const b of g.blocks.query(nearby(p,0)))assert(!inside(p.x,p.y,b.xy));
}
console.log('Rapier',RAPIER.version(),{frames,shortened,glb:models.length});
assert.equal(demo.count,3);assert.equal(demo.cash,150);
assert(demo.traffic.cars.length===3100);
assert.equal(detail.lights.length,65);
assert(detail.lights.every(t=>Number.isFinite(t.yaw)));
assert(detail.stops.some(t=>t.connected));
assert(g.clear({x:-311,y:-210.2},{x:-302,y:-210.2}));
assert.equal(data.yollar.find(r=>r.id===762695316).lanes,1);
const manual=new Ride(g);
manual.traffic.cars=manual.traffic.local=[];
for(let i=0;i<90;i++)manual.update(1/60,true,false);

assert(manual.speed>9);
const heading=manual.angle;
for(let i=0;i<42;i++)manual.update(1/60,true,false,true,1);
assert(Math.abs(turn(manual.angle-heading))>.3);
assert(Math.abs(manual.roll)>.1&&Math.abs(manual.slip)>.1);
assert(manual.revision>1&&manual.remaining>0);
assert(!manual.edge&&manual.link.length);
const check=(type,x,y,angle)=>{
  const ride=new Ride(g);
  ride.traffic.cars=ride.traffic.local=[];
  ride.position={x,y};ride.angle=angle;ride.speed=15;
  assert(!inside(x,y,g.sea)&&g.clear(ride.position,ride.position));
  for(let i=0;i<100;i++){
    ride.update(1/60,true,false);
    assert(!inside(ride.position.x,ride.position.y,g.sea));
    assert(g.clear(ride.position,ride.position));
    if(ride.lastHit===type&&ride.speed<10)break;
  }
  assert.equal(ride.lastHit,type);
  assert(ride.speed<10&&ride.recoil>0);
  console.log(type,ride.position.x.toFixed(2),ride.position.y.toFixed(2));
};
// Real normal to a storefront and real normal to the long seawall segment.
const f=data.dukkanlar[0].front;
check('bina',f.x+f.nx*4,f.y+f.ny*4,Math.atan2(-f.ny,-f.nx));
const [A,B]=data.sahil[2].slice(4,6),dx=B[0]-A[0],dy=B[1]-A[1],len=Math.hypot(dx,dy);
const nx=dy/len,ny=-dx/len,mx=(A[0]+B[0])/2,my=(A[1]+B[1])/2;
check('rıhtım',mx+nx*6,my+ny*6,Math.atan2(-ny,-nx));
for(const type of ['lamp','palm','baba']){
  const p={x:mx+nx*12,y:my+ny*12,radius:type==='baba'?.075:.25,type};
  g.props.add(p,nearby(p,0));
  check(type,p.x+nx*4,p.y+ny*4,Math.atan2(-ny,-nx));
  p.radius=0;
}
const p={x:mx+nx*17,y:my+ny*17};
assert.equal(g.surface(p).name,'Çim');
assert(g.connector(p).length>0);
const car={x:p.x+2,y:p.y,w:2,len:4.5,yaw:0};

const rider=new Ride(g);
rider.traffic.update=()=>{};
rider.position={x:p.x-5,y:p.y};rider.angle=0;rider.speed=10;
rider.traffic.local=[car];
for(let i=0;i<120&&!rider.lastHit;i++)rider.update(1/60,true,false);
assert.equal(rider.lastHit,'araç');assert(car.hold>0);
const van={x:p.x-5,y:p.y,len:5.65,w:2.05,yaw:Math.PI/2,kind:'van'};
assert(chase.arm.limit(p,1,0,8,2.54,{local:[van]})<4.1);
assert(chase.arm.limit(p,1,0,8,2.54,{local:[]})>7.8);
g.parked.add(van,nearby(van,3));
check('park',p.x,p.y,Math.PI);
console.log({buildings:data.binalar.length,edges:edges.length,signs:data.dukkanlar.length,
  vehicles:demo.traffic.cars.length,pickups:ordered.map(s=>s.name),deliveries:demo.count,
  earnings:demo.cash,metres:Math.round(demo.metres),seconds:demo.elapsed.toFixed(1)});

// Street furniture and through-riding regressions (no browser required).
const {curb}=await import('./public/js/urban.js'),{population}=await import('./public/js/crowd.js');
const world=prepare(JSON.parse(read('data/izmir.json')),JSON.parse(read('data/izmir_detay.json')));
const gaps=[];
for(const t of world.detail.lights){
  const q=curb(world,t,.14,true);
  assert(q,'ışık '+t.id);
  const margin=world.margin(q);
  assert(margin>.14&&Number.isFinite(q.angle));
  gaps.push(margin);world.props.add({...q,radius:.14,type:'signal'},nearby(q,0));
}
console.log('Işık',gaps.length,'en az pay',Math.min(...gaps).toFixed(3));
function freeRide(p,angle){
  const a=new Ride(world);
  a.traffic.cars=a.traffic.local=[];
  a.position={...p};a.angle=angle;a.speed=14;
  return a;
}
const coast=stationing(world),surfaces=new Map();
for(let d=345;d<coast.total-10&&surfaces.size<4;d+=7){
  for(const off of [-2.95,0,9,12,16,18,21,25,30,36,42]){
    const start=point(coast.at(d,off)),name=world.surface(start).name;
    if(!['Çim','Kaldırım','Atatürk Caddesi','Yaya yolu'].includes(name)||surfaces.has(name))continue;
    const yaw=coast.yaw(d);
    if(!Array.from({length:10},(_,i)=>({x:start.x+i*Math.cos(yaw),y:start.y+i*Math.sin(yaw)}))
      .every(q=>world.surface(q).name===name&&world.clear(q,q)&&!world.occupied(q,.7)))continue;
    const a=freeRide(start,yaw);
    for(let i=0;i<30;i++)a.update(1/60,true,false);
    if(!a.lastHit)surfaces.set(name,a.speed);
    a.physics.free();
  }
}
console.log('Zemin',Object.fromEntries(surfaces));
assert.equal(surfaces.size,4);
assert(Math.max(...surfaces.values())-Math.min(...surfaces.values())<.001);
const testRide=new Ride(world);
const edge=testRide.path.at(-1);
const start=transfer(edge,1-8.8/edge.len);
const pass=freeRide(start,edge.angle);
for(let i=0;i<15&&!pass.parcel;i++)pass.update(1/60,true,false);
assert(pass.parcel&&!pass.parcel.delivery&&pass.wait===0&&pass.speed*3.6>40);
console.log('Manuel paket',pass.speed*3.6,'km/sa',pass.plan.sequence[0].name);
const sim=new Ride(world,true),log=[];
for(let i=0;i<9000&&!sim.ended;i++){
  const parcel=sim.parcel,v=sim.speed;
  sim.update(1/60);
  if(sim.parcel!==parcel){
    log.push([sim.parcel.delivery?'teslim':'al',v*3.6]);
    assert(sim.wait===0&&(sim.ended||sim.speed*3.6>40&&sim.plan.sequence.length));
  }
}
assert(log.length===6&&sim.count===3);
console.log('Zincir',log);
const walk={a:[414,-972],b:[424,-1010],angle:-1.313,length:Math.hypot(10,38),mall:true,
  loc:(s,k)=>[414+s*10/Math.hypot(10,38),-972-s*38/Math.hypot(10,38)]};
world.createCrowd=population(world,[walk]);
const slip=freeRide({x:415,y:-975.8},walk.angle);
let fallen;
for(let i=0;i<60&&!fallen;i++){
  slip.update(1/60,true,false);
  fallen=slip.crowd.near.find(w=>w.hit);
}
assert(fallen&&slip.crowd.near.some(w=>w.run>slip.elapsed));
const from={x:fallen.x,y:fallen.y};
for(let i=0;i<32;i++)slip.update(1/60,true,false);
assert(fallen.pitch>1.5&&dist(from,fallen)>1&&slip.speed>=14&&slip.cash===0);
for(let i=0;i<255;i++)slip.update(1/60,false,false);
assert(!fallen.hit&&!fallen.hidden&&!fallen.pitch);
const up={x:fallen.x,y:fallen.y};
for(let i=0;i<45;i++)slip.update(1/60,false,false);
assert(dist(fallen,up)>.4);
console.log("çarpma",car.kick,car.x-p.x);
assert(car.kick&&rider.horn);
for(let i=0;i<7;i++)suspension(car,.05);
assert(car.x>p.x+2.1);
console.log('Yaya ve araç teması geçti');

// Compare the actual sign function with an independent Turkish case conversion.
// node verify.mjs --signs also prints the source / corrected / atlas columns.
const {shops,signText,displayName}=await import('./public/js/signs.js');
const allSigns=[...data.dukkanlar.map(s=>s.ad),...shops,'Köz','Taksi'];
const rows=allSigns.map(source=>{
  const printed=signText(source),expected=displayName(source).replaceAll('i','İ').replaceAll('ı','I').toUpperCase();
  assert.equal(printed,expected,source);
  assert(!/[\u00e2\u00ee\u00fb\u00c2\u00ce\u00db\u2014\ufffd]|[a-zçğıöşü]/u.test(printed),source);
  return [source,displayName(source),printed];
});
assert.equal(signText('Çay Evi'),'ÇAY EVİ');
assert.equal(signText('çiğ ışık, üzüm, gözlük'),'ÇİĞ IŞIK, ÜZÜM, GÖZLÜK');
for(const n of ['index.html','js/guide.js','js/main.js','js/landmarks.js','js/signs.js','js/dispatch.js'])
  assert(!/[\u00e2\u00ee\u00fb\u00c2\u00ce\u00db\u2014\ufffd]/u.test(read(n)),n);
for(const road of data.yollar)assert(!/ Bulvari$| Sokagi$|Square$/.test(displayName(road.ad)));
console.log('Tabela',rows.length,'düzeltilen',rows.filter(r=>r[0]!==r[1]).length);
if(process.argv.includes('--signs'))for(const row of rows)console.log(row.join('\t'));

const shift=new Ride(world);shift.auto=true;
for(let n=0;n<9000&&shift.batch===1;n++)shift.update(1/60);
assert.equal(shift.batch,2);assert.equal(shift.count,3);assert.equal(shift.wait,0);
assert(shift.speed>12&&shift.orders.length===3&&shift.path.length);
console.log('Normal vardiya',shift.batch,shift.speed,shift.orders.length);
for(const direction of [-1,1]){
  const a=new Ride(world);
  a.traffic.cars=a.traffic.local=[];
  for(let i=0;i<65;i++)a.update(1/60,true,false);
  for(let i=0;i<12;i++)a.update(1/60,true,false,false,direction);
  assert(a.roll*direction>.1);
  console.log('Yatış',direction,a.roll.toFixed(4));a.physics.free();
}

// Shared pose texture, indexed meshes, assignment to near/far batches.
const {models:library}=await import('./public/js/assets.js');
const {actors}=await import('./public/js/people.js');
library.heads=JSON.parse(read('assets/heads.json'));
for(const seated of [false,true]){
  const scene=new T.Scene(),group=actors(scene,seated);
  group.reset();
  for(let i=0;i<4;i++)for(const d of [5,40])group.put(i,d,.15,0,0,0,0,1,0xffffff);
  if(!seated)group.put(0,3,.64,0,.151,0,0,1,0xffffff,1.55);
  group.flush();
  assert.equal(scene.children.length,8);
  const shader={vertexShader:'',uniforms:{}};
  scene.children[0].customDepthMaterial.onBeforeCompile(shader);
  const {data,width,height}=shader.uniforms.jointMap.value.image;
  assert([...data].every(x=>Number.isFinite(T.DataUtils.fromHalfFloat(x))));
  const tris=[];
  for(const [i,m] of scene.children.entries()){
    const {position,joints,clipRow}=m.geometry.attributes;
    assert(m.isInstancedMesh&&m.count>0&&m.visible);
    assert.equal(position.count,joints.count);
    assert(Math.max(...m.geometry.index.array)<position.count);
    assert(position.array.every(Number.isFinite));
    for(let k=0;k<joints.count;k++){
      assert(joints.getX(k)<width/3&&joints.getY(k)<width/3);
      assert(joints.getZ(k)>=0&&joints.getZ(k)<=1);
    }
    assert(clipRow.getX(0)>0&&clipRow.getX(0)<height);
    if(!seated&&i===0)assert.equal(clipRow.getX(1),height-1);
    tris.push(m.geometry.index.count/3);
    if(i>=4)assert(tris[i]<tris[i-4]/4);
  }
  console.log(seated?'Oturma':'Yürüme ve düşme',tris);
}
