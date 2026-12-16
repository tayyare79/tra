"""Prepare a private static site from a local UE archive. No network access."""
from pathlib import Path
from kapili import kapili
import gzip,hashlib,shutil,json,sys
base=Path(__file__).resolve().parent
src=base/'work/archive/Wasm'
out=base/'work/new'
M=1024**2
assert shutil.disk_usage(base).free>48*1024**3
assert (src/'wasm-cache.json').exists()
if out.exists() or (base/"yayin").exists():sys.exit("Eski work/new veya yayin klasörünü önce ayır.")
out.mkdir()
(out/'parts').mkdir()
def save(p,v):p.write_text(json.dumps(v,indent=1,ensure_ascii=False)+'\n')
entries=json.loads((src/'wasm-cache.json').read_text())
lookup={e['url']:e for e in entries}
sizes={}
for p in sorted(src.rglob('*')):
 if not p.is_file() or p.suffix in ('.br','.gz') or p.name.startswith('.'):continue
 u=p.relative_to(src).as_posix()
 dest=out/u
 dest.parent.mkdir(exist_ok=True,parents=True)
 size=p.stat().st_size
 if u in lookup:lookup[u]['br']=0
 if size<24*M and not (p.suffix=='.pak' and size>2*M):
  shutil.copyfile(p,dest)
  continue
 e=lookup[u]
 assert not e.get('late') and 'body' not in e and size==e['size']
 h=hashlib.sha1()
 e['parts']=[]
 with p.open('rb') as f:
  while b:=f.read(16*M):
   h.update(b)
   candidate=gzip.compress(b,compresslevel=9 if p.suffix=='.wasm' else 5,mtime=0)
   payload=candidate if len(candidate)+65536<len(b) else b
   zipped=payload is not b
   digest=hashlib.sha1(payload).hexdigest()
   url='parts/'+digest+('.gzip.bin' if zipped else '.bin')
   (out/url).write_bytes(payload)
   sizes[url]=len(b)
   e['parts'].append(dict(url=url,sha1=digest,size=len(payload)))
 assert h.hexdigest()==e['sha1']
 print(u,len(e['parts']),size,sum(a['size'] for a in e['parts']))
save(out/'wasm-cache.json',entries)
sw=out/'sw.js'
s=sw.read_text()
assert s.count('bodies.push(response.body);')==1
# Each gzip payload is a separate file with no HTTP Content-Encoding.
# Decode inside the worker before UE checks the full SHA1 and handles Range reads.
sw.write_text(s.replace('bodies.push(response.body);',"""bodies.push(part.url.endsWith('.gzip.bin')
      ? response.body.pipeThrough(new DecompressionStream('gzip')) : response.body);"""))
shutil.copyfile(base/'_headers',out/'_headers')
# Preserve the engine cache hashes. Amend only the HTML shell and byte accounting.
h=out/'index.html'
html=h.read_text().replace('<title>Kordon</title>','<title>TRA · İzmir Kurye</title>')
html=html.replace('</head>','''<link rel="stylesheet" href="menu.css">
<script>
{ const u=new URL(location.href); if(!u.searchParams.has('tier')){
 u.searchParams.set('tier','deferred');history.replaceState(null,'',u);
} }
</script></head>''')
hook='<script src="wasm-gate.js"></script>'
assert hook in html and 'name="ue-query-args" content="all"' not in html
menu=(base/'menu.html').read_text()
# The WebGPU texture streamer can leave the facade atlas at its smallest
# mip in static views. Use the resident, device-profile-capped mip chain.
args='<meta name="ue-args" content="'
assert html.count(args)==1
html=html.replace(args,args+'-NoTextureStreaming ')
html=kapili(html,menu)
html=html.replace('const lock = () => {','const lock = () => { return;')
def wire(e):return sum(x['size'] for x in e['parts']) if e.get('parts') else e['size']
needed=sum(wire(e) for e in entries if '/Binaries/Wasm/' in e['url'] or '/Content/Paks/' in e['url'])
shaders=sum(wire(e) for e in entries if e.get('tier')=='deferred' and Path(e['url']).name.startswith(('GlobalShaderCache-','ShaderArchive-Global-','PipelinePrewarm-')))
html=html.replace('<script src="menu.js">','<script>window.traSizes='+json.dumps(dict(forward=needed,deferred=needed+shaders))+'</script><script src="menu.js">')
h.write_text(html)
loader=out/'wasm-loader.js'
s=loader.read_text()
assert 'const wire = f => f.br || f.size;' in s
loader.write_text(s.replace('const wire = f => f.br || f.size;', 'const wire = f => f.parts?.length ? f.parts.reduce((n,p)=>n+p.size,0) : f.br || f.size;'))
shutil.copytree(base/'web',out,dirs_exist_ok=True)
light=base.parent/'lite'
assert json.loads((light/'public/assets/simgeler/optional.json').read_text())==[]
assert not (light/'public/assets/simgeler/anit.glb').exists()
shutil.copyfile(light/'docs/gorseller/surus.webp',out/'sahil.webp')
shutil.copytree(light/'public',out/'hafif',ignore=shutil.ignore_patterns('_headers','.*'))
litepage=out/'hafif/index.html'
litepage.write_text(kapili(litepage.read_text(),menu,True))
shutil.copyfile(light/'LICENSE',out/'hafif/LICENSE.txt')
credits=['LISANSLAR.md','ACIK_KAYNAK_NOTU.md','FAB_VARLIKLARI.md','lite/public/assets/LISANSLAR.md','LICENSE']
(out/'lisanslar.txt').write_text('\n\n'.join((base.parent/f).read_text() for f in credits))
for e in entries:
 if 'parts' not in e:continue
 h=hashlib.sha1()
 for part in e['parts']:
  b=(out/part['url']).read_bytes()
  assert hashlib.sha1(b).hexdigest()==part['sha1']
  h.update(gzip.decompress(b) if part['url'].endswith('.gzip.bin') else b)
 assert h.hexdigest()==e['sha1']
files=[p for p in out.rglob('*') if p.is_file()]
largest=max(files,key=lambda p:p.stat().st_size)
r=dict(files=len(files),stored=sum(p.stat().st_size for p in files),max=largest.stat().st_size,largest=str(largest.relative_to(out)),parts=len(sizes))
assert r['max']<25*M and len(files)<20000
assert not any(p.is_symlink() for p in out.rglob('*'))
print(r)
save(base/'work/boyut.json',r)
dest=base/'yayin'
out.rename(dest)
