import catalog from './models.json'
const text=(s,n)=>typeof s==='string'&&s.trim().length&&s.length<=n&&!/[<>\p{C}]/u.test(s)
export async function honours(req,db,uid,json){
 if(!uid)return json({},401)
 if(req.method!=='POST'||req.headers.get('origin')!==new URL(req.url).origin||req.headers.get('content-type')!=='application/json'||Number(req.headers.get('content-length')??Infinity)>4096)return json({},403)
 const x=await req.json().catch(()=>null)
 const bad=()=>json({error:'Check your roster, unit and award details.'},400)
 if(!x)return bad()
 if(x.action==='create'){
  if(!text(x.title,64)||!Object.hasOwn(catalog,x.army)||!Array.isArray(x.units)||!x.units.length||x.units.length>60)return bad()
  const units=[]
  for(const slot of x.units){
   if(typeof slot!=='string'||!/^\d{1,6}-\d{1,2}$/.test(slot))return bad()
   const [id,n]=slot.split('-')
   const unit=catalog[x.army].units[id]||(x.army==='CSM'&&['1660','2567'].includes(id)&&catalog.QT.units[id])
   if(!unit)return bad()
   units.push(unit+' · copy '+n)
  }
  await db.prepare('INSERT INTO honours VALUES (?,?,?,?,?,?)').bind(uid,crypto.randomUUID(),x.title,catalog[x.army].name,JSON.stringify(units),'[]').run()
 }else if(x.action!=='list'){
  if(typeof x.id!=='string')return bad()
  if(x.action==='remove')await db.prepare('DELETE FROM honours WHERE uid=? AND id=?').bind(uid,x.id).run()
  else{
   const row=await db.prepare('SELECT awards,units FROM honours WHERE uid=? AND id=?').bind(uid,x.id).first()
   if(!row)return bad()
   const awards=JSON.parse(row.awards)
   if(x.action==='award'&&Number.isInteger(x.unit)&&x.unit>=0&&x.unit<JSON.parse(row.units).length&&text(x.name,80)&&(!x.note||text(x.note,240))){
    awards.push({id:crypto.randomUUID(),unit:x.unit,name:x.name,note:x.note||'',date:new Date().toISOString().slice(0,10)})
   }else if(x.action==='revoke'&&awards.some(a=>a.id===x.award))awards.splice(awards.findIndex(a=>a.id===x.award),1)
   else return bad()
   const result=await db.prepare('UPDATE honours SET awards=? WHERE uid=? AND id=? AND awards=?').bind(JSON.stringify(awards),uid,x.id,row.awards).run()
   if(!result.meta.changes)return json({error:'The roster changed. Reload before trying again.'},409)
  }
 }
 const {results}=await db.prepare('SELECT id,title,army,units,awards FROM honours WHERE uid=? ORDER BY rowid DESC').bind(uid).all()
 return json(results.map(r=>({...r,units:JSON.parse(r.units),awards:JSON.parse(r.awards)})))
}
