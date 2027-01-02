import {armory} from './armory.js'
import {account} from './account.js'
const hash=async s=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",new TextEncoder().encode(s))),x=>x.toString(16).padStart(2,"0")).join("")
const key=s=>typeof s==='string' && /^[a-f0-9]{32}$/.test(s)
function side(v){
 return v && typeof v.army==='string' && v.army.trim() && v.army.length<=80 &&
 typeof v.units==='string' && v.units.trim() && v.units.length<=3000 &&
 Number.isInteger(v.vp) && v.vp>=0 && v.vp<=100
}
export default {async fetch(req,env){
 const {DB}=env
 if(['/profile','/account','/login','/collection','/honours'].includes(new URL(req.url).pathname))return account(req,DB,hash,env)
 const origin=req.headers.get('origin')||''
 const headers={'Cache-Control':'no-store','Vary':'Origin'}
 if(origin==='http://localhost:8787'){
  headers['Access-Control-Allow-Origin']=origin
  headers['Access-Control-Allow-Headers']='content-type'
  headers['Access-Control-Allow-Methods']='POST, OPTIONS'
 }else if(origin)return new Response('Forbidden',{status:403})
 const send=(data,status=200)=>Response.json(data,{status,headers})
 if(new URL(req.url).pathname!='/games')return new Response('Muster Battle Log · Open Game history in Muster to record a game.',{headers})
 if(req.method==='OPTIONS')return new Response(null,{headers})
 if(req.method!=='POST'||!req.headers.get('content-type')?.startsWith('application/json')||Number(req.headers.get('content-length')??Infinity)>48000)return send({},400)
 const x=await req.json().catch(()=>null)
 const label=s=>typeof s==='string' && s.length<=32 && s===s.trim() && /[\p{L}\p{N}]/u.test(s) && !/[\p{C}<>]/u.test(s)
 const short=s=>typeof s==='string' && /^[A-Z0-9]{7}$/.test(s)
 const fail=(error,status=400)=>send({error},status)
 if(x?.action==='create'){
  if(!label(x.name)||!Array.isArray(x.members)||x.members.length>100||!x.members.every(label))return fail('Use names of 1–32 characters and up to 100 members.')
  if(new Set(x.members.map(n=>n.toLowerCase())).size!==x.members.length)return fail('Each player needs a different name.')
  const alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
  for(let n=0;n<5;n++){
   const code=x.invite||Array.from(crypto.getRandomValues(new Uint8Array(7)),v=>alphabet[v%32]).join('')
   if(!short(code))return fail('Choose seven letters or digits.')
   const result=await DB.prepare('INSERT OR IGNORE INTO clubs VALUES (?,?,?)').bind(await hash(code),x.name,JSON.stringify(x.members)).run()
   if(result.meta.changes)return send({name:x.name,members:x.members,code})
   if(x.invite)break
  }
  return fail('That code is taken. Try another or leave it blank.',409)
 }
 if(!short(x?.code)&&!key(x?.code))return fail('Check your invite code.',403)
 const club=await hash(x.code)
 let group=await DB.prepare('SELECT name,members FROM clubs WHERE club=?').bind(club).first()
 if(!group && short(x.code))return fail('No group found. Check your invite code.',404)
 if(!group && x.action==='join'){
  await DB.prepare("INSERT OR IGNORE INTO clubs VALUES (?, 'Original group', '[]')").bind(club).run()
  group=await DB.prepare('SELECT name,members FROM clubs WHERE club=?').bind(club).first()
 }
 let name=group?.name||'Original group', members=JSON.parse(group?.members||'[]')
 if(x.action==='join'){
  if(x.player){
   if(!label(x.player))return fail('Use a player name of 1–32 characters.')
   if(!members.some(m=>m.toLowerCase()===x.player.toLowerCase())){
    if(members.length>=100)return fail('This group is full.')
    const update=await DB.prepare('UPDATE clubs SET members=? WHERE club=? AND members=?').bind(JSON.stringify([...members,x.player]),club,group.members).run()
    if(!update.meta.changes)return fail('Members changed. Please retry.',409)
    members.push(x.player)
   }
  }
  return send({name,members,code:x.code})
 }
 if(x.action==='models'||x.action==='shareModels')return group?armory(DB,club,x,send):fail('Join an existing group first.',404)
 if(x.action==='list'){
  const rows=await DB.prepare('SELECT entry FROM games WHERE club=? ORDER BY rowid DESC LIMIT 501 OFFSET ?').bind(club,Number.isSafeInteger(x.offset)&&x.offset>0?x.offset:0).all()
  return send({name,members,games:rows.results.slice(0,500).map(r=>JSON.parse(r.entry)),more:rows.results.length>500})
 }
 if(!key(x.secret)||!key(x.id))return send({},400)
 const owner=await hash(x.secret)
 if(x.action==='remove'){
  const result=await DB.prepare('DELETE FROM games WHERE club=? AND id=? AND owner=?').bind(club,x.id,owner).run()
  return send({removed:result.meta.changes>0})
 }
 if(x.action!=='add'||!side(x.a)||!side(x.b)||typeof x.date!=='string'||!/^\d{4}-\d\d-\d\d$/.test(x.date)||!Number.isFinite(Date.parse(x.date)))return send({},400)
 if(short(x.code)||x.a.player||x.b.player){
  if(!members.includes(x.a.player)||!members.includes(x.b.player)||x.a.player===x.b.player)return fail('Select two different group members.')
 }
 const clean=({army,units,vp,player})=>({army,units,vp,player})
 const data=JSON.stringify({id:x.id,date:x.date,a:clean(x.a),b:clean(x.b)})
 const result=await DB.prepare('INSERT INTO games VALUES(?,?,?,?) ON CONFLICT(club,id) DO UPDATE SET entry=excluded.entry WHERE games.owner=excluded.owner').bind(club,x.id,data,owner).run()
 return send({saved:result.meta.changes>0})
}}
