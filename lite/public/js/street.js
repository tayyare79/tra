import {cafe} from './cafe.js';
import {curb,furniture,stairs,plazas} from './urban.js';
import {waterfront} from './kordon.js';
import {maps,prop,surface,physical,contacts} from './assets.js';
import {T,Batch,solid,tau,night,instances,canvas,texture} from './kit.js';

export function strip(batch,a,b,w,h,col,extend=0,offset=0){
  const dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz);if(!l)return;
  const u=dx/l,v=dz/l;
  const at=(s,r)=>[a[0]+s*u-(r+offset)*v,h,a[1]+s*v+(r+offset)*u];
  batch.quad(at(-extend,-w/2),at(-extend,w/2),at(l+extend,w/2),at(l+extend,-w/2),col);
}

function terrace(){
  const b=new Batch();
  b.cyl(0x423f35,0,.43,0,.06,.86,.052,6);
  b.cyl(0x665143,0,.86,0,.569,.05,.569,24);
  b.cyl(0xbe9768,0,.889,0,.57,.034,.57,24);
  b.cyl(0x70543a,0,1.52,0,.034,2.9,.031,6);
  for(let i=0;i<10;i++){
    const c=i%2?0xb7835e:0xeadcbf;
    const at=(k,y,r)=>[Math.cos(k*tau/10)*r,y,Math.sin(k*tau/10)*r];
    b.rod(0x635444,at(i,2.365,1.595),at(i,2.894,.04),.014,.012,4);
    for(let j=0;j<3;j++){
      const k=i+j/3,l=k+1/3;
      const edge=(a,h)=>at(a,h-.045*Math.abs(Math.sin(a*Math.PI)),1.6);
      b.quad(edge(k,2.39),edge(l,2.39),at(l,2.91,.05),at(k,2.91,.05),c);
      b.quad(edge(k,2.39),edge(k,2.25),edge(l,2.25),edge(l,2.39),c);
    }
  }
  for(const d of [-1,1]){
    b.box(0x88553b,.92*d,.48,0,.47,.074,.48);
    for(const k of [-1,1])b.rod(0x443e32,[1.11*d,.489,.20*k],[1.167*d,1.014,.20*k],.022,.018,6);
    for(let i=0;i<4;i++)b.box(0x865237,(1.135+i*.011)*d,.695+.097*i,0,.045,.081,.467,0,0,-.107*d);
    for(const a of [-1,1])for(const k of [-1,1])
      b.box(0x443e32,.92*d+a*.197,.244,k*.2,.046,.48,.046);
    b.cyl(0xf4e6d7,.34*d,.914,0,.092,.014,.092,12);
  }
  return b;
}
function planter(){
  const b=new Batch();
  b.cyl(0xaf6544,0,.35,0,.31,.68,.51,9);
  b.cyl(0xe0a271,0,.67,0,.53,.092,.53,9);
  for(let i=0;i<48;i++){
    const k=i*2.399,d=.12+.36*((i%7)/7),x=Math.sin(k)*d,z=Math.cos(k)*d;
    const h=1.3-.55*d+.112*Math.cos(k*3);
    b.rod(0x5e7134,[0,.63,0],[x,h,z],.018,.009,4);
    for(let j=0;j<3;j++){
      const a=k+j*2.08,u=.138*Math.sin(a),v=.138*Math.cos(a);
      b.quad([x,h-.1,z],[x+v*.34,h,z-u*.34],[x+u,h+.05,z+v],[x-v*.34,h,z+u*.34],[0x53732e,0x496028,0x739149][i%3]);
    }
    if(i%3===1)b.rock(0xd73b52,x,h+.037,z,.053,.061,.067);
  }
  return b;
}
function lamp(){
  const b=new Batch(),iron=0x364251;
  b.cyl(iron,0,.39,0,.17,.8,.125,8);b.cyl(iron,0,3.35,0,.086,6.7,.056,8);
  b.rod(iron,[0,6.95,0],[0,6.94,1.32],.049);b.cyl(iron,0,6.74,0,.059,1.3);b.rod(iron,[0,5.21,0],[0,5.21,-1.44],.045);b.oval(iron,0,5.19,-1.44,.19,.093,.31);
  b.oval(iron,0,6.96,1.47,.22,.107,.349);return b;
}
function canopy(scene){
  const list=[];
  for(let j=0;j<2;j++){
    const geo=new T.PlaneGeometry(7.9,7.9).translate(0,3.66,0).rotateY(j*Math.PI/2);
    const mat=physical({map:maps['tree'+j+'.webp'],side:T.DoubleSide,alphaTest:.44,roughness:.92});
    list.push(instances(scene,geo,800,mat));
  }
  return {reset(){list.forEach(m=>m.reset())},put(...args){list.forEach(m=>m.put(...args))},flush(){list.forEach(m=>m.flush())}};
}

