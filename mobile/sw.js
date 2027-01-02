// Only public build assets are eligible. Never store account, group or telemetry traffic.
const version='BUILD_ID', root=new URL('./',self.location.href)
const prefix='muster-shell-', cacheName=prefix+version
const assets=new Set(ASSET_LIST)
const core=['ac0.jpg.webp','guide.json','guide1.webp','status.json',...Array.from(assets).filter(f=>f.endsWith('.woff2'))]
self.addEventListener('install',event=>event.waitUntil((async()=>{
 const cache=await caches.open(cacheName)
 const response=await fetch(root,{cache:'no-cache'})
 // During a rolling deployment, refuse to pair an old page with a new worker.
 if(!response.ok||!(await response.clone().text()).includes('name="muster-build" content="'+version+'"'))throw Error('Incomplete deployment')
 await cache.put(root,response)
 // Reuse the browser's first load. A single unavailable image must not block installation.
 await Promise.allSettled(core.map(file=>cache.add(new Request(new URL(file,root),{cache:'no-cache'}))))
 await self.skipWaiting()
})()))
self.addEventListener('activate',event=>event.waitUntil((async()=>{
 for(const key of await caches.keys())if(key.startsWith(prefix)&&key!==cacheName)await caches.delete(key)
 await self.clients.claim()
})()))
async function navigate(req){
 // Only the exact manifest launch can reuse this verified public shell
 // immediately. The page still checks version.json and registers the new worker.
 const url=new URL(req.url)
 const saved=caches.match(root,{cacheName})
 if(url.pathname===root.pathname&&url.search==='?launch=home'){
  const shell=await saved
  if(shell)return shell
 }
 // Ordinary visits and explicit updates always try a fresh copy first.
 const online=fetch(req,{cache:'no-cache'}).catch(()=>null)
 const fallback=await saved
 if(!fallback)return await online||Response.error()
 const updating=url.searchParams.has('build')
 let timer
 const timeout=new Promise(resolve=>{timer=setTimeout(()=>resolve(null),updating?12000:1800)})
 const res=await Promise.race([online,timeout])
 clearTimeout(timer)
 if(!res?.ok)return fallback
 if(updating){
  const build=url.searchParams.get('build')
  if(!/^[a-f0-9]{16}$/.test(build)||!(await res.clone().text()).includes('name="muster-build" content="'+build+'"'))return fallback
 }
 return res
}
self.addEventListener('fetch',event=>{
 const req=event.request,url=new URL(req.url)
 if(req.method!=='GET'||url.origin!==root.origin||!url.pathname.startsWith(root.pathname))return
 const file=url.pathname.slice(root.pathname.length)
 if(req.mode==='navigate'&&(!file||file==='index.html')){
  event.respondWith(navigate(req))
  return
 }
 // Exact build allowlist. Query parameters, range responses and update checks bypass it.
 if(url.search||req.headers.has('Range')||!assets.has(file))return
 const result=(async()=>{
  const hit=await caches.match(req,{cacheName})
  if(hit)return {response:hit}
  const response=await fetch(req,{cache:'no-cache'})
  const store=response.status===200&&!response.redirected&&!response.headers.get('Content-Type')?.includes('text/html')
  if(!store)return {response}
  const copy=response.clone()
  const write=(async()=>{
   if(await caches.has(cacheName))await (await caches.open(cacheName)).put(req,copy)
  })().catch(()=>{})
  return {response,write}
 })()
 event.respondWith(result.then(r=>r.response))
 event.waitUntil(result.then(r=>r.write).catch(()=>{}))
})
