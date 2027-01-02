"""Stage portable app files from a published Muster release. Never replace the runtime."""
from pathlib import Path
import hashlib, json, re, shutil, tempfile, urllib.request, zipfile

REPO='laforgiamatt/muster'
LIMIT=150*1024*1024
PREFIX='Muster/Resources/'
VERSION='3.8.4'

def version(value):
    if not re.fullmatch(r'3\.\d{1,3}\.\d{1,3}',value):
        raise ValueError('Unsupported runtime')
    return tuple(map(int,value.split('.')))

def download(url,limit,timeout):
    with urllib.request.urlopen(url,timeout=timeout) as r:
        if not r.geturl().startswith('https://'):
            raise ValueError('Insecure redirect')
        data=r.read(limit+1)
        if len(data)>limit:
            raise ValueError('Oversize download')
        return data

def stage(data,digest,cache,tag):
    version(tag)
    if 'sha256:'+hashlib.sha256(data).hexdigest()!=digest:
        raise ValueError('Release checksum mismatch')
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        folder=Path(tmp)
        archive=folder/'release.zip'
        archive.write_bytes(data)
        dest=folder/'app'
        # Windows and Mac share the same Python application and art. Ignore
        # native libraries, executables, dependencies and launcher files.
        size=0
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                if not info.filename.startswith(PREFIX) or info.is_dir():continue
                name=info.filename[len(PREFIX):]
                if name.split('/')[0] not in ('app.py','orders.py','equipment.py','tabletop.py','checks.py','index.html','sources.json','learn.pdf','engine'):continue
                if any(s in ('','.','..') or not re.fullmatch(r'[\w .()-]+',s) or s.endswith((' ','.')) for s in name.split('/')):
                    raise ValueError('Unexpected archive path')
                size+=info.file_size
                if size>LIMIT*2:raise ValueError('Oversize application')
                p=dest/name
                p.parent.mkdir(exist_ok=True,parents=True)
                with z.open(info) as src,p.open('xb') as out:shutil.copyfileobj(src,out)
                if p.suffix=='.py':compile(p.read_bytes(),name,'exec')
        for path in ['app.py','orders.py','checks.py','equipment.py','tabletop.py','index.html','engine/scripts/manual.py','engine/references/catalog.json','engine/references/model-library-11.json']:
            if not (dest/path).is_file():raise ValueError('Incomplete update')
        if tag not in (dest/'index.html').read_text(encoding='utf8'):raise ValueError('Wrong app version')
        (dest/'.ready').write_text(digest)
        dest.rename(cache/tag)
    return cache/tag

def select(cache,base,fetch=download):
    cache.mkdir(exist_ok=True,parents=True)
    selected=base
    current=version(VERSION)
    for folder in cache.iterdir():
        if not (folder/'.ready').is_file() or (folder/'.failed').exists():continue
        try:v=version(folder.name)
        except ValueError:continue
        if v>current:current,selected=v,folder
    try:
        info=json.loads(fetch('https://api.github.com/repos/'+REPO+'/releases/latest',1024*1024,3))
        tag=info['tag_name'].removeprefix('v')
        if info['draft'] or info['prerelease'] or version(tag)<=current or (cache/tag).exists():return selected
        url=f'https://github.com/{REPO}/releases/download/v{tag}/Muster-{tag}-Windows-x64.zip'
        asset=next(a for a in info['assets'] if a['browser_download_url']==url)
        if not re.fullmatch('sha256:[0-9a-f]{64}',asset.get('digest') or ''):return selected
        return stage(fetch(url,LIMIT,20),asset['digest'],cache,tag)
    except Exception as error:
        print('Using previous release',type(error).__name__)
        return selected
