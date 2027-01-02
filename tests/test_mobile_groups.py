"""Touch regressions against the built client, without a live profile or playgroup."""
import json
import os
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

HOME = 'https://laforgiamatt.github.io/muster/'
SERVICE = 'https://muster-battle-log.aquatickite129.chatgpt.site'
INDEX = Path(__file__).resolve().parents[1] / 'dist/index.html'


def exercise(browser, device):
    ctx = browser.new_context(**device, service_workers='block')
    ctx.set_default_timeout(10000)
    errors, writes, counts = [], [], {}
    groups = {
        k: dict(id=k * 64, name='Alliance ' + k, player='Player ' + k,
                members=['Player ' + k, 'Opponent ' + k], token='fixture-' + k)
        for k in 'ab'
    }
    profile = dict(type='muster-player', name='North', tag='TEST', linked=list(groups.values()))

    urls = []

    def route(r):
        url = r.request.url
        urls.append(url)
        if url in (SERVICE + '/other', 'https://example.invalid/other'):
            return r.fulfill(content_type='text/html', body='<p>Other frame</p>')
        if url == HOME:
            return r.fulfill(content_type='text/html', path=INDEX)
        if url.startswith(SERVICE + '/profile') or url == SERVICE + '/signup':
            return r.fulfill(content_type='text/html', body=f"""
              <button onclick="parent.postMessage({{type:'muster-player',name:''}},'*')">Logout</button>
              <script>parent.postMessage({json.dumps(profile)},'https://laforgiamatt.github.io')</script>""")
        if url.startswith(HOME + 'worker.js'):
            # Simulate a library load failure followed by a late plan reply.
            return r.fulfill(content_type='application/javascript', body="""
              onmessage=e=>{postMessage({id:'failed'});postMessage({id:e.data.id})}""")
        if url != SERVICE + '/games':
            return r.abort()
        req = r.request.post_data_json
        action = req['action']
        if action == 'watch':
            return r.abort()
        assert ('access' in req) != ('code' in req)
        key = req.get('access', req.get('code'))[-1].lower()
        group = groups[key]
        if 'access' in req:
            assert req['access'] == group['token']
        if action == 'shareModels':
            writes.append(key)
            counts[key] = req['counts']
        sides = [dict(player=name, army=key, units=key, vp=i + 4)
                 for i, name in enumerate(group['members'])]
        game = dict(id=key, date='2026-12-31', a=sides[0], b=sides[1])
        return r.fulfill(json=dict(name=group['name'], members=group['members'],
                                   cursor=1, revision=1, counts=counts[key],
                                   games=[game], online=[], versions=[]))

    ctx.route('**/*', route)
    page = ctx.new_page()
    page.on('pageerror', lambda exc: errors.append(str(exc)))
    page.goto(HOME, wait_until='domcontentloaded')
    page.wait_for_function('db && db.AC')
    for k, n in [('a', 2), ('b', 5)]:
        counts[k] = page.evaluate('snapshot().owned')
        counts[k]['1453'] = n

    def switch(k):
        page.select_option('#switchGroup', '@' + groups[k]['id'])

    def close():
        page.tap('[aria-label="Close tools"]')

    def fits():
        assert page.evaluate("""() => document.documentElement.scrollWidth<=innerWidth &&
            [...document.querySelectorAll('dialog[open]')].every(d=>d.scrollWidth<=d.clientWidth+1)""")

    fits()
    page.tap('#guestContinue')
    expect(page.locator('#addFirst')).to_be_visible()
    assert page.evaluate('Object.values(snapshot().owned).every(n=>!n)')
    # New players should land in the selected army and see a usable first choice.
    page.select_option('#army','TS')
    page.tap('#addFirst')
    expect(page.locator('#catalogFilter')).to_have_value('TS')
    page.get_by_role('button',name='Add Infernal Master',exact=True).tap()
    page.get_by_role('button',name='Add Rubric Marines',exact=True).tap()
    expect(page.locator('#q1020')).to_have_value('5')
    # Restoring an older collection changes listed counts only.
    page.evaluate("""()=>{
      backupText.value=JSON.stringify({muster:1,army:'TS',counts:{1031:1,1032:1,1472:2,1036:1,1034:20,1035:5,1020:0,1022:2}})
      pasteModels.click()
    }""")
    expect(page.locator('#q2500')).to_have_value('1')
    expect(page.locator('#q1020')).to_have_value('0')
    page.tap('#close')
    page.tap('#addFirst')
    page.get_by_role('button',name='Add Infernal Master',exact=True).tap()
    page.get_by_role('button',name='Add Rubric Marines',exact=True).tap()
    page.tap('#save')
    page.tap('#manualMode')
    assert page.input_value('#pickUnit') in ('2500','1020')
    assert page.locator('#pickUnit option[value="1031"]').is_disabled()
    page.evaluate("document.getElementById('findUnit').closest('details').open=true")
    for query, choice in [('marine rubric','1020'),('thousand sons rubric','1020'),('Infernal-Master','2500')]:
        page.fill('#findUnit',query)
        expect(page.locator('#pickUnit')).to_have_value(choice)
        assert page.locator('#pickUnit option:enabled').count()==1
    page.tap('#addUnit')
    page.once('dialog',lambda dialog: dialog.dismiss())
    page.select_option('#army','AC')
    assert page.evaluate("army==='TS'&&edits['2500-1'].size===1")
    page.once('dialog',lambda dialog: dialog.accept())
    page.select_option('#army','AC')
    page.tap('#generateMode')
    page.evaluate('localStorage.removeItem("musterV1");storage={};selectArmy()')
    page.tap('#collection')
    expect(page.locator('#shelfEmpty')).to_be_visible()
    assert page.evaluate("headerIcon.src===tabIcon.href")
    assert page.locator('#iconOptions').count() == 0
    page.evaluate("localStorage.setItem('muster.icon','1')")
    page.tap('#collectionTransfer summary')
    page.tap('#manualBackup summary')
    page.tap('#copyModels')
    expect(page.locator('#notice')).to_contain_text('No counts were copied')
    expect(page.locator('#backupText')).to_have_value('')
    page.tap('#collectionTransfer summary')
    page.fill('#catalogQuery', 'allaru')
    page.get_by_role('button',name='Add Allarus Custodians',exact=True).tap()
    page.fill('#q1453','3')
    page.fill('#catalogQuery','Rhino')
    rhinos=page.evaluate("catalog.filter(x=>x.text.includes('rhino')).length")
    assert rhinos>=5  # Includes the Space Marines and the shared Chaos profile.
    expect(page.locator('#catalogMatches .unitLink')).to_have_count(rhinos)
    page.get_by_role('button',name='Add Chaos Rhino',exact=True).tap()
    page.fill('#q956','2')
    page.fill('#catalogQuery','nonsense')
    expect(page.locator('#catalogInfo')).to_contain_text('No matches')
    page.fill('#catalogQuery','')
    page.select_option('#catalogFilter','GK')
    page.get_by_role('button',name='Add Castellan Crowe').tap()
    expect(page.locator('#shelfCount')).to_have_text('6 models')
    fits()
    page.tap('#save')
    assert page.evaluate('snapshot().owned[1453]') == 3
    page.reload(wait_until='domcontentloaded')
    page.wait_for_function('db && army')
    assert page.evaluate('snapshot().owned[1453]') == 3
    assert page.evaluate('snapshot().owned[1446]') == 0
    assert page.evaluate('headerIcon.src===favicons[1] && headerIcon.src===tabIcon.href')
    assert page.evaluate('storage.GK[380]===1 && storage.CSM[956]===2 && storage.TS[1022]===2')
    page.tap('#collection')
    page.get_by_role('button',name='Remove Castellan Crowe').tap()
    expect(page.locator('#shelfCount')).to_have_text('5 models')
    page.tap('#close')
    page.tap('#collection')
    expect(page.locator('#shelfCount')).to_have_text('6 models')
    # A second tab saves a newer collection while this editor is open.
    peer = ctx.new_page()
    peer.goto(HOME,wait_until='domcontentloaded')
    peer.evaluate("const data=JSON.parse(localStorage.musterV1);data.GK[380]=2;localStorage.musterV1=JSON.stringify(data)")
    page.tap('#save')
    expect(page.locator('#notice')).to_contain_text('changed in another tab')
    assert page.evaluate('JSON.parse(localStorage.musterV1).GK[380]') == 2
    peer.close()
    page.tap('#close')
    page.tap('#collection')
    expect(page.locator('#q380')).to_have_value('2')
    page.once('dialog',lambda d:d.accept())
    page.tap('#reset')
    page.tap('#save')
    expect(page.locator('#addFirst')).to_be_visible()
    assert page.evaluate('Object.values(snapshot().owned).every(n=>!n)')
    # A saved collection should update another tab without opening its editor.
    other=ctx.new_page()
    other.goto(HOME,wait_until='domcontentloaded')
    other.evaluate('localStorage.musterV1=JSON.stringify({AC:{1453:6}})')
    page.wait_for_function('snapshot().owned[1453]===6')
    expect(page.locator('#firstModels')).to_be_hidden()
    page.tap('#collection')
    other.evaluate('localStorage.musterV1="{}"')
    expect(page.locator('#q1453')).to_have_value('6')
    page.tap('#close')
    expect(page.locator('#addFirst')).to_be_visible()
    other.close()
    page.reload(wait_until='domcontentloaded')
    expect(page.locator('#welcome')).to_be_hidden()
    page.tap('#personalLogin')
    expect(page.locator('#personalLogin')).to_contain_text('North')
    # Only the designated account frame at the approved origin can set identity.
    for url, designated in [(SERVICE + '/other', False), ('https://example.invalid/other', True)]:
        page.evaluate("""([url, designated]) => {
            const f = designated ? document.querySelector('#accountFrame') :
                document.body.appendChild(document.createElement('iframe'))
            window.received = false
            function done(e) {
                if (e.source === f.contentWindow && e.data === 'delivered') {
                    window.received = true
                    removeEventListener('message', done)
                }
            }
            addEventListener('message', done)
            f.src = url
        }""", [url, designated])
        page.frame_locator('iframe[src="' + url + '"]').locator('p').wait_for(state='attached')
        page.frame(url=url).evaluate("""() => {
            parent.postMessage({type:'muster-player',name:'Other'},'https://laforgiamatt.github.io')
            parent.postMessage('delivered','https://laforgiamatt.github.io')
        }""")
        page.wait_for_function('window.received')
        expect(page.locator('#personalLogin')).to_contain_text('North')
    page.tap('#closeAccount')
    page.tap('#activeShortcut')
    switch('a')
    expect(page.locator('#previewName')).to_contain_text('Alliance a')
    page.tap('#applySource')
    assert page.evaluate('snapshot().owned[1453]') == 2
    expect(page.locator('#boot')).to_contain_text('unavailable')
    page.tap('#groupModelsBtn')
    model = page.locator('#groupQ1453')
    expect(model).to_have_value('2')
    fits()
    model.fill('9')
    page.once('dialog', lambda d: d.dismiss())
    switch('b')
    expect(model).to_have_value('9')
    expect(page.locator('#switchGroup')).to_have_value('@' + groups['a']['id'])
    page.once('dialog', lambda d: d.accept())
    switch('b')
    expect(model).to_have_value('5')
    model.fill('4')
    page.once('dialog', lambda d: d.accept())
    page.tap('#saveGroup')
    expect(page.locator('#modelState')).to_contain_text('Saved to group')
    assert writes == ['b'] and counts['b']['1453'] == 4 and counts['a']['1453'] == 2
    page.tap('#groupGames')
    expect(page.locator('#matches')).to_contain_text('Player b')
    for k in 'aba':
        switch(k)
        expect(page.locator('#matches')).to_contain_text('Player ' + k)
        expect(page.locator('#standings')).to_contain_text('Player ' + k)
        expect(page.locator('#leagueTitle')).to_have_text('Alliance ' + k)
        other = 'b' if k == 'a' else 'a'
        expect(page.locator('#matches')).not_to_contain_text('Player ' + other)
        fits()
    page.tap('#record')
    expect(page.locator('#player0')).to_have_value('Player a')
    close()
    page.tap('#groupModelsBtn')
    switch('b')
    expect(model).to_have_value('4')
    close()
    assert page.text_content('#sourceName') == 'Alliance a'
    assert page.evaluate('snapshot().owned[1453]') == 2
    page.tap('#activeShortcut')
    expect(page.locator('#previewName')).to_contain_text('Alliance b')
    page.tap('#applySource')
    assert page.evaluate('snapshot().owned[1453]') == 4
    page.reload(wait_until='domcontentloaded')
    expect(page.locator('#activeShortcut')).to_contain_text('Alliance b')
    def check_private(tab):
        serialized = tab.evaluate("""JSON.stringify([localStorage, sessionStorage,
            document.body.innerText, location.href])""")
        assert all(g['token'] not in serialized for g in groups.values())
        assert all(g['token'] not in u for u in urls for g in groups.values())

    check_private(page)
    peer = ctx.new_page()
    peer.goto(HOME, wait_until='domcontentloaded')
    expect(peer.locator('#activeShortcut')).to_contain_text('Alliance b')
    check_private(peer)
    page.bring_to_front()
    page.tap('#personalLogin')
    page.frame_locator('#accountFrame').get_by_text('Logout').tap()
    expect(page.locator('#activeShortcut')).to_be_hidden()
    page.tap('#closeAccount')

    expect(peer.locator('#activeShortcut')).to_be_hidden()
    expect(peer.locator('#personalLogin')).not_to_contain_text('North')
    check_private(peer)
    peer.close()
    second = ctx.new_page()
    second.goto(HOME, wait_until='domcontentloaded')
    def guest(tab, k):
        tab.evaluate("""k=>{
            const code=k.toUpperCase().repeat(7)
            cachePut('groupInfo',{name:'Guest '+k,code,members:[]})
            cachePut('club',code)
        }""", k)

    guest(page, 'a')
    page.tap('#groupModelsBtn')
    expect(model).to_have_value('2')
    guest(second, 'b')
    expect(page.locator('#groupHeading')).to_contain_text('Guest b')
    expect(model).to_have_value('4')
    model.fill('8')
    guest(second, 'a')
    expect(page.locator('#saveGroup')).to_be_disabled()
    expect(page.locator('#useGroup')).to_be_disabled()
    page.once('dialog', lambda d: d.dismiss())
    page.tap('#reloadCounts')
    expect(model).to_have_value('8')
    page.once('dialog', lambda d: d.accept())
    page.tap('#reloadCounts')
    expect(page.locator('#groupHeading')).to_contain_text('Guest a')
    expect(model).to_have_value('2')
    assert writes == ['b']
    assert not errors, errors
    ctx.close()


