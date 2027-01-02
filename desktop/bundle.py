import sys,subprocess,tarfile,zipfile,shutil,plistlib,os,stat
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parent
work=Path(sys.argv[1]).resolve()
out=root.parent/'output'
subprocess.run([sys.executable,root/'scripts/pack.py',work/'src.zip'],check=True)
for arch,platform,label in [('win','win_amd64','Windows-x64'),('aarch64','macosx_11_0_arm64','Mac-Apple-Silicon'),('x86_64','macosx_10_15_x86_64','Mac-Intel')]:
 if len(sys.argv)>2 and arch not in sys.argv[2:]:continue
 win=arch=='win'
 stage=work/label
 app=stage/('Muster' if win else 'Muster.app')
 content=app if win else app/'Contents'
 folder=content/'Resources'
 folder.mkdir(parents=True,exist_ok=True)
 py=folder/'runtime'
 if not py.exists():
  if win:
   with zipfile.ZipFile(work/'win.zip') as z:z.extractall(py)
  else:
   with tarfile.open(work/(arch+'.tgz')) as z:
    for m in z:
     if not m.isfile() or not m.name.startswith(('python/bin/python3.12','python/lib/','python/licenses/')):continue
     if '/site-packages/' in m.name or m.name.endswith(('.a','.pyc','.tbd.in')):continue
     path=py/m.name[7:];path.parent.mkdir(exist_ok=True,parents=True)
     path.write_bytes(z.extractfile(m).read());path.chmod(0o755 if m.mode&0o111 else 0o644)
  for f in (work/platform).glob('*.whl'):
   with zipfile.ZipFile(f) as z:z.extractall(folder/'packages')
 with zipfile.ZipFile(work/'src.zip') as z:
  for name in z.namelist():
   if not name.startswith('Muster/src/') or name.endswith('/requirements.txt'):continue
   p=folder/name.removeprefix('Muster/src/');p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(name))
 shutil.copy(here/'run.py',folder)
 shutil.copy(here/'refresh.py',folder)
 shutil.copy(work/'go/LICENSE',folder/'Go-LICENSE.txt')
 if win:shutil.copy(work/'Muster.exe',app/'Muster.exe')
 else:
  mac=content/'MacOS';mac.mkdir(exist_ok=True)
  shutil.copy(work/('Muster-'+arch),mac/'Muster')
  (content/'Info.plist').write_bytes(plistlib.dumps(dict(CFBundleName='Muster',CFBundleDisplayName='Muster',CFBundleExecutable='Muster',CFBundlePackageType='APPL',CFBundleIdentifier='local.muster.fieldmanual',CFBundleVersion='32',CFBundleShortVersionString='3.9.0',LSMinimumSystemVersion='11.0',NSHighResolutionCapable=True)))
  signer=next(work.glob('apple-codesign-*/rcodesign'))
  with (work/(arch+'.sign')).open('w') as log:subprocess.run([signer,'sign',app],check=True,stdout=log,stderr=log)
 (stage/'Read me.txt').write_text(('Windows 10 or 11 on x64. Extract the entire ZIP, open Muster and double-click Muster.exe. Keep Resources beside it.' if win else 'macOS 11 or newer. Extract the ZIP and double-click Muster.app. Choose the build for your Mac processor.')+'\n\n'+(here/'guide.txt').read_text()+'\n'+(root/'README.md').read_text().split('## Build a manual')[1].split('For developers')[0].replace(' Run python src/checks.py in the app folder to refresh that local cache separately.',''),encoding='utf8')
 shutil.copy(root/'src/learn.pdf',stage/'How to play.pdf')
 archive=out/('Muster-3.9.0-'+label+'.zip')
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for f in stage.rglob('*'):
   if f.is_file():z.write(f,f.relative_to(stage))
 print(archive,archive.stat().st_size,flush=True)
