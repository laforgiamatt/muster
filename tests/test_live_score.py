"""Isolated Chromium test using simulated group responses."""
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
html=(Path(__file__).resolve().parents[1]/'src/index.html').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('chromium'))
 errors=[]
 page=b.new_page(**pw.devices['Pixel 7'])
 page.set_default_timeout(4500)
 page.route('**/*',lambda r:r.fulfill(body=html,content_type='text/html') if r.request.url.endswith('/') else r.fulfill(json={}) if r.request.url.endswith('/desktop') else r.abort())
 page.on("pageerror",lambda e: errors.append(str(e)))
 page.on('dialog',lambda d:d.accept())
 page.goto('http://localhost:8982/')
 page.evaluate("""()=>{
 cachePut('club','EXAMPLE')
 window.scores={revision:0,card:null}
 window.second={revision:1,card:{players:['Jo','Lee'],vp:[[5,0,0,0,0],[9,0,0,0,0]]}}
 window.watchers=[]
 window.saves=0
 clubRequest=async(code,action,x)=>{
 if(action==='tables')return {limit:50,cursor:0,tables:[{...structuredClone(scores),table:1},{...structuredClone(second),table:2}]}
 if(action==='join')return {members:['Player One','Player Two','Third'],name:'Alpha',code}
 if(action==='score')return structuredClone(x.table===2?second:scores)
 if(action==='watch')return new Promise(resolve=>watchers.push(resolve))
 if(action==='saveScore'){
   if(x.table!==1)throw Error('Wrong table')
   if(x.revision!==scores.revision)throw Object.assign(new Error('out of date'),{status:409})
   saves++
   scores={card:x.card,revision:x.revision+1}
   return structuredClone(scores)
 }
 throw new Error(action)
 }
 score()
 }""")
 page.tap('#scoreLive');page.tap('#choosePlayers')
 page.select_option('#livePlayer0','Player One');page.select_option('#livePlayer1','Player One')
 page.tap('#liveStart');assert 'different' in page.inner_text('#liveStatus')
 page.select_option('#livePlayer1','Player Two');page.tap('#liveStart')
 page.wait_for_selector('#liveVP0_0')
 assert page.evaluate('document.querySelector("#toolbox").scrollWidth <= document.querySelector("#toolbox").clientWidth')
 assert page.is_disabled('#liveSave')
 page.fill('#liveVP0_0','90');page.fill('#liveVP0_1','11')
 assert page.is_disabled('#liveSave')
 page.fill('#liveVP0_0','20');page.fill('#liveVP1_0','8')
 page.tap('#liveSave')
 page.wait_for_function('saves===2&&scores.card.vp[1][0]===8')
 page.evaluate('scores.card.vp[1][1]=6;scores.revision++;watchers.at(-1)({current:scores.revision})')
 page.wait_for_function("document.querySelector('#liveVP1_1').value==='6'")
 page.fill('#liveVP0_2','9')
 page.evaluate('scores.card.vp[1][2]=7;scores.revision++;watchers.at(-1)({current:scores.revision})')
 page.wait_for_selector('#liveReview')
 assert page.input_value('#liveVP0_2')=='9'
 page.tap('#liveReview')
 page.wait_for_function("document.querySelector('#liveVP1_2').value==='7'")
 page.fill('#liveVP0_2','11')
 page.evaluate('scores.card.vp[1][3]=3;scores.revision++')
 page.tap('#liveSave')
 page.wait_for_selector('#liveReview')
 page.tap('#liveReview')
 page.wait_for_function("document.querySelector('#liveVP1_3').value==='3'")
 page.tap('#liveFinish')
 assert page.input_value('#player0')=='Player One'
 assert page.input_value('#vp0')=='31'
 assert page.input_value('#vp1')=='24'
 assert page.evaluate('saves===2')
 page.evaluate('liveScore("EXAMPLE")')
 page.wait_for_selector('.matchTable[data-table="1"]')
 assert page.input_value('#tableNumber')=='3'
 assert '31 VP' in page.inner_text('.matchTable[data-table="1"]')
 page.tap('.matchTable[data-table="1"]');page.tap('#liveClear')
 page.wait_for_selector('#liveStart')
 assert page.evaluate('saves===3&&!scores.card')
 page.tap('#allTables')
 page.tap('.matchTable[data-table="2"]')
 assert page.input_value('#liveVP0_0')=='5'
 assert page.input_value('#liveVP1_0')=='9'
 assert 'Table 2' in page.inner_text('#liveGroup')
 assert not errors,errors
 print("Scorecard start, validation, saved and remote updates, conflict retention/reload, prefill, reset passed")
