"""Test the Pages artifact in a phone viewport before publishing."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
def use_saved_collection(page):
    # Exercise the historical preset pools with an explicit existing collection.
    page.wait_for_function('db && army')
    counts = json.loads((Path(__file__).resolve().parents[1]/'tests/original-models.json').read_text())
    page.evaluate("""counts => {
    storage=counts
    localStorage.musterV1=JSON.stringify(storage)
    selectArmy()
}""",counts)


with sync_playwright() as pw:
    b = pw.chromium.launch()
    page = b.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
    page.on('pageerror', lambda exc: print('Browser error',exc))
    page.on('console', lambda msg: print(msg.text[:200]) if msg.type=='error' else None)
    workers=[]
    page.on('worker',lambda worker: workers.append(worker.url))
    page.goto('http://127.0.0.1:8090/')
    assert page.is_visible('#welcomeLogin') and page.is_visible('#welcomeSignup')
    assert 'developer' in page.inner_text('#welcome')
    page.tap('#guestContinue')
    assert page.is_hidden('#welcome')
    page.wait_for_selector('#addFirst')
    assert page.evaluate("Object.values(snapshot().owned).every(n=>n===0)")
    assert page.is_disabled('#download')
    page.tap('#addFirst')
    assert page.is_visible('#shelfEmpty')
    page.fill('#catalogQuery','Trajann')
    page.get_by_role('button',name='Add Trajann Valoris').tap()
    assert page.input_value('#q1446')=='1'
    page.tap('#close')
    assert page.evaluate("Object.values(snapshot().owned).every(n=>n===0)")
    assert not workers, 'Empty collections should not load the planner'
    use_saved_collection(page)
    page.wait_for_function("valid", timeout=120000)
    before=page.evaluate("localStorage.musterV1")
    workers.clear()
    page.reload()
    page.wait_for_function('db && army')
    assert page.evaluate("localStorage.musterV1") == before
    page.tap('#collection')
    assert page.input_value('#q1453') == '6'
    page.tap('#close')
    assert page.evaluate("localStorage.musterV1") == before
    page.tap('#moreTools')
    page.tap('#accountTools')
    page.tap('#showLink')
    assert page.is_visible('#linkHelp')
    assert page.locator('#toolbox .profileLink').get_attribute('href').endswith('/signup')
    page.keyboard.press('Escape')
    page.tap('#moreTools')
    page.tap('#guideOpen')
    page.wait_for_function("document.querySelector('#guideSheet img')?.naturalWidth > 0")
    page.tap('#startTurn')
    page.tap('#turnSkip')
    page.tap('#turnNext')
    page.tap('#turnUndo')
    page.tap('#turnRule')
    assert page.evaluate('guidePages.selectedIndex')==15
    page.tap('#guideClose')
    assert page.locator('#inventory #raidJump').count()==0
    assert page.locator('#rulesPanel #selectDet').count()==1
    assert page.locator('#downloadsPanel #download').count()==1
    page.tap('#raidJump')
    page.wait_for_selector('#raidBody details')
    page.tap('#raidExit')
    page.wait_for_function("valid",timeout=120000)
    assert page.evaluate('document.body.scrollWidth<=390')
    for faction in ['GK','TS','CSM','QT','AC']:
        page.select_option('#army',faction)
        page.wait_for_function("valid && current.faction_id === document.querySelector('#army').value")
        for budget in [500,1500,2000,1000]:
            page.tap(f'#presets button[value="{budget}"]')
            page.wait_for_function(f'valid && current.briefing.startsWith("Budget {budget} ")')
    assert len(workers)==1, 'Personal builds share one planner worker'
    with page.expect_download(timeout=180000) as pdf:
        page.tap('#download')
    assert pdf.value.path().read_bytes().startswith(b'%PDF-')
    with page.expect_download(timeout=180000) as sheets:
        page.tap('#datasheets')
    assert sheets.value.suggested_filename.endswith('Datasheets.pdf')
    assert sheets.value.path().read_bytes().startswith(b'%PDF-')
    # Image choices differ between exports. Compare page counts, not byte sizes.
    import re
    def pages(path):
        return len(re.findall(rb'/Type\s*/Page\b',path.read_bytes()))
    assert 0 < pages(sheets.value.path()) < pages(pdf.value.path())
    page.tap('#manualMode')
    page.select_option('#army','GK')
    for i in ['374','389']:
        page.select_option('#pickUnit',i)
        if i=='389':
            page.select_option('#pickKit','2')
        page.tap('#addUnit')
        page.wait_for_function('valid')
    assert page.evaluate("current.units.find(u=>u.slot==='389-1').gearPts===15")
    page.once('dialog',lambda dialog:dialog.accept())
    page.select_option('#army','AC')
    for i, points in [(2518,165),(1453,345),(1453,525),(1446,805)]:
        page.select_option('#pickUnit',str(i))
        page.tap('#addUnit')
        page.wait_for_function(f'valid && current.points === {points}')
    assert page.input_value('#lordChoice')=='1446-1' and page.is_disabled('#lordChoice')
    assert page.evaluate('document.body.scrollWidth<=390')
    # The copy cap changes at Strike Force, as does the next legal price.
    allarus=page.locator('#pickUnit option[value="1453"]')
    assert allarus.is_disabled()
    page.fill('#limit','2000')
    page.wait_for_function('valid && current.format==="Strike Force"')
    assert allarus.is_enabled()
    page.select_option('#pickUnit','1453')
    assert page.is_enabled('#addUnit')
    assert '210 pts' in page.locator('#pickUnit option:checked').inner_text()
    assert '210 pts' in page.locator('#pickSize option:checked').inner_text()
    page.wait_for_function('slides.length>=56')
    assert page.evaluate('new Set(slides.map(v=>v.art.asset+":"+v.art.cell)).size===slides.length')
    page.get_by_role('button',name='Game history',exact=True).tap()
    page.tap('#record')
    assert 'Trajann Valoris (Warlord)' in page.input_value('#pieces0')
    page.fill('#force1','Test army')
    page.fill('#pieces1','5 models')
    page.tap('#saveGame')
    page.wait_for_selector('#matches summary')
    page.reload()
    page.wait_for_function("valid",timeout=120000)
    page.get_by_role('button',name='Game history',exact=True).tap()
    assert 'Test army' in page.inner_text('#matches')
    page.tap('#joinGroup')
    page.wait_for_selector('#invite')
    assert 'developer' in page.inner_text('.codeHelp')
    page.get_by_role('button',name='Cancel').tap()
    page.route('**/games', lambda route: route.fulfill(json={'games':[], 'name':'League', 'members':['One','Two'], 'pictures':[['One',['ac1.jpg',2,3,0,1]]]}))
    page.evaluate("localStorage.setItem('muster.club',JSON.stringify('EXAMPLE'))")
    page.evaluate("gameLog()")
    page.wait_for_selector('#standings table')
    page.wait_for_selector('#standings .playerBadge img')
    assert page.locator('#standings .playerBadge').count()==2
    assert page.locator('#standings .playerBadge').last.inner_text()=='T'
    assert page.evaluate("playerBadge('Two',['../untrusted',1,1,0,1]).innerText")=='T'
    page.get_by_role('button',name='Link existing player').tap()
    assert 'One' in page.inner_text('#memberList')
    assert page.get_attribute('#profileInvite','type')=='password'
    page.tap('#profileReveal')
    assert page.input_value('#profileInvite')=='EXAMPLE'
    page.evaluate("gameLog()")
    page.tap('#record')
    page.fill('#force1','Test army')
    page.fill('#pieces1','Test models')
    page.evaluate("localStorage.removeItem('muster.club')")
    page.tap('#sendGame')
    assert 'Game not sent' in page.inner_text('#toolError')
    assert page.is_enabled('#sendGame')
    guest = b.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
    sent = []
    def mock_group(route):
        data = route.request.post_data_json
        if data['action']=='create':
            return route.fulfill(json={'name':data['name'],'code':'EXAMPLE','members':data['members']})
        if data['action']=='models':
            return route.fulfill(json={'counts':guest_counts,'revision':1})
        if data['action']=='presence':
            return route.fulfill(json={'online':[]})
        sent.append(data['action'])
        body = {'name':'Phone league','members':['One','Two'],'code':'EXAMPLE'}
        if data['action']=='list':
            changed = 'watch' in sent
            body.update(games=[],revision='new' if changed else 'test',cursor=int(changed))
            if changed:
                body['members'].append('Three')
        if data['action']=='watch':
            if data['after']==1:
                return route.abort()
            body={'current':1}
        route.fulfill(json=body)
    guest_counts = {}
    guest.route('**/games',mock_group)
    guest.goto('http://127.0.0.1:8090/#join=EXAMPLE')
    guest.wait_for_selector('#acceptInvite')
    assert guest.is_hidden('#welcome')
    assert not sent and '#' not in guest.url
    guest.tap('#acceptInvite')
    guest.wait_for_selector('#standings table')
    assert sent[:2]==['join','list']
    assert guest.inner_text('#leagueTitle')=='Phone league'
    guest.wait_for_function("document.querySelector('#standings')?.innerText.includes('Three')")
    assert sent[:4]==['join','list','watch','list']
    guest.tap('#inviteBtn')
    assert guest.is_visible('#copyInviteLink')
    guest.keyboard.press('Escape')
    guest.wait_for_function('!document.querySelector("#toolbox").open && syncView===null',timeout=3000)
    # Keep one public shell, reader and visited presets across offline launches.
    offline=b.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
    offline.goto('http://127.0.0.1:8090/?launch=home')
    offline.wait_for_function('db && army && !!navigator.serviceWorker.controller')
    # Distinguish the cached document from the network without timing assertions.
    offline.evaluate("""async()=>{
        const id=document.querySelector('meta[name=muster-build]').content
        const cache=await caches.open('muster-shell-'+id)
        const href=new URL('./',location.href)
        const html=await (await cache.match(href)).text()
        await cache.put(href,new Response(html,{headers:{
            'Content-Type':'text/html;charset=utf-8','X-Muster-Test':'cached'
        }}))
    }""")
    with offline.expect_response(lambda r:'/version.json?check=' in r.url) as check:
        home=offline.reload()
    assert home.headers.get('x-muster-test')=='cached' and check.value.ok
    build=offline.locator('meta[name=muster-build]').get_attribute('content')
    mismatch=offline.goto('http://127.0.0.1:8090/?build=1234567890abcdef')
    assert mismatch.ok and mismatch.headers.get('x-muster-test')=='cached'
    fresh=offline.goto('http://127.0.0.1:8090/?build='+build)
    assert fresh.ok and 'x-muster-test' not in fresh.headers
    offline.goto('http://127.0.0.1:8090/?launch=home')
    use_saved_collection(offline)
    offline.select_option('#army','GK')
    offline.wait_for_function('valid && current.faction_id==="GK"')
    offline.wait_for_function("""async()=>{
        const id=document.querySelector('meta[name=muster-build]').content
        const cache=await caches.open('muster-shell-'+id)
        const files=(await cache.keys()).map(r=>new URL(r.url))
        return files.every(u=>!u.search&&u.origin===location.origin&&u.pathname!='/version.json')
          && !!localStorage.getItem('muster.localPlan.GK.1000')
    }""")
    offline.context.set_offline(True)
    offline.reload(wait_until='domcontentloaded')
    offline.wait_for_function('valid')
    offline.select_option('#army','GK')
    offline.wait_for_function('valid && current.faction_id==="GK"')
    offline.tap('#moreTools')
    offline.tap('#guideOpen')
    offline.wait_for_function("document.querySelector('#guideSheet img')?.naturalWidth > 0")
    offline.tap('#startTurn')
    offline.tap('#turnNext')
    offline.reload(wait_until='domcontentloaded')
    offline.tap('#guideOpen')
    offline.tap('#startTurn')
    assert 'Battle-shock' in offline.inner_text('#turnTask')
    assert offline.evaluate('turnCoach.scrollWidth<=turnCoach.clientWidth+1')
    offline.context.close()
    use_saved_collection(guest)
    guest.wait_for_function('valid',timeout=120000)
    guest_counts.update(guest.evaluate('snapshot().owned'))
    guest.tap('#sourceButton')
    guest.tap('#useActive')
    guest.tap('#applySource')
    assert guest.text_content('#sourceName')=='Phone league'
    guest.tap('#sourceButton')
    guest.tap('#useDevice')
    guest.tap('#applySource')
    assert guest.evaluate("groupPool===null && cacheGet('club','')==='EXAMPLE'")
    guest.tap('#sourceButton')
    guest.tap('#manualBuild summary')
    import json
    payload = dict(muster=1,army='GK',counts=guest_counts,label='Linked group')
    guest.fill('#buildText',json.dumps(payload))
    guest.tap('#pasteBuild')
    assert guest.is_hidden('#applySource')
    payload['army'] = guest.evaluate('army')
    guest.fill('#buildText',json.dumps(payload))
    guest.tap('#pasteBuild')
    guest.tap('#applySource')
    assert guest.text_content('#sourceName')=='Linked group · pasted'
    guest.tap('#groupModelsBtn')
    guest.once('dialog',lambda d:d.accept())
    guest.tap('#exitGroup')
    guest.tap('#createModels')
    guest.fill('#groupName','Phone league')
    guest.fill('#members','One, Two')
    guest.tap('#confirmGroup')
    guest.wait_for_selector('#clubKey')
    assert 'Group created' in guest.text_content('#leagueTitle')
    for selector in ['#clubKey','#browseModels']:
        box=guest.locator(selector).bounding_box()
        assert 0 <= box['y'] and box['y']+box['height'] <= 844
    # Exercise the actual Pages origin without sending requests to the network.
    # The frame reports a fictional name. A forged message from the builder
    # itself must never be treated as an authenticated profile.
    panel = b.new_page(viewport={'width':320,'height':568},is_mobile=True,has_touch=True,service_workers='block')
    home='https://laforgiamatt.github.io/muster/'
    account='https://muster-battle-log.aquatickite129.chatgpt.site/profile'
    def fixture(route):
        if route.request.url==home:
            return route.fulfill(path=Path(__file__).resolve().parents[1]/'dist/index.html',content_type='text/html')
        if route.request.url==account:
            return route.fulfill(content_type='text/html',body="""<button onclick="parent.postMessage({type:'muster-player',name:''},'https://laforgiamatt.github.io')">Sign out</button>
              <script>parent.postMessage({type:'muster-player',name:'North',tag:'TEST',
               linked:['a','b'].map(x=>({id:x.repeat(64),name:'League '+x,player:'North',members:['North','South'],token:'test-only-'+x}))},'https://laforgiamatt.github.io')</script>""")
        return route.abort()
    panel.context.route('**/*',fixture)
    panel.goto(home,wait_until='domcontentloaded')
    panel.tap('#personalLogin')
    panel.wait_for_function("document.querySelector('#personalLogin').textContent.includes('North')")
    panel.tap('#closeAccount')
    panel.evaluate("window.postMessage({type:'muster-player',name:'Wrong'},location.origin)")
    panel.evaluate('new Promise(resolve=>requestAnimationFrame(resolve))')
    assert 'North' in panel.text_content('#personalLogin')
    panel.evaluate("gameLog()")
    panel.select_option('#switchGroup','@'+'b'*64)
    assert panel.text_content('#leagueTitle')=='League b'
    assert panel.is_hidden('#inviteBtn')
    assert 'test-only-' not in panel.evaluate("JSON.stringify(localStorage)")
    panel.reload(wait_until='domcontentloaded')
    panel.wait_for_function("document.querySelector('#personalLogin').textContent.includes('North')")
    assert panel.is_hidden('#welcome')
    assert 'League b' in panel.text_content('#activeShortcut')
    panel.tap('#personalLogin')
    panel.frame_locator('#accountFrame').get_by_text('Sign out').tap()
    panel.wait_for_function("document.querySelector('#personalLogin').textContent==='Sign in'")
    assert panel.is_visible('#welcome')
    assert panel.is_hidden('#activeShortcut')
    panel.context.close()
    b.close()
