// Metres. Map y is world z. Only the neighbourhood of the bike needs a solver island.
const yawRotation=a=>({x:0,y:-Math.sin(a/2),z:0,w:Math.cos(a/2)});
const vehicleHeight=c=>({pickup:1.81,van:2.51,bus:3.33,suv:1.73,bike:1.85}[c.kind]||1.5);
function solids(g,p,r,visit){
  const area=nearby(p,r);
  function edge(a,b,h,type,depth){
    if(projection(p,a,b).d>r+2)return;
    const dx=b[0]-a[0],dy=b[1]-a[1];
    visit(type,(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(dx,dy)+.055,depth,h,Math.atan2(dy,dx));
  }
  for(const b of g.blocks.query(area)){
    for(let i=1;i<b.xy.length;i++)edge(b.xy[i-1],b.xy[i],b.height||b.yukseklik||8,'bina',.15);
  }
  for(const t of g.stairs.query(area))visit('merdiven',t.x,t.y,t.len,t.w,.57,t.yaw);
  for(const e of g.shore.query(area))edge(e.a,e.b,.46,'rıhtım',.64);
  for(const t of g.props.query(area)){
    if(t.radius>0)visit(t.type,t.x,t.y,t.radius*2,t.radius*2,({lamp:7,palm:10,tree:6,signal:4,planter:1,bench:1,baba:.86}[t.type]||2.7),0,true);
  }
  for(const c of g.parked.query(area))visit('park',c.x,c.y,c.len,c.w,vehicleHeight(c),c.yaw,false,c);
  const {l,t,r:e,b}=g.limit;
  for(const x of [l,e])visit('sınır',x,(t+b)/2,2,b-t+8,4,0);
  for(const y of [t,b])visit('sınır',(l+e)/2,y,e-l+8,2,4,0);
}
class ScooterPhysics{
  constructor(g){
    const R=globalThis.RAPIER;
    this.g=g;this.world=new R.World({x:0,y:-9.81,z:0});
    const w=this.world;
    this.events=new R.EventQueue(true);this.info=new Map();this.cars=new Map();
    this.bike=w.createRigidBody(R.RigidBodyDesc.dynamic().lockRotations().setCcdEnabled(true).setCanSleep(false));
    // Two rolling contacts and sprung visual lean. Axle centres match the scooter model.
    const add=d=>w.createCollider(d.setCollisionGroups(0x10002).setFriction(0).setFrictionCombineRule(R.CoefficientCombineRule.Min).setRestitution(.26)
      .setActiveEvents(R.ActiveEvents.COLLISION_EVENTS),this.bike);
    this.shell=add(R.ColliderDesc.roundCuboid(.674,.369,.254,.085).setMass(158).setTranslation(0,.50,0));
    for(const x of [-.702,.715])add(R.ColliderDesc.ball(.276).setTranslation(x,0,0).setMass(9));
    const {l,t,r,b}=g.limit;
    w.createCollider(R.ColliderDesc.cuboid((r-l)/2+80,.5,(b-t)/2+80).setTranslation((l+r)/2,-.45,(t+b)/2).setCollisionGroups(0x20005).setRestitution(0));
  }
  free(){this.events.free();this.world.free()}
  stream(p,traffic){
    const R=globalThis.RAPIER,w=this.world;
    if(!this.zone||dist(p,this.zone)>14){
      this.zone={...p};
      if(this.fixed){
        for(let i=0;i<this.fixed.numColliders();i++)this.info.delete(this.fixed.collider(i).handle);
        w.removeRigidBody(this.fixed);
      }
      this.fixed=w.createRigidBody(R.RigidBodyDesc.fixed());
      solids(this.g,p,38,(type,x,z,l,d,h,yaw,round,car)=>{
        if(car)return;
        const shape=round?R.ColliderDesc.cylinder(h*.5,d*.5):R.ColliderDesc.cuboid(l*.5,h*.5,d*.5);
        const c=w.createCollider(shape.setTranslation(x,h*.5,z).setRotation(yawRotation(yaw)).setCollisionGroups(0x20005),this.fixed);
        this.info.set(c.handle,{type});
      });
    }
    for(const [c,body] of this.cars)if(dist(c,p)>35||(!c.parked&&!traffic.local.includes(c))){
      this.info.delete(body.collider(0).handle);w.removeRigidBody(body);this.cars.delete(c);
    }
    for(const c of traffic.local.concat(traffic.parked||[])){
      if(dist(c,p)>30&&!this.cars.has(c))continue;
      const {x,y}=trafficPosition(c,traffic);
      const h=vehicleHeight(c),q=yawRotation(c.yaw),pos={x,y:h/2,z:y};
      let rb=this.cars.get(c);
      if(!rb){
        rb=w.createRigidBody(R.RigidBodyDesc.kinematicPositionBased().setTranslation(x,h/2,y).setRotation(q));
        const box=w.createCollider(R.ColliderDesc.cuboid(c.len/2,h/2,c.w/2).setCollisionGroups(0x20005),rb);
        this.cars.set(c,rb);this.info.set(box.handle,{type:c.parked?'park':'araç',car:c});
      }
      // The autopilot's last resort passes through a traffic knot (Ride.caution).
      const groups=this.ghost?0x80000:0x20005;
      if(rb.groups!==groups){rb.collider(0).setCollisionGroups(groups);rb.groups=groups}
      rb.setNextKinematicTranslation(pos);rb.setNextKinematicRotation(q);
    }
  }
  step(a,dt,p,goal){
    const b=this.bike,w=this.world;
    this.stream(p,a.traffic);
    if(!this.ready){
      b.setTranslation({x:p.x,y:.328,z:p.y},true);this.ready=true;
    }
    b.setRotation(yawRotation(a.angle),true);
    this.shell.setRotationWrtParent({x:Math.sin(a.roll/2),y:0,z:0,w:Math.cos(a.roll/2)});
    this.shell.setTranslationWrtParent({x:0,y:.50,z:.37*Math.sin(a.roll)});
    const v=b.linvel(),dir=a.angle+a.slip,u=Math.cos(dir),s=Math.sin(dir);
    const speed=a.speed-a.reverse;
    // Tyre traction relaxes lateral velocity, leaving the normal rebound from Rapier intact.
    const k=Math.exp(-dt*(a.drifting?5:19)),side=(v.z*u-v.x*s)*k;
    let vx=u*speed-s*side,vz=s*speed+u*side;
    if(goal){
      vx=(goal.x-p.x)/dt;vz=(goal.y-p.y)/dt;
      const cap=Math.max(1,Math.hypot(vx,vz)/Math.max(7,a.speed+2));
      vx/=cap;vz/=cap;
    }else if(a.recoil>.05){
      const blend=Math.min(.93,a.recoil*.34);
      vx+=(v.x-vx)*blend;vz+=(v.z-vz)*blend;
    }
    b.applyImpulse({x:(vx-v.x)*b.mass(),y:0,z:(vz-v.z)*b.mass()},true);
    w.timestep=dt;w.step(this.events);
    const next=b.translation(),out=b.linvel();
    a.recoil*=Math.exp(-dt*9);
    this.events.drainCollisionEvents((i,j,started)=>{
      if(!started)return;
      const h=this.info.get(i)||this.info.get(j);
      if(!h)return;
      a.lastHit=h.type;
      a.recoil=Math.min(6,Math.hypot(out.x-vx,out.z-vz)*.62+.3);
      if(h.car){
        const c=h.car;
        if(c.hornAt==null||a.elapsed-c.hornAt>.85){
          c.hornAt=a.elapsed;a.horn={time:a.elapsed};
          const mass=c.kind==='bus'?5600:c.kind==='van'?1830:1180;
          // CCD may announce first contact before the solver changes velocity.
          // Use the incoming normal speed at the closest point of the car.
          const cos=Math.cos(c.yaw),sin=Math.sin(c.yaw),dx=c.x-p.x,dz=c.y-p.y;
          const along=clamp(dx*cos+dz*sin,-c.len/2,c.len/2);
          const across=clamp(dz*cos-dx*sin,-c.w/2,c.w/2);
          const theta=Math.atan2(dz-along*sin-across*cos,dx-along*cos+across*sin);
          const closing=(vx-(c.v||0)*cos)*Math.cos(theta)+(vz-(c.v||0)*sin)*Math.sin(theta);
          const impulse=clamp(closing*320/mass,.35,4.4);
          c.kick={x:c.kick?.x||0,y:c.kick?.y||0,vx:impulse*Math.cos(theta),vy:impulse*Math.sin(theta)};
        }
        c.v=0;c.hold=1.35;
      }
    });
    if(!goal){
      a.speed=Math.max(0,Math.min(a.speed,out.x*u+out.z*s));
      if(a.recoil>.05)a.reverse=0;
    }
    a.position={x:next.x,y:next.z};
    a.lift=next.y-.326;
    a.crowd?.step(a,dt,p);
    return dist(p,a.position);
  }
}
