const $=id=>document.getElementById(id)
function add(parent,tag,value){
 const node=document.createElement(tag);node.textContent=value;parent.append(node);return node
}
let working=false
async function send(action,data={}){
 if(working)return
 working=true;$('campaignAdd').querySelector('button').disabled=true
 try{
  const res=await fetch('/honours',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action,...data})})
  const rows=await res.json()
  if(!res.ok)throw Error(rows.error||'Sign in again to reopen your awards.')
  $('awardStatus').textContent=action==='list'?'':action==='award'?'Battle honour recorded.':'Roster records updated.'
  $('awardList').replaceChildren()
  for(const row of rows){
   const box=add($('awardList'),'details','')
   box.open=data.id===row.id||action==='create'&&row===rows[0]
   add(box,'summary',row.title+' · '+row.army+' · '+row.awards.length)
   for(const a of row.awards){
    add(box,'strong',a.name)
    add(box,'p',row.units[a.unit]+' · '+a.date+(a.note?' · '+a.note:''))
    const remove=add(box,'button','Remove honour');remove.className='minor'
    remove.onclick=()=>{if(confirm('Remove this award?'))send('revoke',{id:row.id,award:a.id})}
   }
   const form=add(box,'form','')
   const unit=add(add(form,'label','Unit'),'select','')
   row.units.forEach((s,i)=>unit.add(new Option(s,i)))
   const award=add(add(form,'label','Battle honour'),'input','')
   award.required=true;award.maxLength=80
   const note=add(add(form,'label','Campaign note (optional)'),'input','');note.maxLength=240
   add(form,'button','Add honour')
   form.onsubmit=e=>{e.preventDefault();send('award',{id:row.id,unit:+unit.value,name:award.value.trim(),note:note.value.trim()})}
   const remove=add(box,'button','Remove roster and honours');remove.className='minor'
   remove.onclick=()=>{if(confirm('Remove this campaign roster and all of its honours?'))send('remove',{id:row.id})}
  }
 }catch(e){$('awardStatus').textContent=e.message}
 finally{working=false;$('campaignAdd').querySelector('button').disabled=false}
}
$('campaign').ontoggle=()=>{if($('campaign').open)send('list')}
$('campaignAdd').onsubmit=async e=>{
 e.preventDefault()
 try{
  const file=$('armyFile').files[0]
  if(file.size>32000)throw Error()
  const r=JSON.parse(await file.text())
  if(r.version!==1||!Array.isArray(r.units))throw Error()
  await send('create',{title:$('campaignName').value.trim(),army:r.army,units:r.units.map(u=>u.slot)})
 }catch{$('awardStatus').textContent='Choose a Muster roster JSON from Rosters → Share file.'}
}
