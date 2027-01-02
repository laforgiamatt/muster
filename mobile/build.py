"""Build a static browser version from the desktop UI and engine."""
import hashlib, json, shutil, urllib.request, zipfile
from pathlib import Path
repo = Path(__file__).resolve().parents[1]
root = repo/'src'
out = repo/'dist'
out.mkdir(exist_ok=True)
assets = root/'engine/assets'
for preview in (repo/'mobile/previews').glob('*.webp'):
    shutil.copy(preview,out/preview.name)
for path in [*assets.glob('guide*'), *assets.glob('*.jpg'), *assets.glob('*.png'), *(repo/'mobile').glob('*.woff2'), *assets.glob('fonts/*OFL.txt'),root/'learn.pdf',repo/'mobile/worker.js']:
    shutil.copy(path,out/path.name)
wheel = out/'reportlab.zip'
if not wheel.exists():
    urllib.request.urlretrieve('https://files.pythonhosted.org/packages/c7/16/0c26a7bdfd20cba49a011b1095461be120c53df3926e9843fccfb9530e72/reportlab-4.4.5-py3-none-any.whl',wheel)
assert hashlib.sha256(wheel.read_bytes()).hexdigest()=='849773d7cd5dde2072fedbac18c8bc909506c8befba8f088ba7b09243c6684cc'
# Keep full print fonts out of the roster worker until an export needs them.
with zipfile.ZipFile(out/'print-fonts.zip','w',zipfile.ZIP_DEFLATED) as z:
    for path in assets.glob('fonts/*.ttf'):
        z.write(path,path.relative_to(root))
