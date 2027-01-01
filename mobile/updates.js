// A resumed home-screen window may be days old. Never discard an active list.
;(()=>{
 const current='BUILD_ID', byId=id=>document.getElementById(id)
 const bar=byId('versionBar'), status=byId('versionStatus'), button=byId('checkVersion')
 let last=0, checking=false, available=''
 async function check(manual=false){
  if(checking||document.hidden||(!manual&&Date.now()-last<30000))return
  last=Date.now()
  checking=button.disabled=true
  if(manual)status.textContent='Checking…'
  const controller=new AbortController()
  const timeout=setTimeout(()=>controller.abort(),10000)
  try{
   const response=await fetch('./version.json?check='+last,{cache:'no-store',signal:controller.signal})
   if(!response.ok)throw Error()
   const {build}=await response.json()
   if(typeof build!=='string'||!/^[a-f0-9]{16}$/.test(build))throw Error()
   available=build===current?'':build
   bar.hidden=!available
   if(manual||available)status.textContent=available?'Update available':'Up to date'
   if(manual&&available)bar.scrollIntoView({block:'center'})
  }catch{
   if(manual)status.textContent='Could not check. Reconnect and try again.'
  }finally{
   clearTimeout(timeout)
   checking=button.disabled=false
  }
 }
 button.onclick=()=>check(true)
 byId('laterVersion').onclick=()=>{bar.hidden=true}
 byId('applyVersion').onclick=()=>{
  if(!available)return
  if(!navigator.onLine){byId('versionNote').textContent='Reconnect before updating.';return}
  const target=new URL('./',location.href)
  target.searchParams.set('build',available)
  location.replace(target.href)
 }
 // Keep bookmarked addresses stable after a cache-busting navigation.
 const url=new URL(location.href)
 if(url.searchParams.has('build')){
  url.searchParams.delete('build')
  history.replaceState(history.state,'',url.href)
 }
 addEventListener('pageshow',e=>{if(e.persisted)last=0;check()})
 addEventListener('online',()=>{last=0;check()})
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)check()})
 setInterval(()=>check(),15*60*1000)
})()
;(()=>{
 const install=document.getElementById('installApp'), help=document.getElementById('installHelp')
 let prompt
 function installed(){
  return navigator.standalone||matchMedia('(display-mode: standalone)').matches
 }
 install.hidden=!!installed()
 window.addEventListener('beforeinstallprompt',event=>{
  event.preventDefault()
  prompt=event
  install.hidden=!!installed()
  install.textContent='Install Muster'
 })
 window.addEventListener('appinstalled',()=>{install.hidden=true;help.hidden=true;prompt=null})
 install.onclick=async()=>{
  if(prompt){
   const p=prompt;prompt=null
   try{await p.prompt();if((await p.userChoice).outcome==='accepted')return}catch{}
  }
  help.hidden=false
  help.scrollIntoView({block:'nearest'})
 }
 if('serviceWorker' in navigator)navigator.serviceWorker.register('./sw.js',{scope:'./',updateViaCache:'none'}).catch(()=>{})
})()
