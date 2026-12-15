import {Batch,instances,solid,T,tau} from './kit.js';

// Search both curbs, including the intersecting street, not just a normal
// at the original node. The logical stop line stays on the traffic graph.
export function curb(g,t,radius,signal){
  let best,score=Infinity;
  for(const e of g.links.query(nearby(t,38))){
    if(e.r.sinif==='yaya')continue;
    const a=projection(t,e.a,e.b);
    if(a.d>35)continue;
    const flip=Math.cos(t.yaw)*a.dx+Math.sin(t.yaw)*a.dy<0?-1:1;
    const u=flip*a.dx,v=flip*a.dy;
    for(const side of [1,-1]){
      const r=side*(e.r.genislik/2+radius+.52);
      for(let k=0;k<=Math.min(60,2*score+3);k++){
        const off=(k%2?-1:1)*Math.ceil(k/2);
        const along=a.t*a.len+flip*off;
        if(along<-.2||along>a.len+.2)continue;
        const p={x:a.x+u*off-v*r,y:a.y+v*off+u*r};
        const cost=dist(p,t)+(side<0?1.25:0)+(off>0?.25:0)+
          5*(1-Math.abs(Math.cos(t.yaw)*u+Math.sin(t.yaw)*v));
        if(cost>=score||g.margin(p)<radius+.13||inside(p.x,p.y,g.sea)||g.occupied(p,radius+.38))continue;
        if(signal&&[...g.props.query(nearby(p,2))].some(q=>q.type==='signal'&&dist(q,p)<1.6))continue;
        const yaw=Math.atan2(v,u);
        best={...p,angle:signal?-Math.PI/2-yaw-side*.21:(side<0?0:Math.PI)-yaw};
        score=cost;
      }
    }
  }
  return best;
}

export function furniture(scene){
  const rim=0x333e44,silver=0xa3abac,oak=0x986341;
  const bin=new Batch(),rack=new Batch(),shelter=new Batch(),agave=new Batch();
  bin.cyl(rim,0,.5,0,.245,.95,.31);
  bin.cyl(0x171d20,0,.99,0,.26,.02);
  for(let i=0;i<13;i++){
    const a=i*tau/13;
    bin.rod(oak,[.25*Math.cos(a),.11,.25*Math.sin(a)],[.31*Math.cos(a),.89,.31*Math.sin(a)],.041,.051,5);
  }
  for(let i=0;i<19;i++){
    const a=2.399*i,h=.62+.75*(i%6)/5,r=1.37-h*.62;
    const v=(d,y,w)=>[d*Math.cos(a)-w*Math.sin(a),y,d*Math.sin(a)+w*Math.cos(a)];
    for(const s of [1,-1])agave.quad(v(0,0,0),v(r*.42,.36,s*.125),v(r,h,0),v(r*.37,.42,0),s>0?0x647b68:0x94a98e);
  }
  for(const s of [-1,1]){
    shelter.box(rim,s*1.68,1.27,-.57,.11,2.54,.12);
    shelter.box(silver,s*1.69,1.33,0,.064,.09,1.23);
    shelter.box(rim,s*1.68,1.27,.59,.074,2.54,.074);
    shelter.box(rim,s*1.03,.25,0,.08,.5,.45);
  }
  shelter.box(0x465964,0,2.56,0,3.82,.15,1.65);
  shelter.box(0xdbd8d2,0,2.41,.71,3.32,.15,.067);
  shelter.box(0x52656c,0,1.24,-.59,3.32,2.31,.04);
  for(let j=0;j<4;j++)shelter.box(oak,0,.5,j*.125-.24,2.81,.055,.108);
  shelter.box(0xefe6d7,.97,1.51,-.554,.85,1.25,.03);
  for(let j=0;j<9;j++)shelter.box(j?0x76828c:0xd55135,.97,1.98-j*.105,-.53,.69,.045,.025);
  for(let j=-1;j<=1;j++){
    const z=j*.67;
    const paint=[0x25747f,0x93392d,0x43484e][j+1];
    for(const s of [-1,1]){
      const x=s*.57,r=j===1?.105:.324;
      rack.add(new T.TorusGeometry(r,.032,5,18),rim,x,r+.034,z,1,1,1);
      if(j!==1)for(let i=0;i<5;i++){
        const dx=r*Math.cos(i*.628),dy=r*Math.sin(i*.628);
        rack.rod(silver,[x-dx,.35-dy,z],[x+dx,.35+dy,z],.009,.009,4);
      }
    }
    if(j===1){
      rack.box(rim,0,.17,z,.98,.086,.16);
      rack.rod(0x409370,[.57,.12,z],[.38,1.17,z],.043);
    }else{
      const frame=[[-.57,.35],[-.18,.84],[.36,.78],[.57,.35],[.36,.78],[.02,.35],[-.57,.35],[.02,.35],[-.21,.92]];
      for(let i=1;i<frame.length;i++)rack.rod(paint,[...frame[i-1],z],[...frame[i],z],.026);
      rack.box(rim,-.21,.95,z,.23,.08,.17);
      rack.rod(silver,[.36,.78,z],[.38,1.17,z],.022);
    }
    rack.box(rim,.38,1.16,z,.052,.048,.52);
    for(const s of [-1,1])rack.cyl(silver,s*.19,.31,z-.21,.035,.62);
    rack.box(silver,0,.62,z-.21,.42,.069,.07);
  }
  return {bin:instances(scene,bin,120),rack:instances(scene,rack,36),
    shelter:instances(scene,shelter,32),agave:instances(scene,agave,220)};
}

