import {generateRegistrationOptions,verifyRegistrationResponse,generateAuthenticationOptions,verifyAuthenticationResponse} from '@simplewebauthn/server'
const RP='localhost'
const origin='http://localhost:8787'
const send=(body,status=200,cookie='')=>{
 const headers={'Cache-Control':'no-store'}
 if(cookie)headers['Set-Cookie']=cookie
 return Response.json(body,{status,headers})
}
const cookie=(name,value,secs)=>'MusterLocal-'+name+'='+value+'; HttpOnly; Path=/; SameSite=Strict; Max-Age='+secs
const read=(req,name)=>(req.headers.get('cookie')||'').split('; ').find(x=>x.startsWith('MusterLocal-'+name+'='))?.split('=')[1]
export async function identity(req,db,hash){
 const value=read(req,'session')
 if(!value)return null
 return (await db.prepare('SELECT uid FROM sessions WHERE id=? AND expires>?').bind(await hash(value),Date.now()).first())?.uid
}
export async function login(req,db,hash){
 if(req.method!=='POST'||req.headers.get('origin')!==origin||req.headers.get('content-type')!=='application/json'||Number(req.headers.get('content-length')??Infinity)>65536)return send({},403)
 const x=await req.json().catch(()=>null)
 if(x?.action==='logout'){
  await db.prepare('DELETE FROM sessions WHERE id=?').bind(await hash(read(req,'session')||'')).run()
  return send({},200,cookie('session','',0))
 }
 if(x?.action==='register'||x?.action==='signin'){
  const name=x.action==='register'?x.name?.trim():null
  if(name!==null&&(!name||name.length>32||/[<>\p{C}]/u.test(name)))return send({error:'Choose a nickname of 1–32 characters.'},400)
  const opts=name?await generateRegistrationOptions({rpName:'Muster',rpID:RP,userName:name+' · '+crypto.randomUUID().slice(0,6),userDisplayName:name,attestationType:'none',authenticatorSelection:{residentKey:'required',userVerification:'required'}}):await generateAuthenticationOptions({rpID:RP,userVerification:'required'})
  const key=crypto.randomUUID()
  await db.batch([db.prepare('DELETE FROM challenges WHERE expires<=?').bind(Date.now()),db.prepare('DELETE FROM sessions WHERE expires<=?').bind(Date.now()),db.prepare('INSERT INTO challenges VALUES(?,?,?,?)').bind(await hash(key),opts.challenge,name,Date.now()+300000)])
  return send(opts,200,cookie('ceremony',key,300))
 }
 if(x?.action!=='finish'||!x.response?.id)return send({},400)
 const row=await db.prepare('DELETE FROM challenges WHERE id=? AND expires>? RETURNING *').bind(await hash(read(req,'ceremony')||''),Date.now()).first()
 if(!row)return send({error:'This request expired. Try again.'},401)
 const opts={response:x.response,expectedOrigin:origin,expectedRPID:RP,expectedChallenge:row.challenge,requireUserVerification:true}
 const fail=()=>send({error:'Could not verify this passkey. Try the device on which you registered.'},401)
 let uid
 try{
  if(row.name){
   const verified=await verifyRegistrationResponse(opts)
   if(!verified.verified)return fail()
   const c=verified.registrationInfo.credential
   uid=crypto.randomUUID()
   await db.batch([db.prepare('INSERT INTO passkeys VALUES(?,?,?,?)').bind(c.id,uid,btoa(String.fromCharCode(...c.publicKey)),c.counter),db.prepare('INSERT INTO profiles VALUES(?,?)').bind(uid,row.name)])
  }else{
   const c=await db.prepare('SELECT * FROM passkeys WHERE id=?').bind(x.response.id).first()
   if(!c)return fail()
   const result=await verifyAuthenticationResponse({...opts,credential:{id:c.id,publicKey:Uint8Array.from(atob(c.pub),v=>v.charCodeAt(0)),counter:c.counter}})
   if(!result.verified)return fail()
   uid=c.uid
   await db.prepare('UPDATE passkeys SET counter=? WHERE id=?').bind(result.authenticationInfo.newCounter,c.id).run()
  }
 }catch{return fail()}
 const key=crypto.randomUUID()
 await db.prepare('INSERT INTO sessions VALUES(?,?,?)').bind(await hash(key),uid,Date.now()+604800000).run()
 return send({ok:true},200,cookie('session',key,604800))
}
