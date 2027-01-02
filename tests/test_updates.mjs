// Execute the shipped update and install handlers against controlled network outcomes.
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const js=readFileSync(new URL('../mobile/updates.js',import.meta.url),'utf8')
const newer='123456789abcdef0'
async function simulate({mode='clean',ios=false,standalone=false,installed=false}={}){
 const events={},nodes={},redirects=[]
 const listen=(name,f)=>(events[name]??=[]).push(f)
 const emit=async(name,ev={})=>{for(const f of events[name]||[])await f(ev)}
 const location={href:'https://example.org/muster/?launch=home&invite=keep'+(mode==='retry'?'&build='+newer:'')+'#roster',replace:url=>redirects.push(url)}
 const doc={addEventListener:listen,hidden:false,querySelector:()=>mode==='dialog',getElementById:id=>nodes[id]??={setAttribute(){},scrollIntoView(){},hidden:true}}
 const env={document:doc,URL,AbortController,setInterval(){},setTimeout,clearTimeout,location,history:{replaceState(){}},navigator:{platform:'',onLine:true,userAgent:ios?'iPhone':'Android',getInstalledRelatedApps:async()=>installed?[{platform:'webapp',url:'https://example.org/muster/muster.webmanifest'}]:[]},matchMedia:()=>({matches:standalone}),addEventListener:listen,fetch:async url=>{
  if(mode==='offline')throw Error()
  if(String(url).includes('version.json'))return {ok:true,json:()=>({build:newer})}
  if(mode==='late')await emit('input')
  return {ok:true,text:()=>mode==='partial'?'invalid':'name="muster-build" content="'+newer+'"'}
 }}
 env.window=env
 vm.runInNewContext(js,env)
 if(mode==='editing')await emit('keydown')
 await emit('pageshow')
 await new Promise(resolve=>setImmediate(resolve))
 assert.equal(redirects.length,mode==='clean'?1:0,mode)
 if(redirects.length)assert.equal(redirects[0],'https://example.org/muster/?launch=home&invite=keep&build='+newer+'#roster')
 assert.equal(nodes.installBar.hidden,installed||standalone)
 if(!installed&&!standalone){
  await nodes.installApp.onclick()
  assert.equal(nodes.installIOS.hidden,!ios)
  assert.equal(nodes.installAndroid.hidden,ios)
  assert.equal(nodes.installHelp.hidden,false)
  let calls=0
  await emit('beforeinstallprompt',{preventDefault(){},async prompt(){calls++},userChoice:{outcome:'accepted'}})
  await nodes.installApp.onclick()
  assert.equal(calls,1)
  assert.equal(nodes.installBar.hidden,true)
 }
}
for(const mode of ['clean','editing','late','partial','offline','dialog','retry'])await simulate({mode})
await simulate({ios:true})
await simulate({standalone:true})
await simulate({installed:true})
console.log('Update and installation checks passed')

// Manual entries are never sent verbatim, and winners are always first.
const html=readFileSync(new URL('../src/index.html',import.meta.url),'utf8')
const game=vm.runInNewContext(html.slice(html.indexOf('const reportArmies='),html.indexOf('function recordGame('))+';resultEvent')
const a={army:'Black Legion · 2,195 pts',vp:84}
const b={army:'T’au Empire',vp:65}
assert.equal(game(a,b),'match:black-legion:tau-empire:19')
assert.equal(game(b,a),'match:black-legion:tau-empire:19')
assert.equal(game(a,{army:'Secret notes',vp:84}),'match:black-legion:other:0')
assert.equal(game({army:'Grey Knights',vp:0},{army:'Aeldari',vp:100}),'match:aeldari:grey-knights:100')
console.log('Winner, exact VP difference, draw and private text checks passed')
