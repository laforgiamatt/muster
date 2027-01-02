// The static catalogue works before WebAssembly starts.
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
  worker=new Worker('./worker.js?v=340b')
  worker.onerror=failure
  worker.onmessage=({data:{id,result,error}})=>{
   if(failed)return
   if(id==='ready'){ready=true;boot().textContent=message;return}
   if(id==='failed'){failure();return}
   const pending=waiting.get(id)
   if(!pending)return
   const {route,resolve,key,payload,revision}=pending
   if(!error&&key&&!groupPool&&!fixedPool){
    try{
     const build=document.querySelector('meta[name=muster-build]').content
     if(localStorage.musterV1===revision)localStorage.setItem(key,JSON.stringify({build,payload,result:JSON.parse(result)}))
    }catch{} // Storage is optional. An uncached plan is still usable.
   }
   waiting.delete(id)
   resolve(error?Response.json({error},{status:400}):new Response(result,{headers:{'Content-Type':['/pdf','/datasheets'].includes(route)?'application/pdf':'application/json'}}))
  }
 }
 return async(route,payload)=>{
  if(route==='/data'){
   boot().textContent=message
   return Response.json(starter.armies)
  }
  if(route==='/gallery')return Response.json(starter.gallery)
  // Reuse only a matching on-device auto build. Never retain group or account data.
  let key,revision
  if(route==='/plan'&&!groupPool&&!fixedPool){
   const x=JSON.parse(payload)
   if(!x.manual&&!x.export&&!x.pins.length&&!Object.keys(x.edits).length&&x.seed===0&&
      [500,1000,1500,2000].includes(x.limit)){
    try{
     revision=localStorage.musterV1
     if(revision&&revision===JSON.stringify(storage)){
      key='muster.localPlan.'+x.army+'.'+x.limit
      const cached=JSON.parse(localStorage.getItem(key))
      const build=document.querySelector('meta[name=muster-build]').content
      if(cached?.build===build&&cached.payload===payload)return Response.json(cached.result)
     }
    }catch{}
   }
  }
  if(failed)throw Error('Engine unavailable')
  if(!ready)boot().textContent='Loading army rules for your selection…'
  start()
  return new Promise((resolve,reject)=>{
   const id=++next
   waiting.set(id,{route,resolve,reject,key,payload,revision})
   worker.postMessage({id,route,payload})
  })
 }
})()
