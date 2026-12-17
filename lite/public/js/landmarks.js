import {T,Batch,solid,canvas,texture} from './kit.js';
import {models,materials,maps} from './assets.js';
import {font,signText} from './signs.js';
export function landmarks(scene,g){
  const groups=[];
  const views=[];
  function view(name,distance,height,target,angle){
    const {x,z}=groups.at(-1).position;
    views.push({name,x,y:z,distance,height,target,angle});
  }
  function add(x,z,draw,yaw=0){
    const o=models['simgeler/'+draw].scene;
    o.traverse(m=>{
      if(!m.isMesh)return;
      m.castShadow=m.receiveShadow=true;
      const mat=m.material;
      if(/^(E3CBA3|F9EAD2|B6956C|C3BBAE|D5CEC1)/.test(mat.name)){
        mat.color.multiplyScalar(.83);
        mat.map=maps.brushed_concreted;
        mat.onBeforeCompile=s=>{
          s.vertexShader='varying vec3 masonry;\n'+s.vertexShader.replace('#include <begin_vertex>',
            '#include <begin_vertex>\n masonry=(modelMatrix*vec4(position,1.)).xyz;');
          s.fragmentShader='varying vec3 masonry;\n'+s.fragmentShader.replace('#include <map_fragment>',`
            vec2 uvStone=vec2(masonry.x+.74*masonry.z,masonry.y+.14*masonry.z);
            diffuseColor.rgb*=.66+texture2D(map,uvStone*.49).rgb*.95;
          `);
        };
      }
      materials.add(mat);
    });
    o.position.set(x,0,z);o.rotation.y=yaw;scene.add(o);groups.push(o);
  }
  for(const s of g.data.simgeler){
    const [x,z]=s.xy;
    if(s.ad==='İzmir Saat Kulesi'){
      const drum=g.data.binalar.find(b=>b.yukseklik===17.75&&dist(point(b.xy[0]),point(s.xy))<12);
      if(drum)add((drum.box.l+drum.box.r)/2,(drum.box.t+drum.box.b)/2,'saat',.531);
      else add(x,z,'saat');
      view('Konak Saat Kulesi',29,3.55,11.66,1.666);
    }
    if(s.ad==='Atatürk Anıtı'){
      if(models['simgeler/anit'])add(x,z,'anit');
      views.push({name:'Cumhuriyet Meydanı',x,y:z,distance:32,height:15,target:.1,angle:-.32});
    }
    if(/^(Konak|Pasaport) Vapur İskelesi/.test(s.ad)){
      const konak=s.ad.startsWith('Konak');
      add(konak?-1083.14:-485.61,konak?915.79:-204.65,konak?'konak':'pasaport',konak?-.15:-.6245);
      groups.at(-1).traverse(o=>o.layers.enable(1));
      view(s.ad,konak?64:62,konak?14:12.5,4,konak?-1.16:-.54);
    }
  }
  for(const b of g.data.binalar){
    const {l,r,t,b:z}=b.box;
    if(['Konak Camii','Hisar Camii'].includes(b.ad)){
      const small=b.ad==='Konak Camii';
      add((l+r)/2,(t+z)/2,small?'yali':'hisar',small?-.054:.407);
      if(small)view('Konak Yalı Camii',30,10.5,10.1,1.46);
      else view('Hisar Camii',58,38,16,.49);
    }
    if(b.ad==='Alsancak Gar'){
      add(844.1,-1294.2,'gar',-1.234);
      const trim=new Batch();
      trim.box(0xaa4734,0,7.22,1.72,44.6,.18,.34);
      for(const side of [-1,1]){
        trim.box(0xc4bbb0,side*13,2.61,1.94,6.4,.14,1.59);
        for(const x of [10.1,15.9])trim.cyl(0x39494a,x*side,1.31,2.59,.054,2.62);
      }
      groups.at(-1).add(trim.mesh(solid));
      view('Alsancak Garı',24.6,5.4,6.65,-1.31);
    }
  }
  // Kültürpark gates on the park edge nearest each named stop. Lozan has no mapped
  // gatehouse and gets a portal. The other two get a name post beside theirs.
  const park=g.data.parklar.find(p=>p.ad==='Kültürpark');
  for(const [name,portal] of [['Lozan Kapısı',true],['Montrö Kapısı',false],['9 Eylül Kapısı',false]]){
    const stop=g.place?.(name);
    if(!park||!stop)continue;
    let edge;
    for(let i=1;i<park.xy.length;i++){
      const q=projection(stop.node,park.xy[i-1],park.xy[i]);
      if(!edge||q.d<edge.d)edge=q;
    }
    let nx=-edge.dy,ny=edge.dx;
    if(!inside(edge.x+nx*2,edge.y+ny*2,park.xy)){nx=-nx;ny=-ny}
    const span=portal?5.4:0;
    const posts=([k,off])=>(portal?[-1,1]:[0]).map(s=>({x:edge.x+nx*off+edge.dx*(k+s*span),y:edge.y+ny*off+edge.dy*(k+s*span)}));
    // Clear of walls and streets. Trees and lamps that stand in the gate make way.
    const walled=p=>[...g.blocks.query(nearby(p,1.4))].some(b=>inside(p.x,p.y,b.xy)||b.xy.some((q,i)=>i&&projection(p,b.xy[i-1],q).d<1.2));
    // On the park edge, or on the forecourt in front of a mapped gatehouse.
    const slide=[.9,-3.4,-5.2].flatMap(off=>[0,2,-2,4,-4,6,-6,9,-9].map(k=>[k,off]))
      .find(spot=>posts(spot).every(p=>!walled(p)&&g.margin(p)>1.2));
    if(!slide)continue;
    for(const p of posts(slide))for(const t of g.props.query(nearby(p,portal?6:2.4)))
      if(dist(t,p)<(portal?5.6:2.2)&&['tree','lamp','palm','bin','rack','planter','bench','agave'].includes(t.type)){t.gone=true;t.radius=0}
    const b=new Batch(),stone=0xe7e0d2;
    if(portal){
      for(const s of [-1,1]){
        b.box(stone,s*span,3.95,0,1.3,7.9,1.3);
        b.box(0xcfc7b8,s*span,.3,0,1.7,.6,1.7);
        b.box(stone,s*(span+4.1),1.25,0,6.9,2.5,.42);
      }
      b.box(0xdcd5c6,0,7.3,0,2*span+2.6,.8,1.05);
      b.box(0xb5483a,0,6.78,0,2*span+1.2,.16,1.1);
    }else{
      b.box(stone,0,2.6,0,1.05,5.2,1.05);
      b.box(0xcfc7b8,0,.3,0,1.45,.6,1.45);
      b.box(0xb5483a,0,5.28,0,1.15,.16,1.15);
    }
    const mesh=b.mesh(solid),[k,off]=slide,x=edge.x+nx*off+edge.dx*k,z=edge.y+ny*off+edge.dy*k;
    // Local x runs along the park edge. The board faces the street.
    mesh.position.set(x,0,z);mesh.rotation.y=-Math.atan2(edge.dy,edge.dx);
    const ctx=canvas(1024,128);
    ctx.fillStyle='#22313c';ctx.fillRect(0,0,1024,128);ctx.fillStyle='#f6f1e4';ctx.textAlign='center';
    ctx.font='bold 76px '+font;ctx.fillText(signText(portal?'Kültürpark · '+name:name),512,91,980);
    const out=-edge.dy*nx+edge.dx*ny>0?-1:1;
    for(const side of portal?[out]:[1,-1]){
      const board=new T.Mesh(new T.PlaneGeometry(portal?9.4:4.6,portal?1.18:.58),new T.MeshBasicMaterial({map:texture(ctx)}));
      board.position.set(0,portal?7.3:4.2,side*(portal?.54:.54));board.rotation.y=side>0?0:Math.PI;mesh.add(board);
    }
    mesh.traverse(m=>{m.castShadow=m.receiveShadow=true});
    scene.add(mesh);groups.push(mesh);
    for(const p of posts(slide)){
      const xy=[[-.7,-.7],[.7,-.7],[.7,.7],[-.7,.7],[-.7,-.7]].map(([u,v])=>[p.x+u,p.y+v]),box=bounds(xy);
      g.blocks.add({xy,box,height:portal?7.9:5.2},box);
    }
    if(portal)views.push({name:'Kültürpark Lozan Kapısı',x,y:z,distance:27,height:3.4,target:4.6,
      angle:Math.atan2(-nx,-ny)});
  }
  const front=g.place?.('Liman Önü');
  if(front)views.push({name:'Liman Önü',arc:.2,x:front.node.x,y:front.node.y,distance:34,height:5.2,target:2.2,angle:-.9});
  views.push({name:'Fevzi Paşa Bulvarı',arc:.237,x:174,y:499,distance:31,height:4.35,target:1.22,angle:-Math.PI/2});
  views.push({name:'Kordonboyu',x:-125,y:-673,distance:68.82,height:2.21,target:4,angle:2.191});
  views.push({name:'Kıbrıs Şehitleri Caddesi',fixed:true,x:414.5,y:-974,height:2.14,angle:-1.314});
  views.push({name:'Gündoğdu Meydanı',x:119.8,y:-972.1,distance:24.8,height:2.73,target:4.92,angle:-1.49});
  views.push({...g.kordon352Bakis,name:'352 Atatürk Caddesi',fixed:true});
  views.sort((a,b)=>Number(b.name.includes('Saat'))-Number(a.name.includes('Saat')));
  const update=p=>{for(const m of groups)m.visible=Math.hypot(p.x-m.position.x,p.y-m.position.z)<430};
  update.views=views;
  return update;
}
