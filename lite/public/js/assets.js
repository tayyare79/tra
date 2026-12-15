import {T,solid,night,instances,Batch,canvas,texture} from './kit.js';
import {MeshoptDecoder} from 'meshoptimizer';
import {GLTFLoader} from '../vendor/GLTFLoader.js';
import {RGBELoader} from '../vendor/RGBELoader.js';

const maps={},models={},surfaces={},materials=new Set([solid]);
export async function preload(onProgress){
  const queue=[],tex=new T.TextureLoader(),gltf=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const load=(name,loader,save)=>queue.push(()=>loader.loadAsync('assets/'+name).then(save));
  for(const name of ['square_cobblestone','asphalt_04','grass_ground','brushed_concrete','white_plaster_02','concrete_pavers_02']){
    for(const k of (name==='white_plaster_02'?['d']:['d','r','n']))load(name+'_'+k+'.jpg',tex,t=>{
      t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=k==='d'?4:2;
      if(k==='d')t.colorSpace=T.SRGBColorSpace;
      maps[name+k]=t;
    });
  }
  for(const k of ['tree0.webp','tree1.webp','wave_n.png','glass_n.png'])load(k,tex,t=>{
    t.wrapS=t.wrapT=T.RepeatWrapping;
    if(k.startsWith('tree'))t.colorSpace=T.SRGBColorSpace;
    maps[k]=t;
  });
  for(const k of ['simgeler/saat','simgeler/yali','simgeler/hisar','simgeler/gar','simgeler/konak','simgeler/pasaport','palmyra','sedan','compact','suv','bus','van','bike','scooter','bench','fixture'])
    load(k+'.glb',gltf,v=>{v.scene.updateMatrixWorld(true);models[k]=v});
  // tools/serve.py checks the filesystem before serving or publishing static files.
  queue.push(async()=>{
    try{
      const list=await new T.FileLoader().setResponseType('json').loadAsync('assets/simgeler/optional.json');
      if(list.includes('anit.glb'))models['simgeler/anit']=await gltf.loadAsync('assets/simgeler/anit.glb');
    }catch(error){console.warn('İsteğe bağlı model atlandı',error)}
  });
  load('heads.json',new T.FileLoader().setResponseType('json'),data=>{models.heads=data});
  load('sunset.hdr',new RGBELoader(),t=>{
    t.mapping=T.EquirectangularReflectionMapping;
    maps.sky=t;
    const {data,width,height}=t.image;
    let best=0,idx=0;
    for(let i=0;i<data.length;i+=4)if(data[i]>best){idx=i/4;best=data[i]}
    maps.sun=(idx%width)/width;
  });
  let n=0;
  await Promise.all(queue.map(task=>task().then(()=>onProgress(++n/queue.length))));
}
export {maps,models,materials};
export function physical(opts){
  const m=new T.MeshStandardMaterial(opts);materials.add(m);return m;
}
export function illuminate(k){
  for(const m of materials)m.envMapIntensity=(m.userData.power||.45)*(1-.93*k);
}
export function surface(name,scale=3){
  if(surfaces[name])return surfaces[name];
  const m=physical({map:maps[name+'d'],normalMap:maps[name+'n'],roughnessMap:maps[name+'r'],normalScale:new T.Vector2(.66,.66),vertexColors:true,side:T.DoubleSide});
  m.onBeforeCompile=s=>{
    s.vertexShader=s.vertexShader.replace('#include <uv_vertex>',`#include <uv_vertex>
     vMapUv=vNormalMapUv=vRoughnessMapUv=position.xz/${scale.toFixed(2)};`);
  };
  m.customProgramCacheKey=()=>name;
  return surfaces[name]=m;
}
// Bake node transforms once. Every traffic type shares one indexed geometry.
export function model(name,dims,yaw=0){
  const src=models[name].scene,box=new T.Box3().setFromObject(src,true),c=box.getCenter(new T.Vector3());
  const rotation=new T.Matrix4().makeRotationY(yaw);
  const size=box.applyMatrix4(rotation).getSize(new T.Vector3());
  const mat=new T.Matrix4().makeScale(...dims.map((d,i)=>d/size.getComponent(i))).multiply(rotation)
    .multiply(new T.Matrix4().makeTranslation(-c.x,-box.min.y,-c.z));
  const parts=[];
  src.traverse(o=>{if(o.isMesh){
    const geo=o.geometry.clone();
    for(const k of ['position','normal']){
      const a=geo.getAttribute(k);
      if(!a||a.array instanceof Float32Array)continue;
      const out=new T.Float32BufferAttribute(new Float32Array(a.count*3),3);
      for(let i=0;i<a.count;i++)out.setXYZ(i,a.getX(i),a.getY(i),a.getZ(i));
      geo.setAttribute(k,out);
    }
    geo.applyMatrix4(mat.clone().multiply(o.matrixWorld));
    if(!geo.attributes.normal)geo.computeVertexNormals();
    parts.push({geo,material:o.material});
  }});
  return parts;
}
export function prop(scene,name,dims,count,yaw=0){
  const ms=model(name,dims,yaw).map(({geo,material:m})=>{
    const mat=m.clone();
    if(name==='palmyra'){mat.alphaTest=.46;mat.side=T.DoubleSide;mat.transparent=false;mat.color.set(0xacb590)}
    if(name==='fixture'){mat.transparent=false;mat.opacity=1}
    materials.add(mat);
    const mesh=instances(scene,geo,count,mat);mesh.castShadow=name!=='fixture';
    return mesh;
  });
  return {reset(){ms.forEach(m=>m.reset())},put(...args){ms.forEach(m=>m.put(...args))},flush(){ms.forEach(m=>m.flush())}};
}
export function contacts(scene,w,d,count){
  const ctx=canvas(96,96),grad=ctx.createRadialGradient(48,48,2,48,48,48);
  grad.addColorStop(0,'#190e08b8');grad.addColorStop(.57,'#20191175');grad.addColorStop(1,'#1b1d1900');
  ctx.fillStyle=grad;ctx.fillRect(0,0,96,96);
  const m=instances(scene,new T.PlaneGeometry(w,d).rotateX(-Math.PI/2),count,new T.MeshBasicMaterial({map:texture(ctx),transparent:true,depthWrite:false}));
  m.castShadow=false;return m;
}
