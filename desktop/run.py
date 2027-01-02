import os,sys,threading,time,webbrowser,traceback,json,urllib.request,http.client
from pathlib import Path
root=Path(__file__).resolve().parent
cache=Path.home()/('Library/Caches' if sys.platform=='darwin' else 'AppData/Local')/'Muster'
cache.mkdir(exist_ok=True,parents=True)
log=(cache/'Muster.log').open('w',encoding='utf-8',buffering=1)
if sys.stderr is None:sys.stderr=log
if sys.stdout is None:sys.stdout=log
sys.path[:0]=[str(root),str(root/'packages')]
import certifi
os.environ['SSL_CERT_FILE']=certifi.where()
import refresh
release=root if '--test' in sys.argv else refresh.select(cache/'releases',root)
if release!=root:
 sys.path.insert(0,str(release))
 try:
  import app,checks
  app.public()
 except Exception:
  traceback.print_exc()
  (release/'.failed').touch()
  # Restart in a clean interpreter so no partial imports survive.
  os.execv(sys.executable,[sys.executable,'-I','-B',__file__,*sys.argv[1:]])
else:
 import app,checks
checks.last=cache/'last-check.json'
test='--test' in sys.argv
class Desktop(app.Handler):
 def do_POST(self):
  if self.path=='/quit' and self.headers.get('Origin')==url.rstrip('/') and self.headers.get_content_type()=='application/json':
   self.send(b'{}')
   threading.Thread(target=self.server.shutdown,daemon=True).start()
  else:super().do_POST()
 def do_GET(self):
  if self.path=='/desktop':self.send(b'{"musterDesktop":true}')
  else:super().do_GET()
def launch():
 global url
 for port in range(8765,8785):
  url=f'http://127.0.0.1:{port}/'
  try:server=app.ThreadingHTTPServer(('127.0.0.1',port),Desktop);break
  except OSError:
   if test:continue
   try:
    with urllib.request.urlopen(url+'desktop',timeout=.6) as r:
     if r.read(32)==b'{"musterDesktop":true}':webbrowser.open(url);return
   except OSError:pass
 else:raise RuntimeError('No free port 8765–8784')
 print(url,flush=True)
 if not test:threading.Timer(.4,webbrowser.open,args=[url]).start()
 with server:server.serve_forever()
launch()
