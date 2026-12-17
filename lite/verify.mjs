// From the project root: node verify.mjs
import {registerHooks} from 'node:module';
import {readFileSync,readdirSync} from 'node:fs';
import {runInThisContext} from 'node:vm';
import assert from 'node:assert/strict';


import RAPIER from './public/vendor/rapier.mjs';
await RAPIER.init();globalThis.RAPIER=RAPIER;
const root=new URL('./public/',import.meta.url);
const read=path=>readFileSync(new URL(path,root),'utf8');
for(const path of ['js/route.js','js/driving.js','js/physics.js','js/rules.js','js/dispatch.js'])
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
// The demo keeps every rule: three fees, three clean delivery bonuses and
// a yield bonus for each walker it waited for. No fine, no contact.
const fees=demo.orders.reduce((sum,o)=>sum+o.fee,0);
assert.equal(demo.count,3);assert.equal(demo.fines,0);assert(!demo.lastHit,'demo teması '+demo.lastHit);
assert.equal(demo.cash,fees+3*RULES.clean+demo.yields*RULES.yield);
assert.deepEqual(demo.orders.map(o=>o.drop.name),['Alsancak Garı','1472 İş Hanı','Liman Önü']);
assert(demo.traffic.cars.length===3100);
assert.equal(detail.lights.length,71);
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
// Kordon quay south of Gündoğdu. The coast is stored head to tail from the port.
const quay=data.sahil.find(s=>s[0][0]===93.5&&s[0][1]===-995.3);
const [A,B]=quay.slice(4,6),dx=B[0]-A[0],dy=B[1]-A[1],len=Math.hypot(dx,dy);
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
// Through-riding only: no traffic and no braking for lights in this chain.
const sim=new Ride(world,true),log=[];
sim.traffic.cars=sim.traffic.local=[];sim.caution=()=>Infinity;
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
assert(fallen.pitch>1.5&&dist(from,fallen)>1&&slip.speed>=14);
// Every walker hit costs 600 TL once and cancels the clean delivery bonus.
assert(slip.crowd.falls>=1);
assert.equal(slip.cash,-RULES.walker*slip.crowd.falls);assert.equal(slip.fines,RULES.walker*slip.crowd.falls);assert(slip.violation);
assert.equal(slip.notice,'Yayaya çarptın - 600 TL ceza');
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
for(const n of ['index.html','js/guide.js','js/main.js','js/landmarks.js','js/signs.js','js/dispatch.js','js/rules.js'])
  assert(!/[\u00e2\u00ee\u00fb\u00c2\u00ce\u00db\u2014\ufffd]/u.test(read(n)),n);
for(const road of data.yollar)assert(!/ Bulvari$| Sokagi$|Square$/.test(displayName(road.ad)));
console.log('Tabela',rows.length,'düzeltilen',rows.filter(r=>r[0]!==r[1]).length);
if(process.argv.includes('--signs'))for(const row of rows)console.log(row.join('\t'));

const shift=new Ride(world);shift.auto=true;
shift.traffic.cars=shift.traffic.local=[];
for(let n=0;n<12000&&shift.batch===1;n++)shift.update(1/60);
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

// --- Wide İzmir (t38): data limits, closed parcels and named stops.
{
  const raw=JSON.parse(read('data/izmir.json')),bytes=['izmir','izmir_detay'].map(n=>Buffer.byteLength(read('data/'+n+'.json')));
  assert.deepEqual(raw.bbox,[38.411,27.121,38.449,27.158]);
  assert(raw.birim.endsWith('merkez 38.4270,27.1380'),'başlangıç noktası kaydı');
  // The wider map must stay below the old 3,47 MB pair: no repeated road
  // coordinates and no empty building fields in the file.
  assert(!('xy' in raw.yollar[0])&&raw.binalar.every(b=>b.kat!==null&&b.ad!==''));
  assert(bytes[0]+bytes[1]<3.2e6,'harita verisi '+bytes);
  const {l,t,r,b}=world.limit;
  assert.deepEqual([l,t,r,b],raw.sinir);
  assert(l< -1400&&t< -2400&&r>1700&&b>1700);
  for(const n of world.live)assert(n.x>l&&n.x<r&&n.y>t&&n.y<b,'ağ sınır dışında');
  // Restricted parcels: outline only, nothing mapped inside, not drivable.
  assert.equal(raw.kapali.length,6);
  for(const zone of raw.kapali){
    for(const item of [...raw.binalar,...raw.parklar])assert(!item.xy.some(([x,y])=>inside(x,y,zone)));
    for(const s of [...raw.dukkanlar,...raw.simgeler])assert(!inside(...s.xy,zone));
    for(const key of ['trees','benches','lights','stops','crossings'])
      for(const s of detail[key])assert(!inside(...s.xy,zone));
    const [x,y]=zone[0],[u,v]=zone[Math.floor(zone.length/2)];
    assert(!world.clear({x,y},{x:u,y:v}));
  }
  assert(!/askeri|military/i.test(read('data/izmir.json')+read('data/izmir_detay.json')));
  assert.deepEqual(world.places.map(s=>s.name),['Alsancak Garı','Liman Önü','Lozan Kapısı','Montrö Kapısı',
    '9 Eylül Kapısı','1472 İş Hanı','1476 Otopark Girişi','1469 Kitapçısı']);
  for(const s of world.places){
    assert(s.node.live&&dist(s.src,s.node)<25,s.name);
    assert(Number.isFinite(world.length(world.start,s.node))&&Number.isFinite(world.length(s.node,world.start)),s.name);
  }
  assert.equal(world.start,world.place('Alsancak Garı').node);
  console.log('Geniş harita',{bayt:bytes,toplam:bytes[0]+bytes[1],kapalı:raw.kapali.length,
    canlıDüğüm:world.live.length,durak:world.places.length});
}

