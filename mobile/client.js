// The static catalogue and exact default list work before WebAssembly starts.
const mobileRequest=(()=>{
 let worker,next=0,failed=false,ready=false
 const waiting=new Map()
 // Coalesce identical public presets. Each caller gets a fresh response body.
 const presets=new Map()
 function planPreset(file){
  if(!presets.has(file)){
   presets.set(file,fetch('./'+file).then(async response=>{
    if(!response.ok)throw Error('Preset unavailable')
    return response.json()
   }).catch(error=>{presets.delete(file);throw error}))
  }
  return presets.get(file)
 }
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
  worker=new Worker('./worker.js?v=340b')
  worker.onerror=failure
  worker.onmessage=({data:{id,result,error}})=>{
   if(failed)return
   if(id==='ready'){ready=true;boot().textContent=message;return}
   if(id==='failed'){failure();return}
   const pending=waiting.get(id)
   if(!pending)return
   const {route,resolve}=pending
   waiting.delete(id)
   resolve(error?Response.json({error},{status:400}):new Response(result,{headers:{'Content-Type':['/pdf','/datasheets'].includes(route)?'application/pdf':'application/json'}}))
  }
 }
 function defaultList(x){
  const data=starter.armies[x.army]
  return data&&!x.manual&&x.auto&&x.shared&&x.seed===0&&
   !x.ally&&!x.disposition&&!x.opponent&&!x.export&&!x.pins.length&&
   !Object.keys(x.edits).length&&JSON.stringify(x.detachments)===JSON.stringify(data.defaults)&&
   data.units.every(u=>x.owned[u.id]===u.owned)
 }
 return async(route,payload)=>{
  if(route==='/data'){
   boot().textContent=message
   return Response.json(starter.armies)
  }
  if(route==='/gallery')return Response.json(starter.gallery)
  if(route==='/plan'&&!ready){
   const x=JSON.parse(payload)
   if(defaultList(x)){
    const file=presetsByArmy[x.army+'-'+x.limit+'-'+(x.warlordSlot||'')]
    if(file==='inline')return Response.json(starter.first)
    if(file){
     try{
      return Response.json(await planPreset(file))
     }catch{} // An old tab may refer to a previous build. Use the live planner.
    }
   }
  }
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
