"""Exercise a stale home-screen launch without connecting to real groups or telemetry."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'dist'
url='https://laforgiamatt.github.io/muster/'
build=json.loads((root/'version.json').read_text())['build']
page=(root/'index.html').read_text()
def check(pw,device):
    b=pw.webkit.launch() if 'iPhone' in device else pw.chromium.launch(executable_path='/usr/bin/chromium')
    t=b.new_page(**pw.devices[device],service_workers='block')
    reports=[]
    errors=[]
    t.on('pageerror',lambda e:errors.append(str(e)))
    def route(r):
        address=r.request.url
        if address.endswith('/usage'):
            if r.request.method=='POST':reports.append(r.request.post_data_json)
            return r.fulfill(status=204,headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'content-type'})
        if not address.startswith(url):return r.abort()
        path=address[len(url):].split('?')[0]
        if not path:return r.fulfill(content_type='text/html',body=page if 'build=' in address else page.replace(build,'1111111111111111'))
        if (root/path).is_file():return r.fulfill(path=root/path)
        r.abort()
    t.route('**/*',route)
    saved={'musterV1':{'AC':{'2518':1}},'muster.club':'ABC1234','muster.groupInfo':{'code':'ABC1234','members':['Jane']},'muster.rosters':[{'title':'Test','notes':'Private'}],'muster.guidedTurn.v1':{'at':7,'skips':[1,3]},'muster.games':[{'id':'game'}],'muster.metrics':'no','muster.checkProfile':'browser'}
    t.add_init_script("""if(!sessionStorage.seeded){const seed="""+json.dumps(saved)+""";for(const [k,v] of Object.entries(seed))localStorage[k]=k==='muster.metrics'||k==='muster.checkProfile'?v:JSON.stringify(v);sessionStorage.seeded='1'}""")
    t.goto(url+'?launch=home#roster',wait_until='commit')
    t.wait_for_function("document.querySelector('meta[name=muster-build]')?.content==='"+build+"'",timeout=12000)
    t.wait_for_function("!new URL(location.href).searchParams.has('build') && document.readyState!=='loading'",timeout=12000)
    assert t.url.endswith('?launch=home#roster'),t.url
    for key,value in saved.items():
        v=t.evaluate('key=>localStorage[key]',key)
        assert v==(value if key in ['muster.metrics','muster.checkProfile'] else json.dumps(value,separators=(',',':'))),(key,v)
    assert not reports
    assert t.is_visible('#installBar')
    t.click('#installApp')
    assert t.is_visible('#installIOS' if 'iPhone' in device else '#installAndroid')
    t.evaluate("window.dispatchEvent(new Event('appinstalled'))")
    assert not t.is_visible('#installBar')
    t.evaluate("accountView('/signup')")
    assert t.locator('dialog[open] iframe[src$="/signup"]').count()==1
    assert len(t.context.pages)==1
    assert not errors,errors
    b.close()
    print(device,'storage, opt-out, launch, installation, embedded signup passed')
with sync_playwright() as pw:
    for device in ['Pixel 5','iPhone SE']:check(pw,device)