// --- Traffic rules (t36, t40, #18). Each scenario drives the rule checker
// along a line in the frame of one approach: metres past the stop line and
// metres to the right of the street axis. Lamp: green 0-11 s, amber 11-13 s, red 13-28 s.
{
  const arms=world.arms,solo=arms.filter(a=>a.junction.arms.length===1&&a.edge.road.tekyon&&a.at>16);
  assert(arms.length>=60&&world.junctions.length>=20&&solo.length>0);
  for(const j of world.junctions){
    // Streets crossing the widest approach never share its green. Parallel ones do.
    const main=j.arms.reduce((a,b)=>b.half>a.half?b:a);
    for(const a of j.arms){
      const cos=Math.abs(a.ux*main.ux+a.uy*main.uy);
      if(cos<.7)assert.notEqual(a.phase,main.phase,'kesişen kol aynı fazda');
      if(cos>.8)assert.equal(a.phase,main.phase,'paralel kol ayrı fazda');
    }
  }
  for(const a of arms){
    assert(a.edge.live!==false&&a.edge.signal.arm===a&&a.at>=0&&a.at<=a.edge.len+1e-6);
    assert(lampState(a,-a.phase+5)===2&&lampState(a,-a.phase+12)===1&&lampState(a,-a.phase+20)===0);
  }
  const arm=solo.sort((a,b)=>b.half-a.half)[0],edge=arm.half+3;
  const at=([long,side])=>({x:arm.x+arm.ux*long-arm.uy*side,y:arm.y+arm.uy*long+arm.ux*side});
  function rider(sec,start){
    const r=new Ride(world);
    r.traffic.cars=r.traffic.local=[];r.position=at(start);r.angle=arm.edge.angle;
    r.traffic.clock=(sec-arm.phase+56)%28;
    return r;
  }
  const lamp=r=>lampState(arm,r.traffic.clock);
  function glide(r,points,speed=8){
    for(let i=1;i<points.length;i++){
      const a=at(points[i-1]),b=at(points[i]),n=Math.max(1,Math.ceil(dist(a,b)/(speed/60)));
      for(let k=1;k<=n;k++){
        const before=r.position;
        r.position={x:a.x+(b.x-a.x)*k/n,y:a.y+(b.y-a.y)*k/n};
        r.angle=Math.atan2(b.y-a.y,b.x-a.x);r.speed=speed;r.traffic.clock+=1/60;r.elapsed+=1/60;
        r.enforce(before,1/60);
      }
    }
  }
  function wait(r,seconds){
    for(let k=0;k<seconds*60;k++){r.speed=0;r.traffic.clock+=1/60;r.elapsed+=1/60;r.enforce(r.position,1/60)}
  }
  const results={};
  function scenario(name,sec,points,fines,speed){
    const r=rider(sec,points[0]);
    glide(r,points,speed);
    assert.equal(r.fines,fines,name);assert.equal(r.cash,0-fines,name);assert.equal(r.violation,fines>0,name);
    if(fines)assert.equal(r.notice,'Kırmızı ışık ihlali - 90 TL ceza');
    results[name]=0-fines;
    return r;
  }
  // 1. Straight through on red.
  assert.equal(lamp(scenario('içinden',14,[[-12,0],[10,0]],90)),0);
  // 2 and 3. Around the line on either side, then into the junction.
  scenario('soldan etrafından',14,[[-12,-edge-2],[2.5,-edge-2],[2.5,0]],90);
  scenario('sağdan etrafından',14,[[-12,edge+2],[2.5,edge+2],[2.5,0]],90);
  // 4. Along either sidewalk, past the end of the line.
  scenario('sağ kaldırımdan',14,[[-12,arm.half+1.5],[10,arm.half+1.5]],90);
  scenario('sol kaldırımdan',14,[[-12,-arm.half-1.5],[10,-arm.half-1.5]],90);
  // 5. Green and amber entries are free.
  assert.equal(lamp(scenario('yeşilde',1,[[-12,0],[10,0]],0)),2);
  assert.equal(lamp(scenario('sarıda',11.2,[[-12,0],[2,0]],0)),1);
  // 6. The lamp turns red while the bike is inside.
  {
    const r=scenario('içerideyken kırmızı',9.6,[[-12,0],[2,0]],0);
    assert.equal(lamp(r),1);wait(r,4);assert.equal(lamp(r),0);
    glide(r,[[2,0],[12,0]]);
    assert.equal(r.fines,0);assert.equal(r.cash,0);
  }
  // 7. One fine per crossing. A second crossing after leaving is a second fine.
  {
    const r=scenario('aynı geçişte tek ceza',14,[[-12,0],[3,0],[3,2],[1,-2],[5,1],[14,0]],90);
    glide(r,[[14,0],[14,edge+8],[-12,edge+8],[-12,0]],12);
    assert.equal(r.fines,90);
    glide(r,[[-12,0],[10,0]]);
    assert.equal(lamp(r),0);assert.equal(r.fines,180);assert.equal(r.cash,-180);
    results['çıkıp yeniden giriş']=-180;
  }
  // 8. Right turn on red.
  scenario('kırmızıda sağa dönüş',14,[[-12,0],[2.5,0],[2.5,edge+12]],90);
  // 9. Against the flow, beside the junction and stopping short are not entries.
  scenario('ters yönden',14,[[14,0],[-12,0]],0);
  scenario('uzaktan geçiş',14,[[-12,edge+7],[12,edge+7]],0);
  scenario('çizgiden önce durma',14,[[-12,0],[-1.4,0]],0);
  // 10. Yield: stopped at the line while the walker crosses. Paid once per crossing.
  {
    const r=rider(13.2,[-14,0]);
    glide(r,[[-14,0],[-1.6,0]]);
    assert.equal(lamp(r),0);assert.equal(r.yields,0);
    wait(r,1.2);
    assert(zebraWalker(arm,r.traffic.clock).walking);
    assert.equal(r.yields,1);assert.equal(r.cash,RULES.yield);assert.equal(r.notice,'Yayaya yol verdin - 10 TL bonus');
    wait(r,13.5);assert.equal(lamp(r),2);
    glide(r,[[-1.6,0],[14,0]]);
    assert.equal(r.fines,0);assert(!r.violation);
    glide(r,[[14,0],[14,edge+8],[-14,edge+8],[-14,0],[-1.6,0]],12);
    wait(r,28);
    assert.equal(r.yields,1);assert.equal(r.cash,RULES.yield);
    results['yol verme']=RULES.yield;
  }
  // 11. The same crossing with the real solver: manual throttle through red and through green.
  for(const [sec,cash] of [[14,-RULES.red],[1,0]]){
    const mine=g.arms.find(a=>a.edge.road.id===arm.edge.road.id&&Math.abs(a.x-arm.x)<.01&&Math.abs(a.y-arm.y)<.01);
    const r=new Ride(g);
    r.traffic.cars=r.traffic.local=[];
    r.position={x:mine.x-mine.ux*14,y:mine.y-mine.uy*14};r.angle=mine.edge.angle;r.speed=10;
    r.traffic.clock=(sec-mine.phase+56)%28;
    for(let i=0;i<150;i++)r.update(1/60,true,false);
    assert((r.position.x-mine.x)*mine.ux+(r.position.y-mine.y)*mine.uy>10,'kavşak geçilemedi');
    assert.equal(r.cash,cash);assert.equal(r.fines,0-cash);
    r.physics.free();
  }
  results['gerçek sürüş kırmızı/yeşil']=[-RULES.red,0];
  // 12. A walker on the zebra: running the red light into them costs both fines.
  {
    const outcomes=new Set();
    for(let sec=14;sec<24;sec+=.25){
      const r=new Ride(world);
      r.traffic.cars=r.traffic.local=[];
      r.position=at([-14,0]);r.angle=arm.edge.angle;r.speed=10;
      r.traffic.clock=(sec-arm.phase+56)%28;
      for(let i=0;i<150;i++)r.update(1/60,true,false);
      outcomes.add(r.cash);r.physics.free();
    }
    assert(outcomes.has(-RULES.red-RULES.walker),'geçitte yayaya çarpma '+[...outcomes]);
    for(const cash of outcomes)assert([-RULES.red,-RULES.red-RULES.walker].includes(cash),'beklenmeyen tutar '+cash);
    results['geçitte yayaya çarpma']=-RULES.red-RULES.walker;
  }
  // 13. A fine cancels the clean delivery bonus of the parcel on board, not of the next ones.
  {
    const r=new Ride(g,true);
    r.rule(-RULES.red);
    for(let i=0;i<18000&&!r.ended;i++)r.update(1/60);
    const fees=r.orders.reduce((sum,o)=>sum+o.fee,0);
    assert.equal(r.count,3);assert.equal(r.fines,RULES.red);
    assert.equal(r.cash,fees-RULES.red+2*RULES.clean+r.yields*RULES.yield);
    results['ihlalden sonra teslimat']=r.cash;
    r.physics.free();
  }
  console.log('Kırmızı ışık',{kol:arms.length,kavşak:world.junctions.length,yol:arm.edge.road.ad,...results});
}

