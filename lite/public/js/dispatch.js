'use strict';
const AVG=300; // comparison model: metres per minute, both strategies
const transfer = (e,t)=>({x:e.from.x+(e.to.x-e.from.x)*t,y:e.from.y+(e.to.y-e.from.y)*t});
class Shift {
  constructor(graph,demo=false){
    this.g=graph;
    this.demo=demo;
    this.auto=demo;
    this.started=demo;
    this.time=300;
    this.elapsed=0;
    this.metres=this.cash=this.count=this.saved=this.batch=0;
    this.speed=this.wait=this.intent=this.intentTTL=this.progress=0;
    this.newBatch();
    this.angle=this.path[0].angle;
    this.road=this.path[0].road.ad;
  }
  newBatch(){
    this.batch++;
    this.origin=this.node;
    this.before=this.metres;
    const g=this.g;
    const make=(shop,home,i)=>{
      const o={id:i+1,pick:{...shop},drop:{...home},fee:35+5*Math.ceil(g.length(shop.node,home.node)/150)};
      o.pick.order=o.drop.order=o;
      return o;
    };
    const stops=[this.node];
    const choose=(list,center)=>{
      const sorted=list.filter(s=>stops.every(n=>dist(n,s.node)>80))
        .sort((a,b)=>dist(a.node,center)-dist(b.node,center));
      const s=sorted[Math.floor(Math.random()*Math.min(8,sorted.length))];
      stops.push(s.node);return s;
    };
    const goal=this.node.y>400?{x:-310,y:-200}:this.node.y< -600?{x:-400,y:0}:
      this.batch%2===0?{x:200,y:-930}:{x:-800,y:920};
    const toward=t=>({x:this.node.x+(goal.x-this.node.x)*t,y:this.node.y+(goal.y-this.node.y)*t});
    this.orders=[0,1,2].map(i=>make(choose(g.shops,toward(.12+i*.17)),choose(g.homes,toward(.9-i*.12)),i));
    this.message('3 yeni sipariş',2);
    this.replan();
    this.comparison=this.plan;
  }
  replan(){
    const n=this.edge?this.edge.to:this.node;
    this.plan=this.g.plan(n,this.orders);
    let prev=n;
    this.legs=this.plan.sequence.map(s=>{
      const path=this.g.path(prev,s.node);
      prev=s.node;
      return path;
    });
    this.path=this.legs[0]||[];
    this.revision=(this.revision||0)+1;
  }
  get remaining(){
    const target=this.plan.sequence[0];
    if(!target)return 0;
    return this.edge?this.edge.len-this.progress+this.g.length(this.edge.to,target.node):this.g.length(this.node,target.node);
  }
  message(text,seconds=1.7){
    this.notice=text;this.until=this.elapsed+seconds;
  }
  depart(e){
    this.edge=e;this.progress=0;
    this.road=e.road.ad||'Bağlantı yolu';
    if(e===this.path[0])this.path.shift();
    else {this.replan();this.message('Rota güncellendi')}
  }
  finish(){
    if(this.ended)return;
    if(!this.complete){
      const done=this.orders.filter(o=>o.done).map(o=>({...o,picked:false,done:false}));
      const baseline=this.g.plan(this.origin,done).fifo;
      this.saved+=Math.max(0,baseline-(this.metres-this.before))/AVG;
    }
    this.ended=true;this.speed=0;
  }
}

