// The static catalogue and exact default list work before WebAssembly starts.
const mobileRequest=(()=>{
 let worker,next=0,failed=false,ready=false
 const waiting=new Map()
 const boot=()=>document.getElementById('boot')
 const message=''
 function failure(){
  failed=true
  boot().textContent='Roster engine unavailable. Reload to retry. Game history and the guide are still available.'
  for(const {reject} of waiting.values())reject(Error('Engine unavailable'))
  waiting.clear()
 }
 function start(){
  if(worker||failed)return
  worker=new Worker('./worker.js?v=340')
  worker.onerror=failure
  worker.onmessage=({data:{id,result,error}})=>{
   if(id==='ready'){ready=true;boot().textContent=message;return}
   if(id==='failed'){failure();return}
   const {route,resolve}=waiting.get(id)
   waiting.delete(id)
   resolve(error?Response.json({error},{status:400}):new Response(result,{headers:{'Content-Type':['/pdf','/datasheets'].includes(route)?'application/pdf':'application/json'}}))
  }
 }
 function defaultList(x){
  const data=starter.armies.AC
  return x.army==='AC'&&x.limit===1000&&!x.manual&&x.auto&&x.shared&&x.seed===0&&
   !x.warlordSlot&&!x.ally&&!x.disposition&&!x.opponent&&!x.export&&!x.pins.length&&
   !Object.keys(x.edits).length&&JSON.stringify(x.detachments)===JSON.stringify(data.defaults)&&
   data.units.every(u=>x.owned[u.id]===u.owned)
 }
 return async(route,payload)=>{
  if(route==='/data'){
   boot().textContent=message
   if(!navigator.connection?.saveData)setTimeout(start,1600)
   return Response.json(starter.armies)
  }
  if(route==='/gallery')return Response.json(starter.gallery)
  if(route==='/plan'&&defaultList(JSON.parse(payload)))return Response.json(starter.first)
  if(failed)throw Error('Engine unavailable')
  if(!ready)boot().textContent='Loading army rules for your selection…'
  start()
  return new Promise((resolve,reject)=>{
   const id=++next
   waiting.set(id,{route,resolve,reject})
   worker.postMessage({id,route,payload})
  })
 }
})()
