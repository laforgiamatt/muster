"""Isolated Chromium test using simulated group responses."""
import shutil
from playwright.sync_api import sync_playwright
from pathlib import Path
html=(Path(__file__).resolve().parents[1]/'src/index.html').read_text()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'))
 t=b.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
 t.set_default_timeout(5500)
 t.route('**/*',lambda r:r.fulfill(body=html,content_type="text/html") if r.request.is_navigation_request() else r.fulfill(json={}) if r.request.url.endswith('/desktop') else r.abort())
 t.on('dialog',lambda d:d.accept())
 errors=[]
 t.on('pageerror',lambda e: errors.append(str(e)))
 t.goto('http://127.0.0.1:8778/')
 def init():
  t.evaluate("""()=>{
   window.log=[];window.mode='done'
   window.enter=(code)=>{cachePut('club',code);cachePut('groupInfo',{code,name:'League',members:['Alice','Betty']});gameLog()}
   clubRequest=async (code,action,x)=>{
    if(action==='list') return {name:'League',members:['Alice','Betty'],games:[],revision:'test',cursor:0}
    if(action==='add'){
     log.push({code,...x})
     if(mode==='blocked') throw Object.assign(Error('Rejected'),{status:400})
     if(mode==='failed') throw Error('Transient')
     return {saved:true}
    }
    return new Promise(()=>{})
   }
   enter('AAAAAAA')
  }""")
 def submit(button='sendGame'):
  t.click('#record')
  for i,member in enumerate(['Alice','Betty']):
   t.select_option('#player'+str(i),member)
   t.fill('#force'+str(i),'Test')
   t.fill('#pieces'+str(i),'Army')
   t.fill('#vp'+str(i),str(45+i))
  t.click('#'+button)
  t.wait_for_selector('#record')
 init()
 t.context.set_offline(True)
 submit('saveGame')
 assert t.evaluate("cacheGet('games',[]).length===1&&!queueIds().length")
 submit()
 t.wait_for_selector('#pendingShares')
 assert t.evaluate("log.length===0&&queueIds().length===1")
 assert 'AAAAAAA' not in t.evaluate("localStorage.getItem('muster.'+queueKey(queueIds()[0]))")
 t.context.set_offline(False)
 t.wait_for_function('!queueIds().length&&log.length===1')
 print('Automatic reconnect + private save ok')
 t.context.set_offline(True)
 submit()
 t.wait_for_selector('#pendingShares')
 t.evaluate("enter('BBBBBBB')")
 t.context.set_offline(False)
 assert t.evaluate("log.length===1&&queueIds().length===1")
 t.evaluate("enter('AAAAAAA')")
 t.wait_for_function('!queueIds().length&&log.length===2')
 assert t.evaluate("log.every(x=>x.code==='AAAAAAA')")
 print('Switched group isolation passed')
 t.evaluate("window.mode='blocked'")
 submit()
 t.get_by_text('Rejected',exact=True).wait_for()
 t.evaluate("window.mode='done'")
 t.get_by_text('Retry now',exact=True).click()
 t.wait_for_function('!queueIds().length&&log.length===4')
 assert t.evaluate("log[2].id===log[3].id&&log[2].secret===log[3].secret")
 print('Blocked retries and stable keys ok')
 t.evaluate("window.mode='failed'")
 submit()
 t.wait_for_selector('#pendingShares')
 t.get_by_text('Cancel retry',exact=True).click()
 t.wait_for_function('!queueIds().length')
 print('Cancellation ok')
 t.context.set_offline(True)
 submit()
 t.wait_for_selector('#pendingShares')
 t.reload()
 init()
 t.wait_for_selector('#pendingShares')
 t.context.set_offline(False)
 t.wait_for_function('!queueIds().length&&log.length===1')
 print('Durability on reload ok')

 assert not errors,errors
