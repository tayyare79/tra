import {T,Batch} from './kit.js';
// Detailed street LOD. Lofts are defined by cross-sections measured from the centre
// of each axle pair. UV.x selects the instanced paint, UV.y selects polished glass.
export function coachwork(kind){
  const b=new Batch(),pickup=kind==='pickup',van=kind==='van',short=kind==='compact',suv=kind==='suv';
  const [len,width]=sizes[kind],L=len/2,W=width/2;
  const h=pickup?1.81:van?2.51:suv?1.73:short?1.51:1.46,belt=pickup?1.12:van?1.07:suv?1.04:.924;
  const paint=0xffffff,black=0x151a22,window=0x193041,chrome=0x9da6ad;
  function loft(slices,profile,col,variable=false,glass=false){
    const n=profile.length,base=b.p.length/3;
    for(const [z,w,low,top] of slices)for(const [x,y] of profile)
      b.vertex(x*w,low+(top-low)*y,z,0,1,0,col,+variable,+glass);
    for(let i=0;i<slices.length-1;i++)for(let j=0;j<n;j++){
      const a=base+i*n+j,c=base+i*n+(j+1)%n;
      b.indices.push(a,c,a+n,c,c+n,a+n);
    }
    const end=base+(slices.length-1)*n;
    for(let j=1;j<n-1;j++)b.indices.push(base,base+j+1,base+j,end,end+j,end+j+1);
  }
  const side=[[0,0],[.78,0],[.94,.035],[.992,.12],[1,.37],[.992,.64],[.978,.77],[.937,.907],[.82,.985],[.51,1]];
  const section=side.concat([[0,1.015]],side.slice(1).reverse().map(([x,y])=>[-x,y]));
  loft([[-L,.71*W,.26,belt-.09],[-L+.075,.89*W,.21,belt-.028],[-L+.21,.979*W,.18,belt],
    [-L+.53,W,.176,belt+.015],[0,W,.161,belt],[L-.79,W,.166,belt-.026],
    [L-.34,.97*W,.174,belt-.091],[L-.116,.91*W,.196,belt-.16],[L,.72*W,.226,belt-.209]],section,paint,true);
  const rear=pickup?-.79:van?-L+.072:short||suv?-L+.18:-L+.52,front=van?L-.54:L-1.07;
  const roofEnd=pickup?rear+.12:van?rear+.085:short||suv?rear+.265:rear+.814,roofFront=front-(van?.51:.76);
  const windows=[[rear,.862*W,belt-.137,belt+.043],[rear+.076,.894*W,belt-.09,belt+.126],
    [roofEnd,.872*W,belt-.07,h-.108],[(roofEnd+roofFront)*.5,.91*W,belt-.064,h-.05],
    [roofFront,.897*W,belt-.07,h-.109],[front-.08,.882*W,belt-.1,belt+.063],[front,.85*W,belt-.1,belt-.011]];
  loft(windows,[[0,0],[1,0],[.98,.31],[.902,.812],[.8,.977],[.61,1],[-.61,1],[-.8,.977],[-.902,.812],[-.98,.31],[-1,0]],window,false,true);
  loft([[roofEnd-.006,.65*W,h-.13,h-.088],[roofEnd+.092,.745*W,h-.106,h-.043],[(roofEnd+roofFront)/2,.77*W,h-.067,h],
    [roofFront-.091,.747*W,h-.103,h-.046],[roofFront+.025,.66*W,h-.136,h-.083]],section,paint,true);
  const colored=(fn)=>{const start=b.uv.length;fn();for(let i=start;i<b.uv.length;i+=2)b.uv[i]=1};
  for(const s of [-1,1]){
    const x=s*W;
    const pillars=[[rear,roofEnd,van?.155:.094],[(rear+front)*.5,(roofEnd+roofFront)*.5,.063],[front,roofFront,.048]];
    for(const [a,z,r] of pillars)colored(()=>b.rod(paint,[x*.86,belt-.018,a],[x*.726,h-.113,z],r,r*.91));
    b.rod(chrome,[x*.89,belt-.015,rear],[x*.89,belt-.035,front],.014);
    for(const z of [(rear+front)*.5,rear+.48]){
      b.box(black,x*1.005,belt*.72,z+.26,.022,.052,.219);
      b.box(chrome,x*1.015,belt*.73,z+.25,.031,.027,.204);
      b.rod(0x3e3c3c,[x*1.006,.29,z+.09],[x*1.005,belt*.86,z],.009,.009,4);
    }
    b.box(black,x*.984,.225,0,.04,.081,len*.68);
    b.rod(black,[x*.81,belt,front-.27],[x*1.04,belt+.076,front-.26],.038);
    colored(()=>b.oval(paint,x*1.018,belt+.108,front-.285,.146,.066,.091));
    b.oval(black,x*1.023,belt+.106,front-.336,.126,.053,.056);
    for(const z of [-L*.601,L*.608]){
      const r=van?.359:suv?.347:.319;
      for(const [off,radius,d,c] of [[.907,1.07,.157,black],[.974,1,.129,0x1f2022],[1.045,.706,.021,chrome],[1.062,.62,.017,black],[1.083,.18,.02,chrome]])
        b.cyl(c,x*off,r,z,r*radius,d,r*radius,24,0,0,Math.PI/2);
      // Recessed brake rotor, rim flange, paired spokes and five lug nuts.
      b.cyl(0x595b5b,x*1.069,r,z,r*.49,.008,r*.49,20,0,0,Math.PI/2);
      for(const [rad,tube,tint,depth] of [[.84,.011,0x27282b,1.044],[.68,.011,0xc7c9c8,1.064]]){
        b.add(new T.TorusGeometry(r*rad,tube,4,24),tint,x*depth,r,z,1,1,1,0,Math.PI/2);
      }
      for(let j=0;j<5;j++){
        const a=j*Math.PI*.4;
        const polar=(a,l,k)=>[x*k,r+Math.cos(a)*r*l,z+Math.sin(a)*r*l];
        for(const d of [-1,1])b.rod(0xb8bdc2,polar(a,.108,1.093),polar(a+.18*d,.675,1.075),.022,.011,5);
        b.cyl(black,...polar(a,.124,1.098),.009,.009,.009,6,0,0,Math.PI/2);
      }
    }
    b.oval(0xe8f1fa,x*.667,belt*.696,L-.061,.23,.068,.077,-.17,-s*.45);
    b.oval(0x931212,x*.692,belt*.791,-L+.019,.202,.075,.085,0,s*.201);
    if(van){
      colored(()=>{
        b.box(paint,x*.779,h-.191,-.47,.143,.26,len-1.16);
        b.box(paint,x*.893,1.16,-.34,.108,.268,len-.94);
        b.box(paint,x*.833,1.65,1.06,.13,1.36,.144);
        b.box(paint,x*.828,1.67,-2.61,.16,1.37,.238);
      });
      for(const z of [-1.76,-.75,.3])b.rod(black,[x*.928,1.26,z],[x*.814,2.3,z],.029);
      b.box(black,x*.999,.47,0,.035,.204,len-.23);
      b.box(black,x*.999,.95,.04,.019,.063,len-.29);
      for(let i=0;i<23;i++)b.box(i%2?0x363840:0xc33738,x*.942,1.32,i*.156-2.38,.023,.077,.155);
      b.box(black,x*.913,belt+.22,-.36,.05,.064,len-.93);
      b.box(0xd3312c,x*.808,1.14,-L+.012,.111,.735,.07);
      b.box(black,x*.894,.52,0,.059,.179,len-.73);
    }
  }
  if(kind==='taxi'){
    b.box(black,0,h+.035,0,.62,.066,.24);
    b.box(0xffbf0a,0,h+.14,0,.55,.167,.21);
    for(const s of [-1,1])for(let i=0;i<15;i++)
      b.box(black,W*s,.62+(i%2)*.05,(i-7)*.136,.024,.052,.139);
  }
  if(pickup){
    b.box(black,0,belt+.022,-1.66,width*.87,.065,1.62);
    for(const s of [-1,1]){
      colored(()=>b.box(paint,s*W*.89,belt+.126,-1.66,.13,.26,1.73));
      b.box(black,s*W*.89,belt+.266,-1.66,.15,.036,1.73);
      b.rod(chrome,[s*.69,1.22,-1.35],[s*.62,1.73,-.82],.042);
      for(let i=1;i<6;i++)b.box(0x34373a,s*i*.137,belt+.065,-1.66,.047,.025,1.55);
    }
    b.rod(chrome,[-.62,1.73,-.82],[.62,1.73,-.82],.042);
    colored(()=>b.box(paint,0,1.16,-L+.059,width*.88,.44,.1));
    b.box(black,0,1.23,-L,.28,.066,.038);
  }
  if(van){
    b.box(0xe2e2db,0,1.55,-L+.022,1.61,1.526,.106);
    const start=b.uv.length;
    for(const s of [-1,1])b.box(window,s*.37,1.81,-L-.043,.68,.63,.065);
    for(let i=start+1;i<b.uv.length;i+=2)b.uv[i]=1;
    b.box(black,0,.49,-L-.012,1.86,.28,.14);
  }
  b.box(black,0,.398,L-.015,width*.63,.205,.082);
  for(let j=0;j<3;j++)b.box(0x595d61,0,.32+j*.049,L+.027,width*.59,.014,.022);
  for(const s of [-1,1]){
    b.box(0xe2dfd9,0,.445,s*(L+.045),.514,.135,.028);
    b.box(0x264279,-.23,.445,s*(L+.062),.043,.123,.019);
    for(let i=0;i<7;i++)b.box(black,-.157+i*.052,.445,s*(L+.065),.027,.068,.017);
  }
  const geo=b.geometry();geo.computeVertexNormals();return geo;
}
