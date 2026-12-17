'use strict';
const backgroundChrome=require('./arka-plan.cjs');
// Invoked by the local Chrome harness. Read UE frame times without screen captures during a pilot.
const assert=require('node:assert/strict');
module.exports=async ({mode,p,press,snap,wait,play,state,out,memory,save,version})=>{
 if(mode==='bolge'){
  await play();out.places=[];
  for(const [i,name] of ['kordon','gundogdu','cumhuriyet','konak','kibris','gar','lozan','donus'].entries()){
   if(i)await press('m',160);
   await wait(2800);
   const s=await state();out.places.push(s);
   console.log(name,s.slice(7,10));await snap(name);
  }
  const points=out.places.map(s=>s.slice(7,9));
  assert.equal(new Set(points.slice(0,7).map(q=>q.map(Math.round).join(','))).size,7);
  assert(Math.hypot(...points[7].map((n,i)=>n-points[0][i]))<100);
  return;
 }
 if(mode==='meydan'){
  assert(!version.endsWith('-anitli'));
  await play();await press('m');await wait(650);await press('m');await wait(2400);
  await snap('bos-meydan');
  const k=p.keyboard;let held='',start=performance.now();
  out.track=[];await k.down('w');
  while(performance.now()-start<8000){
   const s=await state(),[x,y,v]=s.slice(7,10),yaw=s[28]/100;
   out.track.push([x,y,v,s[14],s[17]]);
   if(Math.hypot(x-1200,y+40900)<140&&v>0)break;
   const a=Math.atan2(-40900-y,1200-x)*180/Math.PI-yaw;
   const b=a>2.6?'d':a< -2.6?'a':'';
   if(b!==held){if(held)await k.up(held);if(b)await k.down(b);held=b}
   await wait(15);
  }
  if(held)await k.up(held);await k.up('w');
  console.log(out.track.slice(-3));await snap('meydan-gecis');
  assert(out.track.some(([x,y,v,h])=>Math.hypot(x-1200,y+40900)<140&&v>0&&h===100));
  return;
 }
 const id=Number(mode.slice(4));
 p.on('console',msg=>{
  const line=msg.text();
  if(line.startsWith('T38ROUTE '))out.route=JSON.parse(line.slice(9));
  if(line.startsWith('T38END '))out.failures=Number(line.slice(7));
 });
 await play();
 const begin=performance.now();
 let index=(await state())[6],next=0;
 out.frameUs=[];out.track=[];
 while(out.failures===undefined && performance.now()-begin<380000){
  await wait(180);
  const [end,times,s]=await p.evaluate(i=>{
   const end=Atomics.load(w,6);
   if(end-i>16384)throw Error('Frame ring overflow');
   return [end,Array.from({length:end-i},(_,n)=>Atomics.load(w,32+((i+n)&16383))),stat()];
  },index);
  out.frameUs.push(...times);index=end;
  const elapsed=performance.now()-begin;
  out.track.push([Math.round(elapsed),...s]);
  if(elapsed>next){
   await memory();save();console.log('ride',Math.round(elapsed),s.slice(7,10),s[14],s[17]);next+=10000;
  }
  if(elapsed>11000)assert(out.track.some(a=>a[10]>10),'Pilot did not move');
 }
 const sorted=[...out.frameUs].sort((a,b)=>b-a);
 const fps=a=>1e6*a.length/a.reduce((s,v)=>s+v,0);
 out.bench={mean:fps(sorted),low:fps(sorted.slice(0,Math.ceil(sorted.length/100))),longestMs:sorted[0]/1000,frames:sorted.length};
 console.log(out.route,out.bench,out.failures);
 await snap(mode+'-son');
 assert.equal(out.failures,0);
 assert.equal(out.route.route,id);
 assert.equal(out.route.ok,1);
 assert(out.route.defects===0&&out.route.contact===0&&out.route.boundary===0);
 if(!id)assert(out.route.seconds>=120&&out.route.seconds<=240);
};

// PW=.../playwright-core node Browser/test-t38.cjs Browser/yayin rota0
if(require.main===module){
 const path=require('node:path');
 const site=path.resolve(process.argv[2]||'Browser/yayin');
 const mode=process.argv[3]||'bolge';
 assert(/^(bolge|meydan|cim|rota[0-7])$/.test(mode));
 const server=require('./server.cjs')(site);
 const {chromium}=require(process.env.PW||'playwright');
 async function test(){
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const browser=await chromium.launch(backgroundChrome({channel:'chrome',args:['--disable-background-networking']}));
  try{
   const p=await browser.newPage({viewport:{width:1920,height:1080},locale:'tr-TR'});
   const errors=[];
   p.on('pageerror',err=>errors.push(err.message));
   p.on('response',r=>{if(r.status()>=400)errors.push([r.url(),r.status()])});
   await p.addInitScript(n=>{
    if(Number.isInteger(n)){
     const watch=new MutationObserver(()=>{
      const meta=document.querySelector('meta[name=ue-args]');
      if(meta){meta.content+=' -T38Test -T38Ilk='+n+' -T38Son='+(n+1);watch.disconnect()}
     });
     watch.observe(document,{childList:true,subtree:true});
    }
    let connect;
    Object.defineProperty(window,'traConnect',{get:()=>connect,set:fn=>{
     connect=(buffer,offset)=>{window.w=new Int32Array(buffer,offset,32+16384);fn(buffer,offset)};
    }});
    window.stat=()=>window.w?Array.from({length:31},(_,i)=>Atomics.load(w,i)):[];
   },mode.startsWith('rota')?Number(mode.at(-1)):null);
   await p.goto('http://127.0.0.1:'+server.address().port+'/');
   await p.locator('#onay').click();await p.locator('#devam').click();
   const out={};
   const play=async()=>{
    await p.locator('[data-action=play]').click({timeout:90000});
    await p.waitForFunction(()=>stat()[6]>4&&stat()[4]===1);
   };
   const state=()=>p.evaluate(()=>stat());
   const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
   const noop=()=>{};
   const drive=mode==='cim'?require('./t42-drive.cjs'):module.exports;
   await drive({p,mode,play,out,state,wait,press:(k,delay=130)=>p.keyboard.press(k,{delay}),
    snap:noop,save:noop,memory:noop,version:path.basename(site).replace(/^yayin-/,'')||'t38'});
   assert.deepEqual(errors,[]);
   console.log('PASS',mode);
  }finally{await browser.close()}
 }
 test().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>{server.closeAllConnections();server.close()});
}