with zipfile.ZipFile(out/'engine.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for f in ('app.py','orders.py','equipment.py','tabletop.py','checks.py','sources.json'):
        z.write(root/f,f)
    z.write(repo/'mobile/bridge.py','bridge.py')
    for pattern in ('scripts/*.py','references/*.json','assets/portraits.json','assets/variants.json'):
        for p in (root/'engine').glob(pattern):
            if p.name!='nec0.jpg':
                z.write(p,p.relative_to(root))
sources=json.loads((root/'sources.json').read_text())
(out/'status.json').write_text(json.dumps(dict(offline=True,date='30 Dec 2026 snapshot',items=[dict(name=k,url=v[0],status='Open source to verify') for k,v in sources.items()])))
import sys
sys.path.insert(0,str(root))
import app
data=dict(armies=app.public(),gallery=app.gallery(),first=app.plan(dict(army='AC',limit=1000)))
starter=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
# Generate each common selection with the same planner that handles custom lists.
data_files={}
for army, info in data['armies'].items():
    limits=(500,1000,1500,2000)
    def preset(limit, slot=''):
        return app.plan(dict(army=army,limit=limit,detachments=info['defaults'],warlordSlot=slot))
    defaults={limit:preset(limit) for limit in limits}
    # Changing points retains the previous Warlord. Only reuse an identical result.
    slots=sorted({slot for r in defaults.values() for slot in r['warlordOptions']})
    for limit, default in defaults.items():
        for slot in ['', *slots]:
            result=preset(limit,slot) if slot else default
            key=f'{army}-{limit}-{slot}'
            if army=='AC' and limit==1000 and result==data['first']:
                data_files[key]='inline'
                continue
            raw=json.dumps(result,ensure_ascii=False,separators=(',',':')).encode()
            name=f'{army}-{limit}-{hashlib.sha256(raw).hexdigest()[:12]}.json'
            (out/name).write_bytes(raw)
            data_files[key]=name
s=(root/'index.html').read_text().replace('.ttf)', '.woff2)')
# Small UI renditions are independent of the full-resolution print assets.
s=s.replace('<title>', '<link rel="preload" href="./ac0.jpg.webp" as="image" fetchpriority="high"><title>')
s=s.replace('#hero{background-color:#181719}', '#hero{background-color:#181719;background-image:url(./ac0.jpg.webp)}#boot:empty{display:none}')
s=s.replace('<span id=artName></span>', '<span id=artName>Adeptus Custodes</span>')
s=s.replace("img.src='./'+asset","img.src='./'+asset+'.webp'").replace("url(/'+asset+')","url(/'+asset+'.webp)")
# Avoid speculative slideshow downloads for users with Data Saver enabled.
s=s.replace("let paused=matchMedia", "let paused=!!navigator.connection?.saveData||!navigator.onLine||matchMedia")
s=s.replace("if(!paused&&!document.hidden", "if(!paused&&navigator.onLine&&!document.hidden")
s=s.replace('url(/','url(./').replace('/learn.pdf?download=1','./learn.pdf').replace("'/guide","'./guide")
s=s.replace("fetch('/gallery')","mobileRequest('/gallery')").replace("fetch('/data')","mobileRequest('/data')").replace("fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:payload})","mobileRequest(url,payload)")
s=s.replace("fetch('/desktop')","Promise.resolve(Response.json({}))").replace("fetch(manual?'/refresh':'/status',{cache:'no-store'})","fetch('./status.json')")
s=s.replace('Check again','Reload source links').replace('Refresh unavailable','Manual source check')
s=s.replace('Checks published file contents against the 30 December 2026 snapshot on opening and before PDF export. Results are cached for one hour.', 'On mobile, open the official sources below to check for updates. The app uses a bundled snapshot.')
s=s.replace('<nav class=tools', '<p id="boot" role="status"></p><nav class=tools',1)
assert s.count('id="boot"')==1, 'Mobile loading status missing'
s=s.replace('<script>', '<script>\nconst starter='+starter+';const presetsByArmy='+json.dumps(data_files)+';\n'+(repo/'mobile/client.js').read_text()+'\n',1)

# Scope installation to this repository on a shared github.io origin.
for path in (repo/'mobile').glob('muster*'):
    if path.suffix in ('.png','.webmanifest'):
        shutil.copy(path,out/path.name)
s=s.replace('<title>', '''<link rel="manifest" href="./muster.webmanifest">
<link rel="apple-touch-icon" sizes="180x180" href="./muster-180.png">
<meta name="apple-mobile-web-app-title" content="Muster">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="theme-color" content="#181719"><title>''')
s=s.replace('</header>', '''</header>
<aside id="versionBar" hidden role="status" style="margin:0 auto 1rem;padding:14px;background:#302719;width:min(1130px,92%);border:1px solid #a38752;border-radius:6px">
<strong>New version available</strong>
<p id="versionNote">Save any unfinished list in Rosters before reloading. Saved lists and game history stay on this device.</p>
<button id="applyVersion">Update now</button> <button id="laterVersion">Later</button></aside>''')
s=s.replace('</footer>', '''</footer><div style="width:min(1130px,92%);margin:0 auto 32px">
<button id="installApp" hidden>Install Muster</button>
<div id="installHelp" hidden><p><b>Android</b> · Open this site directly in Chrome. Choose ⋮ → Add to Home screen → Install. If only a shortcut appears, refresh once and check that Muster is not already installed.</p>
<p><b>iPhone or iPad</b> · In Safari, choose Share → Add to Home Screen. Turn on Open as Web App if shown, then tap Add.</p></div>
<button id="checkVersion">Check for updates</button> <span id="versionStatus" role="status"></span>
<a style="color:#edca87" href="https://github.com/laforgiamatt/muster/wiki/Mobile-shortcuts">Phone setup</a></div>''')
update=(repo/'mobile/updates.js').read_text()
# Hash decompressed entries in a stable order to ignore checkout timestamps.
sw=(repo/'mobile/sw.js').read_text()
digest=hashlib.sha256((s+update+sw).encode())
for name in ('engine.zip','print-fonts.zip'):
    with zipfile.ZipFile(out/name) as archive:
        for entry in sorted(archive.namelist()):
            digest.update(entry.encode())
            digest.update(archive.read(entry))
# Cache only generated presets and reader/UI assets, never arbitrary files from dist.
cacheable={'guide.json','status.json','learn.pdf',*data_files.values()}-{'inline'}
for folder,pattern in [(repo/'mobile','*.woff2'),(repo/'mobile/previews','*.webp'),(assets,'guide*.webp')]:
    cacheable.update(p.name for p in folder.glob(pattern))
sw=sw.replace('ASSET_LIST',json.dumps(sorted(cacheable)))
for name in ('worker.js','muster.webmanifest',*sorted(cacheable)):
    digest.update(name.encode())
    digest.update((out/name).read_bytes())
build=digest.hexdigest()[:16]
s=s.replace('<title>',f'<meta name="muster-build" content="{build}"><title>')
worker=(out/'worker.js').read_text().replace('?v=340b','?v='+build).replace("bytes('print-fonts.zip')",f"bytes('print-fonts.zip?v={build}')")
(out/'worker.js').write_text(worker)
s=s.replace('./worker.js?v=340b','./worker.js?v='+build)
s=s.replace('</html>','<script>'+update.replace('BUILD_ID',build)+'</script></html>')
(out/'sw.js').write_text(sw.replace('BUILD_ID',build))
(out/'version.json').write_text(json.dumps(dict(build=build)))
(out/'index.html').write_text(s)
