export const serviceOrigin=()=> 'http://localhost:8787'
export async function profileCall(env,uid,hash,action,name,revision){
 const res=await fetch('http://127.0.0.1:8787/internal/profile',{
  method:'POST',redirect:'error',signal:AbortSignal.timeout(15000),
  headers:{'Content-Type':'application/json',Authorization:'Bearer '+env.PROFILE_KEY},
  body:JSON.stringify({uid:await hash('muster-user:'+uid),action,name,revision})
 })
 if(!res.ok)throw Error(res.status===409?'conflict':'offline')
 return res.json()
}
