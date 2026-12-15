import fs from 'node:fs'
const {MeshoptDecoder:m}=await import("data:text/javascript;base64,"+fs.readFileSync(process.cwd()+'/lite/public/vendor/meshopt.js').toString('base64'))
await m.ready
const b=fs.readFileSync(process.argv[2] ?? "lite/public/assets/simgeler/saat.glb"), n=b.readUInt32LE(12), j=JSON.parse(b.subarray(20,20+n)),bin=b.subarray(28+n)
let data=[],offset=0
for(let v of j.bufferViews){
 const e=v.extensions?.EXT_meshopt_compression
 const x=Buffer.alloc((v.byteLength+3)&~3)
 if(e)m.decodeGltfBuffer(x,e.count,e.byteStride,bin.subarray(e.byteOffset||0,(e.byteOffset||0)+e.byteLength),e.mode,e.filter)
 else bin.copy(x,0,v.byteOffset||0,(v.byteOffset||0)+v.byteLength)
 v.byteOffset=offset;v.buffer=0;delete v.extensions;data.push(x);offset+=x.length
}
j.buffers=[{byteLength:offset}]
for(let k of ['extensionsUsed','extensionsRequired'])j[k]=j[k].filter(x=>x!='EXT_meshopt_compression')
let txt=Buffer.from(JSON.stringify(j));txt=Buffer.concat([txt,Buffer.alloc((-txt.length)&3,32)])
const u=(...a)=>Buffer.from(new Uint32Array(a).buffer)
fs.writeFileSync(process.argv[3] ?? 'Source/Models/SaatAcik.glb',Buffer.concat([u(0x46546c67,2,28+txt.length+offset,txt.length,0x4e4f534a),txt,u(offset,0x004e4942),...data]))
