(() => {
  'use strict';
  const REPOSITORY_URL = ''; // Açık kaynak deposu duyurulduğunda buraya ekle.
  const key='tra.izmir.v1';
  const id=s=>document.getElementById(s), ui=id('tra'), screen=id('screen'), footer=id('foot');
  const config={quality:2,master:80,music:65};
  let storage=true, running=false, words=null, lastMenu='home', stopped=false;
  try {
    const saved=JSON.parse(localStorage.getItem(key));
    for(const k in config) if(Number.isInteger(saved?.[k]))config[k]=Math.max(0,Math.min(k==='quality'?2:100,saved[k]));
  }catch{storage=false}
  const read=i=>words?Atomics.load(words,i):0;
  function sync(save=false){
    if(save)try{localStorage.setItem(key,JSON.stringify(config))}catch{storage=false}
    if(words){
      Atomics.store(words,1,config.quality);
      Atomics.store(words,2,config.master);
      Atomics.store(words,3,config.music);
      Atomics.store(words,0,running?1:0);
    }
    if(id('remember'))id('remember').textContent=storage?'Değişiklikler bu tarayıcıya kaydedilir.':'Depolama kapalı. Ayarlar bu sekmede geçerli.';
  }
  window.traConnect=(memory,offset)=>{
    words=new Int32Array(memory,offset,32+16384);
    sync();
  };
  const icons={
    play:'<path fill="currentColor" stroke="none" d="M5 3q0-2 2-1l15 9q1 1 0 2L7 22q-2 1-2-1Z"/>',
    controls:'<rect x="1" y="5" width="22" height="14" rx="3"/><path d="M5 9h1m3 0h1m3 0h1m3 0h1M5 12h1m3 0h1m3 0h1m3 0h1M8 15h8"/>',
    settings:'<path d="M3 6h4m4 0h10M3 12h10m4 0h4M3 18h4m4 0h10"/><circle cx="9" cy="6" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="9" cy="18" r="2"/>',
    contribute:'<circle cx="8" cy="7" r="4"/><path d="M1 21v-2a7 6 0 0 1 14 0v2m3-16v8m-4-4h8"/>',
    about:'<circle cx="12" cy="12" r="10"/><path d="M12 11v6m0-10v.6"/>',
    home:'<path d="M2 11 12 2l10 9M5 10v11h14V10M10 21v-7h4v7"/>'
  };
  const btn=(action,label)=>'<button data-action="'+action+'" class="'+(action==='play'?'primary':'')+'"><svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" aria-hidden="true">'+icons[action]+'</svg>'+label+'</button>';
  const back='<button class="back" data-action="back">← Geri</button>';
  const light='<a href="./hafif/">Hafif sürümü dene ↗</a>';
  const hints='<span><kbd>↑ ↓</kbd> Seç</span><span><kbd>Enter</kbd> Onayla</span>';
  const actions=()=>[...ui.querySelectorAll('button,input,a')];
  const focus=(el,pad=false)=>{
    ui.querySelectorAll('[data-pad]').forEach(e=>delete e.dataset.pad);
    if(el){el.focus({preventScroll:true});if(pad)el.dataset.pad='';el.scrollIntoView({block:'nearest'})}
  };
  function show(view,from){
    const prev=ui.dataset.view;
    if(view==='play'){
      running=true;ui.hidden=true;ui.dataset.view='play';ui.dataset.session='yes';
      id('canvas').focus();window.Module?.ueAudioContext?.resume().catch(()=>{});sync();return;
    }
    if(view==='back')return show(lastMenu,prev);
    if(view==='reload')return location.reload();
    running=false;sync();ui.hidden=false;ui.dataset.view=view;
    if(document.pointerLockElement)document.exitPointerLock();
    footer.innerHTML=hints+'<span><kbd>Esc</kbd> Geri</span>';
    let title='',html='';
    if(view==='home'||view==='pause'){
      const home=view==='home';
      lastMenu=view;
      footer.innerHTML=hints+(home?'': '<span><kbd>Esc</kbd> Devam</span>');
      screen.innerHTML=(home?'':'<h2>Oyun duraklatıldı</h2>')+'<nav aria-label="Oyun menüsü">'+
        btn('play',home?'Oyna':'Devam')+(home?btn('controls','Kontroller'):'')+btn('settings','Ayarlar')+
        (home?btn('contribute','Katkı ver')+btn('about','Hakkında'):btn('home','Ana menü'))+'</nav>';
      if(home&&ui.dataset.session==='yes')footer.innerHTML+='<span>Oyna ile kaldığın yerden devam et.</span>';
    }else{
      if(view==='settings'){
        title='Ayarlar';
        const slider=(k,label)=>'<label class="setting">'+label+'<div><input type="range" aria-label="'+label+'" min="0" max="100" step="5" data-volume="'+k+'" value="'+config[k]+'"><output>%'+config[k]+'</output></div></label>';
        html='<div class="setting">Grafik kalitesi<div>'+['Düşük','Orta','Yüksek'].map((q,i)=>'<button data-quality="'+i+'" aria-pressed="'+(i===config.quality)+'">'+q+'</button>').join('')+'</div></div>'+
          slider('master','Ana ses')+slider('music','Müzik / radyo')+
          '<p class="note">Menüde fareyi veya yön tuşlarını kullan. Sürüşte W A S D, radyoyu açıp kapatmak için T.<br><span id="remember"></span></p>';
      }else if(view==='controls'){
        title='Kontroller';
        html='<p>Sarı işaretten paketi al, süre bitmeden yeşil işarete götür. Yaklaşınca teslimat otomatik yapılır.</p>'+
          [['W / S','Gaz / fren ve geri'],['A / D','Sola / sağa dön'],['Boşluk','El freni ve kayma'],['H / T','Korna / radyo'],['R / M','Başlangıca dön / sonraki durak'],['Esc','Duraklat / devam et']].map(([k,v])=>'<div class="row"><kbd>'+k+'</kbd><span>'+v+'</span></div>').join('')+
          '<p class="note">Menüde fare veya yön tuşları ve Enter. Kumandada yön tuşları, A ve B. Sürüşte sol çubuk ve tetikler, duraklatmak için Start.</p>';
      }else if(view==='contribute'){
        title='Katkı ver';
        html='<p>İzmir’i birlikte büyütelim. Mahallendeki yol hatalarını bildir, erişilebilirliği test et veya kendi yaptığın 3B modellerle katıl.</p><p>Bir hata bildirirken konumu, tarayıcını ve aynı sorunu nasıl gördüğünü yaz.</p>'+
          (REPOSITORY_URL?'<a id="repo">Kaynak kodunu aç ↗</a>':'<span class="soon">Açık kaynak deposu yakında</span>');
      }else if(view==='about'){
        title='Hakkında';
        html='<p>TRA · İzmir Kurye<br>Kordon’dan Konak’a bir kurye vardiyası.</p><p>Bu sürüm Unreal Engine 5.9 ile çalışır. Motor, Fab içerikleri, müzik ve marka kendi lisanslarına tabidir. Hafif sürümün oyun kodu MIT lisanslıdır.</p><p>Harita verileri ODbL kapsamında.<br>© OpenStreetMap katkıda bulunanları</p><p class="note"><a href="lisanslar.txt" target="_blank" rel="noopener">İçerik lisansları</a><a href="NOTICES.txt" target="_blank" rel="noopener">Motor bildirimleri</a><br>'+light+'</p>';
      }
      screen.innerHTML='<div class="panel"><h2>'+title+'</h2>'+html+back+'</div>';
      if(id('repo'))id('repo').href=REPOSITORY_URL;
      sync();
    }
    focus(screen.querySelector('[data-action="'+from+'"]')||screen.querySelector('[aria-pressed=true]')||actions()[0]);
  }
  function fail(reason){
    if(stopped)return;
    stopped=true;running=false;sync();ui.hidden=false;ui.dataset.view='error';
    screen.innerHTML='<div class="panel" role="alert"><p></p><p class="note">WebGPU ve donanım hızlandırması açık bir masaüstü Chrome kullan. Bu Mac’te Chrome 158 ile test edildi.</p>'+light+'<button class="back" data-action="reload">Yeniden dene</button></div>';
    screen.querySelector('p').textContent=reason;
    footer.innerHTML='';focus(actions()[0]);
  }
  ui.addEventListener('click',e=>{
    const b=e.target.closest('button');if(!b)return;
    if(b.dataset.quality!==undefined){
      config.quality=+b.dataset.quality;sync(true);
      screen.querySelectorAll('[data-quality]').forEach(q=>q.setAttribute('aria-pressed',q===b));return;
    }
    if(b.dataset.action)show(b.dataset.action);
  });
  ui.addEventListener('input',e=>{
    const el=e.target,k=el.dataset.volume;
    if(k){config[k]=el.valueAsNumber;el.nextElementSibling.textContent='%'+config[k];sync(true)}
  });
  function navigate(k,pad=false){
    if(k==='Escape'){
      if(running)show('pause');
      else if(ui.dataset.view==='pause')show('play');
      else if(!['load','home','error'].includes(ui.dataset.view))show('back');
      return;
    }
    const list=actions(),el=document.activeElement,i=list.indexOf(el);
    if(!list.length)return;
    if(k==='Enter'||k===' '){(list[i]||list[0]).click();return}
    const side=k==='ArrowLeft'||k==='ArrowRight',d=k==='ArrowUp'||k==='ArrowLeft'?-1:1;
    if(side&&el?.type==='range'){
      if(d>0)el.stepUp();else el.stepDown();
      el.dispatchEvent(new Event('input',{bubbles:true}));return;
    }
    if(side&&el?.hasAttribute('data-quality')){
      const b=screen.querySelector('[data-quality="'+((+el.dataset.quality+d+3)%3)+'"]');b.click();focus(b,pad);return;
    }
    focus(list[(Math.max(0,i)+d+list.length)%list.length],pad);
  }
  window.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.metaKey||e.altKey)return;
    if(running&&e.key!=='Escape')return;
    e.stopImmediatePropagation();
    if(e.key==='Tab')return;
    e.preventDefault();
    if(!e.repeat||e.key.startsWith('Arrow'))navigate(e.key);
  },true);
  window.addEventListener('keyup',e=>{if(!running||e.key==='Escape')e.stopImmediatePropagation()},true);
  window.addEventListener('blur',()=>{if(running)show('pause')});
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&running)show('pause')});
  let prev='',repeat=0;
  function pads(t){
    requestAnimationFrame(pads);
    const g=Array.from(navigator.getGamepads?.()||[]).find(Boolean);
    if(!g){prev='';return}
    const b=n=>g.buttons[n]?.pressed;
    const k=b(9)||b(1)?'Escape':b(0)?'Enter':b(12)||g.axes[1]<-.6?'ArrowUp':b(13)||g.axes[1]>.6?'ArrowDown':b(14)||g.axes[0]<-.6?'ArrowLeft':b(15)||g.axes[0]>.6?'ArrowRight':'';
    if(k&&(!running||b(9))&&(k!==prev||k.startsWith('Arrow')&&t>repeat)){
      navigate(k,true);repeat=t+(k===prev?120:390);
    }
    prev=k;
  }
  requestAnimationFrame(pads);
  document.documentElement.lang='tr';
  const blocked=reason=>{fail(reason);return new Promise(()=>{})};
  window.ueStartGate=Promise.resolve(window.ueStartGate).then(async()=>{
    if(!isSecureContext||!crossOriginIsolated||typeof SharedArrayBuffer==='undefined')
      return blocked('Güvenli oyun sayfası açılamadı. Yerelde node Browser/server.cjs ile başlatıp yazdığı adresi aç.');
    if(!navigator.serviceWorker||!window.DecompressionStream)return blocked('Bu tarayıcı oyun parçalarını birleştiremiyor. Önbellek erişimini kontrol et.');
    try{
      const adapter=await navigator.gpu?.requestAdapter({powerPreference:'high-performance'});
      if(!adapter)return blocked('WebGPU kullanılamıyor. Chrome ayarlarında grafik hızlandırmayı aç ve tarayıcıyı yeniden başlat.');
      if(!adapter.features.has('texture-compression-bc'))return blocked('Bu grafik birimi oyunun BC doku sıkıştırmasını desteklemiyor.');
    }catch{return blocked('WebGPU başlatılamadı. Grafik hızlandırmayı kontrol et.')}
    id('gpu').textContent='WebGPU ✓';
    id('phase').textContent='Oyun hazırlanıyor';
  });
  const fmt=n=>(n/1e6).toFixed(1).replace('.',',');
  let high=0, ready=false;
  let tier=new URLSearchParams(location.search).get('tier');
  window.addEventListener('ue-webgpu-tier',e=>{tier=e.detail.tier});
  window.addEventListener('ue-ready',()=>{ready=true});
  function load(){
    if(stopped)return;
    if(document.body.dataset.cover==='error'||id('error-text')?.textContent.trim())return fail('Oyun başlatılamadı. Bağlantıyı, boş alanı ve grafik desteğini kontrol et.');
    const boot=window.ueBootDownload;
    if(boot?.total){
      // UE adds the renderer-specific shaders after the initial file list.
      // Fully cached reads may deliver no per-file progress events at all.
      const total=Math.max(boot.total,window.traSizes?.[tier]||0);
      const cached=!boot.netBytes&&navigator.serviceWorker.controller;
      const bytes=ready?total:Math.min(total,boot.bytes);
      high=Math.max(high,Math.min(100,Math.floor(100*bytes/total)));
      id('phase').textContent=high===100?'İzmir hazırlanıyor':cached?'Önbellek kontrol ediliyor':'Oyun indiriliyor';
      id('pct').textContent='%'+high;
      ui.querySelector('progress').value=high;
      id('mb').textContent=fmt(bytes)+' / '+fmt(total)+' MB'+(cached&&ready?' · Önbellek':'');
    }
    if(read(4)===2&&document.body.dataset.cover==='lifted'){show('home');return}
    requestAnimationFrame(load);
  }
  for(const event of ['ue-error','ue-exit'])addEventListener(event,()=>fail('Oyun durdu. Sayfayı yenile veya hafif sürüme geç.'));
  requestAnimationFrame(load);
})();
