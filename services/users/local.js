import { DatabaseSync } from 'node:sqlite'
import { readFileSync, mkdirSync, existsSync, createReadStream, statSync } from 'node:fs'
import { extname } from 'node:path'
import { randomBytes } from 'node:crypto'
import { start } from './server.js'
import worker from './local-bundle.js'

const root = 'http://localhost:8787'
const key = randomBytes(32).toString('hex')
const desktop=process.argv.includes('--desktop')
const checking=process.argv.includes('--check')
const helper=desktop?await import('./desktop.js'):null
const folder=helper?.dataFolder||'data'
mkdirSync(folder,{recursive:true,mode:0o700})
const sqlite = new DatabaseSync(folder+'/muster.db')
sqlite.exec(readFileSync('local/schema.sql','utf8'))
const DB = {
  prepare(sql) {
    const stmt=sqlite.prepare(sql)
    let args=[]
    return {
      bind(...values){ args=values; return this },
      first(){ return stmt.get(...args) },
      all(){ return {results:stmt.all(...args)} },
      run(){ return {meta:stmt.run(...args)} },
      execute(){ return stmt.columns().length ? this.all() : this.run() }
    }
  },
  batch(queries) {
    sqlite.exec('BEGIN')
    try {
      const result=queries.map(q=>q.execute())
      sqlite.exec('COMMIT')
      return result
    } catch(e) {
      sqlite.exec('ROLLBACK')
      throw e
    }
  }
}
const types={'.html':'text/html;charset=utf-8','.js':'text/javascript','.webmanifest':'application/manifest+json',
  '.json':'application/json','.png':'image/png','.jpg':'image/jpeg','.webp':'image/webp','.woff2':'font/woff2',
  '.pdf':'application/pdf','.zip':'application/zip','.ttf':'font/ttf'}
const base=existsSync('public/index.html')?'public/':'../../dist/'
const html=readFileSync(base+'index.html','utf8')
  .replaceAll('https://muster-battle-log.aquatickite129.chatgpt.site',root)
  .replace('>Muster</div><nav','>Muster Local</div><nav')
  .replace('function usageAllowed(){','function usageAllowed(){return false;')
  .replace(/<button[^>]*onclick="usageOptions\(\)"[^>]*>[^<]*<\/button>/,'')
const routes=new Set(['/profile','/account','/collection','/honours','/login','/games'])
async function localHandler(req,res) {
  const fail=status=>{res.writeHead(status);res.end()}
  if(req.headers.host!=='localhost:8787'||(req.headers.origin&&req.headers.origin!==root))return fail(403)
  const url=new URL(req.url,root)
  if(url.origin!==root)return fail(403)
  if(routes.has(url.pathname)){
    if(!['GET','POST'].includes(req.method))return fail(405)
    const chunks=[]
    let size=0
    for await(const chunk of req){
      size+=chunk.length
      if(size>65536)return fail(413)
      chunks.push(chunk)
    }
    const response=await worker.fetch(new Request(url,{method:req.method,headers:req.headers,
      body:size?Buffer.concat(chunks):undefined}),{DB,PROFILE_KEY:key})
    res.writeHead(response.status,Object.fromEntries(response.headers))
    return res.end(Buffer.from(await response.arrayBuffer()))
  }
  if(req.method!=='GET')return fail(405)
  const file=url.pathname.slice(1)||'index.html'
  if(!/^[a-zA-Z0-9_][-a-zA-Z0-9_. ]*$/.test(file)||!existsSync(base+file)||!statSync(base+file).isFile())return fail(404)
  res.writeHead(200,{'Content-Type':types[extname(file)]||'application/octet-stream','Cache-Control':'no-cache'})
  if(file==='index.html')return res.end(html)
  createReadStream(base+file).pipe(res)
}
try {
  const config=helper?.readAtlas()
  const uri=config?.uri||process.env.MONGODB_URI||readFileSync('atlas-uri.txt','utf8').trim()
  if(desktop)console.log('Connecting to Atlas…')
  if(checking && desktop){
    await helper.testAtlas(uri)
    helper.remember(config.file)
    sqlite.close()
  }else{
    await start({uri,key,port:8787,host:!desktop&&process.env.CONTAINER==='1'?'0.0.0.0':'127.0.0.1',localHandler})
    console.log('Muster Local is ready at '+root)
    if(desktop){
      helper.remember(config.file)
      console.log('Leave this window open while playing. Press Ctrl+C to stop.')
      helper.openApp()
    }
  }
} catch (err) {
  if(err.code==='EADDRINUSE')console.error('Port 8787 is busy. Close the other copy of Muster Local or the Docker edition and retry.')
  else if(err.message==='CONFIG'||err.code==='ENOENT'||err.code==='ERR_INVALID_URL')console.error('Select a valid atlas.env file or place it beside the launcher and retry.')
  else if(err.code===18||err.code===8000)console.error('Atlas rejected the credentials. Check your atlas.env file.')
  else if(err.code===13)console.error('Atlas requires readWrite access on the muster database.')
  else console.error('Could not reach MongoDB. Check your internet connection, Atlas IP access list and database configuration.')
  process.exit(1)
}
