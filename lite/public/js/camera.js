import {T} from './kit.js';
import {MeshBVH} from 'three-mesh-bvh';

// A moving window of the collision world. No BVH over the 18,081 decorative roofs.
const box=new T.BoxGeometry(1,1,1),unit=new MeshBVH(box);
const local=new T.Ray(),mat=new T.Matrix4(),hitPoint=new T.Vector3();
function transform(x,z,l,d,h,yaw){
  return mat.makeRotationY(-yaw).scale(hitPoint.set(l,h,d)).setPosition(x,h/2,z);
}
export class CameraArm{
  constructor(g){
    this.g=g;this.ray=new T.Ray();
  }
  refresh(p){
    if(this.center&&dist(p,this.center)<14)return;
    this.center={x:p.x,y:p.y};
    const pos=[],idx=[],tmp=new T.Vector3();
    solids(this.g,p,39,(_,x,z,l,d,h,yaw)=>{
      const world=transform(x,z,l+.36,d+.36,h+.23,yaw);
      const base=pos.length/3;
      for(const j of box.index.array)idx.push(base+j);
      const a=box.attributes.position;
      for(let j=0;j<a.count;j++)tmp.fromBufferAttribute(a,j).applyMatrix4(world).toArray(pos,pos.length);
    });
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));geo.setIndex(idx);
    this.static?.geometry.dispose();
    this.static=new MeshBVH(geo,{maxLeafTris:10});
  }
  limit(p,u,v,range,height,traffic){
    this.refresh(p);
    const ray=this.ray;
    ray.origin.set(p.x,1.61,p.y);
    ray.direction.set(-u*range,height-1.61,-v*range);
    const total=ray.direction.length();ray.direction.normalize();
    let length=this.static.raycastFirst(ray,T.DoubleSide,0,total)?.distance??total+.42;
    for(const c of traffic.local){
      if(Math.abs(c.x-p.x)>19||Math.abs(c.y-p.y)>19)continue;
      // Sweep the full 20 Hz traffic interpolation interval and include the mirrors.
      const dx=(c.oldX??c.x)-c.x,dy=(c.oldY??c.y)-c.y;
      const world=transform(c.x+dx/2,c.y+dy/2,c.len+.67+Math.hypot(dx,dy),c.w+.68,vehicleHeight(c)+.38,c.yaw);
      local.copy(ray).applyMatrix4(world.invert());
      if(Math.max(Math.abs(local.origin.x),Math.abs(local.origin.y),Math.abs(local.origin.z))<.5)return 0;
      const hit=unit.raycastFirst(local,T.DoubleSide);
      if(hit)length=Math.min(length,hit.point.applyMatrix4(world.invert()).distanceTo(ray.origin));
    }
    return Math.max(0,Math.min(range,(length-.4)*range/total));
  }
}
