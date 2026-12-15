(() => {
  'use strict';
  const key='tra.yas18.v1';
  const id=s=>document.getElementById(s);
  const ui=id('tra'), age=id('yas'), rules=id('kural'), template=id('oyun');
  const lite=!id('canvas');
  document.documentElement.lang='tr';
  for(const node of document.body.children)if(node!==ui)node.inert=true;
  function card(){
    age.hidden=true;
    rules.hidden=false;
    ui.dataset.view='rules';
    id('devam').focus({preventScroll:true});
  }
  id('onay').onclick=()=>{
    try{localStorage.setItem(key,'1')}catch{}
    card();
  };
  id('ret').onclick=()=>{
    template.remove();
    ui.remove();
    location.replace('about:blank');
  };
  id('devam').onclick=async()=>{
    if(!template.isConnected||rules.hidden)return;
    template.remove();
    if(lite)ui.remove();
    else{
      age.remove();rules.remove();
      ui.dataset.view='load';
      id('screen').hidden=false;
      id('foot').hidden=false;
    }
    for(const node of document.body.children)node.inert=false;
    // Parser-created scripts inside a template do not run. Recreate them
    // sequentially so the UE gate, menu and loader see the same globals.
    const scripts=Array.from(template.content.querySelectorAll('script'));
    for(const script of scripts)script.remove();
    document.body.append(template.content);
    for(const source of scripts){
      const script=document.createElement('script');
      for(const a of source.attributes)script.setAttribute(a.name,a.value);
      script.textContent=source.textContent;
      const done=script.src&&new Promise(resolve=>{
        script.onload=()=>resolve(true);
        script.onerror=()=>resolve(false);
      });
      document.body.append(script);
      if(done&&!await done){
        if(id('phase'))id('phase').textContent='Oyun başlatılamadı. Sayfayı yenile.';
        break;
      }
    }
  };
  try{if(localStorage.getItem(key)==='1')card()}catch{}
})();