// Split long OSM links at storefronts so a pickup happens opposite the door.
function projection(p,[x,y],[u,v]){
  const a=u-x,b=v-y,len=Math.hypot(a,b)||1,t=clamp(((p.x-x)*a+(p.y-y)*b)/(len*len),0,1);
  const q={x:x+t*a,y:y+t*b,t,len,dx:a/len,dy:b/len};
  q.d=dist(p,q);return q;
}
function nearby(p,d){return {l:p.x-d,r:p.x+d,t:p.y-d,b:p.y+d}}
function prepare(data,detail){
  for(const r of data.yollar)roadSpec(r,detail);
  const links=new Grid(50), walls=new Grid(40);
  for(const b of data.binalar)walls.add(b,bounds(b.xy));
  for(const r of data.yollar){
    r.links=[];
    for(let i=1;i<r.xy.length;i++){
      const a=r.xy[i-1],b=r.xy[i],edge={r,a,b,cuts:[]};
      r.links.push(edge);
      if(dist(point(a),point(b))>.1)links.add(edge,bounds([a,b]));
    }
  }
  function closest(p,drive=false){
    let best={d:Infinity};
    for(const e of links.query(nearby(p,50))){
      if(drive&&e.r.sinif==='yaya')continue;
      const q=projection(p,e.a,e.b);
      if(q.d<best.d)best={...q,e};
    }
    return best;
  }
  for(const s of data.dukkanlar){
    const p=point(s.xy);s.src=p;
    const candidates=[];
    for(const b of walls.query(nearby(p,65))){
      const contains=inside(p.x,p.y,b.xy);
      let min=Infinity;
      for(let i=1;i<b.xy.length;i++)min=Math.min(min,projection(p,b.xy[i-1],b.xy[i]).d);
      candidates.push({b,contains,rank:contains?-1000+min:min,min});
    }
    candidates.sort((a,b)=>a.rank-b.rank);
    const hit=candidates[0];if(!hit)continue;
    const {b}=hit;
    const edges=[];
    for(let i=1;i<b.xy.length;i++){
      const a=b.xy[i-1],z=b.xy[i],q=projection(p,a,z);
      const length=Math.hypot(a[0]-z[0],a[1]-z[1]);if(length<.3)continue;
      const margin=Math.min(3,length/2),m=clamp(q.t*length,margin,length-margin);
      const x=a[0]+m*q.dx,y=a[1]+m*q.dy;
      let nx=-q.dy,ny=q.dx;
      if(inside(x+nx*.06,y+ny*.06,b.xy)){nx=-nx;ny=-ny}
      const door={x:x+nx,y:y+ny};
      const hidden=[...walls.query(nearby(door,1))].some(w=>inside(door.x,door.y,w.xy));
      const road=closest(door),facing=((road.x-x)*nx+(road.y-y)*ny)/(road.d+1);
      const cost=(hidden?120:0)+dist(p,{x,y})+Math.min(road.d,50)*.75-(facing||0)*7+Math.max(0,5-length)*5;
      edges.push({i,cost,x,y,nx,ny,a,length,dx:q.dx,dy:q.dy,m});
    }
    const edge=edges.sort((a,b)=>a.cost-b.cost)[0];if(!edge)continue;
    s.front=edge;s.host=b;s.inside=hit.contains;s.gap=hit.min;
    (b.shops??=[]).push(s);
  }
  for(const b of data.binalar)if(b.shops){
    const groups=new Map();
    for(const s of b.shops){
      const i=s.front.i;if(!groups.has(i))groups.set(i,[]);groups.get(i).push(s);
    }
    for(const list of groups.values())list.sort((a,b)=>a.front.m-b.front.m).forEach((s,i)=>{
      const f=s.front,span=f.length/list.length;
      const m=clamp(f.m,i*span+Math.min(3.6,span/2),(i+1)*span-Math.min(3.6,span/2));
      f.width=Math.min(7,span*.94); f.x=f.a[0]+m*f.dx; f.y=f.a[1]+m*f.dy;
      const q=closest(f,true);
      if(q.d<45&&Math.min(q.t,1-q.t)*q.len>2)q.e.cuts.push(q);
    });
  }
  let id=-1;
  for(const r of data.yollar){
    const xy=[r.xy[0]],ids=[r.noktalar[0]];
    r.links.forEach((e,i)=>{
      for(const q of e.cuts.sort((a,b)=>a.t-b.t)){
        if(dist(point(xy.at(-1)),q)<2)continue;
        data.dugumler[id]=[q.x,q.y];xy.push(data.dugumler[id]);ids.push(id--);
      }
      xy.push(e.b);ids.push(r.noktalar[i+1]);
    });
    r.xy=xy;r.noktalar=ids;delete r.links;
  }
  const g=new Network(data);
  g.shops=data.dukkanlar.flatMap(s=>{
    if(!s.front||!['cafe','restaurant','fast_food','bakery'].includes(s.tur))return [];
    const node=g.stop(s.front,32);if(!node)return [];
    return [{src:s.src,front:s.front,node,name:clean(s.ad),street:node.street}];
  });
  g.links=links;terrain(g,detail);
  return g;
}
class Ride extends Shift{
  newBatch(){
    if(this.batch)return super.newBatch();
    const g=this.g;
    this.node=this.position=g.stop({x:204,y:-965},5);
    this.batch=1;this.origin=this.node;this.before=0;
    const home=(x,y)=>g.nearest(g.homes.filter(h=>h.street==='Atatürk Caddesi'),{x,y});
    this.orders=[['Cafe Melanie',-284,-353],['Deniz Restaurant',-314,-312],['Özsüt',-265,-380]].map(([name,x,y],i)=>{
      const pick={...g.shops.find(s=>s.name===name&&s.src.y< -450&&s.street==='Atatürk Caddesi')},drop={...home(x,y)};
      const o={id:i+1,pick,drop,fee:35+5*Math.ceil(g.length(pick.node,drop.node)/150)};
      pick.order=drop.order=o;return o;
    });
    this.replan();this.comparison=this.plan;
  }
  constructor(g,demo=false){
    super(g,demo);
    this.position={x:this.node.x,y:this.node.y};
    this.crowd=g.createCrowd?.();this.traffic=new StreetTraffic(g);this.physics=new ScooterPhysics(g);
    this.steering=this.slip=this.roll=this.reverse=this.recoil=this.travel=0;
    this.base=.075;this.link=[];this.traffic.update(0,this.position);
  }
  get remaining(){
    return (this.link||[]).reduce((s,e)=>s+e.len,0)+super.remaining;
  }
  navigate(){
    const way=this.g.connector(this.position);
    if(!way.length){this.auto=false;this.travel=0;this.message('Yola yaklaş');return false}
    this.node=way.at(-1);this.edge=null;this.progress=0;this.replan();
    let from={...this.position};
    this.link=way.map(to=>{
      const len=dist(from,to),angle=Math.atan2(to.y-from.y,to.x-from.x);
      const edge={from,to,angle,len};from=to;return edge;
    }).filter(e=>e.len>.01);
    this.travel=0;return true;
  }
  update(dt,gas,brake,drift=false,axis=0){
    if(this.paused||this.ended||dt<.0001)return;
    this.traffic.update(dt,this.position);
    if(!this.started&&!gas&&!this.auto&&!brake&&!axis)return;
    this.started=true;this.elapsed+=dt;this.time=Math.max(0,this.time-dt);
    if(!this.time){this.finish();return}
    if(this.auto){
      this.roll*=Math.exp(-dt*5);this.slip=0;
      if(this.manual){if(!this.navigate())return;this.manual=false}
      const link=this.link[0];
      if(!link&&!this.edge&&!this.path.length){this.collect();return}
      if(!link&&!this.edge)this.depart(this.path[0]);
      const e=link||this.edge,side=e.road?.id===762695316?-1.23:0;
      const delta=turn(e.angle-this.angle);
      this.roll=clamp(delta,-.4,.4);this.angle+=delta*(1-Math.exp(-dt*12));
      this.speed=Math.min(link?9:13,this.speed+dt*8);
      const next=Math.min(e.len,this.progress+dt*this.speed);
      const goal=transfer(e,next/e.len);
      goal.x-=side*Math.sin(e.angle);goal.y+=side*Math.cos(e.angle);
      this.metres+=this.physics.step(this,dt,this.position,goal);
      // Route progress follows the actual rigid body. A blocked bike cannot collect remotely.
      const q=projection(this.position,[e.from.x,e.from.y],[e.to.x,e.to.y]);
      this.progress=Math.min(next,q.t*e.len);
      if(e.len-this.progress<.067&&dist(this.position,e.to)<2.85){
        this.progress=0;
        if(link)this.link.shift();
        else{
          this.previous=e.from;this.node=e.to;this.heading=e.angle;this.edge=null;
        }
      }
      this.base=side?.075:.055;this.collect();return;
    }
    if(!this.manual){this.manual=true;this.travel=10}
    const g=this.g,p=this.position,ground=g.surface(p),v=this.speed;
    this.road=ground.name;
    this.base+=(ground.h-this.base)*(1-Math.exp(-dt*13));
    this.steering+=(axis-this.steering)*(1-Math.exp(-dt*8));
    if(brake&&v<.01)this.reverse=Math.min(2.4,this.reverse+dt*3);
    else this.reverse=0;
    const rate=this.steering*(drift?1.84:1.32)*Math.min(1,(v+1.8)/5)/(1+v*.036);
    this.angle+=rate*dt*(this.reverse?-1:1);
    this.slip+=((drift?-.72:-.085)*this.steering*clamp(v/7,0,1)-this.slip)*(1-Math.exp(-dt*(drift?3.7:7)));
    this.roll+=(clamp(Math.atan(v*rate/10),-.67,.67)-this.roll)*(1-Math.exp(-dt*6));
    const accel=brake?-13.6:gas?8.6-.017*v*v:-2.1-.014*v*v;
    this.speed=Math.max(0,v+dt*(accel-(drift?5:0)));
    this.drifting=drift;
    const moved=this.physics.step(this,dt,p);
    this.metres+=moved;this.travel+=moved;
    if(!this.collect()&&this.travel>=5)this.navigate();
  }
  collect(){
    // The actual bike crosses the zone. Keep the current segment through its
    // endpoint in autopilot so the new leg never teleports across a corner.
    const p=this.position;
    const target=this.plan.sequence.find(s=>{
      const o=s.order;
      return s===(o.picked?o.drop:o.pick)&&dist(p,s.node)<=7.5&&this.g.clear(p,s.node);
    });
    if(!target)return false;
    const o=target.order,delivery=!!o.picked;
    if(delivery){
      o.done=true;this.count++;this.cash+=o.fee;
    }else o.picked=true;
    this.parcel={time:this.elapsed,delivery,fee:o.fee,from:target.front||target.node};
    if(this.orders.every(o=>o.done)){
      this.saved+=Math.max(0,this.comparison.fifo-(this.metres-this.before))/AVG;
      if(this.demo){this.complete=true;this.replan();this.finish()}
      else{this.node=target.node;this.newBatch()}
    }else this.replan();
    if(!this.auto)this.navigate();
    this.message(delivery?'Teslim edildi   +'+o.fee+' TL':o.pick.name+' · Paket alındı',1.35);
    return true;
  }
}
