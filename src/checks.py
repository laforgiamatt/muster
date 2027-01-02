"""Public document integrity and availability. Never treat an HTTP success as a price match."""
import concurrent.futures as cf,datetime,hashlib,json,re,threading,time,urllib.request,urllib.error
from pathlib import Path
manifest=json.loads(Path(__file__).with_name('sources.json').read_text())
lock=threading.Lock()
cache={}
last=Path(__file__).with_name('.last-check.json')
def probe(pair):
 name,(url,baseline)=pair
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Muster/1.1 (personal tabletop reference)','Accept-Encoding':'identity'}),timeout=9) as response:
   data=response.read(46000000)
  if name=='Official points':status='Page reachable • live values require app comparison'
  elif name=='Official downloads':
   m=re.search(rb'"updated_at":"([0-9-]+)","template":"game_system_downloads","game_system":"warhammer-40000"',data.replace(b'\\"',b'"'))
   status=('Index dated '+m[1].decode()+(' • update detected' if m[1].decode()!=baseline else '')) if m else 'Index date unavailable'
  elif name.startswith('Wahapedia') and (b'force_disposition|' if url.endswith('/Detachments.csv') else b'detachment_id|' if url.endswith('/Detachment_abilities.csv') else b'cost|') not in data[:160]:status='No usable reference file'
  elif name.startswith('Official') and not data.startswith(b'%PDF-'):status='No usable PDF'
  else:status='Matches saved file' if hashlib.sha256(data).hexdigest()==baseline else 'File changed • review required'
 except urllib.error.HTTPError as e:status='Unavailable • HTTP '+str(e.code)
 except Exception:status='Unavailable • check connection'
 return dict(name=name,url=url,status=status)
def check(force=False):
 with lock:
  if time.time()-cache.get('time',0)>(60 if force else 3600):
   with cf.ThreadPoolExecutor(6) as pool:items=list(pool.map(probe,manifest.items()))
   cache.update(time=time.time(),date=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),items=items)
   if any(q['status']=='Matches saved file' for q in items):
    try:
     tmp=last.with_suffix('.tmp')
     tmp.write_text(json.dumps(cache),encoding='utf8');tmp.replace(last)
    except OSError:pass
  if all('Unavailable' in q['status'] for q in cache['items']):
   try:
    old=json.loads(last.read_text(encoding='utf8'))
    if [q['url'] for q in old['items']]==[row[0] for row in manifest.values()]:
     old['date']='Offline • last result '+old['date']
     old['offline']=True
     return old
   except (OSError,ValueError,KeyError,TypeError):pass
  return dict(cache)
def relevant(status,f,ally):
 armies=json.loads((Path(__file__).parent/'engine/references/model-library-11.json').read_text(encoding='utf8'))['armies']
 names={armies[f].get('officialName',armies[f]['name'])}
 if f=='CSM' and ally:names.add('Chaos Knights')
 if f=='DRU' and ally:names.add('Aeldari')
 return [z for z in status['items'] if 'faction pack' not in z['name'].lower() or z['name'].removeprefix('Official Faction Pack: ') in names or f=='DRU' and 'Drukhari' in z['name']]
if __name__=='__main__':
 for x in check()['items']:print(x['name'],x['status'])
