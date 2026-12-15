import {font,signText} from './signs.js';
import {actors} from './people.js';
import {population} from './crowd.js';
import {coachwork} from './vehicles.js';
import {T,Batch,solid,instances,night,tau,canvas,texture} from './kit.js';
import {model,physical,contacts} from './assets.js';

// The two UV channels in baked batches mark variable paint and glass.
function paintMaterial(){
  const mat=physical({vertexColors:true,metalness:.32,roughness:.255,side:T.DoubleSide});
  mat.userData.power=1.08;
  mat.onBeforeCompile=s=>{
    s.vertexShader='varying vec2 finish;\n'+s.vertexShader.replace('#include <color_vertex>',`
      vColor=color;
      finish=uv;
      #ifdef USE_INSTANCING_COLOR
      if(uv.x>.5)vColor.xyz*=instanceColor.xyz;
      #endif
    `);
    s.uniforms.dusk=night;
    s.fragmentShader='uniform float dusk; varying vec2 finish;\n'+s.fragmentShader.replace('#include <roughnessmap_fragment>',`
      #include <roughnessmap_fragment>
      if(finish.y>.5)roughnessFactor=.094;
      else if(finish.x<.5)roughnessFactor=diffuseColor.r<.055?.78:.29;
    `).replace('#include <metalnessmap_fragment>',`
      #include <metalnessmap_fragment>
      if(finish.y>.5)metalnessFactor=.08;
      else if(finish.x<.5)metalnessFactor=diffuseColor.r<.055?.045:.72;
    `).replace('#include <opaque_fragment>',`
      // Local reflection card for the building line missing from the sky HDR.
      if(finish.y>.5 || finish.x>.5){
        vec3 V=normalize(vViewPosition);
        vec3 R=inverseTransformDirection(reflect(-V,normal),viewMatrix);
        float rim=pow(1.-max(0.,dot(V,normal)),4.);
        float az=atan(R.z,R.x)*5.;
        float height=.24+.25*fract(sin(floor(az)*73.25)*53.);
        float sky=smoothstep(height-.02,height+.02,R.y);
        float bay=smoothstep(.28,.39,abs(fract(az*3.)-.5));
        float pane=smoothstep(.13,.22,abs(fract(R.y*14.)-.5));
        vec3 street=mix(vec3(.043,.064,.086),vec3(.219,.208,.197),max(pane,bay));
        street=mix(vec3(.05),street,smoothstep(-.05,.05,R.y));
        street=mix(street,vec3(.63,.79,.94),sky)*(1.-.92*dusk);
        if(finish.y>.5)outgoingLight=outgoingLight*.51+street*(.181+.51*rim);
        else outgoingLight+=street*(.034+.18*rim);
      }
      #include <opaque_fragment>
    `);
  };
  return mat;
}
function fill(batch,geo,material,tint,paint,glass){
  const {position:p,normal:n,uv}=geo.attributes,k=batch.p.length/3,pt=new T.Vector3(),nm=new T.Vector3();
  let img;
  if(material.map){
    const {width,height}=material.map.image,ctx=canvas(width,height);
    ctx.drawImage(material.map.image,0,0);img=ctx.getImageData(0,0,width,height);
  }
  for(let i=0;i<p.count;i++){
    pt.fromBufferAttribute(p,i);
    if(n)nm.fromBufferAttribute(n,i);else nm.set(0,1,0);
    let col=tint;
    if(img){
      const j=4*(clamp(Math.floor(uv.getY(i)*img.height),0,img.height-1)*img.width+clamp(Math.floor(uv.getX(i)*img.width),0,img.width-1));
      const [r,g,b]=img.data.subarray(j,j+3);
      col=r*65536+g*256+b;
      if(b>r+20&&b>165)col=0x25363c;
    }
    batch.vertex(pt.x,pt.y,pt.z,nm.x,nm.y,nm.z,col,Number(paint),Number(glass));
  }
  if(geo.index)for(const i of geo.index.array)batch.indices.push(k+i);
  else for(let i=0;i<p.count;i++)batch.indices.push(k+i);
}
function vehicle(kind){
  if(kind==="pickup")return coachwork(kind);
  const b=new Batch(),[d,w]=sizes[kind],h={sedan:1.46,taxi:1.46,compact:1.5,suv:1.73,van:2.51,bus:3.33,bike:1.14}[kind];
  for(const {geo,material:m} of model(kind==='taxi'?'sedan':kind,[w,h,d],kind==='van'?-Math.PI/2:kind==='bike'?Math.PI:0)){
    const paint=/^(Blue|White|LightBlue|FFFFFF)$/.test(m.name),glass=/Windows|455A64/.test(m.name);
    fill(b,geo,m,paint?0xffffff:glass?0x283d4a:m.name==='Headlights'?0xfff9cf:m.name==='1A1A1A'?0x1b1c1f:m.color,paint,glass);
  }
  if(['sedan','taxi','compact','suv'].includes(kind)){
    b.box(0xd4dcda,0,.566,-d*.5,.51,.147,.05);
    b.box(0x2c3e58,.213,.566,-d*.509,.052,.143,.023);
    for(let i=0;i<7;i++)b.box(0x242622,-.185+i*.051,.566,-d*.508,.024,.083,.014);
    for(const side of [-1,1]){
      
      b.box(0x272932,side*w*.48,1.084,d*.149,.196,.093,.158);
    }
  }
  if(kind==='taxi'){
    b.box(0x22252a,0,h+.035,0,.63,.067,.25);b.box(0xffb700,0,h+.136,0,.54,.16,.21);
    for(const s of [-1,1])for(let j=0;j<14;j++)b.box(0x2b2723,s*w*.461,.766+(j%2)*.045,(j-7)*.112,.038,.052,.113);
  }
  if(kind==='van'||kind==='bus'){
    const bus=kind==='bus';
    for(const s of [-1,1]){
      b.box(bus?0xcc312b:0x2989a5,s*w*.485,h*.345,0,.08,h*.12,d*.96);
      const start=b.uv.length;
      b.box(0x203037,s*w*.49,h*.65,-.3,.041,h*.33,d*.82);
      for(let i=start+1;i<b.uv.length;i+=2)b.uv[i]=1;
      for(let j=-d*.4;j<d*.38;j+=1.28)b.box(0x818a85,s*w*.506,h*.65,j,.025,h*.36,.058);
      b.box(0x282829,0,h*.818,s*d*.497,w*.67,.34,.092);
      b.box(0xfbb848,0,h*.818,s*d*.503,w*.39,.085,.045);
    }
  }
  if(kind==='bus'){
    b.box(0xe3e4de,0,3.29,-.6,1.89,.31,3.5);
    for(const s of [-1,1]){
      b.box(0xf3eee6,s*w*.493,.69,0,.038,.42,d*.93);
      b.box(0xbe2e28,s*w*.497,.43,0,.037,.18,d*.94);
      b.rod(0x202229,[s*1.18,2.58,5.42],[s*1.43,2.46,5.89],.042);
      b.box(0x242626,s*1.44,2.24,5.87,.13,.39,.18);
      for(const j of [-3.8,.6,4.77]){
        b.box(0x141f25,-1.276,1.41,j,.046,2.29,1.15);
        b.box(0x737b76,-1.307,1.41,j,.045,2.29,.044);
        b.box(0x34454b,-1.304,1.42,j+s*.272,.02,1.81,.44);
      }
    }
  }
  if(kind==='bike'){
    b.oval(0x26323a,0,1.19,-.105,.24,.394,.19,.36);b.oval(0x26272a,0,1.64,.09,.205,.218,.224);
    for(const s of [-1,1]){
      b.rod(0x343843,[.16*s,.94,-.19],[.24*s,.61,.3],.115);
      b.rod(0x343843,[.24*s,.61,.3],[.24*s,.36,-.14],.09);
      b.rod(0x272731,[.17*s,1.44,0],[.28*s,1,.43],.085);
    }
  }
  return b;
}
function fleet(scene){
  const mat=paintMaterial(),list={},shade=contacts(scene,3.3,6.75,200);
  const near={};
  for(const type in sizes){
    list[type]=instances(scene,vehicle(type),105,mat);
    if(['sedan','suv','compact','van','taxi'].includes(type))near[type]=instances(scene,coachwork(type),48,mat);
  }
  const palette=[0xdddfe1,0xb1bcc2,0x252832,0x691e26,0x295376,0x6c7777,0x888075,0xd5d5d5,0x32373e,0xf5f6f7];
  const lamp=new Batch();lamp.oval(0xffffff,0,0,0,.158,.062,.065);
  const lights=instances(scene,lamp,680,new T.MeshBasicMaterial({vertexColors:true,toneMapped:false}));
  lights.castShadow=false;
  const ctx=canvas(128,64);ctx.fillStyle='#ffbe15';ctx.fillRect(0,0,128,64);ctx.fillStyle='#28231a';ctx.font='bold 38px '+font;ctx.fillText(signText('Taksi'),6,47,116);
  const sign=instances(scene,new T.PlaneGeometry(.53,.163),110,new T.MeshBasicMaterial({map:texture(ctx)}));
  return (a,visible)=>{
    const all=[...Object.values(list),...Object.values(near),shade,lights,sign];all.forEach(m=>m.reset());
    for(const c of a.traffic.local.concat(a.traffic.parked||[])){
      const {kind,yaw,len,w}=c;
      const {x,y}=trafficPosition(c,a.traffic);
      if((visible&&!visible(x,y))||dist(c,a.position)>180)continue;
      const rot=Math.PI/2-yaw,cs=Math.cos(yaw),sn=Math.sin(yaw);
      const tint=kind==='taxi'?0xffb300:kind==='van'?0xd9dce2:palette[Math.floor(c.color*palette.length)];
      const detail=near[kind]&&dist(c,a.position)<52;
      const clock=a.traffic.clock,osc=Math.sin(clock*7+c.color*31);
      const bump=(c.parked?0:.014*osc*Math.min(1,c.v*.17))+(c.kick?.05*Math.sin((a.elapsed-c.hornAt)*14)*Math.exp(-4*(a.elapsed-c.hornAt)):0);
      const pitch=c.parked?0:clamp(c.v*.00055*osc+(c.braking?.009:0),-.012,.014);
      (detail?near[kind]:list[kind]).put(x,.078+bump,y,rot,1,tint,pitch);shade.put(x,.094,y,rot,len/4.5);
      if(dist(a.position,c)>106)continue;
      if(kind==='taxi')for(const s of [-1,1])sign.put(x+cs*s*.11,1.65,y+sn*s*.11,rot+(s<0?Math.PI:0));
      for(const end of [-1,1])for(const side of [-1,1]){
        const l=end*(len*.5-.018),u=side*w*.322;
        const height=(kind==='bus'?.83:kind==='bike'?.79:kind==='pickup'||kind==='van'?.91:kind==='suv'?.81:.738)+bump-l*pitch;
        if(c.blink===side&&clock<c.until&&clock% .68<.34){
          const r=side*w*.417;
          lights.put(x+cs*l-sn*r,height+.1,y+sn*l+cs*r,rot,.69,0xff8a03);
        }
        lights.put(x+cs*l-sn*u,height,y+sn*l+cs*u,rot,kind==='bike'?.53:1,end===1?(night.value>.3?0xffedcb:0xdadeda):(c.braking?0xff3515:0x9b2114));
      }
    }
    all.forEach(m=>m.flush());
  };
}
function walkers(scene,paths,g){
  const people=actors(scene);
  const shade=contacts(scene,1,1.5,450);
  g.createCrowd=population(g,paths);
  const all=[people,shade];
  return (a,t,visible)=>{
    const crowd=a.crowd,clock=a.traffic.clock;
    if(!a.started||a.sightseeing)crowd.sample(a.position,clock);
    all.forEach(m=>m.reset());
    for(const w of crowd.near){
      const {x,y,yaw,scale,col,model,pitch=0}=w;
      if(w.hidden||(visible&&!visible(x,y))||dist(w,a.position)>84)continue;
      const phase=w.phase;
      const floor=w.p.deck||.049;
      const lift=scale*.151*Math.sin(pitch)+(w.air||0);
      const offset=.82*scale*Math.sin(pitch);
      people.put(model,dist(w,a.position),phase,x-offset*Math.sin(yaw),floor+lift,y-offset*Math.cos(yaw),yaw,scale,col,pitch);
      shade.put(x,floor+.015,y,yaw,scale*(1+.41*Math.sin(pitch)));
    }
    all.forEach(m=>m.flush());
  };
}
function vessels(scene,g){
  const b=new Batch(),white=0xfff5dc,navy=0x244455,teal=0x245b89;
  b.box(navy,0,.424,0,8.5,1.21,28);
  for(const side of [-1,1]){
    b.quad([side*4.23,-.1,13.8],[side*4.23,2.5,13.8],[0,2.5,18.5],[0,.1,16.2],white);
    b.quad([side*4.23,2.5,13.8],[0,2.5,18.5],[0,2.5,13.8],[side*.1,2.5,13.8],white);
    b.rod(white,[side*4.15,3.37,13.8],[0,3.37,18.4],.045);
    for(let i=0;i<6;i++)b.rod(white,[side*4.15*i/6,2.48,18.42-i*.76],[side*4.15*i/6,3.37,18.42-i*.76],.028);
    for(let j=-11;j<=11;j+=1.52)b.oval(navy,side*4.241,2.01,j,.047,.23,.24);
  }
  b.box(white,0,1.79,0,8.47,1.62,27.95);
  b.box(teal,0,1.42,0,8.52,.34,28.03);
  b.box(white,0,3.45,0,7.52,2,23);
  b.box(white,0,4.64,0,8.68,.37,25.5);
  b.box(white,0,5.81,7,7.05,2.3,6);
  b.box(navy,0,6,7,7.17,.97,6.09);
  b.box(white,0,7.07,7,7.82,.32,6.81);
  b.cyl(teal,0,6.32,-6,1.35,3.33,1.14);
  b.cyl(navy,0,8.14,-6,1.15,.42);
  b.cyl(white,0,8.92,7,.091,4.1);
  b.box(white,0,10,7,3.1,.121,.2);
  b.box(0xb73123,.88,10.61,7,1.75,.91,.065);
  for(const d of [-1,1]){
    b.oval(0xffffff,.77,10.61,7+.035*d,.311,.311,.016);
    b.oval(0xb73123,.858,10.61,7+.042*d,.252,.252,.017);
    b.oval(0xffffff,1.188,10.61,7+.042*d,.077,.081,.02);
  }
  for(const d of [-1,1]){
    b.box(navy,0,3.6,d*11.53,6.91,.96,.08);
    for(let i=-10;i<=10;i+=1.45){
      b.box(navy,d*3.79,3.6,i,.137,1.15,1.23);
      b.rod(white,[d*4.15,4.76,i],[d*4.15,5.66,i],.047);
    }
    b.box(white,d*4.15,5.66,0,.08,.08,22);
    for(let i=-12;i<13;i+=4)b.cyl(navy,d*4.24,1.53,i,.43,.19,.43,10,0,0,Math.PI/2);
  }
  const mesh=b.mesh(solid,false);mesh.layers.enable(1);
  const ships=[0,1,2,3,4].map(i=>{
    const m=mesh.clone();scene.add(m);return m;
  });
  const wake=new Batch();
  for(const d of [1,-1])wake.quad([d*4,.02,-11],[d*5,.02,-11],[d*10,.02,-45],[d*8,.02,-36],white);
  const foam=wake.mesh(new T.MeshBasicMaterial({color:0xfffcdb,transparent:true,opacity:.42,side:T.DoubleSide}),false);
  ships.forEach(s=>s.add(foam.clone()));
  const alsancak=mesh.clone();scene.add(alsancak);alsancak.position.set(204,.07,-1330);alsancak.rotation.y=1.15;alsancak.scale.set(1,1,1.32);
  const moored=[mesh.clone(),mesh.clone()];scene.add(...moored);
  return t=>{moored.forEach((m,i)=>{const u=Math.pow(Math.sin(t*Math.PI/64)**2,.6),offset=(1-u)*48; m.position.set(i?-1131-offset:-511-offset,.08+.075*Math.sin(t),i?906:-196+offset*.42);m.rotation.y=i?-.18:.946;});ships.forEach((m,i)=>{
    // Parallel to the coast. Entire lane stays west of the pier heads.
    const rev=i%2===1;
    const z=((i*632+t*5.2)%3160)*(rev?-1:1)+(rev?1480:-1680);
    const x=-.61*z-777-(rev?161:0);
    m.visible=inside(x,z,g.sea);m.position.set(x,.08,z);
    m.rotation.y=Math.atan2(-.61,1)+(rev?Math.PI:0);
    m.rotation.z=.019*Math.sin(t*1.6+i);
  })};
}
export function motion(scene,g,promenade){
  const cars=fleet(scene),crowd=walkers(scene,promenade,g),ships=vessels(scene,g);
  const dir=new T.Vector3();
  const visible=(x,y)=>{
    const dx=x-eyeX,dy=y-eyeY;
    return dx*dir.x+dy*dir.z+11>.37*Math.hypot(dx,dy);
  };
  let eyeX,eyeY;
  return (a,t,cam)=>{
    if(cam){cam.getWorldDirection(dir);eyeX=cam.position.x;eyeY=cam.position.z}
    cars(a,cam&&visible);crowd(a,t,cam&&visible);ships(t)
  };
}
