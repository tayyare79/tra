// Simulation runs at the bike's 60 Hz even when a pedestrian is behind the camera.
// Walk phase is derived from traffic time. Only deviations need per-person state.
export function population(g,paths){
  const rnd=randomSequence(238),bins=new Grid(48);
  const palette=[0xffe5c3,0x384355,0x944b39,0xe5dbc9,0x456960,0x889798,0x882f43,0x302a24,0x4d7292,0x24262f,0xd4ac53,0xcb7850];
  for(const p of paths){
    const coast=p.a[0]<280&&p.a[1]<-250||Math.hypot(p.a[0]+810,p.a[1]-896)<100;
    const density=p.mall?1.47:p.busy?4.6:coast?10:34;
    for(let i=0;i<p.length/density;i++){
      if(!p.mall&&!p.busy&&!coast&&rnd()<.61)continue;
      const k=(rnd()-.5)*(p.mall?5.4:p.busy?2.9:.96);
      const s=((i+rnd())*density)%p.length;
      const w={p,k,s:rnd()>.5?s:2*p.length-s,pace:.88+rnd()*.77,scale:.88+rnd()*.19,
        col:palette[Math.floor(rnd()*palette.length)],model:Math.floor(rnd()*4)};
      bins.add(w,bounds([p.a,p.b]));
    }
  }
  // One walker per signalled approach. They cross on the zebra while it has red.
  for(const arm of g.arms||[]){
    const w={p:arm.zebra,cross:arm,k:0,s:0,pace:1.3,scale:.9+rnd()*.16,
      col:palette[Math.floor(rnd()*palette.length)],model:Math.floor(rnd()*4)};
    bins.add(w,bounds([arm.zebra.a,arm.zebra.b]));
  }
  return ()=>new Crowd(g,bins);
}
const ease=t=>{t=clamp(t,0,1);return t*t*(3-2*t)};
class Crowd{
  constructor(g,bins){
    this.g=g;this.bins=bins;this.state=new Map();this.near=[];this.falls=0;
  }
  walk(w,t){
    if(w.cross){Object.assign(w,zebraWalker(w.cross,t));return}
    const {p,s,k,pace}=w,d=(s+t*pace+w.extra)%(p.length*2),rev=d>p.length;
    const [x,y]=p.loc(rev?2*p.length-d:d,k);
    w.x=x;w.y=y;w.yaw=Math.PI/2-p.angle+(rev?Math.PI:0);
    w.phase=(t*pace+w.extra+s)*.77;
  }
  sample(p,t){
    if(!this.center||dist(this.center,p)>12){
      this.center={x:p.x,y:p.y};
      this.near=Array.from(this.bins.query(nearby(p,110)),seed=>{
        if(!this.state.has(seed))this.state.set(seed,{...seed,extra:0,check:-1,run:0});
        return this.state.get(seed);
      });
    }
    for(const w of this.near){
      if(w.hit)continue;
      this.walk(w,t);
      if(t>=w.check){
        w.check=t+.18;
        w.hidden=!w.cross&&(this.g.occupied(w,.21)||inside(w.x,w.y,this.g.sea)||!!this.g.surface(w).drive);
      }
    }
  }
  tumble(a,w,u,v,t){
    const R=globalThis.RAPIER,world=a.physics.world;
    const body=world.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(w.x,.41,w.y)
      .setLinearDamping(2.65).lockRotations().setCcdEnabled(true));
    // Scenery only. The rider can pass straight through the resulting pratfall.
    world.createCollider(R.ColliderDesc.ball(.24).setFriction(.38).setRestitution(.18)
      .setCollisionGroups(0x40002),body);
    const thrust=clamp(a.speed*.57+1.6,2.6,9);
    body.setLinvel({x:u*thrust,y:2.05,z:v*thrust},true);
    w.dodge=null;w.hit={body,t,angle:Math.atan2(u,v)};this.falls++;
    a.rule?.(-RULES.walker);
    for(const other of this.near){
      if(other===w||other.hit||other.hidden||dist(w,other)>7)continue;
      other.run=t+1.7;
      // Sidestep away from the scooter's line as well as running away.
      const side=(other.y-w.y)*u-(other.x-w.x)*v;
      if(Math.abs(side)<1.4){
        const offset=(Math.sign(side)||1)*(1.46-Math.abs(side));
        const x=other.x-v*offset,y=other.y+u*offset;
        if(this.g.clear(other,{x,y})&&!this.g.occupied({x,y},.25))
          other.dodge={x:-v*offset,y:u*offset,t};
      }
      if(!other.cross&&(other.x-w.x)*Math.sin(other.yaw)+(other.y-w.y)*Math.cos(other.yaw)<0){
        const period=2*other.p.length;
        other.s=period-(other.s+other.extra+other.pace*t)%period;
        other.extra=-other.pace*t;
      }
    }
  }
  step(a,dt,previous){
    const t=a.traffic.clock,p=a.position;
    this.sample(p,t);
    const dx=p.x-previous.x,dy=p.y-previous.y,len=Math.hypot(dx,dy);
    for(const w of this.near){
      if(w.hit){
        const h=w.hit,age=t-h.t;
        if(h.body){
          const q=h.body.translation();
          w.x=q.x;w.y=q.z;w.air=Math.max(0,q.y-.29);
          if(age>.93){
            a.physics.world.removeRigidBody(h.body);
            h.body=null;w.air=0;
          }
        }
        w.yaw=h.angle;
        w.pitch=1.55*ease(age/.44)*(1-ease((age-2.48)/.85));
        if(age>=3.33){
          // Rejoin the same path at the nearest station, without a position jump.
          const pr=projection(w,w.p.a,w.p.b);
          w.s=pr.t*w.p.length;w.extra=-t*w.pace;
          w.returning={x:w.x,y:w.y,t};w.hit=null;w.safe=t+1.6;
        }
        continue;
      }
      if(w.run>t&&!w.cross)w.extra+=dt*2.2;
      if(w.dodge){
        const d=w.dodge,age=t-d.t;
        const k=ease(age/.26)*(1-ease((age-.87)/.87));
        w.x+=d.x*k;w.y+=d.y*k;
        if(age>=1.74)w.dodge=null;
      }
      if(w.returning){
        const r=w.returning,k=ease((t-r.t)/1.35);
        w.x=r.x+(w.x-r.x)*k;w.y=r.y+(w.y-r.y)*k;
        if(k>=1)w.returning=null;
      }
      if(!w.hidden&&!(w.safe>t)&&len>dt*.8&&dist(p,w)<1.75){
        const u=dx/len,v=dy/len;
        if(projection(w,[previous.x-.63*u,previous.y-.63*v],[p.x+.77*u,p.y+.77*v]).d<.62)
          this.tumble(a,w,u,v,t);
      }
    }
  }
}
