import {displayName} from './signs.js';
import {T,Batch,canvas,texture,plane,night,time,tau} from './kit.js';
import {strip} from './street.js';
const el=id=>document.getElementById(id);
function put(id,t){if(el(id).textContent!==String(t))el(id).textContent=t}
const coral='#ff7048';
function marker(scene){
  const ctx=canvas(160,200);ctx.fillStyle=coral;
  ctx.beginPath();ctx.arc(80,79,69,Math.PI*.75,Math.PI*2.25);ctx.lineTo(80,188);ctx.fill();
  ctx.fillStyle='#fff6e7';ctx.beginPath();ctx.arc(80,79,32,0,tau);ctx.fill();
  const pin=plane(2.4,3,texture(ctx));pin.material.fog=false;scene.add(pin);
  const ring=new T.Mesh(new T.RingGeometry(7.38,7.5,48),new T.MeshBasicMaterial({color:coral}));
  ring.rotation.x=-Math.PI/2;scene.add(ring);
  return (a,cam)=>{
    const target=a.plan.sequence[0];pin.visible=ring.visible=!!target;if(!target)return;
    const {x,y}=target.node;
    const scale=clamp(dist(a.position,target.node)*.029,.82,5);
    pin.position.set(x,1.8*scale+.32+Math.sin(time.value*3)*.15,y);
    pin.scale.setScalar(scale);pin.quaternion.copy(cam.quaternion);ring.position.set(x,.161,y);
  };
}
function ribbon(scene){
  const mat=new T.ShaderMaterial({side:T.DoubleSide,transparent:true,depthWrite:false,uniforms:{clock:time},
    vertexShader:`varying vec2 v; void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`varying vec2 v;uniform float clock;void main(){
      float x=abs(v.x*2.-1.);
      float tip=abs(fract(v.y*.125+x*.13-clock*.32)-.55);
      float mark=(1.-smoothstep(.017,.035,tip))*(1.-smoothstep(.42,.47,x));
      float a=(1.-smoothstep(.21,.29,x))*.73+.26*pow(1.-x,2.)+mark;
      gl_FragColor=vec4(mix(vec3(1.,.439,.282),vec3(1.,.95,.86),mark),min(a,.97));
    }`});
  let old,line,revision;
  return a=>{
    const head=a.link[0]||a.edge||a.path[0];
    if(head===old&&revision===a.revision)return;old=head;revision=a.revision;
    if(line){scene.remove(line);line.geometry.dispose();line=null}
    if(!head)return;
    const b=new Batch();let s=0;
    for(const e of [...a.link,...(a.edge?[a.edge,...a.path]:a.path)]){
      const x=-Math.sin(e.angle)*1.22,z=Math.cos(e.angle)*1.22;
      const pt=(n,d)=>[n.x+d*x,.151,n.y+d*z];
      b.quad(pt(e.from,1),pt(e.from,-1),pt(e.to,-1),pt(e.to,1),0xffffff,[0,s,1,s,1,s+e.len,0,s+e.len]);
      s+=e.len;if(s>380)break;
    }
    line=b.mesh(mat,false);line.renderOrder=1;scene.add(line);
  };
}
function cartography(g){
  // 0.9 px per metre keeps the wider map within the old canvas area.
  const {l,t,r,b}=g.limit,k=.9,m=el('map').getContext('2d');
  const c=canvas(Math.ceil((r-l)*k),Math.ceil((b-t)*k));
  c.scale(k,k);c.translate(-l,-t);c.fillStyle='#363838';c.fillRect(l,t,r-l,b-t);
  function path(xy,fill,width){
    c.beginPath();for(const p of xy)c.lineTo(...p);
    if(width){c.lineWidth=width;c.strokeStyle=fill;c.stroke()}else{c.fillStyle=fill;c.fill()}
  }
  for(const b of g.data.binalar)path(b.xy,'#494949');
  for(const p of g.data.parklar)path(p.xy,'#475748');
  for(const z of g.closed)path(z.xy,'#3f4040');
  path(g.sea,'#1f333e');
  for(const r of g.data.yollar)path(r.xy,r.sinif==='yaya'?'#606360':'#868580',r.genislik);
  return a=>{
    const {x,y}=a.position;
    m.save();m.fillStyle='#272929';m.fillRect(0,0,500,352);
    m.translate(250,230);m.rotate(-Math.PI/2-a.angle);m.scale(1.62,1.62);m.translate(-x,-y);
    m.drawImage(c.canvas,l,t,r-l,b-t);
    m.beginPath();m.moveTo(x,y);
    for(const e of a.link)m.lineTo(e.to.x,e.to.y);
    if(a.edge)m.lineTo(a.edge.to.x,a.edge.to.y);
    for(const e of a.path)m.lineTo(e.to.x,e.to.y);
    m.strokeStyle=coral;m.lineWidth=6;m.stroke();
    const goal=a.plan.sequence[0]?.node;
    if(goal){m.beginPath();m.arc(goal.x,goal.y,7,0,tau);m.fillStyle=coral;m.fill();m.strokeStyle='#fff6ea';m.lineWidth=2;m.stroke()}
    m.restore();
    m.beginPath();m.moveTo(250,202);m.lineTo(268,247);m.lineTo(250,240);m.lineTo(232,247);m.closePath();
    m.strokeStyle='#211e1b';m.lineWidth=5;m.stroke();m.fillStyle='#fff9ef';m.fill();
  };
}

// Unlock sound on a real input, including a click during a running demo.
function feedback(scene){
  let audio,lastParcel,lastHorn;
  function unlock(){
    if(!window.AudioContext)return;
    audio??=new AudioContext();
    if(audio.state==='suspended')audio.resume().catch(()=>{});
  }
  for(const event of ['pointerdown','keydown'])window.addEventListener(event,unlock);
  function tone(hz,offset,span,type='sine',level=.053){
    if(audio?.state!=='running')return;
    const start=audio.currentTime+offset,osc=audio.createOscillator(),amp=audio.createGain();
    osc.type=type;osc.frequency.value=hz;
    amp.gain.setValueAtTime(0,start);amp.gain.linearRampToValueAtTime(level,start+.016);
    amp.gain.exponentialRampToValueAtTime(.0001,start+span);
    osc.connect(amp).connect(audio.destination);osc.start(start);osc.stop(start+span+.01);
  }
  const box=new Batch();
  box.box(0xc18853,0,0,0,.45,.34,.35);
  box.box(0xffecd2,0,0,0,.08,.347,.358);
  box.box(0xff7048,0,0,0,.455,.053,.355);
  const pack=box.mesh(new T.MeshStandardMaterial({vertexColors:true}),false);
  pack.name='paket';pack.visible=false;scene.add(pack);
  return a=>{
    if(a.horn&&lastHorn!==a.horn){
      lastHorn=a.horn;for(const hz of [337,424])tone(hz,0,.39,'triangle',.064);
    }
    const e=a.parcel,k=e?(a.elapsed-e.time)/.56:1;
    if(e&&lastParcel!==e){
      lastParcel=e;
      (e.delivery?[660,880,1320]:[523,784]).forEach((hz,i)=>tone(hz,i*.074,.26));
      if(e.delivery){
        const note=el('notice');
        note.animate([{transform:'translate(-50%,12px)',opacity:.3},{transform:'translate(-50%,0)',opacity:1}],{duration:220});
      }
    }
    pack.visible=k<1&&!e.delivery;
    if(!pack.visible)return;
    const f=1-(1-k)**2,p=a.position;
    pack.position.set(e.from.x*(1-f)+(p.x-.46*Math.cos(a.angle))*f,
      1.36+Math.sin(k*Math.PI)*1.52,e.from.y*(1-f)+(p.y-.46*Math.sin(a.angle))*f);
    pack.rotation.set(.35*k,k*4,Math.sin(k*Math.PI)*.4);pack.scale.setScalar(1-f*.62);
  };
}
export function guide(scene,g){
  const fx=feedback(scene);
  const draw=cartography(g),updateRoute=ribbon(scene),pin=marker(scene);
  let prev,stamp=-1;
  return (a,cam,t)=>{
    fx(a);updateRoute(a);pin(a,cam);
    if(t-stamp<.075&&prev===a.plan)return;stamp=t;
    const next=a.plan.sequence[0],sec=Math.ceil(a.time),p=a.position;
    if(!el('mapbox').hidden)draw(a);
    put('road',displayName(a.road||''));put('timer',String(Math.floor(sec/60)).padStart(2,'0')+':'+String(sec%60).padStart(2,'0'));
    put('done',a.count);put('cash',a.cash+' ₺');put('speed',Math.round(a.speed*3.6));
    el('bar').style.width=Math.min(100,100*a.speed/21)+'%';
    put('area',p.x>250&&p.y> -520&&p.y<340?'Kültürpark, İzmir':p.x>700&&p.y< -1340?'Liman önü, İzmir':
      p.y< -585?'Alsancak, İzmir':p.y< -230?'Kordon, İzmir':p.y<250?'Pasaport, İzmir':'Konak, İzmir');
    put('task',a.intent?(a.intent>0?'Sağa dönülecek':'Sola dönülecek'):next?(next.building?'Rota asistanı · Teslim et':'Rota asistanı · Paketi al'):'Tur tamamlandı');
    put('target',next?(next.place?next.name+' · #'+next.order.id:next.building?displayName(next.street)+' · #'+next.order.id:displayName(next.name)):'Tüm paketler teslim edildi');
    put('distance',a.remaining>999?(a.remaining/1000).toFixed(1).replace('.',',')+' km':Math.round(a.remaining)+' m');
    const join=a.link[0]?.to||a.edge?.to||a.path[0]?.to;
    const bend=a.edge&&a.path[0]&&a.edge.len-a.progress<24?turn(a.path[0].angle-a.edge.angle):
      join?turn(Math.atan2(join.y-p.y,join.x-p.x)-a.angle):0;
    el('arrow').setAttribute('d',Math.abs(bend)<.56?'M20 34V6M9 17 20 6l11 11':'M10 34V21Q10 14 17 14H34M24 4l10 10-10 10');
    el('arrow').style.transform=bend<0?'scaleX(-1)':'';
    if(prev!==a.plan){
      prev=a.plan;el('list').replaceChildren();
      for(const o of a.orders){
        const row=document.createElement('div'),name=document.createElement('span'),state=document.createElement('small');
        name.textContent=displayName(o.pick.name);state.textContent=o.done?'Teslim':o.picked?'Çantada':o.fee+' ₺';
        row.className='line '+(o.done?'finished':o===next?.order?'active':'');row.append(name,state);el('list').append(row);
      }
      put('total',a.orders.filter(o=>!o.done).length+' aktif');
      const saving=(a.comparison.fifo-a.comparison.best)/AVG;
      put('save','Yapay zeka ile '+saving.toFixed(1).replace('.',',')+' dk kazanç');
    }
    const notice=a.until>a.elapsed;
    el('notice').hidden=!notice;if(notice)put('notice',a.notice.split(' · ').map(displayName).join(' · '));
    el('hud').classList.toggle('moving',a.started&&!a.paused&&a.speed>.1);
    el('keys').hidden=a.auto;el('auto').classList.toggle('running',a.auto);
    put('auto',a.demo?'Demo · Otomatik sürüş':a.auto?'Sürüşü devral':'Otomatik sürüş');

  };
}
