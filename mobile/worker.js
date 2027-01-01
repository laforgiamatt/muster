importScripts('https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js')
async function boot(){
 const py=await loadPyodide({indexURL:'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'})
 await Promise.all([py.loadPackage(['pillow','charset-normalizer','hashlib','ssl']),
  ...['reportlab.zip','engine.zip'].map(async name=>{
   const res=await fetch(name)
   if(!res.ok)throw Error(name)
   py.unpackArchive(await res.arrayBuffer(),'zip')
  })])
 return py.runPython('from bridge import handle\nhandle')
}
const ready=boot()
self.onmessage=async({data:{id,route,payload}})=>{
 try{
  const handle=await ready
  const result=handle(route,payload)
  if(typeof result==='string')postMessage({id,result})
  else{
   try{postMessage({id,result:result.toJs()})}finally{result.destroy()}
  }
 }catch(e){postMessage({id,error:String(e).trim().split('\n').pop()})}
}
