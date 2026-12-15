import {font,signText} from './signs.js';
import {T,Batch,solid,texture,canvas,instances} from './kit.js';
import {physical,maps} from './assets.js';

// Stations in metres along the OSM centreline. Positive transverse offset faces the bay.
export function stationing(g){
  const road=g.data.yollar.find(r=>r.id===762695316),segments=[];
  let total=0;
  for(let i=1;i<road.xy.length;i++){
    const a=road.xy[i-1],b=road.xy[i],len=dist(point(a),point(b));
    if(len<.01)continue;
    const u=(b[0]-a[0])/len,v=(b[1]-a[1])/len;
    segments.push({s:total,a,b,u,v,end:total+len,angle:Math.atan2(v,u)});total+=len;
  }
  function at(s,r=0){
    const e=segments.find(e=>e.end>=s)||segments.at(-1);
    return [e.a[0]+e.u*(s-e.s)-e.v*r,e.a[1]+e.v*(s-e.s)+e.u*r];
  }
  const yaw=s=>(segments.find(e=>e.end>=s)||segments.at(-1)).angle;
  const eye=359.762634;
  const [x,y]=at(eye,.13);
  g.kordon352Bakis={x,y,angle:yaw(eye)+.044,height:2.5,station:eye};
  return {at,yaw,segments,total,eye};
}
function bollard(){
  const b=new Batch();
  for(const [y,h,r,rt,c] of [[0,.038,.135,.124,0x854a39],[.035,.04,.102,.087,0x995949],[.07,.66,.077,.064,0x1345b5],[.728,.077,.065,.065,0xfaffff],[.806,.05,.067,.067,0x11479d]]){
    b.cyl(c,0,y+h/2,0,r,h,rt,12);
  }
  return b;
}
function shopLabel(text){
  const ctx=canvas(512,64);ctx.fillStyle='#25354a';ctx.fillRect(0,0,512,64);
  ctx.fillStyle='#f9f7ef';ctx.textAlign='center';ctx.font='bold 43px '+font;ctx.fillText(signText(text),256,48,484);
  return new T.MeshBasicMaterial({map:texture(ctx),side:T.DoubleSide});
}
export function waterfront(scene,g,put,path){
  const {at,yaw,segments,total,eye}=stationing(g);
  const rng=randomSequence(1867),curb=new Batch(),road=new Batch(),sidewalk=new Batch(),metal=0x334354;
  const stone=physical({map:maps.square_cobblestoned,normalMap:maps.square_cobblestonen,roughnessMap:maps.square_cobblestoner,
    normalScale:new T.Vector2(1.03,1.03),vertexColors:true,side:T.DoubleSide,roughness:.89});
  stone.onBeforeCompile=s=>{
    s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>',`
      vec3 tile=texture2D(map,vMapUv).rgb;
      float level=dot(tile,vec3(.24,.58,.18));
      float wet=texture2D(map,vMapUv*.159).g;
      diffuseColor.rgb*=mix(tile,vec3(level),.85)*vec3(.93,1.08,1.25)*(1.04+wet*1.62);
    `);
  };
  stone.customProgramCacheKey=()=> 'izmir-parke';
  // Segments share the same end points even when OSM inserts very short links.
  const face=(b,s,e,l,r,h,c,scale=1.49)=>{
    const pos=(k,v)=>{const [x,z]=at(k,v);return [x,h,z]};
    b.quad(pos(s,l),pos(s,r),pos(e,r),pos(e,l),c,[l/scale,s/scale,r/scale,s/scale,r/scale,e/scale,l/scale,e/scale]);
  };
  for(const {s,end,a,b} of segments){
    face(road,s,end,-2.55,-.11,.074,0xf2f6ff);
    face(road,s,end,-.11,.11,.074,0xe9edf2,1.09);
    face(road,s,end,.11,2.67,.074,0xf1f5ff);
    face(road,s,end,2.67,7.88,.074,0xf2efe9);
    face(sidewalk,s,end,-16,-2.55,.137,0xf2f7ff,3.64);
    face(sidewalk,s,end,7.88,10.11,.102,0xe6ded0,3.64);
    for(const [d,h] of [[-2.6,.135],[7.93,.106]]){
      const [x,z]=at((s+end)/2,d);
      curb.box(0x878b91,x,h-.051,z,end-s+.05,.114,.14,0,-yaw((s+end)/2));
    }
    path(a,b,9.1,{deck:.103});path(a,b,-3.69,{deck:.14});
  }
  scene.add(road.mesh(stone,false),curb.mesh(solid,false));
  const pave=physical({map:maps.concrete_pavers_02d,normalMap:maps.concrete_pavers_02n,roughnessMap:maps.concrete_pavers_02r,vertexColors:true,side:T.DoubleSide});
  pave.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>',`
    vec3 slab=texture2D(map,vMapUv).rgb;
    diffuseColor.rgb*=vec3(.94,1.13,1.36)*(.041+dot(slab,vec3(.37,.79,.26)));
  `)};
  scene.add(sidewalk.mesh(pave,false));
  function junction(x,y,margin){
    return [...g.links.query(nearby({x,y},10))].some(e=>e.r.id!==762695316&&e.r.sinif!=='yaya'&&projection({x,y},e.a,e.b).d<e.r.genislik/2+margin);
  }
  for(let s=eye+.28-1.8*111;s<total-3;s+=1.8){
    const pos=at(s,-2.86);
    if(!junction(...pos,.43))put('baba',...pos,0,.87);
  }
  for(let s=eye-14*14;s<total-6;s+=14){
    const a=-yaw(s);
    const p=at(s+20.7,-3.56);
    if(Math.abs(s+20.7-eye)>9&&!junction(...p,.46))put('lamp',...p,a,1);
    const palm=at(s+8.25,-10.26);
    if(!junction(...palm,1)&&![...g.blocks.query(nearby(point(palm),1))].some(b=>inside(...palm,b.xy)))put('palm',...palm,rng()*6.28,1.11+rng()*.18);
    if(s>eye+35||s<eye-10)put('lamp',...at(s,10.92),a+Math.PI,.96);
  }
  // The curbside parking uses the same collision and render dimensions as traffic.
  const parking=[];
  function park(s,kind,color,angle,flip=false){
    const [len,w]=sizes[kind],heading=yaw(s)+angle+(flip?Math.PI:0);
    const [x,y]=at(s,8.43-(Math.abs(Math.sin(angle))*len+Math.abs(Math.cos(angle))*w)*.5);
    if(junction(x,y,1)||inside(x,y,g.sea))return;
    const c={kind,x,y,yaw:heading,len,w,v:0,color,parked:true};
    parking.push(c);
  }
  for(const [s,k,col,angle] of [[4.75,'compact',.01,-1.67],[7.55,'sedan',.32,-1.63],[16.42,'sedan',.33,-1.69],[19.4,'van',.02,1.35],[33.3,'suv',.12,-1.18],[36.7,'van',.01,-1.25],[40,'compact',.07,-1.21]])
    park(eye+s,k,col,angle);
  for(let s=162;s<total-6;s+=3.68){
    if((s>eye-9&&s<eye+44)||rng()<.38||Math.hypot(...at(s,6).map((v,i)=>v-[244,-1323][i]))<28)continue;
    park(s,['sedan','suv','sedan','compact','van'][Math.floor(rng()*5)],rng(),-1.29+rng()*.13,rng()<.26);
  }

  const signs=new Map(),facades=new Batch();
  function tent(s,e,label,index){
    const k=(s+e)/2,width=e-s,angle=yaw(k);
    const [x,z]=at(k,-4.44),u=Math.cos(angle),v=Math.sin(angle);
    const local=(l,h,d)=>[x+u*l+v*d,h,z+v*l-u*d];
    const beam=(color,l,h,d,w,t,b)=>facades.box(color,...local(l,h,d),w,t,b,0,-angle);
    const cloth=[0x9da6b1,0x8e9296,0xc1bbae,0xb0b4b7,0x555f6b][index%5];
    const bays=Math.round(width/4.15),w=width/bays,depth=4.88;
    beam(0x303a41,0,1.58,depth/2,width,3.14,depth);
    beam(0x68737a,0,.54,-.039,width,.96,.081);
    beam(metal,0,1.19,-.09,width,.39,.096);
    beam(cloth,0,2.11,-.06,width,1.44,.124);
    beam(metal,0,2.92,-.095,width,.102,.23);
    beam(0x929da6,0,2.84,-.141,width,.041,.12);
    beam(0x4d5d69,0,.168,-.117,width,.059,.11);
    for(let n=0;n<width;n+=1.03)beam(0x818d96,n-width/2,.58,-.092,.028,.806,.048);
    for(const height of [3.25,3.46])beam(metal,0,height,.44,width,.04,.033);
    if(!index){
      const west=new T.Mesh(new T.PlaneGeometry(3.48,.391),shopLabel('Köz'));
      west.position.set(...local(-width/2-.08,1.19,1.82));west.rotation.y=-angle-Math.PI/2;
      scene.add(west);
    }
    for(const l of [-width/2,width/2]){
      beam(cloth,l,2.11,depth/2,.11,1.49,depth);
      beam(metal,l,1.19,depth/2,.126,.39,depth);
      beam(0x626f78,l,.55,depth/2,.12,1,depth);
    }
    for(let j=0;j<=bays;j++){
      const l=j*w-width/2;
      beam(metal,l,1.56,-.15,.093,3.13,.126);
      beam(metal,l,3.26,.44,.068,.62,.069);
      facades.rod(metal,local(l,2.98,-.19),local(l,3.4,.44),.034);
      facades.rod(0x536373,local(l,2.924,-.19),local(l,2.924,.41),.091);
      facades.rod(metal,local(l,2.99,-.14),local(l,3.7,depth),.087);
      if(j===bays)continue;
      facades.quad(local(l,2.98,0),local(l+w,2.98,0),local(l+w,3.7,depth),local(l,3.7,depth),cloth);
      if(label){
        if(!signs.has(label))signs.set(label,shopLabel(label));
        const logo=new T.Mesh(new T.PlaneGeometry(w*.91,.4),signs.get(label));
        logo.position.set(...local(l+w/2,1.19,-.155));logo.rotation.y=-angle;scene.add(logo);
      }
    }
    const shape=[[-width/2,0],[width/2,0],[width/2,depth],[-width/2,depth],[-width/2,0]].map(([l,d])=>{const [x,,y]=local(l,0,d);return [x,y]});
    const box=bounds(shape);g.blocks.add({xy:shape,box,height:3.2},box);
  }
  tent(eye+8.27,eye+23.76,'Köz',0);
  for(let j=0;j<17;j++){
    const s=eye+24.7+13.6*j;
    if(junction(...at(s+6,-6),4.7)||j===3||j===4||j===6)continue;
    const near=g.data.dukkanlar.filter(q=>dist(point(at(s+6,-13)),point(q.xy))<9);
    tent(s,s+12.9,near[0]?.ad||'',j+1);
  }
  // Alsancak terminal. The camera looks across its landward elevation.
  const dock=new Batch();
  dock.box(0xf0eadb,0,2.63,0,19.38,5.21,18.95);
  for(const side of [-1,1]){
    for(const y of [1.6,4.13]){
      dock.box(0x293b44,9.72*side,y,0,.15,1.66,18.1);
      dock.box(0x293b44,0,y,9.51*side,18.3,1.68,.16);
      for(let n=-8;n<=8;n+=2){
        dock.box(0xf2ead6,9.81*side,y,n,.24,1.92,.139);
        dock.box(0xf2ead6,n,y,9.57*side,.139,1.92,.24);
      }
    }
    dock.box(0xe3d6c8,10*side,2.93,0,2.26,.36,21);
    dock.box(0xb86340,0,5.24,10.48*side,21.13,.22,.4);
    dock.box(0xb86340,10.48*side,5.24,0,.4,.22,21.13);
  }
  dock.cyl(0xa34d30,0,6.17,0,14.91,1.91,2.1,4,0,Math.PI/4);
  const terminal=dock.mesh(solid);terminal.position.set(248.43,0,-1324.41);terminal.rotation.y=-.28;
  terminal.layers.enable(1);scene.add(terminal);
  for(let j=0;j<6;j++){
    const [px,pz]=at(eye+74,12+1.39*j);
    facades.cyl(0xb7b7ad,px,3.78,pz,.045,7.5,.031,6);
    facades.quad([px,7.47,pz],[px,6.76,pz],[px-.37,6.45,pz+.87],[px-.37,7.07,pz+.87],0xc82628);
  }
  const awning=physical({map:maps.white_plaster_02d,vertexColors:true,side:T.DoubleSide,roughness:.79});
  awning.onBeforeCompile=s=>{
    s.vertexShader=s.vertexShader.replace('#include <uv_vertex>',`#include <uv_vertex>
      vMapUv=vec2(position.x+position.z,position.y)*.55;`);
    s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>',`
      diffuseColor.rgb*=(.68+.59*texture2D(map,vMapUv).rgb)*(.84+.16*smoothstep(0.,.65,vMapUv.y));`);
  };
  scene.add(facades.mesh(awning));
  // OSM trees are placed after the waterfront. Resolve bays once, before
  // the first Ride, so the camera, renderer and Rapier share the same cars.
  function placeCars(){
    for(const c of parking){
      const u=Math.cos(c.yaw),v=Math.sin(c.yaw);
      const blocked=[...g.props.query(nearby(c,4))].some(q=>{
        if(!['tree','palm','lamp','terrace'].includes(q.type))return false;
        const dx=q.x-c.x,dz=q.y-c.y;
        const along=Math.max(0,Math.abs(u*dx+v*dz)-c.len/2);
        const across=Math.max(0,Math.abs(u*dz-v*dx)-c.w/2);
        return Math.hypot(along,across)<q.radius;
      });
      if(!blocked)g.parked.add(c,nearby(c,3));
    }
  }
  return {bollards:instances(scene,bollard(),330),placeCars};
}
