import catalog from './models.json'
const el=id=>document.getElementById(id)
const output=el('collectionMessage')
let saved={}, request
const total=counts=>Object.values(counts).reduce((a,b)=>a+b,0)
const valid=(army,counts)=>Object.hasOwn(catalog,army)&&counts&&Object.keys(counts).length===Object.keys(catalog[army].units).length&&Object.keys(catalog[army].units).every(id=>Number.isInteger(counts[id])&&counts[id]>=0&&counts[id]<=200)
const countLabel=c=>total(c)+' models'
function review(){
 if(!request)return
 const {army,mode,counts,origin}=request
 const prior=saved[army]
 const upload=mode==='upload'
 el('models').open=true
 el('transfer').hidden=false
 el('transferTitle').textContent=(upload?'Save to profile · ':'Send to builder · ')+catalog[army].name
 el('transferInfo').textContent=origin+' · '+(prior?'Account has '+countLabel(prior.counts):'No account copy')+'. '+(upload?'Only this army’s saved counts will be replaced.':'Return to the builder and review before saving on this device.')
 const chosen=upload?counts:prior?.counts
 el('confirmTransfer').hidden=!chosen
 el('confirmTransfer').textContent=upload?'Save to profile':'Send to builder'
 el('previewCounts').replaceChildren()
 if(chosen)for(const [key,name] of Object.entries(catalog[army].units)){
  const li=document.createElement('li');li.textContent=name+' × '+chosen[key];el('previewCounts').append(li)
 }
 el('models').scrollIntoView({block:'start'})
}
async function change(data){
 const res=await fetch('/collection',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
 if(!res.ok)throw Error('Check your sign-in and reload the builder before retrying.')
 saved=await res.json()
 el('stored').replaceChildren()
 for(const [army,row] of Object.entries(saved)){
  const item=document.createElement('p')
  item.textContent=catalog[army].name+' · '+countLabel(row.counts)+' · '+row.updated.slice(0,10)+' '
  const download=document.createElement('button')
  download.className='minor';download.textContent='Export CSV'
  download.onclick=()=>{
   const text=['Unit,Models',...Object.entries(catalog[army].units).map(([id,name])=>name+','+row.counts[id])].join('\n')
   const a=document.createElement('a')
   a.href=URL.createObjectURL(new Blob([text],{type:'text/csv'}));a.download=army+'-collection.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
  }
  const del=document.createElement('button');del.textContent='Remove';del.className='minor'
  del.onclick=()=>{if(confirm('Remove this army from your profile? Local counts stay on your device.'))change({action:'remove',army}).then(review).catch(fail)}
  item.append(download,del);el('stored').append(item)
 }
}
function fail(e){output.textContent=e.message}
const ready=change({action:'list'}).catch(fail)
el('confirmTransfer').onclick=async()=>{
 const {army,mode,origin,counts}=request
 const button=el('confirmTransfer');button.disabled=true
 try{
  if(mode==='upload')await change({action:'save',army,counts})
  if(!window.opener||window.opener.closed)throw Error('Builder window closed. Reopen My collection to reconnect.')
  window.opener.postMessage({type:'muster-result',army,mode,counts:mode==='restore'?saved[army].counts:undefined},origin)
  el('transfer').hidden=true
  output.textContent=mode==='upload'?'Saved to your account. Return to the builder.':'Sent. Return to the builder and choose Save collection to keep these counts.'
 }catch(e){fail(e)}finally{button.disabled=false}
}
if(window.opener){
 addEventListener('message',async event=>{
  const x=event.data
  if(event.source!==window.opener||request||x?.type!=='muster-transfer')return
  if(event.origin!=='http://localhost:8787')return
  if(!Object.hasOwn(catalog,x.army)||!['upload','restore'].includes(x.mode)||x.mode==='upload'&&!valid(x.army,x.counts))return
  request={...x,origin:event.origin}
  await ready
  review()
 })
 window.opener.postMessage({type:'muster-ready'},'*')
}
