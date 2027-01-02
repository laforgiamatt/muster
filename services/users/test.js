import test from 'node:test'
import assert from 'node:assert/strict'
import {once} from 'node:events'
import {randomBytes} from 'node:crypto'
import {io} from 'socket.io-client'
import {start} from './server.js'

test('Mongo profiles, isolated events, conflicts, ticket reuse and deletion', {timeout:20000}, async t=>{
  const uri=process.env.TEST_URI
  assert.match(uri,/^mongodb:\/\/127\.0\.0\.1:\d+$/)
  const random=()=>randomBytes(32).toString('hex')
  const key=random(), uid=random(), other=random()
  const server=await start({uri,key,port:0,host:'127.0.0.1'})
  t.after(()=>server.close())
  const url='http://127.0.0.1:'+server.port
  async function request(action, overrides={}, status=200, bearer=key){
    const res=await fetch(url+'/internal/profile',{method:'POST',headers:{
      Authorization:'Bearer '+bearer,'Content-Type':'application/json'
    },body:JSON.stringify({action,uid,name:'Scout',...overrides})})
    assert.equal(res.status,status)
    return res.json()
  }
  async function connect(ticket,allowed=true){
    const socket=io(url,{auth:{ticket},extraHeaders:{Origin:'https://muster-battle-log.aquatickite129.chatgpt.site'},
      transports:['websocket'],reconnection:false,forceNew:true})
    t.after(()=>{socket.close()})
    await once(socket, allowed?'connect':'connect_error')
    return socket
  }
  await request('open',{},403,random())
  const profile=await request('open')
  const a=await connect(profile.ticket)
  await connect(profile.ticket,false)
  const b=await connect((await request('open',{uid:other})).ticket)
  let leaked=false
  b.on('profile:changed',()=>{leaked=true})
  const changed=once(a,'profile:changed')
  await request('save',{revision:0,name:'Leader'})
  assert.deepEqual(await changed,[1])
  await request('save',{revision:0},409)
  assert.equal((await request('open')).name,'Leader')
  await request('save',{revision:1,name:'<test>'},400)
  const closed=once(a,'disconnect')
  await request('erase')
  await closed
  await request('open',{},410)
  assert.equal(leaked,false)
  assert.equal((await request('open',{uid:other})).name,'Scout')
  await request('erase',{uid:other})
})
