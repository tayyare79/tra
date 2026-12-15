import {Batch,solid} from './kit.js';
import {models,materials,maps} from './assets.js';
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
