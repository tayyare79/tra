import {maps,illuminate} from './assets.js';
import {T,Batch,night,time} from './kit.js';

const shared=`
uniform float dusk,clock,azimuth;
uniform sampler2D panorama,waves;
vec3 panoramaColor(vec3 d){
 float u=fract(atan(d.z,d.x)/6.2831853+azimuth);
 float v=.5+asin(clamp(d.y,0.,1.))/3.141593;
 vec3 c=texture2D(panorama,vec2(u,v)).rgb;
 return pow(c/(.74+c),vec3(.4545));
}
varying vec3 world;
float hash(vec2 p){
  vec3 p3=fract(vec3(p.xyx)*.1031);
  p3+=dot(p3,p3.yzx+33.33);
  return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p){
  vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
#define sun normalize(vec3(-.92,.176,.4))
#define horizon mix(vec3(1.56,1.43,1.38),vec3(.095,.17,.245),dusk)
`;
const vertexShader=`
varying vec3 world;
void main(){
 world=(modelMatrix*vec4(position,1.)).xyz;
 gl_Position=projectionMatrix*viewMatrix*vec4(world,1.);
}`;
// Sky and gulf are painted in display space, sharing a single sun vector.
const sky=shared+`
void main(){
  vec3 d=normalize(world-cameraPosition);
  float h=max(d.y,0.),r=length(d-sun);
  vec3 high=mix(vec3(.132,.316,.658),vec3(.009,.022,.056),dusk);
  vec3 sky=mix(horizon,high,1.-exp(-h*8.3));
  sky+=vec3(1.11,.361,.105)*exp(-r*3.)*(1.-dusk);
  vec2 p=d.xz/(h+.065)*vec2(1.6,3.8)+vec2(clock*.005,1.);
  float clouds=noise(p)*.58+.27*noise(p*2.5)+.15*noise(p*6.);
  sky=mix(sky,mix(vec3(.94,.733,.656),vec3(.16,.23,.29),dusk),smoothstep(.54,.89,clouds)*smoothstep(.01,.1,h)*.67);
  sky+=vec3(1.,.66,.2)*(.25*exp(-r*13.))*(1.-dusk);
  sky=mix(sky,panoramaColor(d)*vec3(1.14,.985,.93),.29*(1.-dusk));
  sky=mix(sky,sky*vec3(1.,1.,1.02),exp(-h*3.)*(1.-dusk));
  sky+=vec3(1.,.6,.25)*(.26*exp(-r*14.)+1.-smoothstep(.012,.014,r))*(1.-dusk);
  vec2 star=d.xy*440.;
  sky+=dusk*smoothstep(.11,.38,h)*step(.997,hash(floor(star)))*(1.-smoothstep(.04,.37,length(fract(star)-.5)));
  float moon=length(d-normalize(vec3(-.93,.25,.36)));
  sky+=dusk*vec3(.85,.91,1.)*(.15*exp(-10.*moon)+1.-smoothstep(.024,.026,moon));
  for(int i=0;i<3;i++){
    float k=float(i);
    vec2 a=d.xz*8.+k*21.;
    float peak=(.012+.054*noise(a)+.02*noise(a*2.6)+.013*noise(a*7.)+.004*noise(a*23.)+.0018*noise(a*80.))*(1.-k*.25);
    vec3 ridge=mix(vec3(.61,.733,.87)-k*vec3(.071,.079,.085),vec3(.043,.08,.12)-k*.012,dusk);
    float valley=exp(-h*39.);
    float sunMist=exp(-r*2.7);
    ridge*=1.-.093*noise(a*9.+h*33.)-.047*noise(a*27.);
    ridge=mix(ridge,vec3(.99,.837,.754)+sunMist*vec3(.46,.128,.039),
              (1.-dusk)*(.33-.113*k+.29*valley));
    ridge+=dusk*step(.93,hash(floor(d.xy*vec2(740.,950.))))*(1.-smoothstep(.0,.026,h))*vec3(.9,.65,.35);
    sky=mix(sky,ridge,1.-smoothstep(peak*.97-.0015,peak*.97+.0015,d.y));
  }
  gl_FragColor=vec4(sky+(hash(gl_FragCoord.xy)-.5)/255.,1.);
}`;
const water=shared+`
uniform sampler2D mirrored;
uniform mat4 mirrorVP;
void main(){
  vec3 d=normalize(world-cameraPosition);
  vec2 p=world.xz;
  float t=clock*.023;
  vec2 m=(texture2D(waves,p/9.+vec2(t,t*.7)).xy+texture2D(waves,p.yx/18.-vec2(t*.55,t)).yx-1.);
  float wave=m.y;
  vec3 n=normalize(vec3(m.x*.28,1.,m.y*.33));
  vec3 ref=reflect(d,n);
  float highlight=length(ref-mix(sun,normalize(vec3(-.93,.25,.36)),dusk));
  float f=pow(1.-clamp(-d.y,0.,1.),4.);
  vec3 base=mix(vec3(.025,.255,.33),vec3(.012,.065,.102),dusk);
  vec3 reflected=mix(vec3(.58,.73,.78),vec3(.086,.17,.24),dusk);
  reflected=mix(reflected,panoramaColor(ref),.92*(1.-dusk));
  float depth=dot(refract(d,n,.75),vec3(.3,-1.,.25));
  vec3 c=mix(base*(.82+depth*.32),reflected,.13+.76*f+wave*.17);
  c=mix(c,mix(vec3(.36,.65,.97),horizon,dusk),.39*exp(-abs(ref.y)*6.));
  c+=mix(vec3(1.,.57,.18),vec3(.6,.8,1.),dusk)*(.63*exp(-highlight*6.)+1.3*exp(-highlight*27.));
  c=mix(c,mix(vec3(.35,.59,.93),horizon,dusk),.38*(1.-smoothstep(.0,.019,-d.y)));
  vec4 screen=mirrorVP*vec4(world,1.);
  vec2 q=.5+screen.xy/screen.w*.5;
  vec4 reflectance=texture2D(mirrored,q+m*vec2(.012,.043));
  c=mix(c,pow(reflectance.rgb,vec3(.4545))*vec3(.74,.84,.88),reflectance.a*.84);
  gl_FragColor=vec4(c,1.);
}`;

