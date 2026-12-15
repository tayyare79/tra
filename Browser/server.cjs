const fs=require('node:fs'),path=require('node:path'),http=require('node:http');
function serve(root,events=[]){
 root=fs.realpathSync(root);
 const sizes={};
 const rules=fs.readFileSync(path.join(root,'_headers'),'utf8').trim().split(/\n\n+/).map(block=>{
  const [path,...lines]=block.split('\n');
  return {prefix:path.replace(/\*$/,''),lines:lines.map(s=>s.trim())};
 });
 const types={'.html':'text/html; charset=utf-8','.wasm':'application/wasm','.js':'application/javascript','.json':'application/json','.txt':'text/plain; charset=utf-8','.md':'text/plain; charset=utf-8','.webp':'image/webp','.jpeg':'image/jpeg','.jpg':'image/jpeg','.mjs':'application/javascript','.glb':'model/gltf-binary','.png':'image/png','.svg':'image/svg+xml','.css':'text/css'};
 const s=http.createServer((req,res)=>{
  const end=code=>{res.statusCode=code;res.end()};
  if(!['GET','HEAD'].includes(req.method))return end(405);
  try{
   const url=decodeURIComponent(new URL(req.url,'http://localhost').pathname).replace(/^\/+/, '')||'index.html';
   if(!url||url==='_headers'||url.split('/').includes('..'))return end(404);
   const f=fs.realpathSync(path.join(root,url+(url.endsWith('/')?'index.html':''))),st=fs.statSync(f);
   if(!f.startsWith(root+'/')||!st.isFile())return end(404);
   const n=st.size,tag='"'+n+'-'+Math.trunc(st.mtimeMs)+'"';
   res.setHeader('Content-Type',types[path.extname(f)]||'application/octet-stream');
   for(const rule of rules)if(('/'+url).startsWith(rule.prefix)){
    for(const line of rule.lines){
      if(line.startsWith('! '))res.removeHeader(line.slice(2));
      else {const colon=line.indexOf(':');res.setHeader(line.slice(0,colon),line.slice(colon+1).trim());}
    }
   }
   res.setHeader('Accept-Ranges','bytes');res.setHeader('ETag',tag);
   if(req.headers['if-none-match']===tag&&!req.headers.range)return end(304);
   let a=0,b=n-1;
   if(req.headers.range){
    const m=/^bytes=(\d*)-(\d*)$/.exec(req.headers.range);
    a=m&&m[1]?+m[1]:Math.max(0,n-Number(m?.[2]));
    b=m?.[1]&&m[2]?Math.min(n-1,+m[2]):n-1;
    if(!m||a>b||!Number.isSafeInteger(a)){res.setHeader('Content-Range','bytes */'+n);return end(416)}
    res.statusCode=206;res.setHeader('Content-Range',`bytes ${a}-${b}/${n}`);
   }
   res.setHeader('Content-Length',b-a+1);
   if(req.method==='HEAD'||!n)return res.end();
   const started=Date.now();
   res.on('finish',()=>events?.push({url,started,end:Date.now(),status:res.statusCode,wire:b-a+1,raw:res.statusCode===200&&sizes[url]||b-a+1}));
   const stream=fs.createReadStream(f,{start:a,end:b});
   res.on('close',()=>stream.destroy());stream.on('error',()=>res.destroy());stream.pipe(res);
  }catch(e){end(404)}
 });
 return s;
}
module.exports=serve;
if(require.main===module){
 const port=Number(process.argv[2]||8935);
 const s=serve(path.join(__dirname,'yayin'),null);
 s.on('error',e=>{console.error(e.message);process.exitCode=1});
 s.listen(port,'127.0.0.1',()=>console.log('Chrome ile açın  http://127.0.0.1:'+s.address().port+'/\nKapatmak için Ctrl+C'));
}
