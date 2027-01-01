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
s=s.replace('url(/','url(./').replace('/learn.pdf?download=1','./learn.pdf').replace("'/guide","'./guide")
s=s.replace("fetch('/gallery')","mobileRequest('/gallery')").replace("fetch('/data')","mobileRequest('/data')").replace("fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:payload})","mobileRequest(url,payload)")
s=s.replace("fetch('/desktop')","Promise.resolve(Response.json({}))").replace("fetch(manual?'/refresh':'/status',{cache:'no-store'})","fetch('./status.json')")
s=s.replace('Check again','Reload source links').replace('Refresh unavailable','Manual source check')
s=s.replace('Checks published file contents against the 30 December 2026 snapshot on opening and before PDF export. Results are cached for one hour.', 'On mobile, open the official sources below to check for updates. The app uses a bundled snapshot.')
s=s.replace('<nav class=tools>', '<p id="boot" role="status"></p><nav class=tools>')
s=s.replace('<script>', '<script>\nconst starter='+starter+';const presetsByArmy='+json.dumps(data_files)+';\n'+(repo/'mobile/client.js').read_text()+'\n',1)
(out/'index.html').write_text(s)
