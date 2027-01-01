import zipfile,sys,hashlib,json
from pathlib import Path
base=Path(__file__).resolve().parent
reader=json.loads((base/'engine/assets/guide.json').read_text())
if reader['sha256']!=hashlib.sha256((base/'learn.pdf').read_bytes()).hexdigest() or not all(
 (base/f'engine/assets/guide{i}.webp').is_file() for i in range(1,len(reader['pages'])+1)
):
 raise RuntimeError('Run python build_reader.py to refresh the in-app guide before packaging.')
files=['learn.pdf','orders.py','tabletop.py','app.py','equipment.py','checks.py','Start.py','README.md','sources.json','index.html','verify.py','engine/requirements.txt']
files+=['engine/scripts/'+n+'.py' for n in ('learn','manual','layout','chapters','muster','roster','catalog')]
files+=[str(p.relative_to(base)) for p in (base/'engine/references').glob('*.json')]
files+=[str(p.relative_to(base)) for p in (base/'engine/assets').rglob('*') if p.is_file() and p.name!='nec0.jpg']
path=Path(sys.argv[1])
with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for name in files:z.write(base/name,'Muster/'+name)
with zipfile.ZipFile(path) as z:
 assert not z.testzip()
 for name in files:assert z.read('Muster/'+name)==(base/name).read_bytes()
print(path,len(files),path.stat().st_size)
