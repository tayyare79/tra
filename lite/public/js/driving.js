// Metric layers shared by the renderer, navigator and contact solver.
function roadSpec(r,detail){
  const tag=detail.roads[r.id]||{},walk=r.sinif==='yaya';
  const n=tag.lanes||(r.tekyon?(r.sinif==='ana'?2:1):r.sinif==='ana'?4:2);
  r.lanes=walk?0:n;
  r.mall=r.ad==='Kıbrıs Şehitleri Caddesi';
  r.boulevard=/^(Cumhuriyet|Gazi Osman Paşa) Bulvarı$/.test(r.ad);
  r.sidewalk=r.mall?2.6:r.boulevard?3.05:r.ad==='Anafartalar Caddesi'?2.1:1.625;
  r.genislik=tag.width||(walk?r.genislik:r.id===762695316?4.6:
    tag.lanes?Math.max(3.6,n*3.25+.42):r.tekyon&&n===1?Math.min(5.2,r.genislik):r.genislik);
}
function terrain(g,d){
  const props=g.props=new Grid(28),shore=new Grid(32),lawns=new Grid(40),paths=new Grid(48);
  g.detail=d;
  // Detailed streets: Kordon to the port front and the station in the north,
  // the Kültürpark gates in the middle band, Konak in the south.
  g.focus=(x,y)=>y< -680?x<1180&&x> -240:y<420?x<480&&x> -810:x<120&&x> -1170&&y<1200;
  for(let i=2;i<g.sea.length-3;i++){
    const a=g.sea[i-1],b=g.sea[i];shore.add({a,b},bounds([a,b]));
  }
  for(const p of [...g.data.parklar,...d.grass])lawns.add(p,bounds(p.xy));
  g.stairs=new Grid(36);
  for(const p of d.paths){
    p.w=p.width||(p.kind==='cycleway'?3:p.kind==='pedestrian'?5:2.5);
    if(p.area){paths.add(p,bounds(p.xy));continue}
    for(let i=1;i<p.xy.length;i++){
      const a=p.xy[i-1],b=p.xy[i];paths.add({a,b,w:p.w},bounds([a,b]));
      if(p.kind==='steps'&&dist(point(a),point(b))>.1){
        const len=dist(point(a),point(b)),w=p.w;
        const q={x:(a[0]+b[0])/2,y:(a[1]+b[1])/2};
        const yaw=Math.atan2(b[1]-a[1],b[0]-a[0]);
        g.stairs.add({...q,yaw,len,w},nearby(q,len/2+w));
      }
    }
  }
  // Signed clearance from the union of road strips, including adjoining
  // junction arms and end caps. Pedestrian corridors count for furniture too.
  g.margin=(p,driveOnly=false)=>{
    let gap=Infinity;
    for(const e of g.links.query(nearby(p,24))){
      if(driveOnly&&e.r.sinif==='yaya')continue;
      gap=Math.min(gap,projection(p,e.a,e.b).d-e.r.genislik/2);
    }
    return gap;
  };
  g.surface=p=>{
    let min=Infinity,road;
    for(const r of g.links.query(nearby(p,12))){
      const gap=projection(p,r.a,r.b).d-r.r.genislik/2;
      if(gap<min){min=gap;road=r.r}
    }
    if(min<0&&road.mall)return {name:road.ad,h:.04};
    if(min<0&&road.sinif!=='yaya')return {drive:true,name:road.ad||'Sokak',h:road.id===762695316?.075:.05};
    for(const e of paths.query(nearby(p,5)))
      if(e.area?inside(p.x,p.y,e.xy):projection(p,e.a,e.b).d<e.w/2)return {name:'Yaya yolu',h:.04};
    if(min<(road?.sidewalk||1.65))return {name:min<0?'Yaya yolu':'Kaldırım',h:road.id===762695316?.137:.044};
    for(const e of shore.query(nearby(p,6)))if(projection(p,e.a,e.b).d<5.5)return {name:'Rıhtım',h:.11};
    for(const q of lawns.query(nearby(p,0)))if(inside(p.x,p.y,q.xy))return {name:'Çim',h:.08};
    return {name:'Meydan',h:.1};
  };
  // Only used when choosing spawn points for ambient traffic and walkers.
  g.shore=shore;g.parked=new Grid(28);
  g.occupied=(p,r)=>{
    for(const b of g.blocks.query(nearby(p,r))){
      if(inside(p.x,p.y,b.xy))return true;
      for(let i=1;i<b.xy.length;i++)if(projection(p,b.xy[i-1],b.xy[i]).d<r)return true;
    }
    for(const t of props.query(nearby(p,r+2)))if(dist(t,p)<r+t.radius)return true;
    for(const e of shore.query(nearby(p,r+1)))if(projection(p,e.a,e.b).d<r+.47)return true;
    return false;
  };
  g.pass=(p,q)=>{
    if(!g.clear(p,q))return false;
    // Navigation clearance only. Physical responses are resolved by Rapier.
    const box=bounds([[p.x,p.y],[q.x,q.y]]);
    for(const t of g.stairs.query(box))
      if(projection(t,[p.x,p.y],[q.x,q.y]).d<Math.hypot(t.len,t.w)*.5+.44)return false;
    for(const c of g.parked.query({l:box.l-4,t:box.t-4,r:box.r+4,b:box.b+4})){
      const ux=Math.cos(c.yaw),uz=Math.sin(c.yaw);
      const poly=[[-1,-1],[1,-1],[1,1],[-1,1],[-1,-1]].map(([i,j])=>{
        const u=i*(c.len/2+.46),v=j*(c.w/2+.46);
        return [c.x+u*ux-v*uz,c.y+u*uz+v*ux];
      });
      if(intersects(p,q,poly))return false;
    }
    for(const t of props.query(bounds([[Math.min(p.x,q.x)-2,Math.min(p.y,q.y)-2],[Math.max(p.x,q.x)+2,Math.max(p.y,q.y)+2]])))
      if(t.radius){
        const h=projection(t,[p.x,p.y],[q.x,q.y]);
        if(h.t>.001&&h.d<t.radius+.44)return false;
      }
    return true;
  };
  const nodes=new Grid(48);
  for(const n of g.live)nodes.add(n,nearby(n,0));
  // Search outward on walkable ground when every adjacent road is behind a wall.
  g.connector=p=>{
    const queue=[{...p,prev:null}],seen=new Set(['0,0']);
    for(let i=0;i<queue.length&&i<1500;i++){
      const v=queue[i],r=i?20:128;
      const list=[...nodes.query(nearby(v,r))].filter(n=>dist(v,n)<r).sort((a,b)=>dist(a,v)-dist(b,v));
      const n=list.find(n=>g.pass(v,n));
      if(n){
        const way=[n];for(let z=v;z.prev;z=z.prev)way.unshift(z);
        return way;
      }
      for(let k=0;k<8;k++){
        const a=k*Math.PI/4,x=v.x+4*Math.round(Math.cos(a)),y=v.y+4*Math.round(Math.sin(a)),key=Math.round(x-p.x)+','+Math.round(y-p.y);
        const q={x,y,prev:v};if(seen.has(key)||!g.pass(v,q))continue;
        seen.add(key);queue.push(q);
      }
    }
    return [];
  };
  for(const [kind,places] of [['signal',d.lights],['stop',d.stops]]){
    for(const t of places){
      Object.assign(t,point(t.xy));
      let best=kind==='signal'?14:24,edge;
      for(const n of nodes.query(nearby(t,85)))for(const e of n.out){
        const a=projection(t,[e.from.x,e.from.y],[e.to.x,e.to.y]);
        const cross=(t.y-a.y)*a.dx-(t.x-a.x)*a.dy;
        const score=a.d+(kind==='stop'&&cross<0?8:0);
        if(score<best){best=score;edge=e;t.along=a.t*e.len}
      }
      if(!edge){
        // Disconnected busways and pedestrian crossings still have street furniture.
        let min=Infinity;
        for(const road of g.links.query(nearby(t,40))){
          const pr=projection(t,road.a,road.b);
          if(pr.d<min){min=pr.d;t.yaw=Math.atan2(pr.dy,pr.dx)}
        }
        t.yaw??=0;t.phase=Math.abs(Math.cos(t.yaw))>.69?0:14;
        continue;
      }
      t.connected=true;
      t.yaw=edge.angle;t.phase=Math.abs(Math.cos(edge.angle))>.69?0:14;
      if(kind==='signal'){
        for(const e of edge.to.inc)if(dist(edge.to,t)<4)e.signal={t,at:e.len};
        edge.signal={t,at:t.along};
      }else edge.stop={t,at:t.along};
    }
  }
  signalArms(g,d.lights);
}
// 2 green for 11 s, 1 amber for 2 s, 0 red for 15 s. Crossing approaches are offset by 14 s.
const lampState=(t,clock)=>{const sec=(clock+t.phase)%28;return sec<11?2:sec<13?1:0};
const sizes={bus:[11.7,2.52],pickup:[5.15,1.91],van:[5.65,2.05],bike:[2.12,.75],sedan:[4.52,1.81],taxi:[4.52,1.81],compact:[3.87,1.73],suv:[4.63,1.96]};
function laneCount(e){return Math.max(1,e.road.tekyon?e.road.lanes:Math.floor(e.road.lanes/2))}
function laneOffset(e,i){
  const r=e.road,n=laneCount(e),w=r.genislik/(r.tekyon?1:2)/n;
  return r.lanes===1&&r.tekyon?Math.max(0,(r.genislik-3.1)*.46):w*(Math.min(i,n-1)+.5)-(r.tekyon?r.genislik/2:0);
}
// The rendering and physics transforms must use the same interpolated position.
function trafficPosition(c,traffic){
  const alpha=clamp(traffic.delay/.05,0,1);
  return {x:c.x+((c.oldX??c.x)-c.x)*alpha,y:c.y+((c.oldY??c.y)-c.y)*alpha};
}
// The chassis is constrained to its lane by a damped spring. Moving and
// parked vehicles share this displacement in rendering, camera and Rapier.
function suspension(c,dt){
  if(!c.kick)return;
  const k=c.kick;
  for(const key of ['x','y']){
    c[key]-=k[key];
    const v='v'+key;
    k[v]-=dt*(19*k[key]+6.9*k[v]);k[key]+=dt*k[v];
    c[key]+=k[key];
  }
  if(Math.hypot(k.x,k.y,k.vx,k.vy)<.001){
    c.x-=k.x;c.y-=k.y;c.kick=null;
  }
}
class StreetTraffic{
  constructor(g){
    this.g=g;this.clock=0;this.cars=[];this.local=[];this.delay=0;
    const rand=this.rand=randomSequence(641),spots=[];
    for(const n of g.live)for(const e of n.out){
      if(e.road.sinif==='servis'||e.len<9)continue;
      const coast=e.road.id===762695316;
      const lanes=laneCount(e);
      for(let j=0;j<lanes;j++)for(let d=4+rand()*7;d<e.len-3;d+=coast?21:16+rand()*12)
        spots.push({e,d,j,sort:rand()/(coast?5:e.road.sinif==='ana'?1.7:1)});
    }
    spots.sort((a,b)=>a.sort-b.sort);
    for(const {e,d,j} of spots){
      if(this.cars.length>=3100)break;
      const k=rand(),wide=e.road.sinif==='ana';
      const kind=wide&&j===laneCount(e)-1&&k<.115?'bus':k<.075?'bike':k<.15?'van':k<.225?'pickup':k<.36?'taxi':k<.56?'compact':k<.73?'suv':'sedan';
      const [len,w]=sizes[kind];
      const c={e,d,j,kind,len,w,yaw:e.angle,v:4+rand()*3,cruise:6+rand()*5,side:laneOffset(e,j),color:rand(),cool:rand()*7,hold:0};
      this.place(c,1);
      if(g.kordon352Bakis&&dist(c,g.kordon352Bakis)<26)continue;
      if(dist(c,g.start)>8&&!g.occupied(c,w/2))this.cars.push(c);
    }
  }
  place(c,dt){
    const p=transfer(c.e,c.d/c.e.len);
    c.yaw+=turn(c.e.angle-c.yaw)*Math.min(1,dt*6);
    c.side+=clamp(laneOffset(c.e,c.j)-c.side,-dt*1.65,dt*1.65);
    c.x=p.x-Math.sin(c.yaw)*c.side+(c.kick?.x||0);
    c.y=p.y+Math.cos(c.yaw)*c.side+(c.kick?.y||0);
  }
  update(dt,p=this.focus){
    this.clock+=dt;if(!p)return;
    if(this.focus&&dist(p,this.focus)<8&&(this.delay-=dt)>0)return;
    dt=clamp(.05-this.delay,0,.11);this.delay=.05;
    if(!this.focus||dist(p,this.focus)>7){
      this.focus={x:p.x,y:p.y};this.local=this.cars.filter(c=>dist(p,c)<330);this.parked=[...this.g.parked.query(nearby(p,195))];
      for(const c of this.parked)c.parked=true;
    }
    for(const c of this.parked||[])if(c.kick){
      c.oldX=c.x;c.oldY=c.y;suspension(c,dt);
    }
    const bins=new Grid(24);
    for(const c of this.local)bins.add(c,nearby(c,0));
    for(const c of this.local){
      const e=c.e,left=e.len-c.d,cs=Math.cos(c.yaw),sn=Math.sin(c.yaw);
      let v=c.cruise;
      c.cool-=dt;c.hold-=dt;
      if(e.to.degree>2&&left<16)v=Math.min(v,3.4+left*.18);
      const near=bins.query(nearby(c,24));
      // After six seconds at a standstill a car stops waiting, for a moment, for
      // crossing or oncoming vehicles and for others stuck in the same knot.
      // A queue behind a red light is a legitimate wait and is kept: lit counts
      // the places back from the line, so a closed ring of cars cannot hold it.
      const pushy=c.pass>this.clock;
      let lit=0;
      const follow=o=>{
        if(o===c||(pushy&&o.yaw!==undefined&&(Math.abs(turn(o.yaw-c.yaw))>.6||(!o.lit&&o.v<.05))))return;
        const dx=o.x-c.x,dy=o.y-c.y,long=dx*cs+dy*sn,side=dy*cs-dx*sn;
        if(long<=0||Math.abs(side)>(c.w+(o.w||.95))*.5+.18)return;
        const gap=long-(c.len+(o.len||2))*.5,limit=Math.max(0,(gap-1.45)*.83);
        if(limit<1&&o.lit>0&&o.lit<15&&!(lit&&lit<=o.lit))lit=o.lit+1;
        v=Math.min(v,limit);
      };
      for(const o of near)follow(o);
      // An autopilot rider that is already giving way is not waited for in turn
      // by crossing or oncoming cars. Cars queued behind it still keep their gap.
      if(!this.courteous||Math.abs(turn(c.yaw-this.heading))<.6)follow(p);
      // Hold at the edge of a busy junction until the exit is clear.
      if(!pushy&&e.to.degree>2&&left>c.len*.5+1&&left<21){
        // The vehicle nearest the junction goes first. Two waiting vehicles never block each other.
        const queued=[...near].some(o=>o!==c&&o.e.road.id!==e.road.id&&dist(o,e.to)<Math.min(4.8,left));
        // Give way to a rider at the junction, not to one queued behind this car.
        // A car already past its waiting point clears the junction instead.
        const rider=!this.courteous&&dist(p,e.to)<11&&(p.x-c.x)*cs+(p.y-c.y)*sn>0&&left>c.len*.5+3.45;
        if(queued||rider)v=Math.min(v,Math.max(0,left-c.len*.5-3.45));
      }
      const n=laneCount(e);
      if(c.kind!=='bus'&&c.cool<0&&n>1&&left>22&&(v<c.cruise*.78||this.rand()<.003)){
        const j=c.j===0?1:c.j-1,delta=laneOffset(e,j)-c.side;
        if(![...near].some(o=>o!==c&&Math.abs((o.x-c.x)*cs+(o.y-c.y)*sn)<12&&Math.abs((o.y-c.y)*cs-(o.x-c.x)*sn-delta)<2)){
          c.blink=Math.sign(delta);c.until=this.clock+1.8;c.j=j;c.cool=6;
        }
      }
      // Look through short OSM segments to avoid missing lights at split nodes.
      let next=e,offset=-c.d;
      for(let i=0;i<5&&offset<25&&next;i++){
        if(next.signal&&lampState(next.signal,this.clock)!==2){
          const gap=offset+next.signal.at-c.len*.5;
          if(gap>-.45){v=Math.min(v,Math.max(0,(gap-.95)*.92));lit=1}
        }
        if(c.kind==='bus'&&next.stop&&c.served!==next.stop){
          const gap=offset+next.stop.at;
          if(gap>=0&&gap<17){
            v=Math.min(v,gap*.85);
            if(gap<1.3){c.hold=4.5;c.served=next.stop;c.j=laneCount(e)-1}
          }
        }
        offset+=next.len;
        next=next.to.out.find(o=>Math.abs(turn(o.angle-next.angle))<.45);
      }
      if(c.hold>0)v=0;
      c.lit=lit;
      c.still=c.v<.05&&v<.05&&!lit&&c.hold<=0?(c.still||0)+dt:0;
      if(c.still>6){c.pass=this.clock+2.5;c.still=0}
      c.braking=v<c.v-.35||v<.5;
      c.v+=clamp(v-c.v,-10*dt,2.55*dt);c.d+=dt*c.v;
      if(c.d>=e.len){
        let options=e.to.out.filter(t=>t.to!==e.from&&t.road.sinif!=='servis');
        if(c.kind==='bus'&&options.some(t=>t.road.sinif==='ana'))options=options.filter(t=>t.road.sinif==='ana');
        const straight=options.find(t=>Math.abs(turn(t.angle-e.angle))<.55);
        const pick=straight&&this.rand()<.82?straight:options[Math.floor(this.rand()*options.length)]||e.to.out[0];
        const bend=turn(pick.angle-e.angle);
        if(Math.abs(bend)>.42){c.blink=Math.sign(bend);c.until=this.clock+1.55}
        c.d=Math.min(c.d-e.len,pick.len);c.e=pick;c.j=Math.min(c.j,laneCount(pick)-1);
      }
      c.oldX=c.x;c.oldY=c.y;suspension(c,dt);this.place(c,dt);
    }
  }
}
