// A resumed home-screen window may be days old. Never discard an active list.
;(()=>{
 const current='BUILD_ID', byId=id=>document.getElementById(id)
 const bar=byId('versionBar'), status=byId('versionStatus'), button=byId('checkVersion')
 // Once someone interacts, offer an update without interrupting their work.
 let busy=false
 for(const event of ['pointerdown','input','change','keydown','submit','drop','touchstart']){
  addEventListener(event,()=>{busy=true},{capture:true,once:true})
 }
 const attempted=new URL(location.href).searchParams.get('build')
 async function apply(automatic,signal){
  const build=available
  if(!build||automatic&&(busy||attempted===build))return
  const target=new URL(location.href)
  target.searchParams.set('build',build)
  const note=byId('versionNote')
  try{
   const response=await fetch(target,{signal,cache:'no-store',redirect:'error'})
   if(!response.ok||!(await response.text()).includes('name="muster-build" content="'+build+'"'))throw Error()
   if(available!==build||document.hidden||automatic&&(busy||document.querySelector('dialog[open]')))return
   location.replace(target.href)
  }catch{
   note.textContent='Could not verify the new version. Keep using this one and try again later.'
  }
 }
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
   if(available&&!manual)await apply(true,controller.signal)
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
  apply(false)
 }
 // Keep bookmarked addresses stable after a cache-busting navigation.
 const url=new URL(location.href)
 if(url.searchParams.has('build')){
  url.searchParams.delete('build')
  history.replaceState(history.state,'',url.href)
 }
 addEventListener('pageshow',e=>{if(e.persisted)last=0;check()})
 addEventListener('online',()=>{last=0;check()})
 document.addEventListener('visibilitychange',()=>{if(!document.hidden){last=0;check()}})
 setInterval(()=>check(),15*60*1000)
})()
;(()=>{
 const install=document.getElementById('installApp'), help=document.getElementById('installHelp')
 const bar=document.getElementById('installBar')
 const ios=/iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1)
 const phone=ios||/Android|Mobile/i.test(navigator.userAgent)||navigator.userAgentData?.mobile
 const standalone=matchMedia('(display-mode: standalone)')
 let prompt=null,confirmed=false,pending=false
 function expand(open){
  help.hidden=!open
  install.setAttribute('aria-expanded',String(open))
  install.textContent=open?'Hide steps':'Install Muster'
 }
 function refresh(){
  bar.hidden=!!(confirmed||navigator.standalone||standalone.matches||(!phone&&!prompt))
  if(bar.hidden)expand(false)
 }
 function installed(){
  confirmed=true
  prompt=null
  refresh()
 }
 document.getElementById('installAndroid').hidden=ios
 document.getElementById('installIOS').hidden=!ios
 refresh()
 standalone.addEventListener?.('change',refresh)
 window.addEventListener('beforeinstallprompt',event=>{
  event.preventDefault()
  prompt=event
  expand(false)
  refresh()
 })
 window.addEventListener('appinstalled',installed)
 async function detect(){
  if(!navigator.getInstalledRelatedApps||confirmed)return
  try{
   const manifest=new URL('./muster.webmanifest',location.href).href
   const apps=await navigator.getInstalledRelatedApps()
   if(apps.some(a=>a.platform==='webapp'&&a.url===manifest))installed()
  }catch{}
 }
 detect()
 window.addEventListener('pageshow',detect)
 install.onclick=async()=>{
  if(bar.hidden||pending)return
  if(prompt){
   const event=prompt
   prompt=null
   pending=true
   try{
    await event.prompt()
    if((await event.userChoice).outcome==='accepted'){installed();return}
   }catch{}finally{pending=false}
  }
  if(!bar.hidden)expand(help.hidden)
 }
 if('serviceWorker' in navigator)navigator.serviceWorker.register('./sw.js',{scope:'./',updateViaCache:'none'}).catch(()=>{})
})()
