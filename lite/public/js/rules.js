'use strict';
// Traffic rules shared with the main game (Gecit.cpp, MahalleAkim.cpp, KuryeGameMode).
// Amounts are TL. Lengths are metres in the frame of one signalled approach.
const RULES={red:90,walker:600,yield:10,clean:30};
const BOX=6.2,CURB=3,EXIT=1,REACH=14,SIDE=5,ZEBRA=2.6;
const ruleText=amount=>amount===-RULES.walker?'Yayaya çarptın - '+RULES.walker+' TL ceza':
  amount===-RULES.red?'Kırmızı ışık ihlali - '+RULES.red+' TL ceza':
  amount===RULES.yield?'Yayaya yol verdin - '+RULES.yield+' TL bonus':'İhlalsiz teslimat - '+RULES.clean+' TL bonus';

// One approach per signalled directed edge. The stop line sits before the
// crossing street, with a zebra between the line and the junction.
function signalArms(g,lights){
  const arms=[];
  for(const n of g.live)for(const e of n.out){
    const s=e.signal;if(!s)continue;
    delete e.signal;
    let edge=e,at=s.at;
    if(e.len-at<.5&&e.to.degree>2){
      let back=4.4;
      for(const o of [...e.to.out,...e.to.inc])
        if(o.road!==e.road&&o.road.sinif!=='yaya')back=Math.max(back,o.road.genislik/2+4.4);
      back=Math.min(back,11.4);
      // Short OSM links near a junction: continue on the straight approach.
      for(let i=0;i<4&&back>edge.len-.4;i++){
        const prev=edge.from.degree===2&&edge.from.inc.find(o=>o.from!==edge.to&&Math.abs(turn(o.angle-edge.angle))<.5);
        if(!prev)break;
        back=Math.max(0,back-edge.len);edge=prev;
      }
      at=Math.max(Math.min(.4,edge.len),edge.len-back);
    }
    const ux=Math.cos(edge.angle),uy=Math.sin(edge.angle);
    arms.push({t:s.t,edge,at,ux,uy,x:edge.from.x+ux*at,y:edge.from.y+uy*at,half:edge.road.genislik/2,
      phase:Math.abs(ux)>.69?0:14});
  }
  // Two lamps can fall on the same stretch. The first line the traffic meets stays.
  const first=new Map();
  for(const a of arms)if(!first.has(a.edge)||a.at<first.get(a.edge).at)first.set(a.edge,a);
  arms.splice(0,arms.length,...arms.filter(a=>first.get(a.edge)===a));
  // Signals around one crossing share a single entry decision.
  const parent=arms.map((_,i)=>i),find=i=>parent[i]===i?i:(parent[i]=find(parent[i]));
  for(let i=0;i<arms.length;i++)for(let j=0;j<i;j++)
    if(arms[i].t===arms[j].t||dist(arms[i],arms[j])<45)parent[find(i)]=find(j);
  // One line per way in. A second line that is only reached through another
  // line of the same crossing (a median or a short link) is dropped, so
  // nobody is stopped in the middle of the junction.
  const owner=new Map(arms.map((a,i)=>[a.edge,i])),inner=new Set();
  arms.forEach((a,i)=>{
    const queue=[[a.edge,a.at]],seen=new Set([a.edge]);
    for(const [edge,far] of queue)for(const prev of edge.from.inc){
      if(seen.has(prev)||prev.from===edge.to||far>35)continue;
      seen.add(prev);
      const k=owner.get(prev);
      if(k!==undefined&&k!==i&&!inner.has(k)&&find(k)===find(i)){inner.add(i);return}
      queue.push([prev,far+prev.len]);
    }
  });
  const kept=arms.filter((_,i)=>!inner.has(i)),root=new Map(kept.map(a=>[a,find(arms.indexOf(a))]));
  arms.length=0;arms.push(...kept);
  const groups=new Map(),grid=new Grid(60);
  arms.forEach((a,i)=>{
    const k=root.get(a);if(!groups.has(k))groups.set(k,{arms:[],id:groups.size});
    a.junction=groups.get(k);a.junction.arms.push(a);a.id=i+1;
    // Centre of the box, walker path across the road and the pole face.
    a.cx=a.x+a.ux*BOX/2;a.cy=a.y+a.uy*BOX/2;
    const zx=a.x+a.ux*ZEBRA,zy=a.y+a.uy*ZEBRA,w=a.half+1.1;
    a.zebra={a:[zx+a.uy*w,zy-a.ux*w],b:[zx-a.uy*w,zy+a.ux*w],length:2*w,deck:.05};
    a.zebra.angle=Math.atan2(a.zebra.b[1]-a.zebra.a[1],a.zebra.b[0]-a.zebra.a[0]);
    a.edge.signal={t:a.t,at:a.at,phase:a.phase,arm:a};
    grid.add(a,nearby({x:a.cx,y:a.cy},a.half+CURB+SIDE+REACH+2));
  });
  const junctions=[...groups.values()];
  for(const j of junctions){
    // Streets that cross get opposite phases, also where they meet at a slant.
    const main=j.arms.reduce((a,b)=>b.half>a.half?b:a);
    for(const a of j.arms){
      a.phase=Math.abs(a.ux*main.ux+a.uy*main.uy)>.766?main.phase:(main.phase+14)%28;
      a.edge.signal.phase=a.phase;
    }
    j.x=j.arms.reduce((s,a)=>s+a.cx,0)/j.arms.length;j.y=j.arms.reduce((s,a)=>s+a.cy,0)/j.arms.length;
    j.r=j.arms.length>1?Math.max(...j.arms.map(a=>Math.hypot(a.cx-j.x,a.cy-j.y)))+BOX/2+EXIT:0;
  }
  for(const t of lights)t.arms=arms.filter(a=>a.t===t);
  g.arms=arms;g.junctions=junctions;g.armGrid=grid;
}
// Position of the walker who uses the zebra while the approach has red.
// A pure function of the traffic clock, like every other walker.
function zebraWalker(arm,clock){
  const z=arm.zebra,sec=(clock+arm.phase)%28,turnNo=Math.floor((clock+arm.phase)/28);
  const span=Math.min(12.4,z.length/1.3),k=clamp((sec-14.2)/span,0,1),rev=turnNo%2===1;
  const s=(rev?1-k:k),walking=k>0&&k<1;
  return {x:z.a[0]+(z.b[0]-z.a[0])*s,y:z.a[1]+(z.b[1]-z.a[1])*s,walking,k,
    yaw:Math.PI/2-z.angle+(rev?Math.PI:0),phase:walking?k*z.length*1.9:0};
}
class Patrol{
  constructor(g){this.g=g;this.state=new Map();this.wait=new Map();this.near=new Set();this.paid=new Set();this.last=null}
  // Port of FGecis::Giris. kol: 0 outside, arm id while passing beside its box, -1 entered.
  // An oblique street that only clips the line of another approach does not
  // enter it: the line counts for a rider heading along the approach (ahead).
  static entry(s,id,a,b,sideA,sideB,half,ahead=true){
    const edge=half+CURB;
    if(a<=0&&b>0&&ahead){
      const side=Math.abs(sideA+(sideB-sideA)*(-a/(b-a)));
      if(side<=edge+SIDE)s.kol=id;
      if(side<=edge){s.kol=-1;return true}
    }
    if(s.kol!==id)return false;
    if(Math.abs(sideA)>edge){
      const limit=Math.sign(sideA)*edge;
      if((sideA>0&&sideB<=limit)||(sideA<0&&sideB>=limit)){
        const d=a+(b-a)*(limit-sideA)/(sideB-sideA);
        if(d>0&&d<BOX){s.kol=-1;return true}
      }
    }
    if(b<=0||b>=BOX||Math.abs(sideB)>edge+SIDE)s.kol=0;
    return false;
  }
  inside(j,p){
    if(j.r&&Math.hypot(p.x-j.x,p.y-j.y)<=j.r)return true;
    return j.arms.some(a=>{
      const x=p.x-a.cx,y=p.y-a.cy;
      return Math.abs(x*a.ux+y*a.uy)<=BOX/2+EXIT&&Math.abs(y*a.ux-x*a.uy)<=a.half+CURB+EXIT;
    });
  }
  // One driven step from p to q. Returns the list of rule amounts to apply.
  step(p,q,dt,ride){
    const out=[],clock=ride.traffic.clock;
    // A placed or reset bike did not drive through the junctions in between.
    if(this.last&&dist(this.last,p)>.1){this.state.clear();this.wait.clear();this.near.clear()}
    this.last={x:q.x,y:q.y};
    for(const [j,s] of this.state)if(s.kol<0&&!this.inside(j,p))this.state.delete(j);
    const moved=dist(p,q),hx=Math.cos(ride.angle),hy=Math.sin(ride.angle);
    for(const a of ride.arms()){
      const s=this.state.get(a.junction)||{kol:0};
      const px=p.x-a.x,py=p.y-a.y,qx=q.x-a.x,qy=q.y-a.y;
      const before=px*a.ux+py*a.uy,after=qx*a.ux+qy*a.uy;
      const sideA=py*a.ux-px*a.uy,sideB=qy*a.ux-qx*a.uy;
      // Yield: stopped behind the line, in the road, facing the crossing.
      if(Math.hypot(qx,qy)>18)this.near.delete(a);
      else if(moved>0&&after< -1&&Math.abs(sideB)<=a.half&&((q.x-p.x)*a.ux+(q.y-p.y)*a.uy)/moved>.91)this.near.add(a);
      const held=this.near.has(a)&&after<=0&&after> -5.65&&Math.abs(sideB)<=a.half&&ride.speed<.28&&hx*a.ux+hy*a.uy>.55;
      const waited=held?(this.wait.get(a)||0)+dt:0;
      this.wait.set(a,waited);
      if(waited>=.65&&!this.paid.has(a)&&lampState(a,clock)===0&&zebraWalker(a,clock).walking){
        this.paid.add(a);out.push(RULES.yield);
      }
      if(s.kol<0||!moved)continue;
      if(s.kol!==a.id&&(before>0||after<= -REACH||after<=before))continue;
      this.state.set(a.junction,s);
      // Within 30 degrees. Crossing streets get the other phase from 40 degrees up,
      // so a rider on a green approach can never be read as entering a red one.
      const ahead=this.near.has(a)||((q.x-p.x)*a.ux+(q.y-p.y)*a.uy)/moved>.866;
      if(Patrol.entry(s,a.id,before,after,sideA,sideB,a.half,ahead)){
        this.near.delete(a);
        if(lampState(a,clock)===0)out.push(-RULES.red);
      }
    }
    return out;
  }
}