export function streets(scene,g){
  const paintLines=new Batch(),ground=new Batch(),tiles=new Map(),props=g.props,grass=new Batch(),paving=new Batch(),wall=new Batch();
  const pavement=surface('concrete_pavers_02',3.6),asphalt=surface('asphalt_04',5.5),concrete=surface('brushed_concrete',4.6);
  const promenade=[],signals=[],mall=new Batch();
  const gar=g.data.binalar.find(b=>b.ad==='Alsancak Gar');
  const put=(type,x,y,angle=0,s=1,deck=.04)=>{
    if(type==='signal'||type==='stop'){
      const radius=type==='signal'?.14:.1;
      props.add({type,x,y,angle,s,radius},nearby({x,y},0));return true;
    }
    if((type==='tree'||type==='lamp')&&gar&&Math.hypot(x-gar.box.l,y-(gar.box.t+gar.box.b)/2-17)<19)return;
    if(type==='lamp'&&Math.hypot(x-844.1,y+1294.2)<28)return;
    if(type==='tree'&&Math.hypot(x+757.2,y-877.5)<11)return;
    if(Math.hypot(x+809.45,y-897.1)<16&&type!=='bench')return;
    const radius=({baba:.081,lamp:.14,bench:.63,tree:.28,palm:.32,planter:.36,signal:.13,stop:.09,terrace:.62,rack:.91,bin:.29,shelter:1.78,agave:.41,monument:3.7})[type]*s;
    const p={x,y};
    if(!g.focus(x,y)&&!['monument','baba','palm'].includes(type))return;
    if(type!=='monument'&&(g.margin(p)<radius+.05||inside(x,y,g.sea)||
       g.occupied(p,type==='terrace'?1.31:radius)))return;
    if(type==='terrace'&&[...props.query(nearby(p,4))].some(t=>t.type==='terrace'&&dist(p,t)<3.05*s))return;
    props.add({type,x,y,angle,s,radius,deck},nearby(p,0));return true;
  };
  const at=([x,y],detail=false)=>{
    const i=Math.floor(x/150),j=Math.floor(y/150),key=1000*i+j;
    if(!tiles.has(key))tiles.set(key,{x:150*i+75,y:150*j+75,b:new Batch(),detail:new Batch()});
    return detail?tiles.get(key).detail:tiles.get(key).b;
  };
  const rng=randomSequence(477);
  function open(x,y,clear=.2){
    const p={x,y};
    if(inside(x,y,g.sea))return false;
    for(const b of g.blocks.query(nearby(p,1)))if(inside(x,y,b.xy))return false;
    for(const e of g.links.query(nearby(p,10)))if(projection(p,e.a,e.b).d<e.r.genislik/2+clear)return false;
    return true;
  }
  g.signals=signals;
  for(const t of g.detail.lights){
    const loc=curb(g,t,.14,true);
    if(!loc)throw Error('Işık için boş köşe bulunamadı '+t.id);
    put('signal',loc.x,loc.y,loc.angle);
    // One lamp face per approach on the shared pole. A lamp without a line of
    // its own repeats the nearest approach of the same crossing.
    const near=t.arms.length?t.arms:g.arms.filter(a=>dist(a,t)<45).sort((a,b)=>dist(a,t)-dist(b,t)).slice(0,1);
    const faces=[];
    for(const a of near){
      const angle=t.arms.length?-Math.PI/2-a.edge.angle:loc.angle;
      if(!faces.some(f=>Math.abs(turn(f.angle-angle))<.5))faces.push({phase:a.phase,angle});
    }
    if(!faces.length)faces.push({phase:t.phase,angle:loc.angle});
    signals.push({...t,...loc,faces});
  }
  // Stop line and zebra of every signalled approach. The rules use the same geometry.
  for(const a of g.arms){
    const r=a.edge.road,w=r.genislik,nx=-a.uy,ny=a.ux,from=r.tekyon?-w/2:0;
    strip(paintLines,[a.x+nx*from,a.y+ny*from],[a.x+nx*w/2,a.y+ny*w/2],.42,.058,0xf4f1e8);
    const zx=a.x+a.ux*2.6,zy=a.y+a.uy*2.6;
    for(let k=-w/2+.5;k<w/2-.3;k+=.9)
      strip(paintLines,[zx-a.ux*1.5,zy-a.uy*1.5],[zx+a.ux*1.5,zy+a.uy*1.5],.45,.06,0xebe6d5,0,k);
  }
  // Restricted parcels: a plain wall on the outline and bare ground inside.
  for(const zone of g.closed){
    paving.polygon(zone.xy,.024,0xd9d4c8);
    for(let i=1;i<zone.xy.length;i++){
      const a=zone.xy[i-1],b=zone.xy[i],length=dist(point(a),point(b));
      if(length<.05)continue;
      wall.box(0xcbc4b5,(a[0]+b[0])*.5,1.3,(a[1]+b[1])*.5,length+.3,2.6,.3,0,Math.atan2(a[1]-b[1],b[0]-a[0]));
    }
  }
  for(const t of g.detail.stops){
    const loc=curb(g,t,.1,false);
    if(!loc)continue;
    put('stop',loc.x,loc.y,loc.angle);
    const a=loc.angle;
    put('shelter',loc.x+2.49*Math.cos(a)-1.44*Math.sin(a),loc.y-2.49*Math.sin(a)-1.44*Math.cos(a),a);
  }
  stairs(g,wall);
  // Small cells keep clip interpolation stable near the ground.
  const edge=g.limit;
  for(let x=Math.floor(edge.l/100-4)*100;x<edge.r+300;x+=100)for(let z=Math.floor(edge.t/100-1)*100;z<edge.b+400;z+=100)
    ground.quad([x,-.041,z],[x,-.041,z+100],[x+100,-.041,z+100],[x+100,-.041,z],0xfff9ed);
  for(const p of g.data.parklar){
    grass.polygon(p.xy,.016,0xc8ee85);
    const {l,r,t,b}=bounds(p.xy);
    for(let i=0;i<(r-l)*(b-t)/135;i++){
      const x=l+(r-l)*rng(),y=t+(b-t)*rng();
      if(!(y< -1250&&x<400)&&inside(x,y,p.xy)&&open(x,y,1)&&!(p.ad==='Kordonboyu'&&rng()<.79))put('tree',x,y,tau*rng(),.7+rng()*.7);
    }
  }
  for(const a of g.detail.grass)grass.polygon(a.xy,.018,0xc4ef85);
  const path=(a,b,offset,options={})=>{
    const length=dist(point(a),point(b));if(length<6)return;
    const u=(b[0]-a[0])/length,v=(b[1]-a[1])/length;
    promenade.push({...options,a,b,length,loc:(s,k)=>[a[0]+s*u-(offset+k)*v,a[1]+s*v+(offset+k)*u],angle:Math.atan2(v,u)});
  };
  plazas(scene,g,path,put);
  for(const r of g.detail.paths){
    if(r.kind==='steps')continue;
    if(r.area){paving.polygon(r.xy,.023,0xfff5d9);continue}
    for(let i=1;i<r.xy.length;i++){
      const a=r.xy[i-1],b=r.xy[i],cycle=r.kind==='cycleway';
      strip(paving,a,b,r.w,cycle?.032:.027,cycle?0x6496ab:0xffeed8,.36);
      if(cycle)strip(paintLines,a,b,.067,.036,0xfff6e1,.1);
      else path(a,b,0);
    }
  }
  const {bollards,placeCars}=waterfront(scene,g,put,path);
  for(const k of [-1,1])for(let i=0;i<5;i++)
    put('planter',-758+i*1.26,877+k*2.5,.23,.82);
  for(const e of g.detail.trees)if(open(...e.xy))put('tree',...e.xy,rng()*tau,.8+rng()*.45);
  for(const e of g.detail.benches)put('bench',...e.xy,-1.9);
  for(const q of g.detail.crossings){
    const p=point(q.xy);
    if(g.arms.some(a=>Math.hypot(a.x+a.ux*2.6-p.x,a.y+a.uy*2.6-p.y)<9))continue;
    let near;
    for(const e of g.links.query(nearby(p,6))){
      const a=projection(p,e.a,e.b);if(e.r.sinif!=='yaya'&&a.d<2&&(!near||a.d<near.d))near={...a,w:e.r.genislik};
    }
    if(!near)continue;
    const {x,y,dx,dy,w}=near;
    for(let k=-w/2+.55;k<w/2-.35;k+=.83)strip(paintLines,[x-dx*1.45,y-dy*1.45],[x+dx*1.45,y+dy*1.45],.4,.06,0xebe6d5,0,k);
  }
  // Long contiguous cafe strips. Keep a clear through lane and skip any
  // enclosed Kordon winter terraces already modelled as solid footprints.
  g.tables={mall:0,coast:0};
  for(const r of g.data.yollar){
    if(!r.mall&&r.id!==762695316)continue;
    let start=1.8;
    for(let i=1;i<r.xy.length;i++){
      const a=r.xy[i-1],b=r.xy[i],len=dist(point(a),point(b));
      if(!len)continue;
      const u=(b[0]-a[0])/len,v=(b[1]-a[1])/len;
      for(let d=start;d<len;d+=3.67){
        const side=r.mall?(Math.sin((a[1]+d*v)*.058)>0?1:-1):-1;
        if(!r.mall&&Math.cos(.071*(a[1]+d*v))<-.35)continue;
        if(r.mall&&Math.sin((a[1]+d*v)*.098)<-.48)continue;
        const offset=side*(r.mall?4.08:5.24);
        const x=a[0]+d*u-v*offset,y=a[1]+d*v+u*offset;
        if(put('terrace',x,y,-Math.atan2(v,u),r.mall?.88:1,r.mall?.045:.14))g.tables[r.mall?'mall':'coast']++;
      }
      start=(start+3.67-len%3.67)%3.67;
    }
  }
  for(const s of g.data.dukkanlar){
    if(!s.front||!['restaurant','cafe','bakery'].includes(s.tur))continue;
    const {x,y,nx,ny,width}=s.front,yaw=Math.atan2(nx,ny);
    for(const k of (width>5.6?[-1.78,1.78]:[0])){
      const tx=x+nx*3.55+k*ny,ty=y+ny*3.55-k*nx;
      if(open(tx,ty,1.8))put('terrace',tx,ty,yaw,.93);
    }
    for(const k of [-1,1]){
      const px=x+nx*1.41+k*ny*width*.485,py=y+ny*1.41-k*nx*width*.485;
      if(open(px,py,.55))put('planter',px,py,yaw,.92);
    }
  }
  let nextPalm=8;
  for(let i=2;i<g.sea.length-3;i++){
    const a=g.sea[i-1],b=g.sea[i],length=dist(point(a),point(b));
    strip(paving,a,b,5.1,.029,0xffedd4,.23,-2.55);
    const yaw=Math.atan2(a[1]-b[1],b[0]-a[0]);
    wall.box(0xd3cbb8,(a[0]+b[0])*.5,.168,(a[1]+b[1])*.5,length+.12,.38,.54,0,yaw);
    wall.box(0xf1e2cb,(a[0]+b[0])*.5,.38,(a[1]+b[1])*.5,length+.14,.084,.63,0,yaw);
    path(a,b,-2.15);
    
    if(a[1]>-310||length<1)continue;
    const u=(b[0]-a[0])/length,v=(b[1]-a[1])/length;
    const start=nextPalm;nextPalm=(nextPalm+19-length%19)%19;
    for(let d=start;d<length;d+=19){
      const x=a[0]+d*u,y=a[1]+d*v;
      if((y< -1470||y> -1200)&&!inside(x+7*v,y-7*u,g.sea)&&length>16)put('palm',x+7*v,y-7*u,rng()*tau,.88+rng()*.27);
      if(length>16&&!inside(x+4*v,y-4*u,g.sea))put('bench',x+4*v,y-4*u,Math.atan2(-v,u));
    }
  }
  for(const [x,y] of [[-827,885],[-831,899],[-812,918],[-799,874],[-812,876],[-824,916]])put('palm',x,y,x*.7,1.1);
  for(const road of g.data.yollar){
    if(g.detail.paths.some(r=>r.area&&r.id===road.id))continue;
    const w=road.genislik,walk=road.sinif==='yaya',coast=road.id===762695316;
    if(coast)continue;
    let since=0;
    for(let i=1;i<road.xy.length;i++){
      const a=road.xy[i-1],b=road.xy[i],batch=at(a);
      const length=dist(point(a),point(b));if(!length)continue;
      const u=(b[0]-a[0])/length,v=(b[1]-a[1])/length;
      const loc=(k,r)=>[a[0]+k*u-r*v,a[1]+k*v+r*u];
      const kerb=at(a,true);
      const prime=g.focus(a[0],a[1]),gazi=road.ad==='Gazi Osman Paşa Bulvarı',market=road.ad==='Anafartalar Caddesi'&&a[0]<-180;
      // One continuous surface across the pedestrian street, including cafe edges.
      if(!road.mall)strip(paving,a,b,w+2*road.sidewalk,.026,market?0xdfcbaa:0xf0ede4,1);
      if(walk){
        if(road.mall)strip(mall,a,b,w+2*road.sidewalk,.039,0xe8e6e2,.42);
        else strip(paving,a,b,w,.033,0xffebc9,.42);
        path(a,b,0,{mall:road.mall});
        if(road.mall){
          for(let d=2;d<length;d+=6.2){
            const side=Math.sin((a[1]+d*v)*.058)>0?-1:1;
            const xy=loc(d,side*3.79);
            if(d<3)put('lamp',...xy,Math.atan2(side*v,-side*u),.78);
            else put(d>14?'planter':'bin',...xy);
          }
        }
        continue;
      }
      strip(market?paving:batch,a,b,w,market?.045:.042,market?0xcab8a1:0x969da3,Math.min(w*.31,length*.26));
      for(const dir of [-1,1]){
        // Trim corner markings back from crossings and intersecting lanes.
        const inset=prime?Math.min(length*.26,2.2):0;
        const aa=loc(inset,0),bb=loc(length-inset,0);
        strip(paintLines,aa,bb,.17,.048,0xa7a29a,.1,dir*(w/2+.066));
        if(w>4&&!market)strip(paintLines,aa,bb,.092,.055,0xe8dfcf,0,dir*(w/2-.23));
        if(length>16)path(a,b,dir*(w/2+(road.boulevard?1.95:.93)),{busy:prime&&(market||road.boulevard)});
        if(prime&&length>7){
          for(let d=0;d<length;d+=1.24){
            const span=Math.min(1.24,length-d),r=dir*(w/2+.112);
            const [x,y]=loc(d+span*.5,r);
            if(g.margin({x,y},true)<.01)continue;
            kerb.box(0xb2ada2,x,.054,y,Math.max(.001,span-.012),.099,.21,0,-Math.atan2(v,u));
          }
          if(road.boulevard&&road.tekyon&&dir<0&&!gazi&&length>12){
            const [x,y]=loc(length/2,-w/2-.31);
            if(g.margin({x,y},true)>.1&&g.margin(point(loc(2,-w/2-.31)),true)>.1&&
               g.margin(point(loc(length-2,-w/2-.31)),true)>.1){
              for(const h of [.22,.98])kerb.box(0x45494b,x,h,y,length-4,.052,.054,0,-Math.atan2(v,u));
              for(let d=2;d<length-2;d+=.38){
                const [xx,yy]=loc(d,-w/2-.31);
                kerb.box(0x44494a,xx,.53,yy,.03,.94,.03);
              }
            }
          }
        }
      }
      if(prime&&length>12){
        const [x,z]=loc(length*.34,-.86);
        kerb.cyl(0x414546,x,.045,z,.359,.018,.359,16);
        kerb.cyl(0x777572,x,.056,z,.318,.009,.318,16);
        for(let i=-3;i<=3;i++)kerb.box(0x494c48,x,.062,z+i*.075,.54-.05*Math.abs(i),.007,.029);
        const yaw=-Math.atan2(v,u);
        put('bin',...loc(4,-w/2-.75),yaw);
        if(length>27)put('rack',...loc(length-6,w/2+1.31),yaw);
        if(road.boulevard)for(let d=6;d<length-3;d+=9)put(gazi?'tree':'agave',...loc(d,-w/2-1.4),yaw);
        if(market)put('tree',...loc(9,w/2+.86),yaw);
      }
      if(market)continue;
      for(let lane=1;lane<road.lanes;lane++)
        for(let d=1;d<length-2;d+=6)strip(paintLines,loc(d,0),loc(d+2.36,0),.13,.054,0xe3dec9,0,w*(lane/road.lanes-.5));
      if(w<5||!prime)continue;
      for(let d=since;d<length;d+=15){
        const side=rng()<.5?1:-1;
        const [x,y]=loc(d,side*(w/2+.78)),yaw=Math.atan2(side*v,-side*u);
        if(open(x,y))put('lamp',x,y,yaw);
        const [tx,ty]=loc(d+6,side*(w/2+1.14));
        if(open(tx,ty)&&rng()<.54)put(road.boulevard&&!gazi?'palm':'tree',tx,ty,rng()*tau,.81+rng()*.38);
      }
      since=(since+15-length%15)%15;
    }
  }
  placeCars();
  // Honed stone on the promenade has shallower relief than the sidewalks.
  const slabs=physical({map:maps.concrete_pavers_02d,normalMap:maps.concrete_pavers_02n,
    normalScale:new T.Vector2(.33,.33),roughness:.72,vertexColors:true});
  slabs.onBeforeCompile=s=>{
    s.vertexShader=s.vertexShader.replace('#include <uv_vertex>',
      '#include <uv_vertex>\n vNormalMapUv=vMapUv=position.xz/4.25;');
    s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>',`
      vec3 paver=texture2D(map,vMapUv).rgb;
      diffuseColor.rgb*=vec3(.037)+mix(paver,vec3(dot(paver,vec3(.25,.65,.1))),.63)*1.24;
    `);
  };
  scene.add(mall.mesh(slabs,false));
  scene.add(paintLines.mesh(solid,false),ground.mesh(pavement,false),grass.mesh(surface('grass_ground',4),false),paving.mesh(pavement,false),wall.mesh(concrete,false));
  const roads=[...tiles.values()];
  for(const r of roads){r.mesh=r.b.mesh(asphalt,false);scene.add(r.mesh);if(r.detail.p.length){r.close=r.detail.mesh(solid,false);scene.add(r.close)}delete r.b;delete r.detail}
  const bulb=new Batch();bulb.box(0xffe6ba,0,6.84,1.47,.35,.064,.52);
  const bulbs=new T.MeshBasicMaterial({vertexColors:true,toneMapped:false});
  const pole=new Batch();pole.cyl(0x394048,0,1.75,0,.069,3.5);
  pole.box(0x22252a,0,3.24,0,.41,1.08,.32);
  pole.cyl(0x51545a,0,.29,0,.14,.58,.116);
  for(const h of [2.74,3.07,3.4]){
    pole.box(0x14181c,0,h+.294,.222,.313,.036,.18,-.13);
  }
  const stop=new Batch();stop.cyl(0x494e52,0,1.37,0,.052,2.74);stop.box(0x365a83,0,2.6,0,.57,.68,.1);stop.box(0xfff4dc,0,2.6,.06,.35,.21,.05);
  const lens=new Batch();lens.oval(0xffffff,0,0,0,.119,.119,.045);
  const dots=instances(scene,lens,480,new T.MeshBasicMaterial({vertexColors:true,toneMapped:false}));
  const meshes={...furniture(scene),baba:bollards,fan:prop(scene,'palmyra',[4.24,10.36,4.19],300),stop:instances(scene,stop,80),signal:instances(scene,pole,100),ao:contacts(scene,2.8,2.8,1200),fixture:prop(scene,'fixture',[.46,1.09,.91],200),terrace:instances(scene,terrace(),175),planter:instances(scene,planter(),350),tree:canopy(scene),lamp:instances(scene,lamp(),540),
    bench:prop(scene,"bench",[1.89,.91,.62],120),bulb:instances(scene,bulb,540,bulbs)};
  const ctx=canvas(128,128),rad=ctx.createRadialGradient(64,64,0,64,64,64);
  rad.addColorStop(0,'#fff2c3');rad.addColorStop(.36,'#ffbc666b');rad.addColorStop(1,'#ffad5700');ctx.fillStyle=rad;ctx.fillRect(0,0,128,128);
  const pool=new Batch();pool.quad([-5,0,-5],[-5,0,5],[5,0,5],[5,0,-5],0xffffff);
  const halo=new Batch();
  halo.quad([-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0],0xffffff);
  const light=new T.MeshBasicMaterial({map:texture(ctx),transparent:true,depthWrite:false,blending:T.AdditiveBlending});
  light.onBeforeCompile=shader=>{
    shader.vertexShader=shader.vertexShader.replace('#include <project_vertex>',`
      vec4 mvPosition=modelViewMatrix*instanceMatrix*vec4(0.,0.,0.,1.);
      mvPosition.xy+=position.xy*1.3;
      gl_Position=projectionMatrix*mvPosition;
    `);
  };
  meshes.halo=instances(scene,halo,370,light);meshes.halo.castShadow=false;
  const glow=new T.MeshBasicMaterial({map:texture(ctx),transparent:true,depthWrite:false,blending:T.AdditiveBlending});
  meshes.pool=instances(scene,pool,370,glow);meshes.pool.castShadow=false;
  const guests=cafe(scene,g);
  const forward=new T.Vector3();
  let last,prevYaw;
  return {promenade,update(p,clock=0,cam){
    guests(p,clock);
    if(cam)cam.getWorldDirection(forward);
    const bearing=Math.atan2(forward.z,forward.x);
    dots.reset();
    for(const t of signals){
      if(dist(t,p)>173)continue;
      for(const f of t.faces){
        const active=lampState(f,clock);
        for(let i=0;i<3;i++)dots.put(t.x+.2*Math.sin(f.angle),3.61-i*.33,t.y+.2*Math.cos(f.angle),f.angle,1,i===active?[0xff321a,0xffaf24,0x33f487][i]:0x332f2c);
      }
    }
    dots.flush();
    light.opacity=.85*night.value;meshes.halo.visible=night.value>.01;glow.opacity=.78*night.value;meshes.pool.visible=night.value>.01;
    bulbs.color.setScalar(.52+night.value*1.5);
    if(last&&dist(last,p)<6&&Math.abs(turn(prevYaw-bearing))<.22)return;
    last={x:p.x,y:p.y};prevYaw=bearing;
    for(const r of roads){const d=dist(p,r);r.mesh.visible=d<505;if(r.close)r.close.visible=d<197}
    for(const m of Object.values(meshes))m.reset();
    for(const t of props.query(nearby(p,235))){
      const {type,x,y,angle:a,s}=t;
      if(t.gone)continue;
      if(cam&&(x-p.x)*forward.x+(y-p.y)*forward.z+36<.135*dist(t,p))continue;
      if(dist(t,p)>(type==='bench'?105:type==='palm'?230:173))continue;
      if(type==='monument'||(['rack','planter','bin','agave'].includes(type)&&dist(t,p)>66))continue;
      meshes[type==='palm'?'fan':type].put(x,type==='baba'?.137:t.deck||.04,y,a,s);
      if(type!=='baba'&&dist(t,p)<72)meshes.ao.put(x,Math.max(.065,(t.deck||0)+.012),y,a,s);
      if(type==='lamp'&&dist(t,p)<32)meshes.fixture.put(x+1.4*s*Math.sin(a),6.22*s,y+1.4*s*Math.cos(a),a,.67*s);
      if(type==='lamp'){
        meshes.bulb.put(x,.04,y,a,s);meshes.halo.put(x+Math.sin(a)*1.47*s,6.83*s,y+Math.cos(a)*1.47*s);
        meshes.pool.put(x+Math.sin(a)*1.7,.069,y+Math.cos(a)*1.7);
      }
    }
    for(const m of Object.values(meshes))m.flush();
    meshes.halo.visible=meshes.pool.visible=night.value>.01;
  }};
}
