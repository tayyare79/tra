// Run from the local build directory with PW pointing to playwright-core.
'use strict';
const fs=require('node:fs'), path=require('node:path'), os=require('node:os');
const {chromium}=require(process.env.PW);
const launch=require('./arka-plan.cjs');
const server=require('./server.cjs')(process.argv[2],[]);
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'kordon-t42-'));
Object.assign(process.env,{TMPDIR:temp+'/',HOME:temp,CFFIXED_USER_HOME:temp});
async function run(){
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const browser=await chromium.launch(launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--disable-background-networking','--disable-sync','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']}));
 try{
  const page=await browser.newPage({viewport:{width:1280,height:720},locale:'tr-TR'});
  await page.addInitScript(()=>{
   const watch=new MutationObserver(()=>{
    const meta=document.querySelector('meta[name=ue-args]');
    if(meta){meta.content+=' -T42Test -T38Ust -nosound -unattended -nosplash -RenderOffscreen';watch.disconnect()}
   });
   watch.observe(document,{childList:true,subtree:true});
   addEventListener('ue-webgpu-device',e=>console.log('WebGPU',JSON.stringify(e.detail)));
  });
  let finish,fail;
  const done=new Promise((resolve,reject)=>{finish=resolve;fail=reject});
  page.on('console',m=>{
   const s=m.text();
   if(s.startsWith('T42DATA ')){
    console.log(s);
    if(s.includes('END,'))finish();
   }else console.error(s.slice(0,300));
  });
  page.on('pageerror',e=>console.error(e.message));
  page.on('crash',()=>fail(Error('Chrome crashed')));
  await page.goto('http://127.0.0.1:'+server.address().port+'/',{waitUntil:'commit'});
  await page.locator('#onay').click();
  await page.locator('#devam').click();
  const timeout=setTimeout(()=>fail(Error('T42 timeout')),150000);
  try{await done}finally{clearTimeout(timeout)}
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>{server.close();fs.rmSync(temp,{recursive:true,force:true})});
