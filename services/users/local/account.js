import {serviceOrigin,profileCall} from './profile-store.js'
import {honours} from './honours.js'
import {collection} from './collection.js'
import {identity,login} from './signin.js'
import {page} from './profile.js'
const json=(body,status=200)=>Response.json(body,{status,headers:{'Cache-Control':'private, no-store'}})
export async function account(req,db,hash,env){
 try{return await handle(req,db,hash,env)}
 catch(err){
  return err.message==='conflict'?json({error:'Name changed on another device. Reload before saving.'},409):json({error:'Profile service unavailable. Please retry.'},503)
 }
}
async function handle(req,db,hash,env){
 const origin=serviceOrigin(env)
 let live
 const url=new URL(req.url)
 if(url.pathname==='/login')return login(req,db,hash)
 const uid=await identity(req,db,hash)
 if(url.pathname==='/honours')return honours(req,db,uid,json)
 if(url.pathname==='/collection')return collection(req,db,uid,json)
 if(req.method==='GET'&&url.pathname!=='/account'){
  return new Response(page(Boolean(uid),origin),{headers:{'Content-Type':'text/html;charset=utf-8','Cache-Control':'private, no-store','Referrer-Policy':'no-referrer','Content-Security-Policy':`default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self' ${origin.replace('http:', 'ws:')}; frame-ancestors 'none'; base-uri 'none'`}})
 }
 if(!uid)return json({error:'Sign in to open your profile.'},401)
 if(req.method==='POST'){
  if(req.headers.get('origin')!==url.origin||req.headers.get('content-type')!=='application/json'||Number(req.headers.get('content-length')??Infinity)>2048)return json({},403)
  const x=await req.json().catch(()=>null)
  if(x?.action==='save'){
   if(typeof x.name!=='string'||!x.name.trim()||x.name.length>32||/[<>\p{C}]/u.test(x.name))return json({error:'Choose a name of 1–32 characters.'},400)
   if(origin)live=await profileCall(env,uid,hash,'save',x.name.trim(),x.revision)
   else await db.prepare('INSERT INTO profiles VALUES (?,?) ON CONFLICT(uid) DO UPDATE SET name=excluded.name').bind(uid,x.name.trim()).run()
  }else if(x?.action==='link'||x?.action==='lookup'){
   if(typeof x.code!=='string'||!/^([A-Z0-9]{7}|[a-f0-9]{32})$/.test(x.code)||(x.action==='link'&&typeof x.player!=='string'))return json({error:'Check your code and player name.'},400)
   const club=await hash(x.code)
   const row=await db.prepare('SELECT name,members FROM clubs WHERE club=?').bind(club).first()
   if(x.action==='lookup')return row?json({name:row.name,members:JSON.parse(row.members)}):json({error:'Group not found. Check the invite code with your group.'},404)
   const player=row&&JSON.parse(row.members).find(m=>m.toLowerCase()===x.player.trim().toLowerCase())
   if(!player)return json({error:'Check your code and nickname. Add your nickname to the group in Muster first.'},400)
   await db.prepare('INSERT INTO memberships VALUES (?,?,?) ON CONFLICT(uid,club) DO UPDATE SET player=excluded.player').bind(uid,club,player).run()
  }else if(x?.action==='unlink'&&Number.isSafeInteger(x.id)){
   await db.prepare('DELETE FROM memberships WHERE uid=? AND rowid=?').bind(uid,x.id).run()
  }else if(x?.action==='erase'){
   if(origin)await profileCall(env,uid,hash,'erase')
   await db.batch(['honours','collections','memberships','sessions','passkeys','profiles'].map(table=>db.prepare('DELETE FROM '+table+' WHERE uid=?').bind(uid)))
  }else return json({},400)
 }else if(req.method!=='GET')return json({},405)
 const [profile,groups,matches,record]=await db.batch([
  db.prepare('SELECT name FROM profiles WHERE uid=?').bind(uid),
  db.prepare('SELECT m.rowid AS id,c.name,m.player FROM memberships m JOIN clubs c ON m.club=c.club WHERE m.uid=?').bind(uid),
  db.prepare("SELECT m.rowid AS id,g.entry FROM memberships m JOIN games g ON m.club=g.club WHERE m.uid=? AND m.player IN (json_extract(g.entry,'$.a.player'),json_extract(g.entry,'$.b.player')) ORDER BY json_extract(g.entry,'$.date') DESC,g.rowid DESC LIMIT 100").bind(uid),
  db.prepare(`WITH played AS (
    SELECT m.rowid AS membership,
      CASE WHEN m.player=json_extract(g.entry,'$.a.player') THEN 1 ELSE -1 END *
      (json_extract(g.entry,'$.a.vp')-json_extract(g.entry,'$.b.vp')) AS margin
    FROM memberships m JOIN games g ON m.club=g.club
    WHERE m.uid=? AND m.player IN (json_extract(g.entry,'$.a.player'),json_extract(g.entry,'$.b.player'))
  ) SELECT membership, COUNT(*) AS games, SUM(margin>0) AS wins, SUM(margin=0) AS draws,
    SUM(margin<0) AS losses, SUM(margin) AS diff FROM played GROUP BY membership`).bind(uid)
 ])
 if(origin&&profile.results.length){
  live??=await profileCall(env,uid,hash,'open',profile.results[0].name)
  live.origin=origin
 }
 return json({live,tag:(await hash('profile:'+uid)).slice(0,12).toUpperCase(),record:record.results,name:live?.name||profile.results[0]?.name||'',groups:groups.results,games:matches.results.map(r=>({id:r.id,...JSON.parse(r.entry),membership:r.id}))})
}
