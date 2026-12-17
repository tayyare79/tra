// Three t47 cameras, two north views and four small offsets. Only the QA
// document receives the camera arguments. The local published bundle is read-only.
'use strict';
const fs = require('node:fs'), os = require('node:os'), path = require('node:path');
const assert = require('node:assert/strict');
const {chromium} = require(process.env.PW);
const backgroundChrome = require('./arka-plan.cjs');
const server = require('./server.cjs')(process.argv[2], []);
const out = path.resolve(process.argv[3] || 'work/t49');
const temp = fs.mkdtempSync(path.join(os.tmpdir(),'kordon-t49-'));
Object.assign(process.env, {TMPDIR:temp+'/', HOME:temp, CFFIXED_USER_HOME:temp});
async function sample(browser,id) {
  const page = await browser.newPage({viewport:{width:1920,height:1080}, deviceScaleFactor:1, locale:'tr-TR'});
  try {
    const errors = [];
    page.on('pageerror', e=>errors.push(e.message));
    page.on('response', r=>{ if(r.status()>=400) errors.push([r.status(),r.url()]); });
    await page.addInitScript(angle=>{
      const watch = new MutationObserver(()=>{
        const meta = document.querySelector('meta[name=ue-args]');
        if (meta) {
          meta.content += ' -T49View='+angle+' -nosound -unattended -nosplash -RenderOffscreen';
          watch.disconnect();
        }
      });
      watch.observe(document,{childList:true,subtree:true});
    },id);
    await page.goto('http://127.0.0.1:'+server.address().port+'/',{waitUntil:'commit'});
    await page.locator('#onay').click();
    await page.locator('#devam').click();
    await page.locator('#tra[data-view="home"]').waitFor({state:'attached',timeout:140000});
    await Promise.all([
      page.waitForEvent('console',{predicate:m=>m.text()==='T49VIEW '+id,timeout:60000}),
      page.locator('[data-action="play"]').click()
    ]);
    const size = await page.locator('canvas').first().evaluate(c=>[c.width,c.height]);
    assert.deepEqual(size,[1920,1080]);
    assert.deepEqual(errors,[]);
    await page.screenshot({path:path.join(out,'web-0'+id+'.png')});
    console.log('T49VIEW',id,size,browser.version());
  } finally { await page.close(); }
}
async function run() {
  fs.mkdirSync(out,{recursive:true});
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const browser = await chromium.launch(backgroundChrome({
    executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    args:['--disable-background-networking','--disable-sync','--disable-component-update',
          '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']
  }));
  try { for(let id=1;id<=9;id++) await sample(browser,id); }
  finally { await browser.close(); }
}
run().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>{
  server.close();fs.rmSync(temp,{recursive:true,force:true});
});
