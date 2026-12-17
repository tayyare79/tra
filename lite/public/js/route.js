'use strict';
const dist = (a,b) => Math.hypot(a.x-b.x,a.y-b.y);
const point = ([x,y]) => ({x,y});
const clean = s => s.replaceAll('\u00e2','a').replaceAll('\u00ee','i').replaceAll('\u00fb','u').replaceAll('\u2014','-');
const clamp = (v,a,b) => Math.max(a,Math.min(b,v));
const turn = a => Math.atan2(Math.sin(a),Math.cos(a));
function randomSequence(seed){
  return ()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
}
function bounds(xy){
  let l=Infinity,t=Infinity,r=-Infinity,b=-Infinity;
  for(const [x,y] of xy){l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y)}
  return {l,r,t,b};
}
class Grid {
  constructor(size){this.size=size;this.cells=new Map()}
  each({l,r,t,b},fn){
    const s=this.size;
    for(let i=Math.floor(l/s);i<=Math.floor(r/s);i++)
      for(let j=Math.floor(t/s);j<=Math.floor(b/s);j++)fn(i*100000+j);
  }
  add(item,box){
    this.each(box,key=>{
      if(!this.cells.has(key))this.cells.set(key,[]);
      this.cells.get(key).push(item);
    });
  }
  query(box){
    const set=new Set();
    this.each(box,k=>{const arr=this.cells.get(k);if(arr)for(const item of arr)set.add(item)});
    return set;
  }
}
function inside(x,y,poly){
  let odd=false;
  for(let i=0,j=poly.length-1;i<poly.length;j=i++){
    const [a,b]=poly[i],[c,d]=poly[j];
    if((b>y)!==(d>y) && x<(c-a)*(y-b)/(d-b)+a)odd=!odd;
  }
  return odd;
}
// Check the entire segment, including narrow footprints between two valid nodes.
function intersects(a,b,poly){
  if(inside(a.x,a.y,poly)||inside(b.x,b.y,poly))return true;
  const u=b.x-a.x,v=b.y-a.y;
  for(let i=0,j=poly.length-1;i<poly.length;j=i++){
    const [x,y]=poly[i],[z,w]=poly[j];
    if(Math.max(x,z)<Math.min(a.x,b.x)||Math.min(x,z)>Math.max(a.x,b.x)||
       Math.max(y,w)<Math.min(a.y,b.y)||Math.min(y,w)>Math.max(a.y,b.y))continue;
    if((u*(y-a.y)-v*(x-a.x))*(u*(w-a.y)-v*(z-a.x))<=0 &&
       ((z-x)*(a.y-y)-(w-y)*(a.x-x))*((z-x)*(b.y-y)-(w-y)*(b.x-x))<=0)return true;
  }
  return false;
}
function coastPolygon(lines){
  // Start from the piece no other piece leads into. The port quay turns east
  // at the northern end, so the northernmost start is not always the head.
  const parts=lines.slice(),same=(p,q)=>p[0]===q[0]&&p[1]===q[1];
  const head=parts.findIndex(s=>!parts.some(t=>t!==s&&same(t.at(-1),s[0])));
  const coast=parts.splice(Math.max(0,head),1)[0].slice();
  while(parts.length){
    const p=coast.at(-1),i=parts.findIndex(s=>s[0][0]===p[0]&&s[0][1]===p[1]);
    if(i<0)throw Error('Kıyı çizgisi kesintili');
    coast.push(...parts.splice(i,1)[0].slice(1));
  }
  return [[coast[0][0],-16000],...coast,[coast.at(-1)[0],16000],[-16000,16000],[-16000,-16000]];
}
class Network{
  constructor(data){
    this.data=data;
    this.sea=coastPolygon(data.sahil);
    this.blocks=new Grid(48);
    for(const b of data.binalar){
      b.box=bounds(b.xy);
      this.blocks.add(b,b.box);
    }
    // Restricted parcels are a blank walled outline. Nothing inside is mapped.
    this.closed=(data.kapali||[]).map(xy=>({xy,box:bounds(xy),height:2.6,closed:true}));
    for(const z of this.closed)this.blocks.add(z,z.box);
    // Play area in metres. OSM ways continue past the box. Routes stay inside it.
    const [l,t,r,b]=data.sinir||[-1223,-1658,1223,1658];
    this.limit={l,t,r,b};
    const outside=p=>p.x<l+6||p.x>r-6||p.y<t+6||p.y>b-6;
    this.nodes=Object.entries(data.dugumler).map(([id,p],i)=>({...point(p),id:+id,i,out:[],inc:[]}));
    const byId=new Map(this.nodes.map(n=>[n.id,n]));
    this.blocked=0;
    for(const road of data.yollar){
      road.ad=clean(road.ad);
      if(road.sinif==='yaya')continue;
      for(let i=1;i<road.noktalar.length;i++){
        const a=byId.get(road.noktalar[i-1]),b=byId.get(road.noktalar[i]);
        const len=dist(a,b);
        if(!len||outside(a)||outside(b)||!this.clear(a,b)){this.blocked++;continue}
        const link=(from,to)=>{
          const e={from,to,len,road,angle:Math.atan2(to.y-from.y,to.x-from.x)};
          from.out.push(e);to.inc.push(e);return e;
        };
        const e=link(a,b);
        if(!road.tekyon){e.back=link(b,a);e.back.back=e}
      }
    }
    // Intersection of forward and reverse reachability keeps every stop returnable.
    const root=this.nearest(this.nodes.filter(n=>n.out.length>=2&&n.inc.length),{x:-320,y:-170});
    function reach(reverse){
      const seen=new Set([root]);
      for(const n of seen)for(const e of reverse?n.inc:n.out)seen.add(reverse?e.from:e.to);
      return seen;
    }
    const back=reach(true);
    this.live=[...reach(false)].filter(n=>back.has(n));
    for(const n of this.live)n.live=true;
    this.streets=new Grid(80);
    for(const n of this.live){
      n.out=n.out.filter(e=>e.to.live);n.inc=n.inc.filter(e=>e.from.live);
      n.degree=new Set([...n.out.map(e=>e.to),...n.inc.map(e=>e.from)]).size;
      n.street=[...n.out,...n.inc].find(e=>e.road.ad)?.road.ad;
      if(n.street)this.streets.add(n,{l:n.x,r:n.x,t:n.y,b:n.y});
    }
    this.homes=[];
    const used=new Set();
    for(const building of data.binalar){
      const {l,t,r,b}=building.box;
      const src={x:(l+r)/2,y:(t+b)/2};
      if(!inside(src.x,src.y,building.xy)||r-l<5||b-t<5)continue;
      const node=this.stop(src,32);
      if(!node||used.has(node))continue;
      used.add(node);
      this.homes.push({src,node,building,street:node.street,name:'Teslimat'});
    }
    this.cache=new Map();
  }
  clear(a,b){
    if(intersects(a,b,this.sea))return false;
    const box={l:Math.min(a.x,b.x),r:Math.max(a.x,b.x),t:Math.min(a.y,b.y),b:Math.max(a.y,b.y)};
    for(const item of this.blocks.query(box))if(intersects(a,b,item.xy))return false;
    return true;
  }
  nearest(list,p,limit=Infinity){
    let best;
    for(const n of list){const d=dist(n.node||n,p);if(d<limit){best=n;limit=d}}
    return best;
  }
  stop({x,y},d){
    return this.nearest(this.streets.query({l:x-d,r:x+d,t:y-d,b:y+d}),{x,y},d);
  }
  // Reverse Dijkstra. Each tree gives directed distances and forward edges to one stop.
  tree(target){
    if(this.cache.has(target))return this.cache.get(target);
    const costs=new Float64Array(this.nodes.length).fill(Infinity),next=[];
    costs[target.i]=0;
    const heap=[{n:target,d:0}];
    while(heap.length){
      const {n,d}=heap[0],last=heap.pop();
      if(heap.length){
        let i=0;
        while(2*i+1<heap.length){
          let j=2*i+1;
          if(j+1<heap.length&&heap[j+1].d<heap[j].d)j++;
          if(heap[j].d>=last.d)break;
          heap[i]=heap[j];i=j;
        }
        heap[i]=last;
      }
      if(d>costs[n.i])continue;
      for(const e of n.inc){
        const v=e.from,k=d+e.len;
        if(k>=costs[v.i])continue;
        costs[v.i]=k;next[v.i]=e;
        let j=heap.length;
        while(j>0&&heap[(j-1)>>1].d>k){heap[j]=heap[(j-1)>>1];j=(j-1)>>1}
        heap[j]={n:v,d:k};
      }
    }
    const tree={costs,next};
    if(this.cache.size>=32)this.cache.delete(this.cache.keys().next().value);
    this.cache.set(target,tree);
    return tree;
  }
  length(a,b){return this.tree(b).costs[a.i]}
  path(a,b){
    const edges=[],tree=this.tree(b);
    while(a!==b){
      const e=tree.next[a.i];
      if(!e)throw Error('Ulaşılamayan durak');
      edges.push(e);a=e.to;
    }
    return edges;
  }
  plan(start,orders){
    const stops=orders.flatMap(o=>o.done?[]:o.picked?[o.drop]:[o.pick,o.drop]);
    const trees=stops.map(s=>this.tree(s.node));
    let fifo=0,prev=start;
    for(const [i,s] of stops.entries()){fifo+=trees[i].costs[prev.i];prev=s.node}
    let best=fifo,sequence=stops;
    const path=[];
    // At most three orders. Search every feasible permutation, pruning by distance.
    function visit(n,mask,d){
      if(d>=best)return;
      if(path.length===stops.length){best=d;sequence=path.slice();return}
      for(let i=0;i<stops.length;i++){
        if(mask&(1<<i))continue;
        const s=stops[i];
        if(s.building&&!s.order.picked&&!(mask&(1<<(i-1))))continue;
        path.push(s);
        visit(s.node,mask|(1<<i),d+trees[i].costs[n.i]);
        path.pop();
      }
    }
    visit(start,0,0);
    return {fifo,best,sequence};
  }
}
