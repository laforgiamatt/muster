import catalog from './models.json'
export async function collection(req,db,uid,json){
 if(!uid)return json({},401)
 if(req.method!=='POST'||req.headers.get('origin')!==new URL(req.url).origin||req.headers.get('content-type')!=='application/json'||Number(req.headers.get('content-length')??Infinity)>2048)return json({},403)
 const x=await req.json().catch(()=>null)
 if(!x||!['list','save','remove'].includes(x.action))return json({},400)
 if(x.action!=='list'){
  if(!Object.hasOwn(catalog,x.army))return json({},400)
  if(x.action==='save'){
   const keys=Object.keys(catalog[x.army].units)
   const counts=x.counts
   if(!counts||typeof counts!=='object'||Object.keys(counts).length!==keys.length||!keys.every(id=>Number.isInteger(counts[id])&&counts[id]>=0&&counts[id]<=200))return json({},400)
   await db.prepare('INSERT OR REPLACE INTO collections VALUES(?,?,?,?)').bind(uid,x.army,JSON.stringify(counts),new Date().toISOString()).run()
  }else await db.prepare('DELETE FROM collections WHERE uid=? AND army=?').bind(uid,x.army).run()
 }
 const {results}=await db.prepare('SELECT army,counts,updated FROM collections WHERE uid=?').bind(uid).all()
 return json(Object.fromEntries(results.map(r=>[r.army,{counts:JSON.parse(r.counts),updated:r.updated}])))
}