// --- Routes into the new area. The autopilot obeys every light on the way.
{
  function courier(from,stops,limit=900){
    const r=new Ride(world,true);
    r.traffic.cars=r.traffic.local=[];r.time=limit;
    r.node=from;r.position={x:from.x,y:from.y};r.edge=null;r.progress=0;
    r.orders=stops.map(([pick,drop],i)=>{
      const o={id:i+1,pick:{...pick},drop:{...drop},fee:35+5*Math.ceil(world.length(pick.node,drop.node)/150)};
      o.pick.order=o.drop.order=o;return o;
    });
    r.replan();r.comparison=r.plan;r.angle=r.path[0].angle;
    const reach={l:Infinity,t:Infinity,r:-Infinity,b:-Infinity};
    let waited=0;
    for(let i=0;i<limit*60&&!r.ended;i++){
      r.update(1/60);
      const p=r.position;
      reach.l=Math.min(reach.l,p.x);reach.r=Math.max(reach.r,p.x);reach.t=Math.min(reach.t,p.y);reach.b=Math.max(reach.b,p.y);
      assert(!inside(p.x,p.y,world.sea));
      for(const b of world.blocks.query(nearby(p,0)))assert(!inside(p.x,p.y,b.xy),'yapı içinde');
      if(r.speed<.05&&[...r.patrol.wait.keys()].some(a=>lampState(a,r.traffic.clock)===0&&dist(a,p)<8))waited+=1/60;
    }
    assert.equal(r.count,stops.length);assert.equal(r.fines,0);assert(r.complete);
    return {reach,waited,metres:Math.round(r.metres),seconds:Math.round(r.elapsed),cash:r.cash,r};
  }
  const shop=(x,y)=>world.nearest(world.shops,{x,y}),place=n=>world.place(n);
  // Old start on the Kordon at Gündoğdu, up to the port front and the station.
  const kordon=world.stop({x:204,y:-965},5);
  const north=courier(kordon,[[shop(420,-1280),place('Liman Önü')],[shop(787,-1344),place('Alsancak Garı')]]);
  assert(north.reach.t< -1380&&north.reach.r>930);
  // From the station to the three Kültürpark gates.
  const gates=courier(world.start,[[shop(339,-324),place('Lozan Kapısı')],[shop(297,-101),place('Montrö Kapısı')],[shop(437,318),place('9 Eylül Kapısı')]]);
  assert(gates.reach.b>300&&gates.waited>1,'kapı rotasında ışık beklenmedi');
  // Past the old data box: the old world wall stood at x = 1223 m.
  const home=world.nearest(world.homes.filter(h=>h.node.x>1420&&h.node.x<1600&&Math.abs(h.node.y+400)<500),{x:1500,y:-400});
  const east=courier(world.start,[[shop(799,-1348),home]]);
  assert(east.reach.r>1400&&east.reach.r<world.limit.r);
  console.log('Yeni alan rotaları',Object.fromEntries(Object.entries({kordonLiman:north,kapılar:gates,doğu:east})
    .map(([k,v])=>[k,{metre:v.metres,saniye:v.seconds,ışıkBekleme:+v.waited.toFixed(1),kazanç:v.cash}])));
  for(const v of [north,gates,east])v.r.physics.free();
}
