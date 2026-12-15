import{BufferAttribute as Q,Vector3 as D,Vector2 as Y,Plane as Oe,Line3 as K,Triangle as tt,Sphere as kn,Matrix4 as $,Box3 as L,BackSide as Ln,DoubleSide as Rn,FrontSide as $e,Object3D as Hn,BufferGeometry as _t,Group as qn,LineBasicMaterial as Wn,MeshBasicMaterial as Xn,Ray as On,Mesh as $n,RGBAFormat as Rt,RGFormat as jn,RedFormat as Yn,RGBAIntegerFormat as me,RGIntegerFormat as je,RedIntegerFormat as Zn,DataTexture as ye,NearestFilter as lt,IntType as Ht,UnsignedIntType as Pt,FloatType as Mt,UnsignedByteType as Ye,UnsignedShortType as Kn,ByteType as Ze,ShortType as Gn,Vector4 as xe,Matrix3 as Jn}from"three";const be=0,Ke=1,Ge=2,Qn=0,ti=1,ve=2,qt=1.25,we=1,et=32,Wt=65535,ei=Math.pow(2,-24),ge=Symbol("SKIP_GENERATION");function Je(n){return n.index?n.index.count:n.attributes.position.count}function ut(n){return Je(n)/3}function Qe(n,e=ArrayBuffer){return n>65535?new Uint32Array(new e(4*n)):new Uint16Array(new e(2*n))}function ni(n,e){if(!n.index){const t=n.attributes.position.count,i=e.useSharedArrayBuffer?SharedArrayBuffer:ArrayBuffer,s=Qe(t,i);n.setIndex(new Q(s,1));for(let r=0;r<t;r++)s[r]=r}}function tn(n){const e=ut(n),t=n.drawRange,i=t.start/3,s=(t.start+t.count)/3,r=Math.max(0,i),o=Math.min(e,s)-r;return[{offset:Math.floor(r),count:Math.floor(o)}]}function en(n){if(!n.groups||!n.groups.length)return tn(n);const e=[],t=new Set,i=n.drawRange,s=i.start/3,r=(i.start+i.count)/3;for(const a of n.groups){const c=a.start/3,d=(a.start+a.count)/3;t.add(Math.max(s,c)),t.add(Math.min(r,d))}const o=Array.from(t.values()).sort((a,c)=>a-c);for(let a=0;a<o.length-1;a++){const c=o[a],d=o[a+1];e.push({offset:Math.floor(c),count:Math.floor(d-c)})}return e}function ii(n){if(n.groups.length===0)return!1;const e=ut(n),t=en(n).sort((r,o)=>r.offset-o.offset),i=t[t.length-1];i.count=Math.min(e-i.offset,i.count);let s=0;return t.forEach(({count:r})=>s+=r),e!==s}function Ae(n,e,t,i,s){let r=1/0,o=1/0,a=1/0,c=-1/0,d=-1/0,u=-1/0,f=1/0,l=1/0,p=1/0,b=-1/0,v=-1/0,y=-1/0;for(let m=e*6,h=(e+t)*6;m<h;m+=6){const x=n[m+0],g=n[m+1],w=x-g,A=x+g;w<r&&(r=w),A>c&&(c=A),x<f&&(f=x),x>b&&(b=x);const T=n[m+2],_=n[m+3],B=T-_,M=T+_;B<o&&(o=B),M>d&&(d=M),T<l&&(l=T),T>v&&(v=T);const S=n[m+4],P=n[m+5],I=S-P,F=S+P;I<a&&(a=I),F>u&&(u=F),S<p&&(p=S),S>y&&(y=S)}i[0]=r,i[1]=o,i[2]=a,i[3]=c,i[4]=d,i[5]=u,s[0]=f,s[1]=l,s[2]=p,s[3]=b,s[4]=v,s[5]=y}function si(n,e=null,t=null,i=null){const s=n.attributes.position,r=n.index?n.index.array:null,o=ut(n),a=s.normalized;let c;e===null?(c=new Float32Array(o*6*4),t=0,i=o):(c=e,t=t||0,i=i||o);const d=s.array,u=s.offset||0;let f=3;s.isInterleavedBufferAttribute&&(f=s.data.stride);const l=["getX","getY","getZ"];for(let p=t;p<t+i;p++){const b=p*3,v=p*6;let y=b+0,m=b+1,h=b+2;r&&(y=r[y],m=r[m],h=r[h]),a||(y=y*f+u,m=m*f+u,h=h*f+u);for(let x=0;x<3;x++){let g,w,A;a?(g=s[l[x]](y),w=s[l[x]](m),A=s[l[x]](h)):(g=d[y+x],w=d[m+x],A=d[h+x]);let T=g;w<T&&(T=w),A<T&&(T=A);let _=g;w>_&&(_=w),A>_&&(_=A);const B=(_-T)/2,M=x*2;c[v+M+0]=T+B,c[v+M+1]=B+(Math.abs(T)+B)*ei}}return c}function C(n,e,t){return t.min.x=e[n],t.min.y=e[n+1],t.min.z=e[n+2],t.max.x=e[n+3],t.max.y=e[n+4],t.max.z=e[n+5],t}function Ss(n){n[0]=n[1]=n[2]=1/0,n[3]=n[4]=n[5]=-1/0}function nn(n){let e=-1,t=-1/0;for(let i=0;i<3;i++){const s=n[i+3]-n[i];s>t&&(t=s,e=i)}return e}function sn(n,e){e.set(n)}function on(n,e,t){let i,s;for(let r=0;r<3;r++){const o=r+3;i=n[r],s=e[r],t[r]=i<s?i:s,i=n[o],s=e[o],t[o]=i>s?i:s}}function Xt(n,e,t){for(let i=0;i<3;i++){const s=e[n+2*i],r=e[n+2*i+1],o=s-r,a=s+r;o<t[i]&&(t[i]=o),a>t[i+3]&&(t[i+3]=a)}}function St(n){const e=n[3]-n[0],t=n[4]-n[1],i=n[5]-n[2];return 2*(e*t+t*i+i*e)}const G=32,oi=(n,e)=>n.candidate-e.candidate,nt=new Array(G).fill().map(()=>({count:0,bounds:new Float32Array(6),rightCacheBounds:new Float32Array(6),leftCacheBounds:new Float32Array(6),candidate:0})),Ot=new Float32Array(6);function ri(n,e,t,i,s,r){let o=-1,a=0;if(r===be)o=nn(e),o!==-1&&(a=(e[o]+e[o+3])/2);else if(r===Ke)o=nn(n),o!==-1&&(a=ci(t,i,s,o));else if(r===Ge){const c=St(n);let d=qt*s;const u=i*6,f=(i+s)*6;for(let l=0;l<3;l++){const p=e[l],y=(e[l+3]-p)/G;if(s<G/4){const m=[...nt];m.length=s;let h=0;for(let g=u;g<f;g+=6,h++){const w=m[h];w.candidate=t[g+2*l],w.count=0;const{bounds:A,leftCacheBounds:T,rightCacheBounds:_}=w;for(let B=0;B<3;B++)_[B]=1/0,_[B+3]=-1/0,T[B]=1/0,T[B+3]=-1/0,A[B]=1/0,A[B+3]=-1/0;Xt(g,t,A)}m.sort(oi);let x=s;for(let g=0;g<x;g++){const w=m[g];for(;g+1<x&&m[g+1].candidate===w.candidate;)m.splice(g+1,1),x--}for(let g=u;g<f;g+=6){const w=t[g+2*l];for(let A=0;A<x;A++){const T=m[A];w>=T.candidate?Xt(g,t,T.rightCacheBounds):(Xt(g,t,T.leftCacheBounds),T.count++)}}for(let g=0;g<x;g++){const w=m[g],A=w.count,T=s-w.count,_=w.leftCacheBounds,B=w.rightCacheBounds;let M=0;A!==0&&(M=St(_)/c);let S=0;T!==0&&(S=St(B)/c);const P=we+qt*(M*A+S*T);P<d&&(o=l,d=P,a=w.candidate)}}else{for(let x=0;x<G;x++){const g=nt[x];g.count=0,g.candidate=p+y+x*y;const w=g.bounds;for(let A=0;A<3;A++)w[A]=1/0,w[A+3]=-1/0}for(let x=u;x<f;x+=6){let A=~~((t[x+2*l]-p)/y);A>=G&&(A=G-1);const T=nt[A];T.count++,Xt(x,t,T.bounds)}const m=nt[G-1];sn(m.bounds,m.rightCacheBounds);for(let x=G-2;x>=0;x--){const g=nt[x],w=nt[x+1];on(g.bounds,w.rightCacheBounds,g.rightCacheBounds)}let h=0;for(let x=0;x<G-1;x++){const g=nt[x],w=g.count,A=g.bounds,_=nt[x+1].rightCacheBounds;w!==0&&(h===0?sn(A,Ot):on(A,Ot,Ot)),h+=w;let B=0,M=0;h!==0&&(B=St(Ot)/c);const S=s-h;S!==0&&(M=St(_)/c);const P=we+qt*(B*h+M*S);P<d&&(o=l,d=P,a=g.candidate)}}}}else console.warn(`MeshBVH: Invalid build strategy value ${r} used.`);return{axis:o,pos:a}}function ci(n,e,t,i){let s=0;for(let r=e,o=e+t;r<o;r++)s+=n[r*6+i*2];return s/t}class Te{constructor(){this.boundingData=new Float32Array(6)}}function ai(n,e,t,i,s,r){let o=i,a=i+s-1;const c=r.pos,d=r.axis*2;for(;;){for(;o<=a&&t[o*6+d]<c;)o++;for(;o<=a&&t[a*6+d]>=c;)a--;if(o<a){for(let u=0;u<3;u++){let f=e[o*3+u];e[o*3+u]=e[a*3+u],e[a*3+u]=f}for(let u=0;u<6;u++){let f=t[o*6+u];t[o*6+u]=t[a*6+u],t[a*6+u]=f}o++,a--}else return o}}function li(n,e,t,i,s,r){let o=i,a=i+s-1;const c=r.pos,d=r.axis*2;for(;;){for(;o<=a&&t[o*6+d]<c;)o++;for(;o<=a&&t[a*6+d]>=c;)a--;if(o<a){let u=n[o];n[o]=n[a],n[a]=u;for(let f=0;f<6;f++){let l=t[o*6+f];t[o*6+f]=t[a*6+f],t[a*6+f]=l}o++,a--}else return o}}function k(n,e){return e[n+15]===65535}function R(n,e){return e[n+6]}function H(n,e){return e[n+14]}function W(n){return n+8}function q(n,e){return e[n+6]}function Be(n,e){return e[n+7]}function Is(n){return n}let rn,It,$t,cn;const ui=Math.pow(2,32);function _e(n){return"count"in n?1:1+_e(n.left)+_e(n.right)}function fi(n,e,t){return rn=new Float32Array(t),It=new Uint32Array(t),$t=new Uint16Array(t),cn=new Uint8Array(t),Pe(n,e)}function Pe(n,e){const t=n/4,i=n/2,s="count"in e,r=e.boundingData;for(let o=0;o<6;o++)rn[t+o]=r[o];if(s)if(e.buffer){const o=e.buffer;cn.set(new Uint8Array(o),n);for(let a=n,c=n+o.byteLength;a<c;a+=et){const d=a/2;k(d,$t)||(It[a/4+6]+=t)}return n+o.byteLength}else{const o=e.offset,a=e.count;return It[t+6]=o,$t[i+14]=a,$t[i+15]=Wt,n+et}else{const o=e.left,a=e.right,c=e.splitAxis;let d;if(d=Pe(n+et,o),d/4>ui)throw new Error("MeshBVH: Cannot store child pointer greater than 32 bits.");return It[t+6]=d/4,d=Pe(d,a),It[t+7]=c,d}}function di(n,e){const t=(n.index?n.index.count:n.attributes.position.count)/3,i=t>2**16,s=i?4:2,r=e?new SharedArrayBuffer(t*s):new ArrayBuffer(t*s),o=i?new Uint32Array(r):new Uint16Array(r);for(let a=0,c=o.length;a<c;a++)o[a]=a;return o}function pi(n,e,t,i,s){const{maxDepth:r,verbose:o,maxLeafTris:a,strategy:c,onProgress:d,indirect:u}=s,f=n._indirectBuffer,l=n.geometry,p=l.index?l.index.array:null,b=u?li:ai,v=ut(l),y=new Float32Array(6);let m=!1;const h=new Te;return Ae(e,t,i,h.boundingData,y),g(h,t,i,y),h;function x(w){d&&d(w/v)}function g(w,A,T,_=null,B=0){if(!m&&B>=r&&(m=!0,o&&(console.warn(`MeshBVH: Max depth of ${r} reached when generating BVH. Consider increasing maxDepth.`),console.warn(l))),T<=a||B>=r)return x(A+T),w.offset=A,w.count=T,w;const M=ri(w.boundingData,_,e,A,T,c);if(M.axis===-1)return x(A+T),w.offset=A,w.count=T,w;const S=b(f,p,e,A,T,M);if(S===A||S===A+T)x(A+T),w.offset=A,w.count=T;else{w.splitAxis=M.axis;const P=new Te,I=A,F=S-A;w.left=P,Ae(e,I,F,P.boundingData,y),g(P,I,F,y,B+1);const z=new Te,N=S,J=T-F;w.right=z,Ae(e,N,J,z.boundingData,y),g(z,N,J,y,B+1)}return w}}function hi(n,e){const t=n.geometry;e.indirect&&(n._indirectBuffer=di(t,e.useSharedArrayBuffer),ii(t)&&!e.verbose&&console.warn('MeshBVH: Provided geometry contains groups that do not fully span the vertex contents while using the "indirect" option. BVH may incorrectly report intersections on unrendered portions of the geometry.')),n._indirectBuffer||ni(t,e);const i=e.useSharedArrayBuffer?SharedArrayBuffer:ArrayBuffer,s=si(t),r=e.indirect?tn(t):en(t);n._roots=r.map(o=>{const a=pi(n,s,o.offset,o.count,e),c=_e(a),d=new i(et*c);return fi(0,a,d),d})}class Z{constructor(){this.min=1/0,this.max=-1/0}setFromPointsField(e,t){let i=1/0,s=-1/0;for(let r=0,o=e.length;r<o;r++){const c=e[r][t];i=c<i?c:i,s=c>s?c:s}this.min=i,this.max=s}setFromPoints(e,t){let i=1/0,s=-1/0;for(let r=0,o=t.length;r<o;r++){const a=t[r],c=e.dot(a);i=c<i?c:i,s=c>s?c:s}this.min=i,this.max=s}isSeparated(e){return this.min>e.max||e.min>this.max}}Z.prototype.setFromBox=(function(){const n=new D;return function(t,i){const s=i.min,r=i.max;let o=1/0,a=-1/0;for(let c=0;c<=1;c++)for(let d=0;d<=1;d++)for(let u=0;u<=1;u++){n.x=s.x*c+r.x*(1-c),n.y=s.y*d+r.y*(1-d),n.z=s.z*u+r.z*(1-u);const f=t.dot(n);o=Math.min(f,o),a=Math.max(f,a)}this.min=o,this.max=a}})();const Ds=(function(){const n=new Z;return function(t,i){const s=t.points,r=t.satAxes,o=t.satBounds,a=i.points,c=i.satAxes,d=i.satBounds;for(let u=0;u<3;u++){const f=o[u],l=r[u];if(n.setFromPoints(l,a),f.isSeparated(n))return!1}for(let u=0;u<3;u++){const f=d[u],l=c[u];if(n.setFromPoints(l,s),f.isSeparated(n))return!1}}})(),mi=(function(){const n=new D,e=new D,t=new D;return function(s,r,o){const a=s.start,c=n,d=r.start,u=e;t.subVectors(a,d),n.subVectors(s.end,s.start),e.subVectors(r.end,r.start);const f=t.dot(u),l=u.dot(c),p=u.dot(u),b=t.dot(c),y=c.dot(c)*p-l*l;let m,h;y!==0?m=(f*l-b*p)/y:m=0,h=(f+m*l)/p,o.x=m,o.y=h}})(),Me=(function(){const n=new Y,e=new D,t=new D;return function(s,r,o,a){mi(s,r,n);let c=n.x,d=n.y;if(c>=0&&c<=1&&d>=0&&d<=1){s.at(c,o),r.at(d,a);return}else if(c>=0&&c<=1){d<0?r.at(0,a):r.at(1,a),s.closestPointToPoint(a,!0,o);return}else if(d>=0&&d<=1){c<0?s.at(0,o):s.at(1,o),r.closestPointToPoint(o,!0,a);return}else{let u;c<0?u=s.start:u=s.end;let f;d<0?f=r.start:f=r.end;const l=e,p=t;if(s.closestPointToPoint(f,!0,e),r.closestPointToPoint(u,!0,t),l.distanceToSquared(f)<=p.distanceToSquared(u)){o.copy(l),a.copy(f);return}else{o.copy(u),a.copy(p);return}}}})(),yi=(function(){const n=new D,e=new D,t=new Oe,i=new K;return function(r,o){const{radius:a,center:c}=r,{a:d,b:u,c:f}=o;if(i.start=d,i.end=u,i.closestPointToPoint(c,!0,n).distanceTo(c)<=a||(i.start=d,i.end=f,i.closestPointToPoint(c,!0,n).distanceTo(c)<=a)||(i.start=u,i.end=f,i.closestPointToPoint(c,!0,n).distanceTo(c)<=a))return!0;const v=o.getPlane(t);if(Math.abs(v.distanceToPoint(c))<=a){const m=v.projectPoint(c,e);if(o.containsPoint(m))return!0}return!1}})(),xi=1e-15;function Se(n){return Math.abs(n)<xi}class X extends tt{constructor(...e){super(...e),this.isExtendedTriangle=!0,this.satAxes=new Array(4).fill().map(()=>new D),this.satBounds=new Array(4).fill().map(()=>new Z),this.points=[this.a,this.b,this.c],this.sphere=new kn,this.plane=new Oe,this.needsUpdate=!0}intersectsSphere(e){return yi(e,this)}update(){const e=this.a,t=this.b,i=this.c,s=this.points,r=this.satAxes,o=this.satBounds,a=r[0],c=o[0];this.getNormal(a),c.setFromPoints(a,s);const d=r[1],u=o[1];d.subVectors(e,t),u.setFromPoints(d,s);const f=r[2],l=o[2];f.subVectors(t,i),l.setFromPoints(f,s);const p=r[3],b=o[3];p.subVectors(i,e),b.setFromPoints(p,s),this.sphere.setFromPoints(this.points),this.plane.setFromNormalAndCoplanarPoint(a,e),this.needsUpdate=!1}}X.prototype.closestPointToSegment=(function(){const n=new D,e=new D,t=new K;return function(s,r=null,o=null){const{start:a,end:c}=s,d=this.points;let u,f=1/0;for(let l=0;l<3;l++){const p=(l+1)%3;t.start.copy(d[l]),t.end.copy(d[p]),Me(t,s,n,e),u=n.distanceToSquared(e),u<f&&(f=u,r&&r.copy(n),o&&o.copy(e))}return this.closestPointToPoint(a,n),u=a.distanceToSquared(n),u<f&&(f=u,r&&r.copy(n),o&&o.copy(a)),this.closestPointToPoint(c,n),u=c.distanceToSquared(n),u<f&&(f=u,r&&r.copy(n),o&&o.copy(c)),Math.sqrt(f)}})(),X.prototype.intersectsTriangle=(function(){const n=new X,e=new Array(3),t=new Array(3),i=new Z,s=new Z,r=new D,o=new D,a=new D,c=new D,d=new D,u=new K,f=new K,l=new K,p=new D;function b(v,y,m){const h=v.points;let x=0,g=-1;for(let w=0;w<3;w++){const{start:A,end:T}=u;A.copy(h[w]),T.copy(h[(w+1)%3]),u.delta(o);const _=Se(y.distanceToPoint(A));if(Se(y.normal.dot(o))&&_){m.copy(u),x=2;break}const B=y.intersectLine(u,p);if(!B&&_&&p.copy(A),(B||_)&&!Se(p.distanceTo(T))){if(x<=1)(x===1?m.start:m.end).copy(p),_&&(g=x);else if(x>=2){(g===1?m.start:m.end).copy(p),x=2;break}if(x++,x===2&&g===-1)break}}return x}return function(y,m=null,h=!1){this.needsUpdate&&this.update(),y.isExtendedTriangle?y.needsUpdate&&y.update():(n.copy(y),n.update(),y=n);const x=this.plane,g=y.plane;if(Math.abs(x.normal.dot(g.normal))>1-1e-10){const w=this.satBounds,A=this.satAxes;t[0]=y.a,t[1]=y.b,t[2]=y.c;for(let B=0;B<4;B++){const M=w[B],S=A[B];if(i.setFromPoints(S,t),M.isSeparated(i))return!1}const T=y.satBounds,_=y.satAxes;e[0]=this.a,e[1]=this.b,e[2]=this.c;for(let B=0;B<4;B++){const M=T[B],S=_[B];if(i.setFromPoints(S,e),M.isSeparated(i))return!1}for(let B=0;B<4;B++){const M=A[B];for(let S=0;S<4;S++){const P=_[S];if(r.crossVectors(M,P),i.setFromPoints(r,e),s.setFromPoints(r,t),i.isSeparated(s))return!1}}return m&&(h||console.warn("ExtendedTriangle.intersectsTriangle: Triangles are coplanar which does not support an output edge. Setting edge to 0, 0, 0."),m.start.set(0,0,0),m.end.set(0,0,0)),!0}else{const w=b(this,g,f);if(w===1&&y.containsPoint(f.end))return m&&(m.start.copy(f.end),m.end.copy(f.end)),!0;if(w!==2)return!1;const A=b(y,x,l);if(A===1&&this.containsPoint(l.end))return m&&(m.start.copy(l.end),m.end.copy(l.end)),!0;if(A!==2)return!1;if(f.delta(a),l.delta(c),a.dot(c)<0){let I=l.start;l.start=l.end,l.end=I}const T=f.start.dot(a),_=f.end.dot(a),B=l.start.dot(a),M=l.end.dot(a),S=_<B,P=T<M;return T!==M&&B!==_&&S===P?!1:(m&&(d.subVectors(f.start,l.start),d.dot(a)>0?m.start.copy(f.start):m.start.copy(l.start),d.subVectors(f.end,l.end),d.dot(a)<0?m.end.copy(f.end):m.end.copy(l.end)),!0)}}})(),X.prototype.distanceToPoint=(function(){const n=new D;return function(t){return this.closestPointToPoint(t,n),t.distanceTo(n)}})(),X.prototype.distanceToTriangle=(function(){const n=new D,e=new D,t=["a","b","c"],i=new K,s=new K;return function(o,a=null,c=null){const d=a||c?i:null;if(this.intersectsTriangle(o,d))return(a||c)&&(a&&d.getCenter(a),c&&d.getCenter(c)),0;let u=1/0;for(let f=0;f<3;f++){let l;const p=t[f],b=o[p];this.closestPointToPoint(b,n),l=b.distanceToSquared(n),l<u&&(u=l,a&&a.copy(n),c&&c.copy(b));const v=this[p];o.closestPointToPoint(v,n),l=v.distanceToSquared(n),l<u&&(u=l,a&&a.copy(v),c&&c.copy(n))}for(let f=0;f<3;f++){const l=t[f],p=t[(f+1)%3];i.set(this[l],this[p]);for(let b=0;b<3;b++){const v=t[b],y=t[(b+1)%3];s.set(o[v],o[y]),Me(i,s,n,e);const m=n.distanceToSquared(e);m<u&&(u=m,a&&a.copy(n),c&&c.copy(e))}}return Math.sqrt(u)}})();class V{constructor(e,t,i){this.isOrientedBox=!0,this.min=new D,this.max=new D,this.matrix=new $,this.invMatrix=new $,this.points=new Array(8).fill().map(()=>new D),this.satAxes=new Array(3).fill().map(()=>new D),this.satBounds=new Array(3).fill().map(()=>new Z),this.alignedSatBounds=new Array(3).fill().map(()=>new Z),this.needsUpdate=!1,e&&this.min.copy(e),t&&this.max.copy(t),i&&this.matrix.copy(i)}set(e,t,i){this.min.copy(e),this.max.copy(t),this.matrix.copy(i),this.needsUpdate=!0}copy(e){this.min.copy(e.min),this.max.copy(e.max),this.matrix.copy(e.matrix),this.needsUpdate=!0}}V.prototype.update=(function(){return function(){const e=this.matrix,t=this.min,i=this.max,s=this.points;for(let d=0;d<=1;d++)for(let u=0;u<=1;u++)for(let f=0;f<=1;f++){const l=1*d|2*u|4*f,p=s[l];p.x=d?i.x:t.x,p.y=u?i.y:t.y,p.z=f?i.z:t.z,p.applyMatrix4(e)}const r=this.satBounds,o=this.satAxes,a=s[0];for(let d=0;d<3;d++){const u=o[d],f=r[d],l=1<<d,p=s[l];u.subVectors(a,p),f.setFromPoints(u,s)}const c=this.alignedSatBounds;c[0].setFromPointsField(s,"x"),c[1].setFromPointsField(s,"y"),c[2].setFromPointsField(s,"z"),this.invMatrix.copy(this.matrix).invert(),this.needsUpdate=!1}})(),V.prototype.intersectsBox=(function(){const n=new Z;return function(t){this.needsUpdate&&this.update();const i=t.min,s=t.max,r=this.satBounds,o=this.satAxes,a=this.alignedSatBounds;if(n.min=i.x,n.max=s.x,a[0].isSeparated(n)||(n.min=i.y,n.max=s.y,a[1].isSeparated(n))||(n.min=i.z,n.max=s.z,a[2].isSeparated(n)))return!1;for(let c=0;c<3;c++){const d=o[c],u=r[c];if(n.setFromBox(d,t),u.isSeparated(n))return!1}return!0}})(),V.prototype.intersectsTriangle=(function(){const n=new X,e=new Array(3),t=new Z,i=new Z,s=new D;return function(o){this.needsUpdate&&this.update(),o.isExtendedTriangle?o.needsUpdate&&o.update():(n.copy(o),n.update(),o=n);const a=this.satBounds,c=this.satAxes;e[0]=o.a,e[1]=o.b,e[2]=o.c;for(let l=0;l<3;l++){const p=a[l],b=c[l];if(t.setFromPoints(b,e),p.isSeparated(t))return!1}const d=o.satBounds,u=o.satAxes,f=this.points;for(let l=0;l<3;l++){const p=d[l],b=u[l];if(t.setFromPoints(b,f),p.isSeparated(t))return!1}for(let l=0;l<3;l++){const p=c[l];for(let b=0;b<4;b++){const v=u[b];if(s.crossVectors(p,v),t.setFromPoints(s,e),i.setFromPoints(s,f),t.isSeparated(i))return!1}}return!0}})(),V.prototype.closestPointToPoint=(function(){return function(e,t){return this.needsUpdate&&this.update(),t.copy(e).applyMatrix4(this.invMatrix).clamp(this.min,this.max).applyMatrix4(this.matrix),t}})(),V.prototype.distanceToPoint=(function(){const n=new D;return function(t){return this.closestPointToPoint(t,n),t.distanceTo(n)}})(),V.prototype.distanceToBox=(function(){const n=["x","y","z"],e=new Array(12).fill().map(()=>new K),t=new Array(12).fill().map(()=>new K),i=new D,s=new D;return function(o,a=0,c=null,d=null){if(this.needsUpdate&&this.update(),this.intersectsBox(o))return(c||d)&&(o.getCenter(s),this.closestPointToPoint(s,i),o.closestPointToPoint(i,s),c&&c.copy(i),d&&d.copy(s)),0;const u=a*a,f=o.min,l=o.max,p=this.points;let b=1/0;for(let y=0;y<8;y++){const m=p[y];s.copy(m).clamp(f,l);const h=m.distanceToSquared(s);if(h<b&&(b=h,c&&c.copy(m),d&&d.copy(s),h<u))return Math.sqrt(h)}let v=0;for(let y=0;y<3;y++)for(let m=0;m<=1;m++)for(let h=0;h<=1;h++){const x=(y+1)%3,g=(y+2)%3,w=m<<x|h<<g,A=1<<y|m<<x|h<<g,T=p[w],_=p[A];e[v].set(T,_);const M=n[y],S=n[x],P=n[g],I=t[v],F=I.start,z=I.end;F[M]=f[M],F[S]=m?f[S]:l[S],F[P]=h?f[P]:l[S],z[M]=l[M],z[S]=m?f[S]:l[S],z[P]=h?f[P]:l[S],v++}for(let y=0;y<=1;y++)for(let m=0;m<=1;m++)for(let h=0;h<=1;h++){s.x=y?l.x:f.x,s.y=m?l.y:f.y,s.z=h?l.z:f.z,this.closestPointToPoint(s,i);const x=s.distanceToSquared(i);if(x<b&&(b=x,c&&c.copy(i),d&&d.copy(s),x<u))return Math.sqrt(x)}for(let y=0;y<12;y++){const m=e[y];for(let h=0;h<12;h++){const x=t[h];Me(m,x,i,s);const g=i.distanceToSquared(s);if(g<b&&(b=g,c&&c.copy(i),d&&d.copy(s),g<u))return Math.sqrt(g)}}return Math.sqrt(b)}})();class Ie{constructor(e){this._getNewPrimitive=e,this._primitives=[]}getPrimitive(){const e=this._primitives;return e.length===0?this._getNewPrimitive():e.pop()}releasePrimitive(e){this._primitives.push(e)}}class bi extends Ie{constructor(){super(()=>new X)}}const O=new bi;class vi{constructor(){this.float32Array=null,this.uint16Array=null,this.uint32Array=null;const e=[];let t=null;this.setBuffer=i=>{t&&e.push(t),t=i,this.float32Array=new Float32Array(i),this.uint16Array=new Uint16Array(i),this.uint32Array=new Uint32Array(i)},this.clearBuffer=()=>{t=null,this.float32Array=null,this.uint16Array=null,this.uint32Array=null,e.length!==0&&this.setBuffer(e.pop())}}}const E=new vi;let it,ft;const dt=[],jt=new Ie(()=>new L);function wi(n,e,t,i,s,r){it=jt.getPrimitive(),ft=jt.getPrimitive(),dt.push(it,ft),E.setBuffer(n._roots[e]);const o=De(0,n.geometry,t,i,s,r);E.clearBuffer(),jt.releasePrimitive(it),jt.releasePrimitive(ft),dt.pop(),dt.pop();const a=dt.length;return a>0&&(ft=dt[a-1],it=dt[a-2]),o}function De(n,e,t,i,s=null,r=0,o=0){const{float32Array:a,uint16Array:c,uint32Array:d}=E;let u=n*2;if(k(u,c)){const l=R(n,d),p=H(u,c);return C(n,a,it),i(l,p,!1,o,r+n,it)}else{let M=function(P){const{uint16Array:I,uint32Array:F}=E;let z=P*2;for(;!k(z,I);)P=W(P),z=P*2;return R(P,F)},S=function(P){const{uint16Array:I,uint32Array:F}=E;let z=P*2;for(;!k(z,I);)P=q(P,F),z=P*2;return R(P,F)+H(z,I)};const l=W(n),p=q(n,d);let b=l,v=p,y,m,h,x;if(s&&(h=it,x=ft,C(b,a,h),C(v,a,x),y=s(h),m=s(x),m<y)){b=p,v=l;const P=y;y=m,m=P,h=x}h||(h=it,C(b,a,h));const g=k(b*2,c),w=t(h,g,y,o+1,r+b);let A;if(w===ve){const P=M(b),F=S(b)-P;A=i(P,F,!0,o+1,r+b,h)}else A=w&&De(b,e,t,i,s,r,o+1);if(A)return!0;x=ft,C(v,a,x);const T=k(v*2,c),_=t(x,T,m,o+1,r+v);let B;if(_===ve){const P=M(v),F=S(v)-P;B=i(P,F,!0,o+1,r+v,x)}else B=_&&De(v,e,t,i,s,r,o+1);return!!B}}const Dt=new D,Fe=new D;function gi(n,e,t={},i=0,s=1/0){const r=i*i,o=s*s;let a=1/0,c=null;if(n.shapecast({boundsTraverseOrder:u=>(Dt.copy(e).clamp(u.min,u.max),Dt.distanceToSquared(e)),intersectsBounds:(u,f,l)=>l<a&&l<o,intersectsTriangle:(u,f)=>{u.closestPointToPoint(e,Dt);const l=e.distanceToSquared(Dt);return l<a&&(Fe.copy(Dt),a=l,c=f),l<r}}),a===1/0)return null;const d=Math.sqrt(a);return t.point?t.point.copy(Fe):t.point=Fe.clone(),t.distance=d,t.faceIndex=c,t}const pt=new D,ht=new D,mt=new D,Yt=new Y,Zt=new Y,Kt=new Y,an=new D,ln=new D,un=new D,Gt=new D;function Ai(n,e,t,i,s,r,o,a){let c;if(r===Ln?c=n.intersectTriangle(i,t,e,!0,s):c=n.intersectTriangle(e,t,i,r!==Rn,s),c===null)return null;const d=n.origin.distanceTo(s);return d<o||d>a?null:{distance:d,point:s.clone()}}function Ti(n,e,t,i,s,r,o,a,c,d,u){pt.fromBufferAttribute(e,r),ht.fromBufferAttribute(e,o),mt.fromBufferAttribute(e,a);const f=Ai(n,pt,ht,mt,Gt,c,d,u);if(f){i&&(Yt.fromBufferAttribute(i,r),Zt.fromBufferAttribute(i,o),Kt.fromBufferAttribute(i,a),f.uv=tt.getInterpolation(Gt,pt,ht,mt,Yt,Zt,Kt,new Y)),s&&(Yt.fromBufferAttribute(s,r),Zt.fromBufferAttribute(s,o),Kt.fromBufferAttribute(s,a),f.uv1=tt.getInterpolation(Gt,pt,ht,mt,Yt,Zt,Kt,new Y)),t&&(an.fromBufferAttribute(t,r),ln.fromBufferAttribute(t,o),un.fromBufferAttribute(t,a),f.normal=tt.getInterpolation(Gt,pt,ht,mt,an,ln,un,new D),f.normal.dot(n.direction)>0&&f.normal.multiplyScalar(-1));const l={a:r,b:o,c:a,normal:new D,materialIndex:0};tt.getNormal(pt,ht,mt,l.normal),f.face=l,f.faceIndex=r}return f}function Jt(n,e,t,i,s,r,o){const a=i*3;let c=a+0,d=a+1,u=a+2;const f=n.index;n.index&&(c=f.getX(c),d=f.getX(d),u=f.getX(u));const{position:l,normal:p,uv:b,uv1:v}=n.attributes,y=Ti(t,l,p,b,v,c,d,u,e,r,o);return y?(y.faceIndex=i,s&&s.push(y),y):null}function U(n,e,t,i){const s=n.a,r=n.b,o=n.c;let a=e,c=e+1,d=e+2;t&&(a=t.getX(a),c=t.getX(c),d=t.getX(d)),s.x=i.getX(a),s.y=i.getY(a),s.z=i.getZ(a),r.x=i.getX(c),r.y=i.getY(c),r.z=i.getZ(c),o.x=i.getX(d),o.y=i.getY(d),o.z=i.getZ(d)}const Qt=new D,te=new D,ee=new D,fn=new Y,dn=new Y,pn=new Y;function Bi(n,e,t,i){const s=e.getIndex().array,r=e.getAttribute("position"),o=e.getAttribute("uv"),a=s[t*3],c=s[t*3+1],d=s[t*3+2];Qt.fromBufferAttribute(r,a),te.fromBufferAttribute(r,c),ee.fromBufferAttribute(r,d);let u=0;const f=e.groups,l=t*3;for(let b=0,v=f.length;b<v;b++){const y=f[b],{start:m,count:h}=y;if(l>=m&&l<m+h){u=y.materialIndex;break}}let p=null;return o&&(fn.fromBufferAttribute(o,a),dn.fromBufferAttribute(o,c),pn.fromBufferAttribute(o,d),i&&i.uv?p=i.uv:p=new Y,tt.getInterpolation(n,Qt,te,ee,fn,dn,pn,p)),i?(i.face||(i.face={}),i.face.a=a,i.face.b=c,i.face.c=d,i.face.materialIndex=u,i.face.normal||(i.face.normal=new D),tt.getNormal(Qt,te,ee,i.face.normal),p&&(i.uv=p),i):{face:{a,b:c,c:d,materialIndex:u,normal:tt.getNormal(Qt,te,ee,new D)},uv:p}}function _i(n,e,t,i,s,r,o,a){const{geometry:c,_indirectBuffer:d}=n;for(let u=i,f=i+s;u<f;u++)Jt(c,e,t,u,r,o,a)}function Pi(n,e,t,i,s,r,o){const{geometry:a,_indirectBuffer:c}=n;let d=1/0,u=null;for(let f=i,l=i+s;f<l;f++){let p;p=Jt(a,e,t,f,null,r,o),p&&p.distance<d&&(u=p,d=p.distance)}return u}function Mi(n,e,t,i,s,r,o){const{geometry:a}=t,{index:c}=a,d=a.attributes.position;for(let u=n,f=e+n;u<f;u++){let l;if(l=u,U(o,l*3,c,d),o.needsUpdate=!0,i(o,l,s,r))return!0}return!1}function Si(n,e=null){e&&Array.isArray(e)&&(e=new Set(e));const t=n.geometry,i=t.index?t.index.array:null,s=t.attributes.position;let r,o,a,c,d=0;const u=n._roots;for(let l=0,p=u.length;l<p;l++)r=u[l],o=new Uint32Array(r),a=new Uint16Array(r),c=new Float32Array(r),f(0,d),d+=r.byteLength;function f(l,p,b=!1){const v=l*2;if(a[v+15]===Wt){const m=o[l+6],h=a[v+14];let x=1/0,g=1/0,w=1/0,A=-1/0,T=-1/0,_=-1/0;for(let B=3*m,M=3*(m+h);B<M;B++){let S=i[B];const P=s.getX(S),I=s.getY(S),F=s.getZ(S);P<x&&(x=P),P>A&&(A=P),I<g&&(g=I),I>T&&(T=I),F<w&&(w=F),F>_&&(_=F)}return c[l+0]!==x||c[l+1]!==g||c[l+2]!==w||c[l+3]!==A||c[l+4]!==T||c[l+5]!==_?(c[l+0]=x,c[l+1]=g,c[l+2]=w,c[l+3]=A,c[l+4]=T,c[l+5]=_,!0):!1}else{const m=l+8,h=o[l+6],x=m+p,g=h+p;let w=b,A=!1,T=!1;e?w||(A=e.has(x),T=e.has(g),w=!A&&!T):(A=!0,T=!0);const _=w||A,B=w||T;let M=!1;_&&(M=f(m,p,w));let S=!1;B&&(S=f(h,p,w));const P=M||S;if(P)for(let I=0;I<3;I++){const F=m+I,z=h+I,N=c[F],J=c[F+3],Tt=c[z],Bt=c[z+3];c[l+I]=N<Tt?N:Tt,c[l+I+3]=J>Bt?J:Bt}return P}}}function st(n,e,t,i,s){let r,o,a,c,d,u;const f=1/t.direction.x,l=1/t.direction.y,p=1/t.direction.z,b=t.origin.x,v=t.origin.y,y=t.origin.z;let m=e[n],h=e[n+3],x=e[n+1],g=e[n+3+1],w=e[n+2],A=e[n+3+2];return f>=0?(r=(m-b)*f,o=(h-b)*f):(r=(h-b)*f,o=(m-b)*f),l>=0?(a=(x-v)*l,c=(g-v)*l):(a=(g-v)*l,c=(x-v)*l),r>c||a>o||((a>r||isNaN(r))&&(r=a),(c<o||isNaN(o))&&(o=c),p>=0?(d=(w-y)*p,u=(A-y)*p):(d=(A-y)*p,u=(w-y)*p),r>u||d>o)?!1:((d>r||r!==r)&&(r=d),(u<o||o!==o)&&(o=u),r<=s&&o>=i)}function Ii(n,e,t,i,s,r,o,a){const{geometry:c,_indirectBuffer:d}=n;for(let u=i,f=i+s;u<f;u++){let l=d?d[u]:u;Jt(c,e,t,l,r,o,a)}}function Di(n,e,t,i,s,r,o){const{geometry:a,_indirectBuffer:c}=n;let d=1/0,u=null;for(let f=i,l=i+s;f<l;f++){let p;p=Jt(a,e,t,c?c[f]:f,null,r,o),p&&p.distance<d&&(u=p,d=p.distance)}return u}function Fi(n,e,t,i,s,r,o){const{geometry:a}=t,{index:c}=a,d=a.attributes.position;for(let u=n,f=e+n;u<f;u++){let l;if(l=t.resolveTriangleIndex(u),U(o,l*3,c,d),o.needsUpdate=!0,i(o,l,s,r))return!0}return!1}function zi(n,e,t,i,s,r,o){E.setBuffer(n._roots[e]),ze(0,n,t,i,s,r,o),E.clearBuffer()}function ze(n,e,t,i,s,r,o){const{float32Array:a,uint16Array:c,uint32Array:d}=E,u=n*2;if(k(u,c)){const l=R(n,d),p=H(u,c);_i(e,t,i,l,p,s,r,o)}else{const l=W(n);st(l,a,i,r,o)&&ze(l,e,t,i,s,r,o);const p=q(n,d);st(p,a,i,r,o)&&ze(p,e,t,i,s,r,o)}}const Ci=["x","y","z"];function Ei(n,e,t,i,s,r){E.setBuffer(n._roots[e]);const o=Ce(0,n,t,i,s,r);return E.clearBuffer(),o}function Ce(n,e,t,i,s,r){const{float32Array:o,uint16Array:a,uint32Array:c}=E;let d=n*2;if(k(d,a)){const f=R(n,c),l=H(d,a);return Pi(e,t,i,f,l,s,r)}else{const f=Be(n,c),l=Ci[f],b=i.direction[l]>=0;let v,y;b?(v=W(n),y=q(n,c)):(v=q(n,c),y=W(n));const h=st(v,o,i,s,r)?Ce(v,e,t,i,s,r):null;if(h){const w=h.point[l];if(b?w<=o[y+f]:w>=o[y+f+3])return h}const g=st(y,o,i,s,r)?Ce(y,e,t,i,s,r):null;return h&&g?h.distance<=g.distance?h:g:h||g||null}}const ne=new L,yt=new X,xt=new X,Ft=new $,hn=new V,ie=new V;function Ni(n,e,t,i){E.setBuffer(n._roots[e]);const s=Ee(0,n,t,i);return E.clearBuffer(),s}function Ee(n,e,t,i,s=null){const{float32Array:r,uint16Array:o,uint32Array:a}=E;let c=n*2;if(s===null&&(t.boundingBox||t.computeBoundingBox(),hn.set(t.boundingBox.min,t.boundingBox.max,i),s=hn),k(c,o)){const u=e.geometry,f=u.index,l=u.attributes.position,p=t.index,b=t.attributes.position,v=R(n,a),y=H(c,o);if(Ft.copy(i).invert(),t.boundsTree)return C(n,r,ie),ie.matrix.copy(Ft),ie.needsUpdate=!0,t.boundsTree.shapecast({intersectsBounds:h=>ie.intersectsBox(h),intersectsTriangle:h=>{h.a.applyMatrix4(i),h.b.applyMatrix4(i),h.c.applyMatrix4(i),h.needsUpdate=!0;for(let x=v*3,g=(y+v)*3;x<g;x+=3)if(U(xt,x,f,l),xt.needsUpdate=!0,h.intersectsTriangle(xt))return!0;return!1}});for(let m=v*3,h=(y+v)*3;m<h;m+=3){U(yt,m,f,l),yt.a.applyMatrix4(Ft),yt.b.applyMatrix4(Ft),yt.c.applyMatrix4(Ft),yt.needsUpdate=!0;for(let x=0,g=p.count;x<g;x+=3)if(U(xt,x,p,b),xt.needsUpdate=!0,yt.intersectsTriangle(xt))return!0}}else{const u=n+8,f=a[n+6];return C(u,r,ne),!!(s.intersectsBox(ne)&&Ee(u,e,t,i,s)||(C(f,r,ne),s.intersectsBox(ne)&&Ee(f,e,t,i,s)))}}const se=new $,Ne=new V,zt=new V,Ui=new D,Vi=new D,ki=new D,Li=new D;function Ri(n,e,t,i={},s={},r=0,o=1/0){e.boundingBox||e.computeBoundingBox(),Ne.set(e.boundingBox.min,e.boundingBox.max,t),Ne.needsUpdate=!0;const a=n.geometry,c=a.attributes.position,d=a.index,u=e.attributes.position,f=e.index,l=O.getPrimitive(),p=O.getPrimitive();let b=Ui,v=Vi,y=null,m=null;s&&(y=ki,m=Li);let h=1/0,x=null,g=null;return se.copy(t).invert(),zt.matrix.copy(se),n.shapecast({boundsTraverseOrder:w=>Ne.distanceToBox(w),intersectsBounds:(w,A,T)=>T<h&&T<o?(A&&(zt.min.copy(w.min),zt.max.copy(w.max),zt.needsUpdate=!0),!0):!1,intersectsRange:(w,A)=>{if(e.boundsTree)return e.boundsTree.shapecast({boundsTraverseOrder:_=>zt.distanceToBox(_),intersectsBounds:(_,B,M)=>M<h&&M<o,intersectsRange:(_,B)=>{for(let M=_,S=_+B;M<S;M++){U(p,3*M,f,u),p.a.applyMatrix4(t),p.b.applyMatrix4(t),p.c.applyMatrix4(t),p.needsUpdate=!0;for(let P=w,I=w+A;P<I;P++){U(l,3*P,d,c),l.needsUpdate=!0;const F=l.distanceToTriangle(p,b,y);if(F<h&&(v.copy(b),m&&m.copy(y),h=F,x=P,g=M),F<r)return!0}}}});{const T=ut(e);for(let _=0,B=T;_<B;_++){U(p,3*_,f,u),p.a.applyMatrix4(t),p.b.applyMatrix4(t),p.c.applyMatrix4(t),p.needsUpdate=!0;for(let M=w,S=w+A;M<S;M++){U(l,3*M,d,c),l.needsUpdate=!0;const P=l.distanceToTriangle(p,b,y);if(P<h&&(v.copy(b),m&&m.copy(y),h=P,x=M,g=_),P<r)return!0}}}}}),O.releasePrimitive(l),O.releasePrimitive(p),h===1/0?null:(i.point?i.point.copy(v):i.point=v.clone(),i.distance=h,i.faceIndex=x,s&&(s.point?s.point.copy(m):s.point=m.clone(),s.point.applyMatrix4(se),v.applyMatrix4(se),s.distance=v.sub(s.point).length(),s.faceIndex=g),i)}function Hi(n,e=null){e&&Array.isArray(e)&&(e=new Set(e));const t=n.geometry,i=t.index?t.index.array:null,s=t.attributes.position;let r,o,a,c,d=0;const u=n._roots;for(let l=0,p=u.length;l<p;l++)r=u[l],o=new Uint32Array(r),a=new Uint16Array(r),c=new Float32Array(r),f(0,d),d+=r.byteLength;function f(l,p,b=!1){const v=l*2;if(a[v+15]===Wt){const m=o[l+6],h=a[v+14];let x=1/0,g=1/0,w=1/0,A=-1/0,T=-1/0,_=-1/0;for(let B=m,M=m+h;B<M;B++){const S=3*n.resolveTriangleIndex(B);for(let P=0;P<3;P++){let I=S+P;I=i?i[I]:I;const F=s.getX(I),z=s.getY(I),N=s.getZ(I);F<x&&(x=F),F>A&&(A=F),z<g&&(g=z),z>T&&(T=z),N<w&&(w=N),N>_&&(_=N)}}return c[l+0]!==x||c[l+1]!==g||c[l+2]!==w||c[l+3]!==A||c[l+4]!==T||c[l+5]!==_?(c[l+0]=x,c[l+1]=g,c[l+2]=w,c[l+3]=A,c[l+4]=T,c[l+5]=_,!0):!1}else{const m=l+8,h=o[l+6],x=m+p,g=h+p;let w=b,A=!1,T=!1;e?w||(A=e.has(x),T=e.has(g),w=!A&&!T):(A=!0,T=!0);const _=w||A,B=w||T;let M=!1;_&&(M=f(m,p,w));let S=!1;B&&(S=f(h,p,w));const P=M||S;if(P)for(let I=0;I<3;I++){const F=m+I,z=h+I,N=c[F],J=c[F+3],Tt=c[z],Bt=c[z+3];c[l+I]=N<Tt?N:Tt,c[l+I+3]=J>Bt?J:Bt}return P}}}function qi(n,e,t,i,s,r,o){E.setBuffer(n._roots[e]),Ue(0,n,t,i,s,r,o),E.clearBuffer()}function Ue(n,e,t,i,s,r,o){const{float32Array:a,uint16Array:c,uint32Array:d}=E,u=n*2;if(k(u,c)){const l=R(n,d),p=H(u,c);Ii(e,t,i,l,p,s,r,o)}else{const l=W(n);st(l,a,i,r,o)&&Ue(l,e,t,i,s,r,o);const p=q(n,d);st(p,a,i,r,o)&&Ue(p,e,t,i,s,r,o)}}const Wi=["x","y","z"];function Xi(n,e,t,i,s,r){E.setBuffer(n._roots[e]);const o=Ve(0,n,t,i,s,r);return E.clearBuffer(),o}function Ve(n,e,t,i,s,r){const{float32Array:o,uint16Array:a,uint32Array:c}=E;let d=n*2;if(k(d,a)){const f=R(n,c),l=H(d,a);return Di(e,t,i,f,l,s,r)}else{const f=Be(n,c),l=Wi[f],b=i.direction[l]>=0;let v,y;b?(v=W(n),y=q(n,c)):(v=q(n,c),y=W(n));const h=st(v,o,i,s,r)?Ve(v,e,t,i,s,r):null;if(h){const w=h.point[l];if(b?w<=o[y+f]:w>=o[y+f+3])return h}const g=st(y,o,i,s,r)?Ve(y,e,t,i,s,r):null;return h&&g?h.distance<=g.distance?h:g:h||g||null}}const oe=new L,bt=new X,vt=new X,Ct=new $,mn=new V,re=new V;function Oi(n,e,t,i){E.setBuffer(n._roots[e]);const s=ke(0,n,t,i);return E.clearBuffer(),s}function ke(n,e,t,i,s=null){const{float32Array:r,uint16Array:o,uint32Array:a}=E;let c=n*2;if(s===null&&(t.boundingBox||t.computeBoundingBox(),mn.set(t.boundingBox.min,t.boundingBox.max,i),s=mn),k(c,o)){const u=e.geometry,f=u.index,l=u.attributes.position,p=t.index,b=t.attributes.position,v=R(n,a),y=H(c,o);if(Ct.copy(i).invert(),t.boundsTree)return C(n,r,re),re.matrix.copy(Ct),re.needsUpdate=!0,t.boundsTree.shapecast({intersectsBounds:h=>re.intersectsBox(h),intersectsTriangle:h=>{h.a.applyMatrix4(i),h.b.applyMatrix4(i),h.c.applyMatrix4(i),h.needsUpdate=!0;for(let x=v,g=y+v;x<g;x++)if(U(vt,3*e.resolveTriangleIndex(x),f,l),vt.needsUpdate=!0,h.intersectsTriangle(vt))return!0;return!1}});for(let m=v,h=y+v;m<h;m++){const x=e.resolveTriangleIndex(m);U(bt,3*x,f,l),bt.a.applyMatrix4(Ct),bt.b.applyMatrix4(Ct),bt.c.applyMatrix4(Ct),bt.needsUpdate=!0;for(let g=0,w=p.count;g<w;g+=3)if(U(vt,g,p,b),vt.needsUpdate=!0,bt.intersectsTriangle(vt))return!0}}else{const u=n+8,f=a[n+6];return C(u,r,oe),!!(s.intersectsBox(oe)&&ke(u,e,t,i,s)||(C(f,r,oe),s.intersectsBox(oe)&&ke(f,e,t,i,s)))}}const ce=new $,Le=new V,Et=new V,$i=new D,ji=new D,Yi=new D,Zi=new D;function Ki(n,e,t,i={},s={},r=0,o=1/0){e.boundingBox||e.computeBoundingBox(),Le.set(e.boundingBox.min,e.boundingBox.max,t),Le.needsUpdate=!0;const a=n.geometry,c=a.attributes.position,d=a.index,u=e.attributes.position,f=e.index,l=O.getPrimitive(),p=O.getPrimitive();let b=$i,v=ji,y=null,m=null;s&&(y=Yi,m=Zi);let h=1/0,x=null,g=null;return ce.copy(t).invert(),Et.matrix.copy(ce),n.shapecast({boundsTraverseOrder:w=>Le.distanceToBox(w),intersectsBounds:(w,A,T)=>T<h&&T<o?(A&&(Et.min.copy(w.min),Et.max.copy(w.max),Et.needsUpdate=!0),!0):!1,intersectsRange:(w,A)=>{if(e.boundsTree){const T=e.boundsTree;return T.shapecast({boundsTraverseOrder:_=>Et.distanceToBox(_),intersectsBounds:(_,B,M)=>M<h&&M<o,intersectsRange:(_,B)=>{for(let M=_,S=_+B;M<S;M++){const P=T.resolveTriangleIndex(M);U(p,3*P,f,u),p.a.applyMatrix4(t),p.b.applyMatrix4(t),p.c.applyMatrix4(t),p.needsUpdate=!0;for(let I=w,F=w+A;I<F;I++){const z=n.resolveTriangleIndex(I);U(l,3*z,d,c),l.needsUpdate=!0;const N=l.distanceToTriangle(p,b,y);if(N<h&&(v.copy(b),m&&m.copy(y),h=N,x=I,g=M),N<r)return!0}}}})}else{const T=ut(e);for(let _=0,B=T;_<B;_++){U(p,3*_,f,u),p.a.applyMatrix4(t),p.b.applyMatrix4(t),p.c.applyMatrix4(t),p.needsUpdate=!0;for(let M=w,S=w+A;M<S;M++){const P=n.resolveTriangleIndex(M);U(l,3*P,d,c),l.needsUpdate=!0;const I=l.distanceToTriangle(p,b,y);if(I<h&&(v.copy(b),m&&m.copy(y),h=I,x=M,g=_),I<r)return!0}}}}}),O.releasePrimitive(l),O.releasePrimitive(p),h===1/0?null:(i.point?i.point.copy(v):i.point=v.clone(),i.distance=h,i.faceIndex=x,s&&(s.point?s.point.copy(m):s.point=m.clone(),s.point.applyMatrix4(ce),v.applyMatrix4(ce),s.distance=v.sub(s.point).length(),s.faceIndex=g),i)}function yn(){return typeof SharedArrayBuffer<"u"}function Fs(n,e){if(n===null)return n;if(n.buffer){const t=n.buffer;if(t.constructor===e)return n;const i=n.constructor,s=new i(new e(t.byteLength));return s.set(n),s}else{if(n.constructor===e)return n;const t=new e(n.byteLength);return new Uint8Array(t).set(new Uint8Array(n)),t}}const Nt=new E.constructor,ae=new E.constructor,ot=new Ie(()=>new L),wt=new L,gt=new L,Re=new L,He=new L;let qe=!1;function Gi(n,e,t,i){if(qe)throw new Error("MeshBVH: Recursive calls to bvhcast not supported.");qe=!0;const s=n._roots,r=e._roots;let o,a=0,c=0;const d=new $().copy(t).invert();for(let u=0,f=s.length;u<f;u++){Nt.setBuffer(s[u]),c=0;const l=ot.getPrimitive();C(0,Nt.float32Array,l),l.applyMatrix4(d);for(let p=0,b=r.length;p<b&&(ae.setBuffer(r[u]),o=j(0,0,t,d,i,a,c,0,0,l),ae.clearBuffer(),c+=r[p].length,!o);p++);if(ot.releasePrimitive(l),Nt.clearBuffer(),a+=s[u].length,o)break}return qe=!1,o}function j(n,e,t,i,s,r=0,o=0,a=0,c=0,d=null,u=!1){let f,l;u?(f=ae,l=Nt):(f=Nt,l=ae);const p=f.float32Array,b=f.uint32Array,v=f.uint16Array,y=l.float32Array,m=l.uint32Array,h=l.uint16Array,x=n*2,g=e*2,w=k(x,v),A=k(g,h);let T=!1;if(A&&w)u?T=s(R(e,m),H(e*2,h),R(n,b),H(n*2,v),c,o+e,a,r+n):T=s(R(n,b),H(n*2,v),R(e,m),H(e*2,h),a,r+n,c,o+e);else if(A){const _=ot.getPrimitive();C(e,y,_),_.applyMatrix4(t);const B=W(n),M=q(n,b);C(B,p,wt),C(M,p,gt);const S=_.intersectsBox(wt),P=_.intersectsBox(gt);T=S&&j(e,B,i,t,s,o,r,c,a+1,_,!u)||P&&j(e,M,i,t,s,o,r,c,a+1,_,!u),ot.releasePrimitive(_)}else{const _=W(e),B=q(e,m);C(_,y,Re),C(B,y,He);const M=d.intersectsBox(Re),S=d.intersectsBox(He);if(M&&S)T=j(n,_,t,i,s,r,o,a,c+1,d,u)||j(n,B,t,i,s,r,o,a,c+1,d,u);else if(M)if(w)T=j(n,_,t,i,s,r,o,a,c+1,d,u);else{const P=ot.getPrimitive();P.copy(Re).applyMatrix4(t);const I=W(n),F=q(n,b);C(I,p,wt),C(F,p,gt);const z=P.intersectsBox(wt),N=P.intersectsBox(gt);T=z&&j(_,I,i,t,s,o,r,c,a+1,P,!u)||N&&j(_,F,i,t,s,o,r,c,a+1,P,!u),ot.releasePrimitive(P)}else if(S)if(w)T=j(n,B,t,i,s,r,o,a,c+1,d,u);else{const P=ot.getPrimitive();P.copy(He).applyMatrix4(t);const I=W(n),F=q(n,b);C(I,p,wt),C(F,p,gt);const z=P.intersectsBox(wt),N=P.intersectsBox(gt);T=z&&j(B,I,i,t,s,o,r,c,a+1,P,!u)||N&&j(B,F,i,t,s,o,r,c,a+1,P,!u),ot.releasePrimitive(P)}}return T}const le=new V,xn=new L,Ji={strategy:be,maxDepth:40,maxLeafTris:10,useSharedArrayBuffer:!1,setBoundingBox:!0,onProgress:null,indirect:!1,verbose:!0};class Lt{static serialize(e,t={}){t={cloneBuffers:!0,...t};const i=e.geometry,s=e._roots,r=e._indirectBuffer,o=i.getIndex();let a;return t.cloneBuffers?a={roots:s.map(c=>c.slice()),index:o?o.array.slice():null,indirectBuffer:r?r.slice():null}:a={roots:s,index:o?o.array:null,indirectBuffer:r},a}static deserialize(e,t,i={}){i={setIndex:!0,indirect:!!e.indirectBuffer,...i};const{index:s,roots:r,indirectBuffer:o}=e,a=new Lt(t,{...i,[ge]:!0});if(a._roots=r,a._indirectBuffer=o||null,i.setIndex){const c=t.getIndex();if(c===null){const d=new Q(e.index,1,!1);t.setIndex(d)}else c.array!==s&&(c.array.set(s),c.needsUpdate=!0)}return a}get indirect(){return!!this._indirectBuffer}constructor(e,t={}){if(e.isBufferGeometry){if(e.index&&e.index.isInterleavedBufferAttribute)throw new Error("MeshBVH: InterleavedBufferAttribute is not supported for the index attribute.")}else throw new Error("MeshBVH: Only BufferGeometries are supported.");if(t=Object.assign({...Ji,[ge]:!1},t),t.useSharedArrayBuffer&&!yn())throw new Error("MeshBVH: SharedArrayBuffer is not available.");this.geometry=e,this._roots=null,this._indirectBuffer=null,t[ge]||(hi(this,t),!e.boundingBox&&t.setBoundingBox&&(e.boundingBox=this.getBoundingBox(new L))),this.resolveTriangleIndex=t.indirect?i=>this._indirectBuffer[i]:i=>i}refit(e=null){return(this.indirect?Hi:Si)(this,e)}traverse(e,t=0){const i=this._roots[t],s=new Uint32Array(i),r=new Uint16Array(i);o(0);function o(a,c=0){const d=a*2,u=r[d+15]===Wt;if(u){const f=s[a+6],l=r[d+14];e(c,u,new Float32Array(i,a*4,6),f,l)}else{const f=a+et/4,l=s[a+6],p=s[a+7];e(c,u,new Float32Array(i,a*4,6),p)||(o(f,c+1),o(l,c+1))}}}raycast(e,t=$e,i=0,s=1/0){const r=this._roots,o=this.geometry,a=[],c=t.isMaterial,d=Array.isArray(t),u=o.groups,f=c?t.side:t,l=this.indirect?qi:zi;for(let p=0,b=r.length;p<b;p++){const v=d?t[u[p].materialIndex].side:f,y=a.length;if(l(this,p,v,e,a,i,s),d){const m=u[p].materialIndex;for(let h=y,x=a.length;h<x;h++)a[h].face.materialIndex=m}}return a}raycastFirst(e,t=$e,i=0,s=1/0){const r=this._roots,o=this.geometry,a=t.isMaterial,c=Array.isArray(t);let d=null;const u=o.groups,f=a?t.side:t,l=this.indirect?Xi:Ei;for(let p=0,b=r.length;p<b;p++){const v=c?t[u[p].materialIndex].side:f,y=l(this,p,v,e,i,s);y!=null&&(d==null||y.distance<d.distance)&&(d=y,c&&(y.face.materialIndex=u[p].materialIndex))}return d}intersectsGeometry(e,t){let i=!1;const s=this._roots,r=this.indirect?Oi:Ni;for(let o=0,a=s.length;o<a&&(i=r(this,o,e,t),!i);o++);return i}shapecast(e){const t=O.getPrimitive(),i=this.indirect?Fi:Mi;let{boundsTraverseOrder:s,intersectsBounds:r,intersectsRange:o,intersectsTriangle:a}=e;if(o&&a){const f=o;o=(l,p,b,v,y)=>f(l,p,b,v,y)?!0:i(l,p,this,a,b,v,t)}else o||(a?o=(f,l,p,b)=>i(f,l,this,a,p,b,t):o=(f,l,p)=>p);let c=!1,d=0;const u=this._roots;for(let f=0,l=u.length;f<l;f++){const p=u[f];if(c=wi(this,f,r,o,s,d),c)break;d+=p.byteLength}return O.releasePrimitive(t),c}bvhcast(e,t,i){let{intersectsRanges:s,intersectsTriangles:r}=i;const o=O.getPrimitive(),a=this.geometry.index,c=this.geometry.attributes.position,d=this.indirect?b=>{const v=this.resolveTriangleIndex(b);U(o,v*3,a,c)}:b=>{U(o,b*3,a,c)},u=O.getPrimitive(),f=e.geometry.index,l=e.geometry.attributes.position,p=e.indirect?b=>{const v=e.resolveTriangleIndex(b);U(u,v*3,f,l)}:b=>{U(u,b*3,f,l)};if(r){const b=(v,y,m,h,x,g,w,A)=>{for(let T=m,_=m+h;T<_;T++){p(T),u.a.applyMatrix4(t),u.b.applyMatrix4(t),u.c.applyMatrix4(t),u.needsUpdate=!0;for(let B=v,M=v+y;B<M;B++)if(d(B),o.needsUpdate=!0,r(o,u,B,T,x,g,w,A))return!0}return!1};if(s){const v=s;s=function(y,m,h,x,g,w,A,T){return v(y,m,h,x,g,w,A,T)?!0:b(y,m,h,x,g,w,A,T)}}else s=b}return Gi(this,e,t,s)}intersectsBox(e,t){return le.set(e.min,e.max,t),le.needsUpdate=!0,this.shapecast({intersectsBounds:i=>le.intersectsBox(i),intersectsTriangle:i=>le.intersectsTriangle(i)})}intersectsSphere(e){return this.shapecast({intersectsBounds:t=>e.intersectsBox(t),intersectsTriangle:t=>t.intersectsSphere(e)})}closestPointToGeometry(e,t,i={},s={},r=0,o=1/0){return(this.indirect?Ki:Ri)(this,e,t,i,s,r,o)}closestPointToPoint(e,t={},i=0,s=1/0){return gi(this,e,t,i,s)}getBoundingBox(e){return e.makeEmpty(),this._roots.forEach(i=>{C(0,new Float32Array(i),xn),e.union(xn)}),e}}const bn=new L;class Qi extends Hn{get isMesh(){return!this.displayEdges}get isLineSegments(){return this.displayEdges}get isLine(){return this.displayEdges}constructor(e,t,i=10,s=0){super(),this.material=t,this.geometry=new _t,this.name="MeshBVHRootHelper",this.depth=i,this.displayParents=!1,this.bvh=e,this.displayEdges=!0,this._group=s}raycast(){}update(){const e=this.geometry,t=this.bvh,i=this._group;if(e.dispose(),this.visible=!1,t){const s=this.depth-1,r=this.displayParents;let o=0;t.traverse((l,p)=>{if(l>=s||p)return o++,!0;r&&o++},i);let a=0;const c=new Float32Array(24*o);t.traverse((l,p,b)=>{const v=l>=s||p;if(v||r){C(0,b,bn);const{min:y,max:m}=bn;for(let h=-1;h<=1;h+=2){const x=h<0?y.x:m.x;for(let g=-1;g<=1;g+=2){const w=g<0?y.y:m.y;for(let A=-1;A<=1;A+=2){const T=A<0?y.z:m.z;c[a+0]=x,c[a+1]=w,c[a+2]=T,a+=3}}}return v}},i);let d,u;this.displayEdges?u=new Uint8Array([0,4,1,5,2,6,3,7,0,2,1,3,4,6,5,7,0,1,2,3,4,5,6,7]):u=new Uint8Array([0,1,2,2,1,3,4,6,5,6,7,5,1,4,5,0,4,1,2,3,6,3,7,6,0,2,4,2,6,4,1,5,3,3,5,7]),c.length>65535?d=new Uint32Array(u.length*o):d=new Uint16Array(u.length*o);const f=u.length;for(let l=0;l<o;l++){const p=l*8,b=l*f;for(let v=0;v<f;v++)d[b+v]=p+u[v]}e.setIndex(new Q(d,1,!1)),e.setAttribute("position",new Q(c,3,!1)),this.visible=!0}}}class he extends qn{get color(){return this.edgeMaterial.color}get opacity(){return this.edgeMaterial.opacity}set opacity(e){this.edgeMaterial.opacity=e,this.meshMaterial.opacity=e}constructor(e=null,t=null,i=10){e instanceof Lt&&(i=t||10,t=e,e=null),typeof t=="number"&&(i=t,t=null),super(),this.name="MeshBVHHelper",this.depth=i,this.mesh=e,this.bvh=t,this.displayParents=!1,this.displayEdges=!0,this._roots=[];const s=new Wn({color:65416,transparent:!0,opacity:.3,depthWrite:!1}),r=new Xn({color:65416,transparent:!0,opacity:.3,depthWrite:!1});r.color=s.color,this.edgeMaterial=s,this.meshMaterial=r,this.update()}update(){const e=this.bvh||this.mesh.geometry.boundsTree,t=e?e._roots.length:0;for(;this._roots.length>t;){const i=this._roots.pop();i.geometry.dispose(),this.remove(i)}for(let i=0;i<t;i++){const{depth:s,edgeMaterial:r,meshMaterial:o,displayParents:a,displayEdges:c}=this;if(i>=this._roots.length){const u=new Qi(e,r,s,i);this.add(u),this._roots.push(u)}const d=this._roots[i];d.bvh=e,d.depth=s,d.displayParents=a,d.displayEdges=c,d.material=c?r:o,d.update()}}updateMatrixWorld(...e){const t=this.mesh,i=this.parent;t!==null&&(t.updateWorldMatrix(!0,!1),i?this.matrix.copy(i.matrixWorld).invert().multiply(t.matrixWorld):this.matrix.copy(t.matrixWorld),this.matrix.decompose(this.position,this.quaternion,this.scale)),super.updateMatrixWorld(...e)}copy(e){this.depth=e.depth,this.mesh=e.mesh,this.bvh=e.bvh,this.opacity=e.opacity,this.color.copy(e.color)}clone(){return new he(this.mesh,this.bvh,this.depth)}dispose(){this.edgeMaterial.dispose(),this.meshMaterial.dispose();const e=this.children;for(let t=0,i=e.length;t<i;t++)e[t].geometry.dispose()}}class zs extends he{constructor(...e){super(...e),console.warn("MeshBVHVisualizer: MeshBVHVisualizer has been deprecated. Use MeshBVHHelper, instead.")}}const Ut=new L,vn=new L,At=new D;function wn(n){switch(typeof n){case"number":return 8;case"string":return n.length*2;case"boolean":return 4;default:return 0}}function ts(n){return/(Uint|Int|Float)(8|16|32)Array/.test(n.constructor.name)}function es(n,e){const t={nodeCount:0,leafNodeCount:0,depth:{min:1/0,max:-1/0},tris:{min:1/0,max:-1/0},splits:[0,0,0],surfaceAreaScore:0};return n.traverse((i,s,r,o,a)=>{const c=r[3]-r[0],d=r[4]-r[1],u=r[5]-r[2],f=2*(c*d+d*u+u*c);t.nodeCount++,s?(t.leafNodeCount++,t.depth.min=Math.min(i,t.depth.min),t.depth.max=Math.max(i,t.depth.max),t.tris.min=Math.min(a,t.tris.min),t.tris.max=Math.max(a,t.tris.max),t.surfaceAreaScore+=f*qt*a):(t.splits[o]++,t.surfaceAreaScore+=f*we)},e),t.tris.min===1/0&&(t.tris.min=0,t.tris.max=0),t.depth.min===1/0&&(t.depth.min=0,t.depth.max=0),t}function ns(n){return n._roots.map((e,t)=>es(n,t))}function is(n){const e=new Set,t=[n];let i=0;for(;t.length;){const s=t.pop();if(!e.has(s)){e.add(s);for(let r in s){if(!Object.hasOwn(s,r))continue;i+=wn(r);const o=s[r];o&&(typeof o=="object"||typeof o=="function")?ts(o)||yn()&&o instanceof SharedArrayBuffer||o instanceof ArrayBuffer?i+=o.byteLength:t.push(o):i+=wn(o)}}}return i}function ss(n){const e=n.geometry,t=[],i=e.index,s=e.getAttribute("position");let r=!0;return n.traverse((o,a,c,d,u)=>{const f={depth:o,isLeaf:a,boundingData:c,offset:d,count:u};t[o]=f,C(0,c,Ut);const l=t[o-1];if(a)for(let p=d,b=d+u;p<b;p++){const v=n.resolveTriangleIndex(p);let y=3*v,m=3*v+1,h=3*v+2;i&&(y=i.getX(y),m=i.getX(m),h=i.getX(h));let x;At.fromBufferAttribute(s,y),x=Ut.containsPoint(At),At.fromBufferAttribute(s,m),x=x&&Ut.containsPoint(At),At.fromBufferAttribute(s,h),x=x&&Ut.containsPoint(At),console.assert(x,"Leaf bounds does not fully contain triangle."),r=r&&x}if(l){C(0,c,vn);const p=vn.containsBox(Ut);console.assert(p,"Parent bounds does not fully contain child."),r=r&&p}}),r}function os(n){const e=[];return n.traverse((t,i,s,r,o)=>{const a={bounds:C(0,s,new L)};i?(a.count=o,a.offset=r):(a.left=null,a.right=null),e[t]=a;const c=e[t-1];c&&(c.left===null?c.left=a:c.right=a)}),e[0]}function gn(n,e,t){return n===null?null:(n.point.applyMatrix4(e.matrixWorld),n.distance=n.point.distanceTo(t.ray.origin),n.object=e,n)}const ue=new On,An=new D,Tn=new $,rs=$n.prototype.raycast,Bn=new D;function cs(n,e){if(this.geometry.boundsTree){if(this.material===void 0)return;Tn.copy(this.matrixWorld).invert(),ue.copy(n.ray).applyMatrix4(Tn),us(this.matrixWorld,Bn),An.copy(ue.direction).multiply(Bn);const t=An.length(),i=n.near/t,s=n.far/t,r=this.geometry.boundsTree;if(n.firstHitOnly===!0){const o=gn(r.raycastFirst(ue,this.material,i,s),this,n);o&&e.push(o)}else{const o=r.raycast(ue,this.material,i,s);for(let a=0,c=o.length;a<c;a++){const d=gn(o[a],this,n);d&&e.push(d)}}}else rs.call(this,n,e)}function as(n){return this.boundsTree=new Lt(this,n),this.boundsTree}function ls(){this.boundsTree=null}function us(n,e){const t=n.elements,i=e.set(t[0],t[1],t[2]).length(),s=e.set(t[4],t[5],t[6]).length(),r=e.set(t[8],t[9],t[10]).length();return e.set(i,s,r)}function fs(n){switch(n){case 1:return"R";case 2:return"RG";case 3:return"RGBA";case 4:return"RGBA"}throw new Error}function ds(n){switch(n){case 1:return Yn;case 2:return jn;case 3:return Rt;case 4:return Rt}}function _n(n){switch(n){case 1:return Zn;case 2:return je;case 3:return me;case 4:return me}}class fe extends ye{constructor(){super(),this.minFilter=lt,this.magFilter=lt,this.generateMipmaps=!1,this.overrideItemSize=null,this._forcedType=null}updateFrom(e){const t=this.overrideItemSize,i=e.itemSize,s=e.count;if(t!==null){if(i*s%t!==0)throw new Error("VertexAttributeTexture: overrideItemSize must divide evenly into buffer length.");e.itemSize=t,e.count=s*i/t}const r=e.itemSize,o=e.count,a=e.normalized,c=e.array.constructor,d=c.BYTES_PER_ELEMENT;let u=this._forcedType,f=r;if(u===null)switch(c){case Float32Array:u=Mt;break;case Uint8Array:case Uint16Array:case Uint32Array:u=Pt;break;case Int8Array:case Int16Array:case Int32Array:u=Ht;break}let l,p,b,v,y=fs(r);switch(u){case Mt:b=1,p=ds(r),a&&d===1?(v=c,y+="8",c===Uint8Array?l=Ye:(l=Ze,y+="_SNORM")):(v=Float32Array,y+="32F",l=Mt);break;case Ht:y+=d*8+"I",b=a?Math.pow(2,c.BYTES_PER_ELEMENT*8-1):1,p=_n(r),d===1?(v=Int8Array,l=Ze):d===2?(v=Int16Array,l=Gn):(v=Int32Array,l=Ht);break;case Pt:y+=d*8+"UI",b=a?Math.pow(2,c.BYTES_PER_ELEMENT*8-1):1,p=_n(r),d===1?(v=Uint8Array,l=Ye):d===2?(v=Uint16Array,l=Kn):(v=Uint32Array,l=Pt);break}f===3&&(p===Rt||p===me)&&(f=4);const m=Math.ceil(Math.sqrt(o))||1,h=f*m*m,x=new v(h),g=e.normalized;e.normalized=!1;for(let w=0;w<o;w++){const A=f*w;x[A]=e.getX(w)/b,r>=2&&(x[A+1]=e.getY(w)/b),r>=3&&(x[A+2]=e.getZ(w)/b,f===4&&(x[A+3]=1)),r>=4&&(x[A+3]=e.getW(w)/b)}e.normalized=g,this.internalFormat=y,this.format=p,this.type=l,this.image.width=m,this.image.height=m,this.image.data=x,this.needsUpdate=!0,this.dispose(),e.itemSize=i,e.count=s}}class Pn extends fe{constructor(){super(),this._forcedType=Pt}}class ps extends fe{constructor(){super(),this._forcedType=Ht}}class Mn extends fe{constructor(){super(),this._forcedType=Mt}}class hs{constructor(){this.index=new Pn,this.position=new Mn,this.bvhBounds=new ye,this.bvhContents=new ye,this._cachedIndexAttr=null,this.index.overrideItemSize=3}updateFrom(e){const{geometry:t}=e;if(ys(e,this.bvhBounds,this.bvhContents),this.position.updateFrom(t.attributes.position),e.indirect){const i=e._indirectBuffer;if(this._cachedIndexAttr===null||this._cachedIndexAttr.count!==i.length)if(t.index)this._cachedIndexAttr=t.index.clone();else{const s=Qe(Je(t));this._cachedIndexAttr=new Q(s,1,!1)}ms(t,i,this._cachedIndexAttr),this.index.updateFrom(this._cachedIndexAttr)}else this.index.updateFrom(t.index)}dispose(){const{index:e,position:t,bvhBounds:i,bvhContents:s}=this;e&&e.dispose(),t&&t.dispose(),i&&i.dispose(),s&&s.dispose()}}function ms(n,e,t){const i=t.array,s=n.index?n.index.array:null;for(let r=0,o=e.length;r<o;r++){const a=3*r,c=3*e[r];for(let d=0;d<3;d++)i[a+d]=s?s[c+d]:c+d}}function ys(n,e,t){const i=n._roots;if(i.length!==1)throw new Error("MeshBVHUniformStruct: Multi-root BVHs not supported.");const s=i[0],r=new Uint16Array(s),o=new Uint32Array(s),a=new Float32Array(s),c=s.byteLength/et,d=2*Math.ceil(Math.sqrt(c/2)),u=new Float32Array(4*d*d),f=Math.ceil(Math.sqrt(c)),l=new Uint32Array(2*f*f);for(let p=0;p<c;p++){const b=p*et/4,v=b*2,y=b;for(let m=0;m<3;m++)u[8*p+0+m]=a[y+0+m],u[8*p+4+m]=a[y+3+m];if(k(v,r)){const m=H(v,r),h=R(b,o),x=4294901760|m;l[p*2+0]=x,l[p*2+1]=h}else{const m=4*q(b,o)/et,h=Be(b,o);l[p*2+0]=h,l[p*2+1]=m}}e.image.data=u,e.image.width=d,e.image.height=d,e.format=Rt,e.type=Mt,e.internalFormat="RGBA32F",e.minFilter=lt,e.magFilter=lt,e.generateMipmaps=!1,e.needsUpdate=!0,e.dispose(),t.image.data=l,t.image.width=f,t.image.height=f,t.format=je,t.type=Pt,t.internalFormat="RG32UI",t.minFilter=lt,t.magFilter=lt,t.generateMipmaps=!1,t.needsUpdate=!0,t.dispose()}const rt=new D,ct=new D,at=new D,Sn=new xe,de=new D,We=new D,In=new xe,Dn=new xe,pe=new $,Fn=new $;function Vt(n,e){if(!n&&!e)return;const t=n.count===e.count,i=n.normalized===e.normalized,s=n.array.constructor===e.array.constructor,r=n.itemSize===e.itemSize;if(!t||!i||!s||!r)throw new Error}function kt(n,e=null){const t=n.array.constructor,i=n.normalized,s=n.itemSize,r=e===null?n.count:e;return new Q(new t(s*r),s,i)}function zn(n,e,t=0){if(n.isInterleavedBufferAttribute){const i=n.itemSize;for(let s=0,r=n.count;s<r;s++){const o=s+t;e.setX(o,n.getX(s)),i>=2&&e.setY(o,n.getY(s)),i>=3&&e.setZ(o,n.getZ(s)),i>=4&&e.setW(o,n.getW(s))}}else{const i=e.array,s=i.constructor,r=i.BYTES_PER_ELEMENT*n.itemSize*t;new s(i.buffer,r,n.array.length).set(n.array)}}function xs(n,e,t){const i=n.elements,s=e.elements;for(let r=0,o=s.length;r<o;r++)i[r]+=s[r]*t}function Cn(n,e,t){const i=n.skeleton,s=n.geometry,r=i.bones,o=i.boneInverses;In.fromBufferAttribute(s.attributes.skinIndex,e),Dn.fromBufferAttribute(s.attributes.skinWeight,e),pe.elements.fill(0);for(let a=0;a<4;a++){const c=Dn.getComponent(a);if(c!==0){const d=In.getComponent(a);Fn.multiplyMatrices(r[d].matrixWorld,o[d]),xs(pe,Fn,c)}}return pe.multiply(n.bindMatrix).premultiply(n.bindMatrixInverse),t.transformDirection(pe),t}function Xe(n,e,t,i,s){de.set(0,0,0);for(let r=0,o=n.length;r<o;r++){const a=e[r],c=n[r];a!==0&&(We.fromBufferAttribute(c,i),t?de.addScaledVector(We,a):de.addScaledVector(We.sub(s),a))}s.add(de)}function bs(n,e={useGroups:!1,updateIndex:!1,skipAttributes:[]},t=new _t){const i=n[0].index!==null,{useGroups:s=!1,updateIndex:r=!1,skipAttributes:o=[]}=e,a=new Set(Object.keys(n[0].attributes)),c={};let d=0;t.clearGroups();for(let u=0;u<n.length;++u){const f=n[u];let l=0;if(i!==(f.index!==null))throw new Error("StaticGeometryGenerator: All geometries must have compatible attributes; make sure index attribute exists among all geometries, or in none of them.");for(const p in f.attributes){if(!a.has(p))throw new Error('StaticGeometryGenerator: All geometries must have compatible attributes; make sure "'+p+'" attribute exists among all geometries, or in none of them.');c[p]===void 0&&(c[p]=[]),c[p].push(f.attributes[p]),l++}if(l!==a.size)throw new Error("StaticGeometryGenerator: Make sure all geometries have the same number of attributes.");if(s){let p;if(i)p=f.index.count;else if(f.attributes.position!==void 0)p=f.attributes.position.count;else throw new Error("StaticGeometryGenerator: The geometry must have either an index or a position attribute");t.addGroup(d,p,u),d+=p}}if(i){let u=!1;if(!t.index){let f=0;for(let l=0;l<n.length;++l)f+=n[l].index.count;t.setIndex(new Q(new Uint32Array(f),1,!1)),u=!0}if(r||u){const f=t.index;let l=0,p=0;for(let b=0;b<n.length;++b){const v=n[b],y=v.index;if(o[b]!==!0)for(let m=0;m<y.count;++m)f.setX(l,y.getX(m)+p),l++;p+=v.attributes.position.count}}}for(const u in c){const f=c[u];if(!(u in t.attributes)){let b=0;for(const v in f)b+=f[v].count;t.setAttribute(u,kt(c[u][0],b))}const l=t.attributes[u];let p=0;for(let b=0,v=f.length;b<v;b++){const y=f[b];o[b]!==!0&&zn(y,l,p),p+=y.count}}return t}function vs(n,e){if(n===null||e===null)return n===e;if(n.length!==e.length)return!1;for(let t=0,i=n.length;t<i;t++)if(n[t]!==e[t])return!1;return!0}function ws(n){const{index:e,attributes:t}=n;if(e)for(let i=0,s=e.count;i<s;i+=3){const r=e.getX(i),o=e.getX(i+2);e.setX(i,o),e.setX(i+2,r)}else for(const i in t){const s=t[i],r=s.itemSize;for(let o=0,a=s.count;o<a;o+=3)for(let c=0;c<r;c++){const d=s.getComponent(o,c),u=s.getComponent(o+2,c);s.setComponent(o,c,u),s.setComponent(o+2,c,d)}}return n}class gs{constructor(e){this.matrixWorld=new $,this.geometryHash=null,this.boneMatrices=null,this.primitiveCount=-1,this.mesh=e,this.update()}update(){const e=this.mesh,t=e.geometry,i=e.skeleton,s=(t.index?t.index.count:t.attributes.position.count)/3;if(this.matrixWorld.copy(e.matrixWorld),this.geometryHash=t.attributes.position.version,this.primitiveCount=s,i){i.boneTexture||i.computeBoneTexture(),i.update();const r=i.boneMatrices;!this.boneMatrices||this.boneMatrices.length!==r.length?this.boneMatrices=r.slice():this.boneMatrices.set(r)}else this.boneMatrices=null}didChange(){const e=this.mesh,t=e.geometry,i=(t.index?t.index.count:t.attributes.position.count)/3;return!(this.matrixWorld.equals(e.matrixWorld)&&this.geometryHash===t.attributes.position.version&&vs(e.skeleton&&e.skeleton.boneMatrices||null,this.boneMatrices)&&this.primitiveCount===i)}}class As{constructor(e){Array.isArray(e)||(e=[e]);const t=[];e.forEach(i=>{i.traverseVisible(s=>{s.isMesh&&t.push(s)})}),this.meshes=t,this.useGroups=!0,this.applyWorldTransforms=!0,this.attributes=["position","normal","color","tangent","uv","uv2"],this._intermediateGeometry=new Array(t.length).fill().map(()=>new _t),this._diffMap=new WeakMap}getMaterials(){const e=[];return this.meshes.forEach(t=>{Array.isArray(t.material)?e.push(...t.material):e.push(t.material)}),e}generate(e=new _t){let t=[];const{meshes:i,useGroups:s,_intermediateGeometry:r,_diffMap:o}=this;for(let a=0,c=i.length;a<c;a++){const d=i[a],u=r[a],f=o.get(d);!f||f.didChange(d)?(this._convertToStaticGeometry(d,u),t.push(!1),f?f.update():o.set(d,new gs(d))):t.push(!0)}if(r.length===0){e.setIndex(null);const a=e.attributes;for(const c in a)e.deleteAttribute(c);for(const c in this.attributes)e.setAttribute(this.attributes[c],new Q(new Float32Array(0),4,!1))}else bs(r,{useGroups:s,skipAttributes:t},e);for(const a in e.attributes)e.attributes[a].needsUpdate=!0;return e}_convertToStaticGeometry(e,t=new _t){const i=e.geometry,s=this.applyWorldTransforms,r=this.attributes.includes("normal"),o=this.attributes.includes("tangent"),a=i.attributes,c=t.attributes;!t.index&&i.index&&(t.index=i.index.clone()),c.position||t.setAttribute("position",kt(a.position)),r&&!c.normal&&a.normal&&t.setAttribute("normal",kt(a.normal)),o&&!c.tangent&&a.tangent&&t.setAttribute("tangent",kt(a.tangent)),Vt(i.index,t.index),Vt(a.position,c.position),r&&Vt(a.normal,c.normal),o&&Vt(a.tangent,c.tangent);const d=a.position,u=r?a.normal:null,f=o?a.tangent:null,l=i.morphAttributes.position,p=i.morphAttributes.normal,b=i.morphAttributes.tangent,v=i.morphTargetsRelative,y=e.morphTargetInfluences,m=new Jn;m.getNormalMatrix(e.matrixWorld),i.index&&t.index.array.set(i.index.array);for(let h=0,x=a.position.count;h<x;h++)rt.fromBufferAttribute(d,h),u&&ct.fromBufferAttribute(u,h),f&&(Sn.fromBufferAttribute(f,h),at.fromBufferAttribute(f,h)),y&&(l&&Xe(l,y,v,h,rt),p&&Xe(p,y,v,h,ct),b&&Xe(b,y,v,h,at)),e.isSkinnedMesh&&(e.applyBoneTransform(h,rt),u&&Cn(e,h,ct),f&&Cn(e,h,at)),s&&rt.applyMatrix4(e.matrixWorld),c.position.setXYZ(h,rt.x,rt.y,rt.z),u&&(s&&ct.applyNormalMatrix(m),c.normal.setXYZ(h,ct.x,ct.y,ct.z)),f&&(s&&at.transformDirection(e.matrixWorld),c.tangent.setXYZW(h,at.x,at.y,at.z,Sn.w));for(const h in this.attributes){const x=this.attributes[h];x==="position"||x==="tangent"||x==="normal"||!(x in a)||(c[x]||t.setAttribute(x,kt(a[x])),Vt(a[x],c[x]),zn(a[x],c[x]))}return e.matrixWorld.determinant()<0&&ws(t),t}}const En=`

// A stack of uint32 indices can can store the indices for
// a perfectly balanced tree with a depth up to 31. Lower stack
// depth gets higher performance.
//
// However not all trees are balanced. Best value to set this to
// is the trees max depth.
#ifndef BVH_STACK_DEPTH
#define BVH_STACK_DEPTH 60
#endif

#ifndef INFINITY
#define INFINITY 1e20
#endif

// Utilities
uvec4 uTexelFetch1D( usampler2D tex, uint index ) {

	uint width = uint( textureSize( tex, 0 ).x );
	uvec2 uv;
	uv.x = index % width;
	uv.y = index / width;

	return texelFetch( tex, ivec2( uv ), 0 );

}

ivec4 iTexelFetch1D( isampler2D tex, uint index ) {

	uint width = uint( textureSize( tex, 0 ).x );
	uvec2 uv;
	uv.x = index % width;
	uv.y = index / width;

	return texelFetch( tex, ivec2( uv ), 0 );

}

vec4 texelFetch1D( sampler2D tex, uint index ) {

	uint width = uint( textureSize( tex, 0 ).x );
	uvec2 uv;
	uv.x = index % width;
	uv.y = index / width;

	return texelFetch( tex, ivec2( uv ), 0 );

}

vec4 textureSampleBarycoord( sampler2D tex, vec3 barycoord, uvec3 faceIndices ) {

	return
		barycoord.x * texelFetch1D( tex, faceIndices.x ) +
		barycoord.y * texelFetch1D( tex, faceIndices.y ) +
		barycoord.z * texelFetch1D( tex, faceIndices.z );

}

void ndcToCameraRay(
	vec2 coord, mat4 cameraWorld, mat4 invProjectionMatrix,
	out vec3 rayOrigin, out vec3 rayDirection
) {

	// get camera look direction and near plane for camera clipping
	vec4 lookDirection = cameraWorld * vec4( 0.0, 0.0, - 1.0, 0.0 );
	vec4 nearVector = invProjectionMatrix * vec4( 0.0, 0.0, - 1.0, 1.0 );
	float near = abs( nearVector.z / nearVector.w );

	// get the camera direction and position from camera matrices
	vec4 origin = cameraWorld * vec4( 0.0, 0.0, 0.0, 1.0 );
	vec4 direction = invProjectionMatrix * vec4( coord, 0.5, 1.0 );
	direction /= direction.w;
	direction = cameraWorld * direction - origin;

	// slide the origin along the ray until it sits at the near clip plane position
	origin.xyz += direction.xyz * near / dot( direction, lookDirection );

	rayOrigin = origin.xyz;
	rayDirection = direction.xyz;

}
`,Nn=`

float dot2( vec3 v ) {

	return dot( v, v );

}

// https://www.shadertoy.com/view/ttfGWl
vec3 closestPointToTriangle( vec3 p, vec3 v0, vec3 v1, vec3 v2, out vec3 barycoord ) {

    vec3 v10 = v1 - v0;
    vec3 v21 = v2 - v1;
    vec3 v02 = v0 - v2;

	vec3 p0 = p - v0;
	vec3 p1 = p - v1;
	vec3 p2 = p - v2;

    vec3 nor = cross( v10, v02 );

    // method 2, in barycentric space
    vec3  q = cross( nor, p0 );
    float d = 1.0 / dot2( nor );
    float u = d * dot( q, v02 );
    float v = d * dot( q, v10 );
    float w = 1.0 - u - v;

	if( u < 0.0 ) {

		w = clamp( dot( p2, v02 ) / dot2( v02 ), 0.0, 1.0 );
		u = 0.0;
		v = 1.0 - w;

	} else if( v < 0.0 ) {

		u = clamp( dot( p0, v10 ) / dot2( v10 ), 0.0, 1.0 );
		v = 0.0;
		w = 1.0 - u;

	} else if( w < 0.0 ) {

		v = clamp( dot( p1, v21 ) / dot2( v21 ), 0.0, 1.0 );
		w = 0.0;
		u = 1.0-v;

	}

	barycoord = vec3( u, v, w );
    return u * v1 + v * v2 + w * v0;

}

float distanceToTriangles(
	// geometry info and triangle range
	sampler2D positionAttr, usampler2D indexAttr, uint offset, uint count,

	// point and cut off range
	vec3 point, float closestDistanceSquared,

	// outputs
	inout uvec4 faceIndices, inout vec3 faceNormal, inout vec3 barycoord, inout float side, inout vec3 outPoint
) {

	bool found = false;
	vec3 localBarycoord;
	for ( uint i = offset, l = offset + count; i < l; i ++ ) {

		uvec3 indices = uTexelFetch1D( indexAttr, i ).xyz;
		vec3 a = texelFetch1D( positionAttr, indices.x ).rgb;
		vec3 b = texelFetch1D( positionAttr, indices.y ).rgb;
		vec3 c = texelFetch1D( positionAttr, indices.z ).rgb;

		// get the closest point and barycoord
		vec3 closestPoint = closestPointToTriangle( point, a, b, c, localBarycoord );
		vec3 delta = point - closestPoint;
		float sqDist = dot2( delta );
		if ( sqDist < closestDistanceSquared ) {

			// set the output results
			closestDistanceSquared = sqDist;
			faceIndices = uvec4( indices.xyz, i );
			faceNormal = normalize( cross( a - b, b - c ) );
			barycoord = localBarycoord;
			outPoint = closestPoint;
			side = sign( dot( faceNormal, delta ) );

		}

	}

	return closestDistanceSquared;

}

float distanceSqToBounds( vec3 point, vec3 boundsMin, vec3 boundsMax ) {

	vec3 clampedPoint = clamp( point, boundsMin, boundsMax );
	vec3 delta = point - clampedPoint;
	return dot( delta, delta );

}

float distanceSqToBVHNodeBoundsPoint( vec3 point, sampler2D bvhBounds, uint currNodeIndex ) {

	uint cni2 = currNodeIndex * 2u;
	vec3 boundsMin = texelFetch1D( bvhBounds, cni2 ).xyz;
	vec3 boundsMax = texelFetch1D( bvhBounds, cni2 + 1u ).xyz;
	return distanceSqToBounds( point, boundsMin, boundsMax );

}

// use a macro to hide the fact that we need to expand the struct into separate fields
#define	bvhClosestPointToPoint(		bvh,		point, faceIndices, faceNormal, barycoord, side, outPoint	)	_bvhClosestPointToPoint(		bvh.position, bvh.index, bvh.bvhBounds, bvh.bvhContents,		point, faceIndices, faceNormal, barycoord, side, outPoint	)

float _bvhClosestPointToPoint(
	// bvh info
	sampler2D bvh_position, usampler2D bvh_index, sampler2D bvh_bvhBounds, usampler2D bvh_bvhContents,

	// point to check
	vec3 point,

	// output variables
	inout uvec4 faceIndices, inout vec3 faceNormal, inout vec3 barycoord,
	inout float side, inout vec3 outPoint
 ) {

	// stack needs to be twice as long as the deepest tree we expect because
	// we push both the left and right child onto the stack every traversal
	int ptr = 0;
	uint stack[ BVH_STACK_DEPTH ];
	stack[ 0 ] = 0u;

	float closestDistanceSquared = pow( 100000.0, 2.0 );
	bool found = false;
	while ( ptr > - 1 && ptr < BVH_STACK_DEPTH ) {

		uint currNodeIndex = stack[ ptr ];
		ptr --;

		// check if we intersect the current bounds
		float boundsHitDistance = distanceSqToBVHNodeBoundsPoint( point, bvh_bvhBounds, currNodeIndex );
		if ( boundsHitDistance > closestDistanceSquared ) {

			continue;

		}

		uvec2 boundsInfo = uTexelFetch1D( bvh_bvhContents, currNodeIndex ).xy;
		bool isLeaf = bool( boundsInfo.x & 0xffff0000u );
		if ( isLeaf ) {

			uint count = boundsInfo.x & 0x0000ffffu;
			uint offset = boundsInfo.y;
			closestDistanceSquared = distanceToTriangles(
				bvh_position, bvh_index, offset, count, point, closestDistanceSquared,

				// outputs
				faceIndices, faceNormal, barycoord, side, outPoint
			);

		} else {

			uint leftIndex = currNodeIndex + 1u;
			uint splitAxis = boundsInfo.x & 0x0000ffffu;
			uint rightIndex = boundsInfo.y;
			bool leftToRight = distanceSqToBVHNodeBoundsPoint( point, bvh_bvhBounds, leftIndex ) < distanceSqToBVHNodeBoundsPoint( point, bvh_bvhBounds, rightIndex );//rayDirection[ splitAxis ] >= 0.0;
			uint c1 = leftToRight ? leftIndex : rightIndex;
			uint c2 = leftToRight ? rightIndex : leftIndex;

			// set c2 in the stack so we traverse it later. We need to keep track of a pointer in
			// the stack while we traverse. The second pointer added is the one that will be
			// traversed first
			ptr ++;
			stack[ ptr ] = c2;
			ptr ++;
			stack[ ptr ] = c1;

		}

	}

	return sqrt( closestDistanceSquared );

}
`,Un=`

#ifndef TRI_INTERSECT_EPSILON
#define TRI_INTERSECT_EPSILON 1e-5
#endif

// Raycasting
bool intersectsBounds( vec3 rayOrigin, vec3 rayDirection, vec3 boundsMin, vec3 boundsMax, out float dist ) {

	// https://www.reddit.com/r/opengl/comments/8ntzz5/fast_glsl_ray_box_intersection/
	// https://tavianator.com/2011/ray_box.html
	vec3 invDir = 1.0 / rayDirection;

	// find intersection distances for each plane
	vec3 tMinPlane = invDir * ( boundsMin - rayOrigin );
	vec3 tMaxPlane = invDir * ( boundsMax - rayOrigin );

	// get the min and max distances from each intersection
	vec3 tMinHit = min( tMaxPlane, tMinPlane );
	vec3 tMaxHit = max( tMaxPlane, tMinPlane );

	// get the furthest hit distance
	vec2 t = max( tMinHit.xx, tMinHit.yz );
	float t0 = max( t.x, t.y );

	// get the minimum hit distance
	t = min( tMaxHit.xx, tMaxHit.yz );
	float t1 = min( t.x, t.y );

	// set distance to 0.0 if the ray starts inside the box
	dist = max( t0, 0.0 );

	return t1 >= dist;

}

bool intersectsTriangle(
	vec3 rayOrigin, vec3 rayDirection, vec3 a, vec3 b, vec3 c,
	out vec3 barycoord, out vec3 norm, out float dist, out float side
) {

	// https://stackoverflow.com/questions/42740765/intersection-between-line-and-triangle-in-3d
	vec3 edge1 = b - a;
	vec3 edge2 = c - a;
	norm = cross( edge1, edge2 );

	float det = - dot( rayDirection, norm );
	float invdet = 1.0 / det;

	vec3 AO = rayOrigin - a;
	vec3 DAO = cross( AO, rayDirection );

	vec4 uvt;
	uvt.x = dot( edge2, DAO ) * invdet;
	uvt.y = - dot( edge1, DAO ) * invdet;
	uvt.z = dot( AO, norm ) * invdet;
	uvt.w = 1.0 - uvt.x - uvt.y;

	// set the hit information
	barycoord = uvt.wxy; // arranged in A, B, C order
	dist = uvt.z;
	side = sign( det );
	norm = side * normalize( norm );

	// add an epsilon to avoid misses between triangles
	uvt += vec4( TRI_INTERSECT_EPSILON );

	return all( greaterThanEqual( uvt, vec4( 0.0 ) ) );

}

bool intersectTriangles(
	// geometry info and triangle range
	sampler2D positionAttr, usampler2D indexAttr, uint offset, uint count,

	// ray
	vec3 rayOrigin, vec3 rayDirection,

	// outputs
	inout float minDistance, inout uvec4 faceIndices, inout vec3 faceNormal, inout vec3 barycoord,
	inout float side, inout float dist
) {

	bool found = false;
	vec3 localBarycoord, localNormal;
	float localDist, localSide;
	for ( uint i = offset, l = offset + count; i < l; i ++ ) {

		uvec3 indices = uTexelFetch1D( indexAttr, i ).xyz;
		vec3 a = texelFetch1D( positionAttr, indices.x ).rgb;
		vec3 b = texelFetch1D( positionAttr, indices.y ).rgb;
		vec3 c = texelFetch1D( positionAttr, indices.z ).rgb;

		if (
			intersectsTriangle( rayOrigin, rayDirection, a, b, c, localBarycoord, localNormal, localDist, localSide )
			&& localDist < minDistance
		) {

			found = true;
			minDistance = localDist;

			faceIndices = uvec4( indices.xyz, i );
			faceNormal = localNormal;

			side = localSide;
			barycoord = localBarycoord;
			dist = localDist;

		}

	}

	return found;

}

bool intersectsBVHNodeBounds( vec3 rayOrigin, vec3 rayDirection, sampler2D bvhBounds, uint currNodeIndex, out float dist ) {

	uint cni2 = currNodeIndex * 2u;
	vec3 boundsMin = texelFetch1D( bvhBounds, cni2 ).xyz;
	vec3 boundsMax = texelFetch1D( bvhBounds, cni2 + 1u ).xyz;
	return intersectsBounds( rayOrigin, rayDirection, boundsMin, boundsMax, dist );

}

// use a macro to hide the fact that we need to expand the struct into separate fields
#define	bvhIntersectFirstHit(		bvh,		rayOrigin, rayDirection, faceIndices, faceNormal, barycoord, side, dist	)	_bvhIntersectFirstHit(		bvh.position, bvh.index, bvh.bvhBounds, bvh.bvhContents,		rayOrigin, rayDirection, faceIndices, faceNormal, barycoord, side, dist	)

bool _bvhIntersectFirstHit(
	// bvh info
	sampler2D bvh_position, usampler2D bvh_index, sampler2D bvh_bvhBounds, usampler2D bvh_bvhContents,

	// ray
	vec3 rayOrigin, vec3 rayDirection,

	// output variables split into separate variables due to output precision
	inout uvec4 faceIndices, inout vec3 faceNormal, inout vec3 barycoord,
	inout float side, inout float dist
) {

	// stack needs to be twice as long as the deepest tree we expect because
	// we push both the left and right child onto the stack every traversal
	int ptr = 0;
	uint stack[ BVH_STACK_DEPTH ];
	stack[ 0 ] = 0u;

	float triangleDistance = INFINITY;
	bool found = false;
	while ( ptr > - 1 && ptr < BVH_STACK_DEPTH ) {

		uint currNodeIndex = stack[ ptr ];
		ptr --;

		// check if we intersect the current bounds
		float boundsHitDistance;
		if (
			! intersectsBVHNodeBounds( rayOrigin, rayDirection, bvh_bvhBounds, currNodeIndex, boundsHitDistance )
			|| boundsHitDistance > triangleDistance
		) {

			continue;

		}

		uvec2 boundsInfo = uTexelFetch1D( bvh_bvhContents, currNodeIndex ).xy;
		bool isLeaf = bool( boundsInfo.x & 0xffff0000u );

		if ( isLeaf ) {

			uint count = boundsInfo.x & 0x0000ffffu;
			uint offset = boundsInfo.y;

			found = intersectTriangles(
				bvh_position, bvh_index, offset, count,
				rayOrigin, rayDirection, triangleDistance,
				faceIndices, faceNormal, barycoord, side, dist
			) || found;

		} else {

			uint leftIndex = currNodeIndex + 1u;
			uint splitAxis = boundsInfo.x & 0x0000ffffu;
			uint rightIndex = boundsInfo.y;

			bool leftToRight = rayDirection[ splitAxis ] >= 0.0;
			uint c1 = leftToRight ? leftIndex : rightIndex;
			uint c2 = leftToRight ? rightIndex : leftIndex;

			// set c2 in the stack so we traverse it later. We need to keep track of a pointer in
			// the stack while we traverse. The second pointer added is the one that will be
			// traversed first
			ptr ++;
			stack[ ptr ] = c2;

			ptr ++;
			stack[ ptr ] = c1;

		}

	}

	return found;

}
`,Vn=`
struct BVH {

	usampler2D index;
	sampler2D position;

	sampler2D bvhBounds;
	usampler2D bvhContents;

};
`;var Ts=Object.freeze({__proto__:null,bvh_distance_functions:Nn,bvh_ray_functions:Un,bvh_struct_definitions:Vn,common_functions:En});const Bs=Vn,_s=Nn,Ps=`
	${En}
	${Un}
`;export{Ke as AVERAGE,Ts as BVHShaderGLSL,be as CENTER,ve as CONTAINED,X as ExtendedTriangle,Mn as FloatVertexAttributeTexture,ti as INTERSECTED,ps as IntVertexAttributeTexture,Lt as MeshBVH,he as MeshBVHHelper,hs as MeshBVHUniformStruct,Qn as NOT_INTERSECTED,V as OrientedBox,Ge as SAH,As as StaticGeometryGenerator,Pn as UIntVertexAttributeTexture,fe as VertexAttributeTexture,cs as acceleratedRaycast,as as computeBoundsTree,ls as disposeBoundsTree,is as estimateMemoryInBytes,ns as getBVHExtremes,os as getJSONStructure,Bi as getTriangleHitPointInfo,_s as shaderDistanceFunction,Ps as shaderIntersectFunction,Bs as shaderStructs,ss as validateBounds};
