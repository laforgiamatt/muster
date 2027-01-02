import {build} from 'esbuild'
const define={}
for(const name of ['live','auth','honours','collection']){
 const key=({collection:'MODEL',honours:'HONOUR'})[name]||name.toUpperCase()
 const script=await build({entryPoints:['local/'+name+'-ui.js'],platform:'browser',bundle:true,minify:true,write:false})
 define[key+'_CLIENT']=JSON.stringify(script.outputFiles[0].text)
}
await build({entryPoints:['local/index.js'],platform:'node',bundle:true,format:'esm',outfile:'local-bundle.js',define})