def check_restore(browser, device):
    ctx = browser.new_context(**device, service_workers='block')
    ctx.set_default_timeout(12000)
    profile = dict(type='muster-player', name='Returning', tag='TEST', linked=[])
    requests = []

    def serve(r):
        if r.request.url == HOME:
            return r.fulfill(content_type='text/html', path=INDEX)
        if r.request.url == SERVICE + '/profile':
            requests.append(r.request.url)
            return r.fulfill(content_type='text/html', body=f"""
                <p id="ready">Profile</p>
                <script>
                function report() {{
                    (opener || parent).postMessage({json.dumps(profile)}, 'https://laforgiamatt.github.io')
                }}
                if (opener) report()
                </script>""")
        return r.abort()

    ctx.route('**/*', serve)
    t = ctx.new_page()
    t.goto(HOME, wait_until='domcontentloaded')
    t.evaluate("localStorage.setItem('muster.checkProfile','1')")
    t.reload(wait_until='domcontentloaded')
    t.frame_locator('#accountFrame').locator('#ready').wait_for(state='attached')
    peer = ctx.new_page()
    peer.goto(HOME, wait_until='domcontentloaded')
    peer.evaluate("localStorage.removeItem('muster.checkProfile')")
    expect(t.locator('#welcome')).to_be_visible()
    expect(t.locator('#accountFrame[src]')).to_have_count(0)
    expect(t.locator('#personalLogin')).to_have_text('Sign in')
    assert t.evaluate("localStorage.getItem('muster.checkProfile')") is None
    peer.close()
    t.bring_to_front()
    t.tap('#welcomeLogin')
    with t.expect_popup() as opened:
        t.tap('#externalAccount')
    popup = opened.value
    expect(t.locator('#personalLogin')).to_contain_text('Returning')
    popup.close()
    before = len(requests)
    t.reload(wait_until='domcontentloaded')
    expect(t.locator('#welcomeLogin')).to_have_text('Reconnect in browser')
    assert len(requests) == before
    with t.expect_popup() as opened:
        t.tap('#welcomeLogin')
    popup = opened.value
    expect(t.locator('#personalLogin')).to_contain_text('Returning')
    peer = ctx.new_page()
    peer.goto(HOME, wait_until='domcontentloaded')
    peer.evaluate("localStorage.removeItem('muster.checkProfile')")
    expect(t.locator('#personalLogin')).to_have_text('Sign in')
    popup.evaluate("report()")
    t.wait_for_function("typeof accountTab !== 'object' || accountTab === null")
    expect(t.locator('#personalLogin')).to_have_text('Sign in')
    ctx.close()


if __name__ == '__main__':
    with sync_playwright() as p:
        for engine, name in [(p.chromium, 'Pixel 5'), (p.webkit, 'iPhone SE')]:
            if os.getenv('BROWSER') not in (None, engine.name):
                continue
            options = {}
            if engine == p.chromium and os.getenv('CHROMIUM_PATH'):
                options['executable_path'] = os.environ['CHROMIUM_PATH']
            with engine.launch(**options) as browser:
                print(name, flush=True)
                check_restore(browser, p.devices[name])
                exercise(browser, p.devices[name])
                print('Group switching, drafts, history, roster, session and offline checks passed')
