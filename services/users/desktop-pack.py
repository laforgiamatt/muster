"""Build no-install Atlas editions. Run package-local.sh first."""
from pathlib import Path
import hashlib,io,sys,zipfile,tarfile,urllib.request,shutil

here=Path(__file__).resolve().parent
out=Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
for row in (here/'node-checksums.txt').read_text().splitlines():
    checksum,filename=row.split()
    version=filename.split('-')[1]
    path=out/filename
    if not path.exists():
        with urllib.request.urlopen(f'https://nodejs.org/dist/{version}/{filename}') as stream,path.open('wb') as f:
            shutil.copyfileobj(stream,f)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=checksum:
        raise ValueError('Node.js archive checksum mismatch')
    win=filename.endswith('.zip')
    platform='Windows-x64' if win else 'Mac-Apple-Silicon' if 'arm64' in filename else 'Mac-Intel'
    target=out/f'Muster-Local-{platform}.zip'
    prefix='Muster Local/'
    def put(name,data,mode=0o644):
        info=zipfile.ZipInfo(prefix+name)
        info.create_system=3
        info.external_attr=(0o100000|mode)<<16
        archive.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=4)
    with zipfile.ZipFile(target,'w') as archive:
        if win:
            with zipfile.ZipFile(path) as node:
                put('app/node.exe',node.read(path.stem+'/node.exe'),0o755)
                put('app/LICENSE-node.txt',node.read(path.stem+'/LICENSE'))
        else:
            with tarfile.open(path) as node:
                root=filename.removesuffix('.tar.gz')
                put('app/node',node.extractfile(root+'/bin/node').read(),0o755)
                put('app/LICENSE-node.txt',node.extractfile(root+'/LICENSE').read())
        with zipfile.ZipFile(here/'Muster-Local.zip') as package:
            for name in package.namelist():
                sub=name.removeprefix('Muster-Local/').replace('runtime/node_modules/','node_modules/')
                if sub.startswith(('public/','node_modules/')) or sub in ['local/schema.sql','local-bundle.js','package.json']:
                    put('app/'+sub,package.read(name))
        for name in ['desktop.js','local.js','server.js']:
            put('app/'+name,(here/name).read_bytes())
        for title,args in [('Start Muster',''),('Test Atlas',' --check')]:
            if win:
                body=f'''@echo off
setlocal
cd /d "%~dp0app" || exit /b 1
title Muster Local
"node.exe" --disable-warning=ExperimentalWarning local.js --desktop{args}
if errorlevel 1 (
  pause
  exit /b 1
)
{'pause' if args else ''}
'''
                put(title+'.cmd',body.replace('\n','\r\n'))
            else:
                body=f'''#!/bin/sh
cd "$(dirname "$0")/app" || exit 1
./node --disable-warning=ExperimentalWarning local.js --desktop{args}
status=$?
if [ "$status" -ne 0 ] || [ "{title}" = "Test Atlas" ]; then
  printf 'Press Return to close. '
  read -r answer
fi
exit "$status"
'''
                put(title+'.command',body,0o755)
        ext='cmd' if win else 'command'
        put('Read Me.txt',f'''MUSTER LOCAL  |  {platform}

1. Extract this entire folder. Keep the app folder beside the launchers.
2. Double-click Start Muster.{ext}. Choose your private atlas.env file when asked.
   Keep the file in a stable, private location. Only its path is remembered.
   Alternatively put atlas.env beside the launcher. Never share a configured folder.
3. Your browser opens http://localhost:8787. Leave the terminal open during play.
   Press Ctrl+C there to stop. Sign in uses a separate local passkey.

Double-click Test Atlas.{ext} to check access. It writes, reads and removes one temporary record.
No Docker, Python or Node installation is required. Internet access is needed for Atlas.
If your IP changes, update the Atlas project access list. Avoid allowing all addresses.
Quit the old Docker edition before starting this one. The two editions use different local data.
Your hosted account and group codes are separate. Friends should use the public builder.
Local account files and the configuration path are in {r'%LOCALAPPDATA%/Muster Local' if win else '~/Library/Application Support/Muster Local'}.
The launcher is unsigned. Only open files from a trusted source.
''')
    with zipfile.ZipFile(target) as check:
        assert not check.testzip()
        assert not any(n.endswith(('.env','.db','atlas-uri.txt')) for n in check.namelist())
    print(platform,target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)
