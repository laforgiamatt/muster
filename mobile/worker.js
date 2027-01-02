const base='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'
async function bytes(name){
 const res=await fetch(name)
 if(!res.ok)throw Error('Unable to load '+name)
 return res.arrayBuffer()
}
async function boot(){
 const engine=bytes('./engine.zip?v=340b')
 importScripts(base+'pyodide.js')
 const py=await loadPyodide({indexURL:base})
 await Promise.all([py.loadPackage(['hashlib','ssl']),engine.then(data=>py.unpackArchive(data,'zip'))])
 const handle=py.runPython('from bridge import handle\nhandle')
 postMessage({id:'ready'})
 return {py,handle}
}
const ready=boot()
ready.catch(()=>postMessage({id:'failed'}))
let renderer,printFiles
// On the first export, fetch both archives while the worker initializes.
// Do not consume bandwidth for a player who only builds lists.
function loadPrintFiles(){
 if(!printFiles){
  printFiles=Promise.all([bytes('print-fonts.zip'),bytes('reportlab.zip')])
  printFiles.catch(()=>{printFiles=null})
 }
 return printFiles
}
async function renderTools(py){
 await Promise.all([py.loadPackage(['pillow','charset-normalizer']),loadPrintFiles().then(files=>{for(const data of files)py.unpackArchive(data,'zip')})])
}
let queue=Promise.resolve()
self.onmessage=({data:{id,route,payload}})=>{
 const print=['/pdf','/datasheets','/tts'].includes(route)
 if(print&&!renderer)loadPrintFiles()
 queue=queue.then(async()=>{
  try{
   const {py,handle}=await ready
   if(print){
    if(!renderer)renderer=renderTools(py).catch(e=>{renderer=null;throw e})
    await renderer
    printFiles=null
   }
   if(route==='/pdf'||route==='/datasheets'){
    const names=JSON.parse(handle('/prepare',payload))
    await Promise.all(names.map(async name=>{
     const path='engine/assets/'+name
     if(!py.FS.analyzePath(path).exists)py.FS.writeFile(path,new Uint8Array(await bytes('./'+name)))
    }))
   }
   const result=handle(route,payload)
   if(typeof result==='string')postMessage({id,result})
   else{
    try{const data=result.toJs();postMessage({id,result:data},[data.buffer])}finally{result.destroy()}
   }
  }catch(e){postMessage({id,error:String(e).trim().split('\n').pop()})}
 })
}
