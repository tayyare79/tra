import backgroundChrome from '../../Browser/arka-plan.cjs';
// Sunucuyu önce python3 tools/serve.py --gzip ile başlat.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const {chromium}=createRequire(import.meta.url)(process.env.PW||'playwright-core');

const drive=process.argv.includes('--drive');
const metal=process.platform==='darwin';
const browser=await chromium.launch(backgroundChrome({
  executablePath:process.env.CHROME_PATH,
  args:metal?['--use-angle=metal','--disable-breakpad','--disable-crashpad']:
    ['--use-angle=swiftshader','--enable-unsafe-swiftshader']
}));
try{
  const page=await browser.newPage({viewport:drive?{width:2560,height:1440}:{width:640,height:360}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('response',r=>{if(!r.ok())errors.push([r.status(),r.url()])});
  page.on('console',m=>{
    if(m.type()==='error')errors.push(m.text());
    if(m.type()==='warning')console.warn(m.text().slice(0,180));
  });
  await page.addInitScript(()=>{
    window.notes=[];
    window.labels=[];
    const start=OscillatorNode.prototype.start;
    OscillatorNode.prototype.start=function(...args){
      notes.push(this.frequency.value);
      return start.apply(this,args);
    };
    const draw=CanvasRenderingContext2D.prototype.fillText;
    CanvasRenderingContext2D.prototype.fillText=function(...args){
      // Tabela atlasları, tenteler ve taksi levhası. Glif testinin yazılarını sayma.
      if([116,483,484,593].includes(args[3]))labels.push(args[0]);
      return draw.apply(this,args);
    };
  });
  await page.goto('http://127.0.0.1:'+Number(process.env.TRA_LITE_PORT||8764)+'/?stats=1&demo=1'+(drive?'&1440':''));
  await page.waitForFunction(()=>window.ilkSunum,
    null,{timeout:120000});
  await page.mouse.click(10,110);
  const metrics=await page.evaluate(()=>{
    const gl=kurye.renderer.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');
    const entries=['navigation','resource'].flatMap(k=>performance.getEntriesByType(k))
      .filter(e=>e.name.startsWith(location.origin));
    const total=key=>entries.reduce((sum,e)=>sum+e[key],0);
    return {renderer:ext&&gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),
      size:[gl.drawingBufferWidth,gl.drawingBufferHeight],requests:entries.length,
      encoded:total('encodedBodySize'),decoded:total('decodedBodySize'),gl:gl.getError()};
  });
  console.log(metrics);
  assert.equal(metrics.gl,0);
  assert(await page.getByText('© OpenStreetMap katkıda bulunanları').isVisible());
  if(drive){
    const run=await page.evaluate(()=>new Promise(resolve=>{
      const start=performance.now(),a=kurye.ride,pack=kurye.scene.getObjectByName('paket');
      let frames=0,prev,minute;
      const events=[];
      function step(){
        const elapsed=performance.now()-start;
        if(a.parcel!==prev){
          prev=a.parcel;
          events.push([a.elapsed,pack.visible,notes.length,document.querySelector('#target').textContent]);
        }
        frames++;
        if(!minute&&elapsed>=60000){
          minute={elapsed,frames,fps:frames*1000/elapsed,hud:document.querySelector('#fps').textContent};
        }
        if(a.ended||elapsed>95000){
          resolve({minute,events,notes,seconds:a.elapsed,metres:a.metres,count:a.count,cash:a.cash});
        }else requestAnimationFrame(step);
      }
      requestAnimationFrame(step);
    }));
    console.log(run);
    assert(run.minute);
    assert.equal(run.count,3);
    assert.equal(run.cash,150);
    assert.deepEqual(run.events.map(e=>e[1]),[true,true,true,false,false,false]);
    assert.deepEqual(run.events.map(e=>e[2]),[2,4,6,9,12,15]);
    assert.equal(new Set(run.events.map(e=>e[3])).size,6);
    await page.evaluate(()=>kurye.begin(false));
    await page.keyboard.press('t');
    await page.waitForFunction(()=>kurye.night.value===1);
    await page.keyboard.press('t');
    await page.waitForFunction(()=>kurye.night.value===0);
    await page.evaluate(()=>kurye.tour(kurye.icons.views.findIndex(v=>v.name==='Cumhuriyet Meydanı')));
    await page.waitForTimeout(650);
    assert(await page.getByText('Cumhuriyet Meydanı',{exact:true}).isVisible());
    if(process.env.SQUARE_PNG)await page.screenshot({path:process.env.SQUARE_PNG});
  }
  const layout=await page.evaluate(async()=>{
    const {g}=kurye;
    const all=grid=>[...new Set([...grid.cells.values()].flat())];
    const props=all(g.props),cars=all(g.parked);
    const counts={},gaps={};
    for(const t of props){
      counts[t.type]=(counts[t.type]||0)+1;
      gaps[t.type]=Math.min(gaps[t.type]??Infinity,g.margin(t));
    }
    const overlap=cars.filter(c=>[...g.props.query(nearby(c,4))].some(q=>{
      if(!['tree','palm'].includes(q.type))return false;
      const dx=q.x-c.x,dz=q.y-c.y,u=Math.cos(c.yaw),v=Math.sin(c.yaw);
      return Math.hypot(Math.max(0,Math.abs(u*dx+v*dz)-c.len/2),
        Math.max(0,Math.abs(u*dz-v*dx)-c.w/2))<q.radius;
    }));
    const {font}=await import('/js/signs.js');
    const canvas=document.createElement('canvas'),ctx=canvas.getContext('2d');
    function glyph(letter){
      ctx.clearRect(0,0,300,150);
      ctx.font='bold 40px '+font;
      ctx.fillText(letter,5,55);
      return canvas.toDataURL();
    }
    const turkish=[...'ÇĞİÖŞÜı'].every((letter,i)=>
      glyph(letter)!==glyph('CGIOSUi'[i])&&glyph(letter)!==glyph('\ufffd'));
    return {counts,gaps,parked:cars.length,overlap:overlap.length,tables:g.tables,turkish,
      labels:labels.length,clear:g.clear({x:-311,y:-210.2},{x:-302,y:-210.2}),
      gl:kurye.renderer.getContext().getError(),speed:kurye.ride.speed};
  });
  console.log(layout);
  assert(layout.clear&&layout.turkish);
  assert.equal(layout.gl,0);
  assert.equal(layout.overlap,0);
  assert.equal(layout.parked,244);
  assert.equal(layout.counts.signal,65);
  assert.equal(layout.counts.terrace,529);
  assert.equal(layout.tables.coast,252);
  assert.equal(layout.tables.mall,107);
  assert.equal(layout.labels,469);
  assert(Object.values(layout.gaps).every(n=>n>0));
  if(!drive)assert(layout.speed>0);
  assert.deepEqual(errors,[]);
}finally{
  await browser.close();
}
