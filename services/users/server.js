import { createServer } from 'node:http'
import { randomBytes, timingSafeEqual } from 'node:crypto'
import { MongoClient } from 'mongodb'
import { Server } from 'socket.io'

const origin = 'https://muster-battle-log.aquatickite129.chatgpt.site'
const token = () => randomBytes(32).toString('hex')
const validName = value => typeof value === 'string' && value.trim() &&
  value.length <= 32 && !/[<>\p{C}]/u.test(value)

export async function start({uri, key, port, localHandler, host = '0.0.0.0'}) {
  if (!/^[a-f0-9]{64}$/.test(key || '')) throw Error('Missing service key')
  if (!uri || (!(localHandler && uri === "mongodb://database:27017") && !uri.startsWith('mongodb+srv://') && !uri.startsWith('mongodb://127.0.0.1:')))
    throw Error('Configure Atlas or a loopback test instance')
  const db = new MongoClient(uri, {maxPoolSize: 8, serverSelectionTimeoutMS: 5000,
    ...(uri.startsWith('mongodb+srv:') ? {tls: true} : {})})
  await db.connect()
  const users = db.db('muster').collection('users')
  // A brief deletion marker rejects late requests during account removal.
  await users.createIndex({purgeAt: 1}, {expireAfterSeconds: 0})
  const tickets = new Map()
  const server = createServer(async (req, res) => {
    const reply = (status, value = {}) => {
      res.writeHead(status, {'Content-Type':'application/json','Cache-Control':'no-store'})
      res.end(JSON.stringify(value))
    }
    try {
      if (localHandler && req.url !== "/internal/profile") return await localHandler(req,res)
      if (req.url === '/health' && req.method === 'GET') return reply(200, {ready:true})
      if (req.url !== '/internal/profile' || req.method !== 'POST') return reply(404)
      const actual = Buffer.from(req.headers.authorization || '')
      const expected = Buffer.from('Bearer ' + key)
      if (actual.length !== expected.length || !timingSafeEqual(actual, expected)) return reply(403)
      if (req.headers['content-type'] !== 'application/json') return reply(415)
      let body = ''
      req.setEncoding('utf8')
      for await (const chunk of req) {
        body += chunk
        if (body.length > 1024) return reply(413)
      }
      const {uid, action, name, revision} = JSON.parse(body) || {}
      if (typeof uid !== 'string' || !/^[a-f0-9]{64}$/.test(uid)) return reply(400)
      if (action === 'erase') {
        await users.replaceOne({_id:uid}, {_id:uid, purgeAt:new Date(Date.now()+3600000)}, {upsert:true})
        for (const [k,t] of tickets) if (t.uid === uid) tickets.delete(k)
        io.in(uid).disconnectSockets(true)
        return reply(200)
      }
      if (!validName(name)) return reply(400)
      let user
      if (action === 'open') {
        user = await users.findOneAndUpdate({_id:uid}, {$setOnInsert:{
          name:name.trim(), revision:0, createdAt:new Date()
        }}, {upsert:true,returnDocument:'after'})
        if (user.purgeAt) return reply(410)
      } else if (action === 'save' && Number.isSafeInteger(revision) && revision >= 0) {
        user = await users.findOneAndUpdate({_id:uid,revision}, {
          $set:{name:name.trim(), updatedAt:new Date()}, $inc:{revision:1}
        }, {returnDocument:'after'})
        if (!user) return reply(409)
        io.to(uid).emit('profile:changed', user.revision)
      } else return reply(400)
      const ticket = token()
      tickets.set(ticket, {uid, expires:Date.now()+60000})
      reply(200, {name:user.name,revision:user.revision,ticket})
    } catch (err) {
      reply(err instanceof SyntaxError ? 400 : 503)
    }
  })
  const sweep = setInterval(() => {
    for (const [k,t] of tickets) if (t.expires <= Date.now()) tickets.delete(k)
  }, 30000).unref()
  const io = new Server(server, {
    serveClient:false, transports:['websocket'], maxHttpBufferSize:1024,
    allowRequest:(req, done) => done(null, req.headers.origin === (localHandler ? "http://localhost:8787" : origin))
  })
  io.use((socket, next) => {
    const {ticket} = socket.handshake.auth || {}
    const entry = tickets.get(ticket)
    tickets.delete(ticket)
    if (!entry || entry.expires <= Date.now()) return next(Error('Sign in again'))
    socket.data.uid = entry.uid
    next()
  })
  io.on('connection', socket => {
    socket.join(socket.data.uid)
    const expiry = setTimeout(() => socket.disconnect(true), 15*60000).unref()
    socket.once('disconnect', () => clearTimeout(expiry))
  })
  await new Promise((resolve,reject) => server.once('error',reject).listen(port,host,resolve))
  return {port:server.address().port, async close(){
    clearInterval(sweep)
    await io.close()
    await db.close()
  }}
}

if (import.meta.main) {
  try {
    const app = await start({uri:process.env.MONGODB_URI,key:process.env.PROFILE_KEY,
      port:Number(process.env.PORT || 8080)})
    process.once('SIGTERM', () => app.close())
  } catch {
    console.error('Could not start profile service. Check configuration and database access.')
    process.exit(1)
  }
}
