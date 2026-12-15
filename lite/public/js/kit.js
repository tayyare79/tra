import * as T from '../vendor/three.module.min.js';
export {T};
export const tau=2*Math.PI,night={value:0},time={value:0};
const palette=new Map();
export function color(hex){
  if(hex.isColor)return hex;
  if(!palette.has(hex))palette.set(hex,new T.Color(hex));
  return palette.get(hex);
}
// Append already transformed primitives to a single indexed mesh.
export class Batch{
  p=[];n=[];c=[];uv=[];indices=[];
  vertex(x,y,z,nx,ny,nz,tint,u=0,v=0){
    const c=color(tint);this.p.push(x,y,z);this.n.push(nx,ny,nz);this.c.push(c.r,c.g,c.b);this.uv.push(u,v);
  }
  quad(a,b,c,d,col,uv=[0,0,1,0,1,1,0,1]){
    const i=this.p.length/3;
    const n=new T.Vector3().subVectors(vec(b),vec(a)).cross(new T.Vector3().subVectors(vec(c),vec(a))).normalize();
    [a,b,c,d].forEach((p,k)=>this.vertex(...p,n.x,n.y,n.z,col,uv[k*2],uv[k*2+1]));
    this.indices.push(i,i+1,i+2,i,i+2,i+3);
  }
  polygon(xy,h,col){
    const pts=xy.map(([x,y])=>new T.Vector2(x,y)),i=this.p.length/3;
    const faces=T.ShapeUtils.triangulateShape(pts,[]);
    for(const p of pts)this.vertex(p.x,h,p.y,0,1,0,col);
    for(const [a,b,c] of faces)this.indices.push(i+a,i+c,i+b);
  }
  geometry(){
    const g=new T.BufferGeometry();
    for(const [key,a,size] of [['position',this.p,3],['normal',this.n,3],['color',this.c,3],['uv',this.uv,2]])
      g.setAttribute(key,new T.Float32BufferAttribute(a,size));
    g.setIndex(this.indices);g.computeBoundingSphere();return g;
  }
  mesh(mat,shadow=true){
    const m=new T.Mesh(this.geometry(),mat);
    m.castShadow=shadow;m.receiveShadow=true;return m;
  }
  add(geo,col,x,y,z,w,h,d,rx=0,ry=0,rz=0){
    const q=rx?.isQuaternion?rx:new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz,'YXZ'));
    const {position:p,normal:n}=geo.attributes,k=this.p.length/3;
    const a=new T.Vector3(),b=new T.Vector3();
    for(let i=0;i<p.count;i++){
      a.fromBufferAttribute(p,i).multiply(new T.Vector3(w,h,d)).applyQuaternion(q);
      b.fromBufferAttribute(n,i).divide(new T.Vector3(w,h,d)).normalize().applyQuaternion(q);
      this.vertex(x+a.x,y+a.y,z+a.z,b.x,b.y,b.z,col);
    }
    if(geo.index)for(const j of geo.index.array)this.indices.push(k+j);
    else for(let j=0;j<p.count;j++)this.indices.push(k+j);
  }
  box(col,...params){this.add(cube,col,...params)}
  oval(col,...params){this.add(sphere,col,...params)}
  rock(col,...params){this.add(ico,col,...params)}
  cyl(col,x,y,z,r,h,rt=r,segments=12,rx=0,ry=0,rz=0){
    this.add(cylinder(rt/r,segments),col,x,y,z,r,h,r,rx,ry,rz);
  }
  rod(col,a,b,r,rt=r,sides=8){
    const v=vec(b).sub(vec(a)),mid=vec(a).lerp(vec(b),.5);
    const q=new T.Quaternion().setFromUnitVectors(up,v.clone().normalize());
    this.cyl(col,mid.x,mid.y,mid.z,r,v.length(),rt,sides,q);
  }
}
const vec=p=>new T.Vector3(...p),up=vec([0,1,0]);
const cube=new T.BoxGeometry(),sphere=new T.SphereGeometry(1,16,10),ico=new T.IcosahedronGeometry(1,0),cylinders=new Map();
function cylinder(t,n){
  const key=t+'_'+n;
  if(!cylinders.has(key))cylinders.set(key,new T.CylinderGeometry(t,1,1,n));
  return cylinders.get(key);
}
export const solid=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.78});
export function instances(scene,batch,count,mat=solid){
  const m=new T.InstancedMesh(batch.isBufferGeometry?batch:batch.geometry(),mat,count);
  m.frustumCulled=false;m.castShadow=m.receiveShadow=true;
  m.instanceMatrix.setUsage(T.DynamicDrawUsage);
  scene.add(m);
  const o=new T.Object3D();
  m.reset=()=>m.count=0;
  m.put=(x,y,z,yaw=0,s=1,col=null,pitch=0)=>{
    if(m.count>=count)return;
    o.position.set(x,y,z);o.rotation.set(pitch,yaw,0,'YXZ');o.scale.setScalar(s);o.updateMatrix();
    if(col!==null)m.setColorAt(m.count,color(col));
    m.setMatrixAt(m.count++,o.matrix);
  };
  m.flush=()=>{m.visible=m.count>0;m.instanceMatrix.needsUpdate=true;if(m.instanceColor)m.instanceColor.needsUpdate=true};
  return m;
}
export function canvas(w,h){
  const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d');
}
export function texture(ctx){
  const t=new T.CanvasTexture(ctx.canvas);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t;
}
export function plane(w,h,map){
  const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}));
  return m;
}
