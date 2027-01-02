import catalog from './models.json'
export async function armory(db,club,x,send){
 const fail=(error,status=400)=>send({error},status)
 if(typeof x.army!=='string'||!Object.hasOwn(catalog,x.army))return fail('Select an army.')
 if(x.action==='models'){
  const row=await db.prepare('SELECT counts,revision FROM armories WHERE club=? AND army=?').bind(club,x.army).first()
  return send(row?{revision:row.revision,counts:JSON.parse(row.counts)}:{revision:0,counts:null})
 }
 const ids=Object.keys(catalog[x.army].units)
 if(!Number.isSafeInteger(x.revision)||x.revision<0||!x.counts||Array.isArray(x.counts)||
    Object.keys(x.counts).length!==ids.length||!ids.every(id=>Number.isInteger(x.counts[id])&&x.counts[id]>=0&&x.counts[id]<=200))
  return fail('Enter whole model counts from 0 to 200.')
 const result=x.revision===0?
  await db.prepare('INSERT OR IGNORE INTO armories VALUES (?,?,?,1)').bind(club,x.army,JSON.stringify(x.counts)).run():
  await db.prepare('UPDATE armories SET counts=?,revision=revision+1 WHERE club=? AND army=? AND revision=?').bind(JSON.stringify(x.counts),club,x.army,x.revision).run()
 if(!result.meta.changes)return fail('Someone changed this collection. Reopen Group models before saving.',409)
 return send({revision:x.revision+1})
}
