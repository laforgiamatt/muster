// Network-first navigation. Keep a last-known builder for interrupted connections.
// Never cache profiles, telemetry, game data, or the update check.
const prefix='muster-shell-', cacheName=prefix+'BUILD_ID', root=new URL('./',self.location.href)
self.addEventListener('install',event=>event.waitUntil((async()=>{
 const cache=await caches.open(cacheName)
 const response=await fetch(root,{cache:'reload'})
 if(!response.ok||!(await response.clone().text()).includes('id="checkVersion"'))throw Error('Incomplete deployment')
 await cache.put(root,response)
 await self.skipWaiting()
})()))
self.addEventListener('activate',event=>event.waitUntil((async()=>{
 for(const key of await caches.keys())if(key.startsWith(prefix)&&key!==cacheName)await caches.delete(key)
 await self.clients.claim()
})()))
self.addEventListener('fetch',event=>{
 const req=event.request,url=new URL(req.url)
 if(req.method!=='GET'||url.origin!==root.origin||!url.pathname.startsWith(root.pathname))return
 const file=url.pathname.slice(root.pathname.length)
 if(req.mode==='navigate'&&(!file||file==='index.html')){
  event.respondWith((async()=>{
   let res
   try{
    res=await fetch(req,{cache:'no-cache'})
    if(res.ok&&(await res.clone().text()).includes('id="checkVersion"')){
     const cache=await caches.open(cacheName)
     await cache.put(root,res.clone()).catch(()=>{})
     return res
    }
   }catch{}
   return await caches.match(root,{cacheName})||res||Response.error()
  })())
 }
})
