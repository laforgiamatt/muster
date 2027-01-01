"""Build a static browser version from the desktop UI and engine."""
import hashlib, json, shutil, urllib.request, zipfile
from pathlib import Path
root = Path(__file__).resolve().parents[1]
out = root/'dist'
out.mkdir(exist_ok=True)
assets = root/'engine/assets'
for path in [*assets.glob('guide*'), *assets.glob('*.jpg'), *assets.glob('*.png'), *assets.glob('fonts/*.ttf'),root/'learn.pdf',root/'mobile/worker.js']:
    shutil.copy(path,out/path.name)
wheel = out/'reportlab.zip'
if not wheel.exists():
    urllib.request.urlretrieve('https://files.pythonhosted.org/packages/c7/16/0c26a7bdfd20cba49a011b1095461be120c53df3926e9843fccfb9530e72/reportlab-4.4.5-py3-none-any.whl',wheel)
assert hashlib.sha256(wheel.read_bytes()).hexdigest()=='849773d7cd5dde2072fedbac18c8bc909506c8befba8f088ba7b09243c6684cc'
with zipfile.ZipFile(out/'engine.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in ('app.py','orders.py','equipment.py','tabletop.py','checks.py','sources.json'):
        z.write(root/f,f)
    z.write(root/'mobile/bridge.py','bridge.py')
    for pattern in ('scripts/*.py','references/*.json','assets/*.jpg','assets/*.png','assets/fonts/*','assets/portraits.json'):
        for p in (root/'engine').glob(pattern):
            if p.name!='nec0.jpg':
                z.write(p,p.relative_to(root))
sources=json.loads((root/'sources.json').read_text())
(out/'status.json').write_text(json.dumps(dict(offline=True,date='30 Dec 2026 snapshot',items=[dict(name=k,url=v[0],status='Open source to verify') for k,v in sources.items()])))
s=(root/'index.html').read_text()
s=s.replace('url(/','url(./').replace('/learn.pdf?download=1','./learn.pdf').replace("'/guide","'./guide")
s=s.replace("fetch('/gallery')","mobileRequest('/gallery')").replace("fetch('/data')","mobileRequest('/data')").replace("fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:payload})","mobileRequest(url,payload)")
s=s.replace("fetch('/desktop')","Promise.resolve(Response.json({}))").replace("fetch(manual?'/refresh':'/status',{cache:'no-store'})","fetch('./status.json')")
s=s.replace('Check again','Reload source links').replace('Refresh unavailable','Manual source check')
s=s.replace('Checks published file contents against the 30 December 2026 snapshot on opening and before PDF export. Results are cached for one hour.', 'On mobile, open the official sources below to check for updates. The app uses a bundled snapshot.')
s=s.replace('<nav class=tools>', '<p id="boot" role="status">Loading Muster on this device… You can open How to play while it loads.</p><nav class=tools>')
s=s.replace('<script>', '<script>\n'+(root/'mobile/client.js').read_text()+'\n',1)
(out/'index.html').write_text(s)
