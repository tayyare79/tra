import {T,Batch,instances,tau,color} from './kit.js';
import {models,physical} from './assets.js';

// Rest pose in metres, +Z forward. 14 bones, two influences at each joint.
// Precompute the cycles once. Each instance supplies just a pose and a shirt color.
const bones=14, frames=32, rows=1+3*(frames+1);
const walk=1,sit=walk+frames+1,fall=sit+frames+1;
const {sin,cos,PI}=Math;
const pivot=(x,y,z,rx,ry=0,rz=0)=>new T.Matrix4().makeTranslation(x,y,z)
  .multiply(new T.Matrix4().makeRotationFromEuler(new T.Euler(rx,ry,rz,'YXZ')))
  .multiply(new T.Matrix4().makeTranslation(-x,-y,-z));
// Solve two rigid links towards the cup. The elbow pole points down and out.
function reach(back,s,drink){
  const origin=new T.Vector3(s*.207,1.405,0);
  const cup=new T.Vector3(s*(.138-.12*drink),1.402+.177*drink,.526-.281*drink);
  const hand=cup.clone().add(new T.Vector3(s*.062,-.015,0));
  const axis=hand.clone().sub(origin),d=axis.length();axis.normalize();
  const pole=new T.Vector3(s*.24,-1,-.13);
  pole.addScaledVector(axis,-axis.dot(pole)).normalize();
  const length=(.3**2-.312**2+d*d)/(2*d);
  const elbow=origin.clone().addScaledVector(axis,length).addScaledVector(pole,Math.sqrt(Math.max(0,.09-length**2)));
  function link(from,to,y){
    const rotation=new T.Quaternion().setFromUnitVectors(new T.Vector3(0,-1,0),to.clone().sub(from).normalize());
    return back.clone().multiply(new T.Matrix4().makeTranslation(...from))
      .multiply(new T.Matrix4().makeRotationFromQuaternion(rotation))
      .multiply(new T.Matrix4().makeTranslation(-origin.x,-y,0));
  }
  const mug=back.clone().multiply(new T.Matrix4().makeTranslation(...cup))
    .multiply(new T.Matrix4().makeRotationX(-.149-.81*drink));
  return [link(origin,elbow,1.405),link(elbow,hand,1.105),mug];
}
function pose(action,t){
  const a=t*tau,seated=action===sit,k=action===fall?t:0;
  const stride=action===walk?1:0,drink=seated?Math.max(0,cos(a))**5:0;
  const pelvis=new T.Matrix4().makeTranslation(.022*sin(a)*stride,seated?-.337:(-.025*cos(a*2)-.044)*stride,0);
  const back=pelvis.clone().multiply(pivot(0,.93,0,seated?.149-.045*drink+.024*sin(a):.035+.18*sin(PI*k)-.021*k,-.099*sin(a)*stride));
  const head=back.clone().multiply(pivot(0,1.507,0,seated?-.09+.046*sin(2*a):-.028-.17*k,
    seated?.169*sin(a)+.09*sin(2*a):.08*sin(a)+.86*k));
  const out=[pelvis,back,head];
  let cup=new T.Matrix4();
  for(const s of [-1,1]){
    const phase=a+(s<0?PI:0);
    // For half a stride the planted sole recedes at the person's walking speed.
    // During recovery the heel rises before the toe swings through.
    const u=(phase%tau)/PI;
    const reachZ=u<1?.321*(1-2*u):.321*cos(phase);
    const rise=u<1?0:.115*sin((u-1)*PI)**2;
    const down=.843+pelvis.elements[13]-rise;
    const flex=Math.acos(clamp((down*down+reachZ*reachZ-.435**2-.401**2)/(2*.435*.401),-1,1));
    const hip=seated?-1.325+.027*s:stride*(Math.atan2(-reachZ,down)-Math.atan2(.401*sin(flex),.435+.401*cos(flex)))+.033*s*k;
    const bend=seated?1.55+s*.09:stride*flex+.175*k*(1+s*.74)+.37*sin(PI*k);
    const thigh=pelvis.clone().multiply(pivot(s*.096,.94,0,hip,seated?s*.117:0,.016*s));
    const shin=thigh.clone().multiply(pivot(s*.096,.505,0,bend));
    const foot=shin.clone().multiply(pivot(s*.096,.104,0,-hip-bend+.28*stride*Math.max(0,-sin(phase))+.93*k,s*.076));
    const swing=.329*cos(phase)*stride;
    if(seated){
      const [upper,fore,mug]=reach(back,s,s>0?drink:0);
      if(s>0)cup=mug;
      out.push(thigh,shin,foot,upper,fore);
      continue;
    }
    const arm=swing+.142-.211*k-.37*sin(PI*k);
    const elbow=-.245-.12*stride*(1-cos(phase))+.22*k-.18*sin(PI*k);
    const upper=back.clone().multiply(pivot(s*.186,1.405,0,arm,0,s*(.076+(.96+.099*s)*k)));
    const fore=upper.clone().multiply(pivot(s*.218,1.105,0,elbow,-s*.14));
    out.push(thigh,shin,foot,upper,fore);
  }
  out.push(cup);
  return out;
}
let atlas;
function motionMap(){
  if(atlas)return atlas;
  const data=new Uint16Array(rows*bones*12);
  for(const clip of [walk,sit,fall])for(let j=0;j<=frames;j++){
    pose(clip,j/frames).forEach((m,b)=>{
      const mat=m.transpose().elements;
      for(let l=0;l<12;l++)data[((clip+j)*bones+b)*12+l]=T.DataUtils.toHalfFloat(mat[l]);
    });
  }
  atlas=new T.DataTexture(data,bones*3,rows,T.RGBAFormat,T.HalfFloatType);
  atlas.magFilter=atlas.minFilter=T.LinearFilter;atlas.needsUpdate=true;
  return atlas;
}
// The normal prepass also renders non-animated instances (clipRow defaults to 0).
export function animatePeople(mat,paint=false){
  mat.onBeforeCompile=shader=>{
    shader.uniforms.jointMap={value:motionMap()};
    shader.vertexShader=`
      #ifdef USE_INSTANCING
      attribute vec3 joints;
      attribute float clipRow;
      uniform sampler2D jointMap;
      mat4 joint(float id){
        vec2 uvBone=vec2((id*3.+.5)/${bones*3}.,(clipRow+.5)/${rows}.);
        vec2 dx=vec2(1./${bones*3}.,0.);
        return transpose(mat4(texture2D(jointMap,uvBone),texture2D(jointMap,uvBone+dx),
          texture2D(jointMap,uvBone+2.*dx),vec4(0.,0.,0.,1.)));
      }
      #endif
    `+shader.vertexShader.replace('void main() {',`void main() {
      mat4 deform=mat4(1.);
      #ifdef USE_INSTANCING
      if(clipRow>.5){
        deform=joint(joints.x);
        if(joints.z>0.)deform=deform*(1.-joints.z)+joint(joints.y)*joints.z;
      }
      #endif
    `).replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\n objectNormal=mat3(deform)*objectNormal;')
      .replace('#include <begin_vertex>','#include <begin_vertex>\n transformed=(deform*vec4(transformed,1.)).xyz;');
    if(paint){
      shader.vertexShader='varying vec3 fabric;\n'+shader.vertexShader.replace('#include <color_vertex>',`
        vColor=color*mix(vec3(1.),instanceColor,uv.x);
        fabric=vec3(position.y,position.x+position.z,uv.x);
      `);
      shader.fragmentShader='varying vec3 fabric;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
        #include <color_fragment>
        if(fabric.z>.5){
          float crease=sin(84.*fabric.x+sin(fabric.y*29.)*1.7);
          float weave=cos(fabric.x*610.)*cos(fabric.y*720.);
          diffuseColor.rgb*=.947+.065*crease*smoothstep(.015,.095,abs(fabric.x-1.32))+.036*weave;
        }
      `);
    }
  };
  mat.customProgramCacheKey=()=>paint?'people-color':'people-depth-normal';
  return mat;
}

function body(style,near,seated){
  const b=new Batch(),weights=[],female=style%2===1;
  const skin=[0xc08462,0xe2aa85,0x915b41,0xd39569][style];
  const hair=[0x352926,0x4c2d22,0x211e1c,0x8a5431][style];
  const denim=[0x314157,0x434746,0x877965,0x445a6d][style];
  const white=0xffffff;
  function bind(start,j,k=j,w=0,shirt=false){
    for(let i=start;i<b.p.length/3;i++){
      weights.push(j,k,w);
      if(shirt)b.uv[i*2]=1;
    }
  }
  // Profiles from hem to collar. Shared vertices keep curved cloth normals continuous.
  function loft(j,col,x,profile,shirt=false,n=near?16:7){
    let prev;
    for(const [y,rx,rz,z=0,tone=1,k=j,w=0] of profile){
      const start=b.p.length/3;
      const tint=color(col).clone().multiplyScalar(tone);
      for(let i=0;i<n;i++){
        const a=tau*i/n,fold=near&&shirt?.0035*sin(a*5+y*7):0;
        b.vertex(x+(rx+fold)*sin(a),y,z+(rz+fold)*cos(a),0,1,0,tint);
        if(prev!==undefined){
          const u=(i+1)%n;
          b.indices.push(prev+i,prev+u,start+i,prev+u,start+u,start+i);
        }
      }
      bind(start,j,k,w,shirt);
      prev=start;
    }
    const base=prev-n*(profile.length-1);
    for(let i=1;i<n-1;i++)b.indices.push(base,base+i+1,base+i,prev,prev+i,prev+i+1);
  }
  function oval(j,col,x,y,z,rx,ry,rz,rot=0,shirt=false){
    const start=b.p.length/3;
    b.add(near?round:small,col,x,y,z,rx,ry,rz,rot);
    bind(start,j,j,0,shirt);
  }
  const width=female?.172:.197;
  loft(0,denim,0,[[.845,.128,.075],[.91,.17,.119],[.98,.159,.114],[1.027,.155,.107]]);
  const torso=[[.937,.184,.128,0,.57],[.956,.184,.132,0,.94],[.968,.178,.126,0,.8],
    [1.026,.177,.126,.003],[1.059,.167,.114,.004,.85],[1.11,female?.143:.164,.112,.006],
    [1.209,width*.88,.115,.004],[1.306,width,.131,female?.022:.012],[1.39,width+.009,.119],
    [1.429,width+.011,.104],[1.46,.166,.093,-.005],[1.488,.088,.075,0,.79],[1.502,.076,.069,0,.47]];
  loft(1,white,0,near?torso:torso.filter((_,i)=>[0,3,5,7,9,12].includes(i)),true,near?24:8);
  if(near){
    loft(1,white,0,[[1.468,.103,.09,0,.69],[1.5,.085,.077,0,1.1],[1.513,.08,.07,0,.93]],true);
    if(style>=2){
      // Bound placket, turned collar and an undershirt.
      const first=b.p.length/3;
      b.quad([-.054,1.487,.074],[0,1.318,.159],[.054,1.487,.074],[0,1.48,.096],0xd7d4c9);
      for(const d of [-1,1]){
        const t=d*.075;
        b.quad([0,1.32,.16],[t,1.401,.119],[t,1.498,.062],[d*.045,1.48,.097],0x474347);
      }
      for(const [y,z,end,r] of [[.95,.136,1.079,.121],[1.079,.121,1.209,.126],[1.209,.126,1.32,.159]])
        b.rod(0x453c39,[0,y,z],[0,end,r],.006,.006,5);
      bind(first,1);
    }
    if(style===3){
      const first=b.p.length/3;
      b.rod(0x573b2d,[.151,1.449,.072],[-.147,.963,.093],.019,.019,6);
      b.rod(0x573b2d,[.151,1.449,-.059],[-.147,.963,-.101],.019,.019,6);
      bind(first,1);
      oval(0,0x613f2e,-.18,.952,0,.056,.128,.123);
    }
  }
  loft(1,skin,0,[[1.452,.062,.065],[1.512,.057,.056,.001,.73,2,.35],[1.56,.061,.063,.011,.74,2,1]]);
  const top=female?1.738:1.758;
  if(near){
    const {p,i}=models.heads[+female],start=b.p.length/3;
    for(let a=0;a<p.length;a+=3){
      const x=p[a]*.0001,y=p[a+1]*.0001,z=p[a+2]*.0001;
      const lip=Math.abs(y+(female?.161:.177))<.006&&Math.abs(x)<.024&&z>.085;
      const beard=style===0&&z>.032&&-y>.147+.018*cos(50*x)&&!lip;
      const socket=Math.abs(y+.107)<.013&&Math.abs(Math.abs(x)-.032)<.023&&z>.062;
      const c=color(lip?0x994e41:beard?0x52352b:skin).clone().multiplyScalar(socket?.65:y<-.19?.79:1);
      b.vertex(x,top+y,z+.023,0,1,0,c);
    }
    for(const idx of i)b.indices.push(start+idx);
    bind(start,2);
    for(const s of [-1,1]){
      const eye=top-(female?.105:.11),z=female?.104:.114;
      oval(2,0xa98c73,s*.032,eye,z,.013,.004,.007);
      oval(2,0x281e1a,s*.032,eye,z+.006,.005,.005,.003);
      oval(2,hair,s*.033,eye+.015,z+.002,.021,.003,.004);
    }
  }else oval(2,skin,0,top-.125,.036,.079,.115,.091);
  // Swept hairline, longer at the nape and temples.
  const n=near?28:9,m=near?9:4,start=b.p.length/3;
  for(let j=0;j<=m;j++)for(let i=0;i<n;i++){
    const a=tau*i/n,r=(j+.03)/(m+.03),f=cos(a),cut=.87+.83*(1-f)+.12*sin(3*a);
    const v=r*(style===2?cut-.132:cut)+.076*r*sin(5*a);
    const h=near?.0039*cos(13*a+v*2)+.002*sin(a*21-v*3):0;
    const c=color(hair).clone().multiplyScalar(.78+.31*sin(7*a+v)+.33*sin(v));
    b.vertex((.086+h)*sin(v)*sin(a),top-.1+(.12+h)*cos(v),.022+(.12+h)*sin(v)*f,0,1,0,c);
    const l=start+j*n+i,u=start+j*n+(i+1)%n;
    if(j)b.indices.push(l-n,l,u,u,u-n,l-n);
  }
  bind(start,2);
  if(near){
    for(const d of [-1,1]){
      oval(2,hair,.066*d,top-.092,.06,.012,.044,.023,-.25);
      if(female)oval(2,0xe2c69a,d*.079,top-.135,.025,.006,.009,.006);
    }
    if(style===0||style===3)for(let i=0;i<7;i++)
      oval(2,hair,-.045+i*.013,top-.038+.009*sin(i),.085,.023,.04,.053,-.41);
  }
  if(style===1){
    oval(2,hair,0,top-.105,-.088,.063,.068,.056);
    oval(2,hair,0,top-.203,-.101,.047,.119,.041,.13);
  }
  if(style===3){
    oval(2,hair,0,top-.169,-.046,.093,.156,.069,.23);
    for(const s of [-1,1])oval(2,hair,s*.072,top-.161,.013,.026,.129,.059,.15);
  }
  for(const s of [-1,1]){
    const j=s<0?3:8,x=s*.096;
    const legs=[[.086,.057,.061,0,.63],[.112,.066,.074,0,.95],[.128,.06,.067,0,.77],
      [.186,.056,.061],[.338,.072,.078,-.012],[.445,.066,.074,0,.83],[.49,.071,.079,0,.86,j,.31],
      [.521,.072,.082,0,1,j,.71],[.559,.073,.082,.002,.88,j,1],[.738,.092,.105,0,1,j,1],
      [.87,.098,.117,0,.95,j,1],[.95,.09,.102,0,.8,j,1]];
    loft(j+1,denim,x,near?legs:legs.filter((_,i)=>[0,4,6,7,9,11].includes(i)),false,near?13:6);
    oval(j+2,style===0?0x603e2b:0x303338,x,.078,.056,.06,.066,.139,-.16);
    oval(j+2,0xd3cec2,x,.034,.061,.062,.024,.145);
    const u=s*(female?.192:.206),arm=j+3,fore=j+4;
    const long=style>=2;
    loft(fore,long?white:skin,u,[[.834,.032,.034],[.909,.036,.04],[1.025,.049,.052],
      [1.091,.041,.046,0,.84,arm,.32],[1.126,.047,.051,0,.94,arm,.79],[1.23,.056,.058,0,1,arm,1]],long,near?11:6);
    const shoulder=b.p.length/3;
    loft(arm,white,u,[[long?1.099:1.193,.054,.061,0,.79],[long?1.121:1.208,.057,.063],
      [1.297,.062,.07],[1.38,.069,.082],[1.421,.069,.077],[1.453,.056,.057],[1.465,.028,.032]],true,near?12:6);
    // Ease the sleeve cap into the shoulder line and share rotation with the spine.
    for(let i=shoulder;i<b.p.length/3;i++){
      const k=Math.max(0,(b.p[3*i+1]-1.38)/.085);
      b.p[3*i]-=s*k*k*.061;
      weights[i*3+1]=1;weights[i*3+2]=k*.85;
    }
    if(near)oval(arm,long?white:skin,u,1.105,0,.05,.055,.052,0,long);
    if(near)for(let j=0;j<4;j++)oval(fore,skin,u,.75,.034-j*.016,.014,.036,.01,-.3);
    oval(fore,skin,u,.8,.009,.028,.063,.041);
    if(near){
      oval(fore,skin,u-s*.018,.794,.041,.017,.042,.016,-.39);
      if(style===1||style===2)loft(fore,0x302d29,u,[[.851,.039,.039],[.874,.04,.04]]);
    }
    if(seated&&s===1){
      // Cup is a child of the grasping hand. Its tilt follows the sip.
      const start=b.p.length/3;
      b.cyl(style%2?0x79452a:0xf7eee0,0,0,0,.039,.091,.051,14);
      b.cyl(0x482217,0,.046,0,.044,.004,.044,14);
      bind(start,13);
    }
  }
  const geo=b.geometry();geo.computeVertexNormals();
  geo.setAttribute('joints',new T.Float32BufferAttribute(weights,3));
  return geo;
}
const round=new T.SphereGeometry(1,10,7),small=new T.SphereGeometry(1,6,4);
export function actors(scene,seated=false){
  const mat=animatePeople(physical({vertexColors:true,roughness:.87,side:T.DoubleSide}),true);
  const depth=animatePeople(new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide}));
  const groups=Array.from({length:8},(_,i)=>{
    const geo=body(i%4,i<4,seated),count=128;
    geo.setAttribute('clipRow',new T.InstancedBufferAttribute(new Float32Array(count),1).setUsage(T.DynamicDrawUsage));
    const mesh=instances(scene,geo,count,mat);
    mesh.customDepthMaterial=depth;mesh.castShadow=i<4;
    mesh.name=seated?'Kafe':'Yaya';
    return mesh;
  });
  return {
    reset(){for(const m of groups)m.reset()},
    put(style,distance,phase,x,y,z,yaw,scale,col,pitch=0){
      const mesh=groups[style+(distance>21?4:0)];
      if(mesh.count>=mesh.instanceMatrix.count)return;
      const sample=seated?sit:walk;
      const row=pitch>0?fall+frames*Math.min(1,pitch/1.55):sample+frames*(phase-Math.floor(phase));
      mesh.geometry.attributes.clipRow.setX(mesh.count,row);
      mesh.put(x,y,z,yaw,scale,col,pitch);
    },
    flush(){for(const m of groups){m.flush();if(m.count)m.geometry.attributes.clipRow.needsUpdate=true}}
  };
}
