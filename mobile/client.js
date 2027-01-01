const mobileRequest=(()=>{
 const worker=new Worker('./worker.js')
 const waiting=new Map()
 let next=0, failed=false
 function failure(){
  failed=true
  document.getElementById('boot').textContent='Unable to load the army builder. Check your connection and reload. The guide is still available.'
  for(const {reject} of waiting.values())reject(Error('Engine unavailable'))
  waiting.clear()
 }
 worker.onerror=failure
 worker.onmessage=({data:{id,result,error}})=>{
  const {route,resolve}=waiting.get(id)
  waiting.delete(id)
  if(route==='/data'){
   if(error)failure()
   else document.getElementById('boot').textContent='Mobile edition • Rosters stay in this browser. Check current rules and points before play.'
  }
  resolve(error ? Response.json({error},{status:400}) : new Response(result,{headers:{'Content-Type':['/pdf','/datasheets'].includes(route)?'application/pdf':'application/json'}}))
 }
 return (route,payload='')=>new Promise((resolve,reject)=>{
  if(failed)return reject(Error('Engine unavailable'))
  const id=++next
  waiting.set(id,{route,resolve,reject})
  worker.postMessage({id,route,payload})
 })
})()