// Three shallow treads at each end of the mapped raised crossing.
export function stairs(g,batch){
  for(const t of g.stairs.query({l:-1500,r:1500,t:-1900,b:1900})){
    const n=Math.min(19,Math.max(3,Math.round(t.len/.34))),d=t.len/n;
    for(let i=0;i<n;i++){
      const a=(i+.5)*d-t.len*.5,h=.05+Math.min(i+1,n-i,4)*.146;
      batch.box(i%2?0xb2a898:0xc9bfab,t.x+Math.cos(t.yaw)*a,h*.5,t.y+Math.sin(t.yaw)*a,d,h,t.w,0,-t.yaw);
    }
  }
}

export function plazas(scene,g,path,put){
  const b=new Batch();
  for(const [x,y,r,stone] of [[119.8,-972.1,18,0xdcd6c5],[-306.4,-210.2,15,0xb2b4b1],[-812.2,898.2,16,0xcdbfa6]]){
    const tree=x>0,konak=x< -700;
    for(let i=0;i<4;i++){
      b.cyl(i%2?stone:0x847e76,x,.02+i*.003,y,r-i*.29,.043,r-i*.29,60);
    }
    for(let i=0;i<24;i++){
      const a=i*tau/24,u=Math.cos(a),v=Math.sin(a);
      b.box(0x938d84,x+u*r*.56,.054,y+v*r*.56,r*.83,.003,.058,0,-a);
      if(i%2===0)path([x+u*r*.81-v*5,y+v*r*.81+u*5],[x+u*r*.81+v*5,y+v*r*.81-u*5],0,{busy:true,deck:.058});
      if(!tree&&i%4===0&&(!konak||i!==0))put('palm',x+u*(r+8),y+v*(r+8),a,konak?1.04:.91);
    }
    if(!tree)continue;
    // Cumhuriyet Ağacı, a pale relief column below a branching bronze crown.
    for(let i=0;i<3;i++)b.cyl(0xe0d6c9,x,.16+i*.19,y,5-i*.46,.19,5-i*.46,40);
    b.cyl(0xdfd4c5,x,4.22,y,1.24,7.23,1.02,12);
    for(let i=0;i<12;i++){
      const a=tau*i/12,u=Math.cos(a),v=Math.sin(a);
      const at=(r,h)=>[x+u*r,h,y+v*r];
      b.rod(0xbfb7ac,at(1.21,.68),at(1.02,7.8),.095);
      b.rod(0x3d4341,at(.35,7.64),at(2.35,8.6),.37,.13);
      for(let j=0;j<3;j++){
        const k=i*9+j;
        b.rock(j%2?0x484a46:0x303934,...at(1+j*.66,8.6+.78*Math.sin(k)),.84,.65,.46,0,a,k);
      }
    }
    put('monument',x,y);
  }
  // Forecourt planters and low clipped hedges on the sides of the square.
  for(const s of [-1,1]){
    for(let k=0;k<8;k++){
      const x=-306.4+s*18.6,y=-217.5+k*1.48;
      if(g.margin({x,y})>1.2&&g.clear({x,y},{x,y})){
        b.box(0x807765,x,.21,y,.98,.4,1.51);
        b.rock(0x526133,x,.53,y,.77,.54,1.18);
      }
    }
    for(let k=0;k<4;k++)put('planter',822+s*2.6+k, -1293+s*12+k*1.21,0,.9);
  }
  scene.add(b.mesh(solid));
}
