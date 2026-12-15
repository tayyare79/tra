import {signText,shops,font} from './signs.js';
import {maps,physical} from './assets.js';
import {T,Batch,solid,canvas,texture,night,color} from './kit.js';

const paint=[0xead2b4,0xe9e0cf,0xffebc7,0xdeaa88,0xc8d3cd,0xc98c71,0xc7b8aa,0xfff4df,0xadbfc2,0xdfc3a5,0xe7dfd8];
const signs=[0xa73f27,0x205451,0x783c2d,0x263440,0xb66632,0x35554a];
const face=physical({vertexColors:true,side:T.DoubleSide,roughness:.82});
face.userData.power=.64;
face.onBeforeCompile=shader=>{
  shader.uniforms.dusk=night;
  shader.uniforms.plaster={value:maps.white_plaster_02d};
  shader.uniforms.glass={value:maps['glass_n.png']};
  shader.vertexShader='varying vec2 grid;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n grid=uv;');
  shader.fragmentShader='uniform sampler2D plaster,glass; varying vec2 grid; uniform float dusk;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
  #include <color_fragment>
  if(grid.y>0.){
    vec2 f=fract(grid);
    float style=floor(fract(vColor.g*43.3+vColor.b*53.)*16.)*.0625;
    float ground=1.-step(1.,grid.y);
    float random=fract(sin(dot(floor(grid),vec2(24.51,3.77))+style*73.)*4206.);
    float curtain=.58+.42*smoothstep(.018,.25,abs(f.x-.5));
    float w=mix(.322+.105*style,.462,ground);
    // Ribbon windows and limestone spandrels on some modern buildings.
    float ribbon=step(.805,style)*(1.-ground);
    w=mix(w,.502,ribbon);
    float bottom=mix(mix(.25,.336,ribbon),.045,ground);
    float top=mix(.83,.79,ground);
    float x=abs(f.x-.5);
    vec3 wall=diffuseColor.rgb*(.65+.94*texture2D(plaster,grid*.93).rgb);
    float stain=texture2D(plaster,vec2(grid.x*2.81,grid.y*.47)).r;
    float rain=texture2D(plaster,vec2(grid.x*4.9,grid.y*.16)).g;
    float drip=texture2D(plaster,vec2(grid.x*11.7,grid.y*.32)).g;
    float runoff=smoothstep(.22,.55,1.-drip)*(1.-smoothstep(.008,.095,abs(x-w)));
    float underSill=1.-smoothstep(.0,.23,bottom-f.y);
    wall*=1.-.29*runoff*underSill;
    wall=mix(wall,wall*vec3(.59,.52,.435),.57*(1.-smoothstep(0.,.185,grid.y))*(1.-rain));
    wall*=.74+.34*stain-.33*smoothstep(.64,.96,f.y)*(1.-stain);
    wall*=1.-.31*smoothstep(.37,.46,x)*(1.-rain)*smoothstep(.2,.9,f.y);
    wall=mix(wall,wall*vec3(.77,.58,.4),smoothstep(.52,.9,1.-rain)*.53);
    wall*=.76+.24*smoothstep(0.,.52,grid.y);
    wall*=1.-.14*smoothstep(.34,.51,x)*step(.65,style);
    wall*=.53+.47*smoothstep(.01,.27,grid.y);
    wall*=1.-.28*smoothstep(.69,1.,f.y);
    if(f.y<.049||f.y>.966)wall*=vec3(.84,.82,.8);
    wall=mix(wall,wall*vec3(.86,.88,.91),ribbon*step(f.y,.307));
    if(x<w+.027&&f.y>bottom-.037&&f.y<top+.036){
      wall*=1.23;
      if(x<w&&f.y>bottom&&f.y<top){
        float lit=step(.54-ground*.37,random);
        float shade=step(.92-pow(random,2.)*.67,f.y)*(1.-ground);
        vec3 glass=mix(vec3(.028,.058,.079),vec3(.19,.28,.315),f.y*random+.17);
        glass+=vec3(.156,.112,.09)*smoothstep(.52,.79,f.y)*(1.-dusk);
        glass=mix(glass,mix(vec3(.79,.77,.7),vec3(.37,.21,.092),style)*(.89+.11*cos(f.y*162.)),shade);
        glass*=.62+.38*smoothstep(0.,.12,top-f.y);
        glass*=.81+.19*smoothstep(.0,.13,w-x);
        // Parallax between the front glazing, curtains and the rear wall.
        // Horizontal tangent from world up, so the room follows each facade.
        vec3 V=normalize(vViewPosition),N=normalize(vNormal)*(gl_FrontFacing?1.:-1.);
        vec3 up=viewMatrix[1].xyz;
        vec2 slope=vec2(dot(V,cross(up,N)),dot(V,up))/max(.24,dot(V,N));
        vec2 pane=vec2((f.x-.5)/(2.*w)+.5,(f.y-bottom)/(top-bottom));
        vec2 room=pane-slope*vec2(.27,.36);
        float side=smoothstep(.37,.51,abs(room.x-.5));
        float ceiling=smoothstep(.83,.86,room.y);
        float back=step(.12,room.x)*step(room.x,.83)*step(.37,room.y)*step(room.y,.73);
        float cabinet=step(room.y,.26)*step(.43,abs(room.x-.23));
        vec3 inside=mix(vec3(.158,.121,.09),vec3(.077,.095,.099),style);
        inside*=1.-back*.57-cabinet*.41;
        inside=mix(inside,vec3(.215,.202,.176),ceiling);
        inside*=1.-side*.63;
        float fabric=smoothstep(.48-.31*random,.51-.31*random,abs(pane.x-.5-.06*slope.x));
        inside=mix(inside,vec3(.32,.291,.244)*(.8+.2*cos(96.*pane.x-5.*slope.x)),fabric*.79);
        float lamp=1.-smoothstep(.025,.059,length(room-vec2(.42,.722)));
        float viewWeight=.26+.38*pow(1.-max(0.,dot(V,N)),3.);
        glass=mix(mix(inside,glass,viewWeight),glass,shade);
        float frame=max(step(w-.018,x),max(step(f.y, bottom+.019),step(top-.019,f.y)));
        float divider=style<.32?.135:style<.72?0.:.197;
        frame=max(frame,step(abs(x-divider),.010));
        if(style>.38)frame=max(frame,step(abs(f.y-top+.139),.009));
        if(ground>.5)frame=max(frame,step(abs(x-.25),.012));
        vec3 trim=style<.32?vec3(.52,.505,.46):style<.72?vec3(.047,.051,.057):vec3(.17,.108,.073);
        wall=mix(glass,trim,frame);
        totalEmissiveRadiance+=vec3(.91,.596,.31)*lamp*lit*(1.-shade)*(1.-side)*(1.-frame)*(.35+dusk);
        totalEmissiveRadiance+=vec3(1.,.43+.28*random,.17)*lit*(dusk*.94+.036)*(.9-.5*shade)*(1.-frame)*(.39+f.y*.52+random*.18)*curtain;
      }
    }
    diffuseColor.rgb=wall;
  }`).replace('#include <roughnessmap_fragment>',`
   #include <roughnessmap_fragment>
   vec2 cell=fract(grid);
   if(abs(cell.x-.5)<(grid.y<1.?.43:.28)&&cell.y>.23&&cell.y<.78)
     roughnessFactor=.105+.19*texture2D(glass,grid*.63).r;
  `);
};

function atlas(list){
  const ctx=canvas(4096,Math.ceil(list.length/8)*64);
  list.forEach((s,i)=>{
    const tint=signs[i%signs.length];s.tint=tint;
    const x=(i%8)*512,y=Math.floor(i/8)*64;
    ctx.fillStyle='#'+color(tint).getHexString();ctx.fillRect(x,y,512,64);
    ctx.fillStyle='#fff3d9';ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.font='bold 40px '+font;
    ctx.fillText(signText(s.ad),x+256,y+33,483);
    const u=(x+1)/4096,v=1-(y+1)/ctx.canvas.height;
    s.uv=[u,v-62/ctx.canvas.height,u+510/4096,v-62/ctx.canvas.height,u+510/4096,v,u,v];
  });
  const map=texture(ctx);
  return new T.MeshLambertMaterial({map,emissiveMap:map,emissive:0xffffff,emissiveIntensity:.25,side:T.DoubleSide});
}

// Shop windows are drawn into a single local atlas. Interior shelves,
// silhouettes, glass highlights and mullions remain legible at street level.
function displays(){
  const c=canvas(2048,1536),rnd=randomSequence(75);
  const names=shops.map(signText);
  const box=(col,x,y,w,h)=>{c.fillStyle=col;c.fillRect(x,y,w,h)};
  const disk=(col,x,y,r)=>{c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill()};
  for(let i=0;i<names.length;i++){
    c.save();c.translate(i%3*680,Math.floor(i/3)*384);
    const wood=['#6b3d2d','#163a38','#423831','#392926','#2b323a','#884332'][i%6];
    const g=c.createLinearGradient(0,0,0,384);
    g.addColorStop(0,'#2a211d');g.addColorStop(.52,i%2?'#bc8055':'#735048');g.addColorStop(1,'#302720');
    box(g,0,0,680,384);
    for(let n=0;n<5;n++){
      const x=50+145*n;
      box('#443128',x,63,3,53);disk('#f2a24b',x,119,15);disk('#ffedb4',x,125,11);
      const lamp=c.createRadialGradient(x,125,0,x,125,68);
      lamp.addColorStop(0,'#ffdf8599');lamp.addColorStop(1,'#f7943300');box(lamp,x-68,57,136,136);
    }
    for(let j=0;j<3;j++){
      const y=199+j*56;
      for(let k=0;k<32;k++){
        const x=14+k*21,h=11+30*rnd();
        if(x>239&&x<430)continue;
        box(['#a84625','#e7bf74','#d1c3ac','#405940','#db822f','#402c2a'][Math.floor(rnd()*6)],x,y-h,11+rnd()*9,h);
        box('#ffe0a3aa',x,y-h+4,8,3);
      }
      box('#423028',0,y,680,8);box('#dfad6e',0,y,680,2);
    }
    if(i!==0){
      for(const x of [118,559]){
        box(i%2?'#493228':'#292e2e',x-111,144,222,198);
        if([4,8].includes(i)){
          box('#f1e5c6',x-108,159,216,4);
          for(let m=-1;m<=1;m++){
            const left=x+65*m;
            const cloth=['#ce9265','#ddd6bb','#566578'][m+1];
            box('#b79b7d',left,161,3,27);box(cloth,left-29,183,60,34);box(cloth,left-21,202,43,84);
            disk('#343135',left,183,9);
          }
        }else if(i===1){
          for(let m=0;m<46;m++)disk(['#526237','#888d4c','#be4f44','#f4bb5e'][m%4],x-99+rnd()*196,184+rnd()*110,7+rnd()*12);
        }else if(i===11||i===7||i===9){
          for(let m=0;m<6;m++){
            const a=x-68+m%3*68,h=m<3?206:276;
            disk('#cfaa69',a,h,30);disk('#191b1b',a,h,27);disk('#cb6e42',a,h,9);
          }
        }else{
          for(let j=0;j<3;j++){
            for(let m=0;m<5;m++){
              const a=x-83+m*42,h=193+j*49;
              const ceramic=['#e1d5bc','#ab9075','#67858a','#d7d4c6'][Math.floor(rnd()*4)];
              if(rnd()<.14)continue;
              const w=8+rnd()*6;
              if(i===2||i===5){
                if((j+m)%3===0){
                  const tall=19+rnd()*15;
                  box('#71492c',a-w,h-tall,2*w,tall);
                  box('#c29c68',a-w,h-tall,2*w,3);
                  box('#e1d8c8',a-6,h-tall*.75,12,8);
                  box('#ffffff38',a-w+2,h-tall,3,tall);
                }else{
                  disk(ceramic,a+8,h-9,7);disk('#382821',a+8,h-9,4);
                  box(ceramic,a-9,h-16,18,16);box('#fffcf7a3',a-7,h-15,3,11);
                  box('#382518',a-8,h-16,16,2);box('#b49168',a-12,h,24,2);
                }
              }else{
                c.fillStyle=j===0?'#91522d':'#be8042';c.beginPath();c.ellipse(a,h-7,w+4,8,rnd()*.6,0,Math.PI*2);c.fill();
                for(let n=0;n<9;n++)box('#edc38a',a-w+rnd()*2*w,h-11+rnd()*6,3,1.6);
              }
            }
            box('#33221a',x-111,195+j*49,222,8);
            box('#af8659',x-111,195+j*49,222,2);
          }
        }
      }
    }
    // Recessed counter and a reflection of adjoining shop fronts.
    for(const x of [118,559]){
      const pane=c.createLinearGradient(0,93,0,326);
      pane.addColorStop(0,'#111b30a6');pane.addColorStop(.48,'#43536752');pane.addColorStop(1,'#181919ae');
      box(pane,x-111,88,222,254);
      for(let n=0;n<4;n++)box('#cddce119',x-104+54*n,129+8*n,41,63);
      box('#211a14',x-111,309,222,33);box('#977553',x-111,308,222,5);
      const k=x+(i%2?64:-64);
      box('#bca384',k-17,276,34,31);
      for(let j=0;j<35;j++)disk(j%3?'#405441':'#6a8046',k-20+40*rnd(),247+32*rnd(),2+7*rnd());
    }
    box('#201e1c',241,100,198,284);
    box('#a0764b',264,146,141,191);
    box('#342e2a',276,154,119,183);
    box('#5c5148',283,172,104,92);box('#312d2b',291,184,88,80);
    for(let j=0;j<8;j++)box(j%2?'#816049':'#a37250',310+j*6,205,4,59);
    box('#b49063',281,256,108,5);
    box('#54443b',272,261,123,59);box('#292929',278,267,115,47);
    box('#f2dab966',272,151,119,2);
    for(const x of [40,468]){
      box('#fff4d51f',x,76,105,250);
      box('#fff4d51a',x+112,76,61,250);
    }
    for(const x of [0,119,238,337,436,555,671]){
      box('#282a28',x,74,9,310);box('#908571',x,74,2,310);
    }
    box('#c5b394',321,210,4,51);box('#c5b394',354,210,4,51);
    box(wood,0,0,680,87);box('#e1c589',0,77,680,3);
    c.fillStyle='#fff2d4';c.textAlign='center';c.font='bold 50px '+font;
    c.fillText(names[i],340,54,593);
    box(wood,0,342,680,42);c.restore();
  }
  const map=texture(c);
  const front=physical({map,emissiveMap:map,emissive:0xffffff,emissiveIntensity:.28,side:T.DoubleSide,roughness:.35});
  front.onBeforeCompile=s=>{
    s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`
      #include <roughnessmap_fragment>
      float h=fract(4.*vMapUv.y);
      if(h>.119&&h<.773)roughnessFactor=.37;
    `);
  };
  front.userData.power=.32;
  return front;
}
function shop(s,labels,props){
  const {x,y,nx,ny,width:w}=s.front;
  const at=(u,h,d)=>[x+ny*u+nx*d,h,y-nx*u+ny*d];
  const q=(a,b,c,d,tint)=>props.quad(at(...a),at(...b),at(...c),at(...d),tint);
  const l=-w/2,r=w/2;
  const top=Math.min(3.46,s.host.height-.06),h=top-clamp(w*.125,.57,.89);
  labels.quad(at(l,h,.17),at(r,h,.17),at(r,top,.17),at(l,top,.17),0xffffff,s.uv);
  q([l,.07,.085],[r,.07,.085],[r,.37,.085],[l,.37,.085],s.tint);
  for(let k=0;k<=4;k++){
    const a=l+w*k/4;
    q([a-.04,.07,.12],[a+.04,.07,.12],[a+.04,h,.12],[a-.04,h,.12],0xbe9d76);
  }
  for(let k=0;k<13;k++){
    const a=l+w*k/13,b=a+w/13,t=k%2?0xffe7bf:s.tint;
    q([a,h-.44,1.42],[b,h-.44,1.42],[b,h-.01,.1],[a,h-.01,.1],t);
    q([a,h-.62,1.42],[b,h-.62,1.42],[b,h-.44,1.42],[a,h-.44,1.42],t);
  }
}

function details(b,props,windows){
  const {height:h,levels,xy}=b;
  if(h<5||b.special)return;
  const level=h/levels;
  for(let i=1;i<xy.length;i++){
    const [x,z]=xy[i-1],[u,v]=xy[i],length=Math.hypot(x-u,z-v);
    if(length<4.3)continue;
    const dx=(u-x)/length,dz=(v-z)/length;
    const sign=b.area>0?1:-1;
    const at=(s,y,r)=>[x+s*dx+dz*sign*r,y,z+s*dz-dx*sign*r];
    const q=(a,b,c,d,col)=>props.quad(at(...a),at(...b),at(...c),at(...d),col);
    const band=(y,r,h,c,l=0,t=length)=>{
      q([l,y,r],[t,y,r],[t,y+h,r],[l,y+h,r],c);
      q([l,y+h,r],[t,y+h,r],[t,y+h,0],[l,y+h,0],c);
    };
    band(h-.17,.24,.28,0xf0e3d1);
    const shopWall=b.shops?.some(s=>s.front.i===i);
    if(b.retail&&length>3.3&&!shopWall){
      const n=Math.max(1,Math.round(length/6.6)),w=length/n;
      for(let j=0;j<n;j++){
        const k=(Math.floor(b.seed*57)+i+j)%12,l=j*w+.09,r=(j+1)*w-.09;
        const u=k%3*680/2048,v=1-Math.floor(k/3)/4,du=677/2048;
        const top=Math.min(level+.1,3.6);
        windows.quad(at(l,.08,.151),at(r,.08,.151),at(r,top,.151),at(l,top,.151),
          0xffffff,sign>0?[u+du,v-.249,u,v-.249,u,v,u+du,v]:[u,v-.249,u+du,v-.249,u+du,v,u,v]);
        const tint=signs[k%signs.length];
        const y=top*.754;
        if(k%4!==0){
          q([l,y,.14],[r,y,.14],[r,y-.23,1.09],[l,y-.23,1.09],tint);
          band(y-.39,1.09,.16,tint,l,r);
        }
        for(const x of [l,r])q([x-.066,0,.18],[x+.066,0,.18],[x+.066,top,.18],[x-.066,top,.18],0x49413a);
      }
    }else if(length>7&&!shopWall){
      const y=Math.min(3.3,h/levels+.11);
      band(y,.5,.13,0xb7a28b);
      for(let a=.18;a<length;a+=4.7){
        q([a,.01,.12],[a+.23,.01,.12],[a+.23,y,.12],[a,y,.12],0xc3aa8c);
      }
    }
    if(length>7&&(b.shore||b.seed>.27&&b.seed<.77)){
      const k=length*(b.seed>.55?.75:.23);
      for(let j=1;j<levels;j+=2){
        const y=j*level+level*.53;
        if(b.shore||b.retail){
          props.box(0xd6d2c7,...at(k,y+.29,.28),.93,.61,.46,0,-Math.atan2(dz,dx));
          props.rod(0x485056,at(k-.148,y+.28,.51),at(k-.148,y+.28,.55),.228,.228,12);
          props.rod(0x9e9b8d,at(k-.148,y+.28,.55),at(k-.148,y+.28,.57),.065);
          for(let v=-2;v<=2;v++)props.rod(0xbbbbbb,at(k-.32,y+.28+.07*v,.56),at(k+.05,y+.28+.07*v,.56),.014,.014,4);
          continue;
        }
        q([k-.45,y,.12],[k+.45,y,.12],[k+.45,y+.58,.12],[k-.45,y+.58,.12],0xe9e4da);
        for(let t=0;t<6;t++)band(y+.07+t*.081,.14,.028,0x878684,k-.33,k+.13);
      }
    }
    if(b.office&&!b.retail||!b.shore&&b.seed>.68||length<6||levels>14)continue;
    const l=length*.06,t=length*(b.seed>.3?.94:.57);
    for(let j=1;j<levels;j++){
      const y=j*level+.22;
      if(shopWall&&y<3.77)continue;
      band(y,1.17,.16,0xf3e7d5,l,t);
      q([l,y,0],[t,y,0],[t,y,1.17],[l,y,1.17],0xb4a18d);
      for(const a of [l,t])q([a,y,0],[a,y,1.17],[a,y+.63,1.17],[a,y+.63,0],b.tint);
      if((i+j)%3===1){
        const end=Math.min(t-.12,l+1.92);
        band(y+.32,1.12,.28,0xa45136,l+.09,end);
        band(y+.57,1.15,.066,0xd48e69,l+.05,end);
        for(let u=l+.31;u<end;u+=.27)props.rock(j%2?0xbc3645:0xf7dfab,...at(u,y+1.04,1.06),.105,.113,.102);
        for(let u=l+.21;u<Math.min(t-.25,l+1.8);u+=.39){
          props.rock(u>l+.75?0x628340:0x455d31,...at(u,y+.76,1),.37,.35,.286);
        }
      }
      if(b.seed<.32)band(y+.16,1.16,.47,b.tint,l,t);
      else {
        for(let u=l;u<t;u+=.27)q([u,y+.15,1.16],[u+.028,y+.15,1.16],[u+.028,y+1,1.16],[u,y+1,1.16],0x434a4a);
        band(y+.28,1.16,.034,0x50514e,l,t);
      }
      q([l,y+.98,1.16],[t,y+.98,1.16],[t,y+1.04,1.16],[l,y+1.04,1.16],0x3c4b51);
      for(let a=l;a<t;a+=1.6)q([a,y+.6,1.16],[a+.047,y+.6,1.16],[a+.047,y+1,1.16],[a,y+1,1.16],0x4f5351);
    }
  }
}

export function buildCity(scene,g){
  const tiles=new Map(),size=112,rng=randomSequence(172),signMat=atlas(g.data.dukkanlar),displayMat=displays();
  const clock=g.data.simgeler.find(s=>s.ad==='İzmir Saat Kulesi');
  const kordon=g.data.yollar.filter(r=>r.ad==='Atatürk Caddesi'&&r.sinif==='sokak');
  const station=g.data.binalar.find(b=>b.ad==='Alsancak Gar');
  const piers=g.data.simgeler.filter(s=>s.tur==='iskele'&&s.ad.includes('Vapur'));
  for(const b of g.data.binalar){
    const {l,r,t,b:s}=b.box,x=(l+r)/2,z=(t+s)/2,xy=b.xy;
    b.area=xy.slice(1).reduce((v,[x,y],i)=>v+xy[i][0]*y-xy[i][1]*x,0)/2;
    const area=Math.abs(b.area),a=Math.floor(x/size),j=Math.floor(z/size),key=a*1000+j;
    const tile=tiles.get(key)||{x:(a+.5)*size,z:(j+.5)*size,buildings:[],faces:new Batch(),roof:new Batch()};
    tiles.set(key,tile);tile.buildings.push(b);
    b.seed=rng();b.tint=paint[Math.floor(rng()*paint.length)];
    const shore=kordon.some(r=>r.xy.some((p,i)=>i&&projection({x,y:z},r.xy[i-1],p).d<49));
    b.shore=shore;
    b.focus=g.focus(x,z);
    if(b.focus){
      for(const e of g.links.query(nearby({x,y:z},33))){
        if(!(e.r.mall||e.r.boulevard||e.r.ad==='Anafartalar Caddesi'||e.r.id===762695316))continue;
        if(projection({x,y:z},e.a,e.b).d>Math.min(34,11+Math.sqrt(area)*.66))continue;
        if(e.r.boulevard&&!/Anafartalar/.test(e.r.ad))b.office=true;
        if(!e.r.boulevard)b.retail=true;
      }
    }
    if(b.office&&!b.retail)b.tint=[0xc2c5c2,0xa1b5bb,0xe8dbc9,0xf6ebdb][Math.floor(b.seed*4)];
    if(shore&&!b.ad&&z< -1160)b.tint=[0xb3aca2,0xedeae4,0xccc0b4,0xc79779,0x98958f,0xe6dfd6][Math.floor(b.seed*6)];
    const bazaar=z>455&&z<1140&&x<120&&x> -800;
    const floors=area<28?1:shore?6+Math.floor(b.seed*4):bazaar?1+Math.floor(b.seed*2.7):
      Math.min(13,2+Math.floor(b.seed*3+Math.sqrt(area)/6));
    const isClock=clock&&dist({x,y:z},point(clock.xy))<11;
    const pier=piers.find(p=>x>=p.xy[0]-32&&x<=p.xy[0]+38&&Math.abs(z-p.xy[1])<21);
    const special={'Alsancak Gar':9,'Konak Camii':8,'Hisar Camii':13,'Konak Vapur İskelesi':5,'Alsancak Vapur İskelesi':5}[b.ad]||
      (pier?.ad.includes('Pasaport')&&area>180?5:0);
    const annex=station&&b!==station&&inside(x,z,station.xy);
    b.special=special||isClock||annex||b.tur==='roof'||b.tur==='ship'||Math.hypot(x+756.5,z-871.5)<1.5;
    if(special)b.tint=0xf5dfb4;
    b.height=b.yukseklik||b.kat*3.2||special||(annex?8:floors*3.2);
    const h=b.height,levels=b.levels=Math.max(1,Math.round(h/3.2));
    if(b.ad==='Alsancak Vapur İskelesi'||b.tur==='ship'||(Math.hypot(x+756.5,z-871.5)<1.5)||isClock||b.ad==='Konak Camii'||b.ad==='Hisar Camii'||b.ad==='Konak Vapur İskelesi'||(special===5&&pier?.ad.includes('Pasaport')))continue;
    if(b.tur==='roof'||annex){
      if(b.ad==='Alsancak Gar'||annex)continue;
      const top=b.yukseklik||3.6;
      tile.roof.polygon(xy,top,0xc2b9a6);
      for(const [u,v] of xy.slice(0,-1))tile.roof.box(0xbab3a4,u,top/2,v,.19,top,.19);
      continue;
    }
    tile.roof.polygon(xy,h,special?0x96654c:area<130?0xba765b:0xb5a899);

    const batch=h<2.7||isClock?tile.roof:tile.faces;
    for(let i=1;i<xy.length;i++){
      const [x,z]=xy[i-1],[u,v]=xy[i],w=Math.hypot(x-u,z-v);
      if(!w)continue;
      const n=Math.max(1,Math.round(w/(b.seed*1.2+2.8))),f=w<1.45?0:levels;
      batch.quad([x,0,z],[x,h,z],[u,h,v],[u,0,v],b.tint,[0,0,0,f,n,f,n,0]);
    }
  }
  const list=[...tiles.values()];
  for(const t of list){
    t.walls=t.faces.mesh(face);t.caps=t.roof.mesh(solid);
    if(t.x+.65*t.z<100)t.walls.layers.enable(1);
    t.faces=t.roof=null;scene.add(t.walls,t.caps);
  }
  return p=>{
    displayMat.emissiveIntensity=.28+night.value*1.26;
    signMat.emissiveIntensity=.39+night.value*1.15;
    for(const t of list){
      const d=Math.hypot(t.x-p.x,t.z-p.y);
      t.walls.visible=t.caps.visible=d<665;
      t.walls.castShadow=t.caps.castShadow=d<150;
      t.walls.material=d<398?face:solid;
      if(d<156&&!t.close){
        const props=new Batch(),labels=new Batch(),windows=new Batch();
        for(const b of t.buildings){
          if(!b.focus)continue;
          details(b,props,windows);
          for(const s of b.shops||[])shop(s,labels,props);
        }
        t.close=[props.mesh(solid)];
        if(windows.p.length)t.close.push(windows.mesh(displayMat,false));
        if(labels.p.length)t.close.push(labels.mesh(signMat,false));
        scene.add(...t.close);
      }
      if(t.close)for(const m of t.close)m.visible=d<156;
      if(d>440&&t.close){for(const m of t.close){scene.remove(m);m.geometry.dispose()}t.close=null}
    }
  };
}
