import {animatePeople} from './people.js';
import {T} from './kit.js';
import {EffectComposer,RenderPass,NormalPass,EffectPass,SSAOEffect,SMAAEffect,
  LUT3DEffect,LookupTexture,ToneMappingEffect,ToneMappingMode,BloomEffect,
  Effect,EffectAttribute,BlendFunction} from 'postprocessing';

export function finish(renderer,scene,cam){
  renderer.toneMapping=T.NoToneMapping;
  const composer=new EffectComposer(renderer,{frameBufferType:T.HalfFloatType});
  composer.addPass(new RenderPass(scene,cam));
  const normals=new NormalPass(scene,cam,{resolutionScale:.5});
  animatePeople(normals.renderPass.overrideMaterial);
  composer.addPass(normals);
  const ao=new SSAOEffect(cam,normals.texture,{resolutionScale:.5,samples:7,rings:3,
    radius:.082,intensity:1.35,bias:.03,worldDistanceThreshold:65,worldDistanceFalloff:20,
    worldProximityThreshold:1.45,worldProximityFalloff:.55});
  const lut=LookupTexture.createNeutral(17),data=lut.image.data;
  // Cooler skylight in shade, neutral whites, slight warm shoulder.
  for(let i=0;i<data.length;i+=4){
    const y=.213*data[i]+.715*data[i+1]+.072*data[i+2];
    const warm=clamp((data[i]-data[i+2])*.97,0,1);
    for(let k=0;k<3;k++)data[i+k]=clamp((data[i+k]-.48)*1.032+.48+
      (y-data[i+k])*(.063+.17*warm)+(.5-y)*[-.019,.003,.041][k],0,1);
  }
  lut.convertToUint8();
  const bloom=new BloomEffect({intensity:.115,mipmapBlur:true,levels:4,luminanceThreshold:.94,luminanceSmoothing:.32});
  composer.addPass(new EffectPass(cam,ao,bloom,new ToneMappingEffect({mode:ToneMappingMode.ACES_FILMIC}),new LUT3DEffect(lut)));
  const speed=new T.Uniform(0);
  const blur=new Effect('Hız',`
    uniform float velocity;
    void mainImage(const in vec4 src,const in vec2 uv,out vec4 dst){
      vec2 v=uv-vec2(.5,.55);
      vec2 stepUV=v*velocity*smoothstep(.19,.57,length(v));
      dst=src*.42+.29*(texture2D(inputBuffer,uv-stepUV)+texture2D(inputBuffer,uv+stepUV));
    }`,{blendFunction:BlendFunction.SRC,attributes:EffectAttribute.CONVOLUTION,uniforms:new Map([['velocity',speed]])});
  const motion=new EffectPass(cam,blur);composer.addPass(motion);
  const film=new Effect('Film',`
    void mainImage(const in vec4 src,const in vec2 uv,out vec4 dst){
      vec2 r=uv-.5;
      float edge=smoothstep(.065,.50,dot(r,r));
      float grain=fract(52.982*fract(dot(gl_FragCoord.xy+floor(time*24.),
                        vec2(.06711056,.00583715))))-.5;
      dst=vec4(src.rgb*(1.-.105*edge)+grain*.014*sqrt(max(src.rgb,vec3(.008))),src.a);
    }`,{blendFunction:BlendFunction.SRC});
  composer.addPass(new EffectPass(cam,new SMAAEffect(),film));
  return {resize(){composer.setSize()},draw(v,dt){
    motion.enabled=v>11;speed.value=clamp((v-11)*.00053,0,.005);
    composer.render(dt);
  }};
}
