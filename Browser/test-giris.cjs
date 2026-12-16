'use strict';
// PW=.../playwright-core node Browser/test-giris.cjs Browser/yayin [renders]
const assert=require('node:assert/strict');
const path=require('node:path');
const {chromium}=require(process.env.PW||'playwright');
const server=require('./server.cjs')(process.argv[2]||path.join(__dirname,'yayin'));
async function test(){
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
  const origin='http://127.0.0.1:'+server.address().port+'/';
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--headless=new','--mute-audio','--disable-audio-output','--disable-background-networking']});
  try{
    const p=await browser.newPage({viewport:{width:1920,height:1080},locale:'tr-TR'});
    // Observe the same read-only position and balance counters used by menu.js.
    await p.addInitScript(()=>{
      let connect;
      Object.defineProperty(window,'traConnect',{
        get:()=>connect,
        set:fn=>{connect=(memory,offset)=>{
          const words=new Int32Array(memory,offset,32);
          window.sample=i=>Atomics.load(words,i);
          fn(memory,offset);
        }}
      });
    });
    const urls=[];
    p.on('request',r=>urls.push(r.url()));
    const snap=async name=>{
      if(process.argv[3])await p.screenshot({path:path.join(process.argv[3],'v15-'+name+'.png')});
    };
    const gateOnly=()=>assert.deepEqual(urls.filter(u=>!['','?tier=deferred','hafif/','hafif/style.css','giris.js','menu.css','sahil.webp'].includes(u.slice(origin.length))),[]);
    for(const suffix of ['','?tier=deferred','hafif/']){
      await p.goto(origin+suffix);
      await p.waitForTimeout(500);
      assert.equal(await p.locator('#yas-baslik').innerText(),'18 Yaş ve Üzeri');
      if(!suffix)await snap('yas');
      await p.locator('#ret').click();
      await p.waitForURL('about:blank');
      gateOnly();
    }
    await p.goto(origin);
    await p.locator('#onay').click();
    await p.locator('#kural:visible').waitFor();
    await snap('kural');
    await p.reload();
    assert(await p.locator('#yas').isHidden());
    assert(await p.locator('#devam').isVisible());
    assert.equal(await p.evaluate(()=>localStorage.getItem('tra.yas18.v1')),'1');
    gateOnly();
    console.log('PASS Çık, hafif, yerel onay, kart öncesi sıfır oyun isteği');
    if(process.env.TRA_WEBGPU==='1'){
      await p.locator('#devam').click();
      await p.locator('[data-action=play]').click({timeout:90000});
      await p.waitForFunction(()=>sample(4)===1);
      await p.keyboard.down('w');
      // At full throttle the first light is green and the second one red.
      await p.waitForFunction(()=>sample(8)<-9500);
      assert.equal(await p.evaluate(()=>sample(12)),0);
      // TRA_KALDIRIM=1 reproduces #18 on the left pavement. Read the
      // actual position at the second stop line, not just the steering input.
      if(process.env.TRA_KALDIRIM==='1'){
        // Steer through the opening after the bollards. Hitting one
        // delays the bike until the next green light.
        await p.waitForFunction(()=>sample(8)<-11300);
        await p.keyboard.down('a');
        await p.waitForFunction(()=>sample(28)<-11000);
        await p.keyboard.up('a');
        const crossing=await p.waitForFunction(()=>{
          if(sample(8)<=-12295)return [sample(7),sample(8),sample(9),sample(10)];
        });
        const [x,y,speed,remaining]=await crossing.jsonValue();
        console.log('Kaldırım',x,y,speed/10,remaining);
        assert(x< -285 && x> -565 && y> -12500,'İkinci ışıkta kaldırımdan geçilmeli');
        assert(speed>500,'Kaldırıma çıkarken hız korunmalı');
      }
      await p.waitForFunction(()=>sample(8)<-13000);
      await p.keyboard.up('w');
      assert.equal(await p.evaluate(()=>sample(12)),-90);
      console.log('PASS WebGPU, yeşil ışık, kırmızı ışık, tek kesinti');
    }
  } finally{await browser.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>server.close());
