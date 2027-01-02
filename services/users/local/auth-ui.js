import {startRegistration,startAuthentication} from '@simplewebauthn/browser'
async function post(data){
 const res=await fetch('/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
 const json=await res.json()
 if(!res.ok)throw Error(json.error||'Could not sign in. Please try again.')
 return json
}
async function submit(action){
 const error=document.getElementById('error')
 if(action==='register'&&!document.getElementById('nick').value.trim()){
  document.getElementById('nick').focus()
  error.textContent='Enter a display name first.'
  return
 }
 const buttons=document.querySelectorAll('[data-auth]')
 buttons.forEach(b=>b.disabled=true)
 error.textContent=action==='logout'?'Signing out…':'Approve the passkey prompt on your device…'
 try{
  if(action==='logout')await post({action})
  else{
   if(!window.PublicKeyCredential)throw Error('Open this page in Safari, Chrome or Edge with passkeys enabled.')
   const optionsJSON=await post({action,name:document.getElementById('nick').value})
   const response=action==='register'?await startRegistration({optionsJSON}):await startAuthentication({optionsJSON})
   await post({action:'finish',response})
  }
  location.replace(action==='register'?'/profile?created=1':'/profile')
 }catch(e){error.textContent=e.name==='NotAllowedError'?'Passkey prompt cancelled. You can try again.':e.message;buttons.forEach(b=>b.disabled=false)}
}
document.querySelectorAll('[data-auth]').forEach(b=>b.onclick=()=>submit(b.dataset.auth))

// Strict session cookies can be omitted on the first visit from the builder.
// Confirm locally before showing sign-up to a returning player.
if(document.getElementById('nick')){
 fetch('/account',{cache:'no-store'}).then(r=>{if(r.ok)location.replace('/profile')}).catch(()=>{})
 document.getElementById('nick').onkeydown=e=>{if(e.key==='Enter')document.querySelector('[data-auth=register]').click()}
}