export function atmosphere(scene,g,renderer){
  const mirror=new T.PerspectiveCamera(),vp=new T.Matrix4();
  const rt=new T.WebGLRenderTarget(512,288);
  const direction=new T.Vector3(),tintBefore=new T.Color();
  let stamp=-1,previous=new T.Vector3();
  function reflect(cam){
    if(!renderer)return;
    if(time.value-stamp<.052&&previous.distanceTo(cam.position)<1)return;
    stamp=time.value;previous.copy(cam.position);
    mirror.copy(cam);mirror.layers.set(1);mirror.position.y=.01-cam.position.y;
    cam.getWorldDirection(direction);direction.y*=-1;
    mirror.up.set(0,-1,0);mirror.lookAt(direction.add(mirror.position));mirror.updateMatrixWorld();
    vp.multiplyMatrices(mirror.projectionMatrix,mirror.matrixWorldInverse);
    const alpha=renderer.getClearAlpha(),shadows=renderer.shadowMap.autoUpdate;
    renderer.getClearColor(tintBefore);
    const needed=renderer.shadowMap.needsUpdate;renderer.shadowMap.needsUpdate=renderer.shadowMap.autoUpdate=false;
    renderer.setClearColor(0,0);renderer.setRenderTarget(rt);
    renderer.render(scene,mirror);renderer.setRenderTarget(null);
    renderer.setClearColor(tintBefore,alpha);renderer.shadowMap.autoUpdate=shadows;renderer.shadowMap.needsUpdate=needed;
  }
  scene.environment=maps.sky;
  const make=fragmentShader=>new T.ShaderMaterial({vertexShader,fragmentShader,side:T.DoubleSide,uniforms:{dusk:night,clock:time,panorama:{value:maps.sky},waves:{value:maps["wave_n.png"]},azimuth:{value:maps.sun-Math.atan2(.4,-.92)/(2*Math.PI)}}});
  const dome=new T.Mesh(new T.SphereGeometry(1600,40,24),make(sky));
  dome.material.depthWrite=false;dome.renderOrder=10;scene.add(dome);
  const bay=new Batch();bay.polygon(g.sea,.005,0xffffff);
  const ocean=bay.mesh(make(water),false);ocean.material.uniforms.mirrorVP={value:vp};
  ocean.material.uniforms.mirrored={value:rt.texture};
  ocean.receiveShadow=false;scene.add(ocean);
  // Compress the far shore radially so the coastline and its haze stay within the depth range.
  const skyline=new Batch(),rng=randomSequence(88);
  for(const {xy} of g.detail.opposite){
    for(let i=1;i<xy.length;i++){
      const [x,z]=xy[i-1],[u,v]=xy[i],len=Math.hypot(x-u,z-v);
      if(z> -2400||x>2300||x< -9000||len>1300)continue;
      const angle=Math.atan2(v-z,u-x);
      for(let j=0;j<len;j+=18){
        const px=x+Math.cos(angle)*j,pz=z+Math.sin(angle)*j;
        const slope=12+8*Math.cos(.0021*px)+8*Math.sin(.003*pz);
        for(let layer=0;layer<2;layer++){
          const w=12+16*rng(),h=8+Math.floor(rng()*6)*3.2+layer*(slope+17*rng())+(rng()>.982?34:0);
          const xx=px+layer*(rng()-.5)*70,zz=pz-layer*89;
          const c=[0xe4d2c3,0xf3e5db,0xb8babc,0xaaa6a4][Math.floor(rng()*4)];
          skyline.box(c,xx,h*.5,zz,w,h,17,0,-angle);
          skyline.box(0xb5aea8,xx,h+.93,zz,w*.52,2.24,10,0,-angle);
          if(!layer&&rng()<.39)skyline.rock(0x698076,xx,4,zz+11,11,6+rng()*6,7);
        }
      }
    }
  }
  const far=skyline.mesh(new T.ShaderMaterial({vertexColors:true,uniforms:{dusk:night},
    vertexShader:`varying vec3 tint,pos;varying float haze;
    void main(){
      vec3 delta=position-cameraPosition;float d=length(delta);
      haze=smoothstep(1900.,7900.,d);pos=position;
      tint=color*(.86+.14*normal.x);
      gl_Position=projectionMatrix*viewMatrix*vec4(cameraPosition+delta*min(1.,1200./d),1.);
    }`,
    fragmentShader:`varying vec3 tint,pos;varying float haze;uniform float dusk;
    void main(){
      vec2 f=vec2((pos.x+pos.z)*.24,pos.y*.31);
      float w=step(.54,fract(f.y))*step(.28,fract(f.x));
      float light=step(.74,fract(sin(dot(floor(f),vec2(17.31,91.23)))*6342.));
      vec3 mist=mix(vec3(.821,.783,.77),vec3(.05,.085,.139),dusk);
      vec3 face=mix(tint*(1.-.27*w),tint*.08+w*light*vec3(.94,.53,.22),dusk);
      gl_FragColor=vec4(mix(face,mist,.38+.42*haze+.15*exp(-pos.y*.066)),1.);
    }`}),false);
  far.frustumCulled=false;
  scene.add(far);
  const sun=new T.DirectionalLight(),ambient=new T.HemisphereLight(0xfff7f2,0xc3aa95);
  sun.castShadow=true;
  Object.assign(sun.shadow.camera,{left:-57,right:57,top:57,bottom:-57,near:2,far:330});
  sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00018;sun.shadow.normalBias=.036;
  sun.layers.enable(1);ambient.layers.enable(1);scene.add(sun,sun.target,ambient);
  scene.fog=new T.FogExp2(0xffceae,.0037);
  const tint=(a,b)=>new T.Color(a).lerp(new T.Color(b),night.value);
  return (cam,p)=>{
    dome.position.copy(cam.position);
    const k=night.value;
    illuminate(k);
    ambient.color.copy(tint(0xbddeff,0x9ebee9));ambient.groundColor.copy(tint(0xbfc6d5,0x586885));
    ambient.intensity=1.79-k*1.05;
    sun.color.copy(tint(0xffd29e,0x9dbce6));sun.intensity=3.12-2.5*k;
    const x=Math.round(p.x*4)/4,z=Math.round(p.y*4)/4;
    sun.position.set(x-131,62,z+57);sun.target.position.set(x,0,z);
    scene.fog.color.copy(tint(0xdaccc1,0x1b3046));scene.fog.density=.0034+k*.0013;
    if(cam.position.x<580&&cam.position.x+.65*cam.position.z<90)reflect(cam);
  };
}
