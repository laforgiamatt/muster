import sys,os,json,re,random,itertools,io,tempfile,threading,traceback
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
ROOT=Path(__file__).resolve().parent
E=ROOT/'engine'
sys.path.insert(0,str(E/'scripts'))
from catalog import load
def build(*args,**kwargs):
 from manual import build as render
 return render(*args,**kwargs)
from equipment import equip,attach,compare,gear
from roster import resolve,warlord_rule
import checks,collections,tabletop,orders
db=load()
for sheet,options in json.loads((E/'references/options.json').read_text()).items():
 db['cards'][sheet]['options']=options
arts=json.loads((E/'assets/portraits.json').read_text(encoding='utf8'))
def sid(i):return str(i).zfill(9)
# Supported IDs are independent of the model counts in any collection.
library=json.loads((E/'references/model-library-11.json').read_text(encoding='utf8'))
if library['edition']!=db['edition'] or library['schema']!=1:
 raise ValueError('Unsupported model library ')
stock={}
for f,army in library['armies'].items():
 ids=army['datasheets']
 if len(ids)!=len(set(ids)) or any(db['cards'][sid(i)]['faction_id']!=f for i in ids):
  raise ValueError('Check datasheet IDs for '+f)
 if army.get('referenceOnly'):continue
 stock[f]=(army['name'],army['detachment'],army['cover'],dict.fromkeys(ids,0))

orders.setup(db,stock)
# Official v1.7 Leader lists with Legends enabled.
for leader,bodyguard in ((634,2471),(4197,4171),(4198,4171)):
 targets=db['cards'][sid(leader)]['leaders']
 if sid(bodyguard) not in targets:targets.append(sid(bodyguard))
titles={'AC':'The Auric Watch','GK':'The Silver Vigil','CSM':'The Iron Debt','TS':'The Ninth Seal','QT':'The Dread March'}
lore={'AC':'The order came on a strip of vellum bearing the oldest seal on Terra. One gate was to remain open until the last pilgrim had crossed. The rest of the wall could fall.','GK':'A dead astropath spoke through the teeth of every man in the choir. By the third word the silver warriors had sealed the doors. By the fourth they had drawn their blades.','CSM':'The governor offered his crown in exchange for the lives of his sons. The warriors in black and gold had come for the names engraved inside it.','TS':'Dust rose from the books before the shelves caught fire. Each grain carried a syllable of the spell that had bound a legion to its armour.','QT':'Each stride drove another foundation stone into the mud. Inside the first engine, a choir of long-dead pilots argued over who would take the honour of breaking the keep.'}
titles['DRU']='The Price of Dawn'
lore['DRU']='The governor had paid for one more dawn. In the dark over his capital, a blade cut the last cable of the orbital mirror. Sunlight swept across the prison yards. Only then did the raiders open the gates.'
titles.update(AE='Threads of Tomorrow',QI='The Last Banner',SM='The Unbroken Line')
lore.update(AE='The runes came to rest on a single name.',QI='The throne remembered its first pilot.',SM='At dawn the watchfires went dark.')
def card(i):return db['cards'][sid(i)]
def flags(i):return {a.get('keyword','').lower() for a in card(i)['keywords']}
def char(i):return 'character' in flags(i)
def support(i):return card(i).get('is_support')=='true'
def summoned(i):return 'scintillating legions' in flags(i)
def rates(i,n):
 tier=1;out={}
 for a in card(i)['prices']:
  s=a['description']
  if s.startswith('YOUR'):
   m=re.match(r'YOUR (\d+)',s);tier=int(m[1]) if m else 1
  m=re.fullmatch(r'(\d+) models?',s)
  span=re.fullmatch(r'(\d+)[–-](\d+) models',s)
  if span and tier<=n:
   for size in range(int(span[1]),int(span[2])+1):out[size]=int(a['cost'])
  if m and tier<=n:out[int(m[1])]=int(a['cost'])
 return out
def copy_cap(i,limit,names):
 if 'epic hero' in flags(i) or any(q['name'].upper()=='TRAVELLING PLAYERS' for q in card(i)['rules']):return 1
 double=i in CARRIERS or 'battleline' in flags(i) or i in orders.RHINOS or i in RAID_BOATS or orders.battleline(i,names)
 return (2 if limit<=1000 else 3)*(2 if double else 1)
def unit_info(i,num):
 c=card(i)
 return dict(id=i,name=c['name'],keywords=sorted({k['keyword'] for k in c['keywords'] if k.get('keyword')}),owned=num,role=c['role'],rates=rates(i,1),
             tiers=[rates(i,n) for n in range(1,7)],character=char(i),epic='epic hero' in flags(i),
             caps=[copy_cap(i,n,set()) for n in (1000,2000)],
             extraCopies=[d['name'] for d in orders.menu(db,c['faction_id']) if copy_cap(i,1000,{d['name']})>copy_cap(i,1000,set())],
             mandate=warlord_rule(c),kits={n:gear(i,n,c) for n in rates(i,1)},kitCosts={n:[o[2] for o in gear(i,n,c)] for n in rates(i,1)},art=arts.get(sid(i)))

def can_lead(i,names):
 return warlord_rule(card(i))!='barred' and ('anathema psykana' not in flags(i) or 'Null Maiden Vigil' in names)

def name_warlord(r,requested):
 names={d['name'] for d in r['detachments']}
 eligible=[]
 for u in r['units']:
  i=int(u['sheet_id'])
  rule=warlord_rule(card(i))
  if not summoned(i) and not u.get('allied') and (char(i) or u.get('packLeader')) and can_lead(i,names):
   eligible.append(u)
   if rule=='required':u['must_lead']=True
 if 'Devoted of Ynnead' in names:
  eligible=[u for u in eligible if u['name'] in ('Yvraine','The Yncarne')]
  for u in eligible:u['must_lead']=True
 mandatory=[u for u in eligible if u.get('must_lead')]
 candidates=mandatory or eligible
 require(candidates,'Add an eligible Character from your army to serve as Warlord.')
 selected=next((u for u in candidates if u['slot']==requested),candidates[0])
 r['warlord']=selected['id']
 r['warlordOptions']=[u['slot'] for u in candidates]
 r['warlordRequired']=bool(mandatory)
 r['story'][0]['text']=r['story'][0]['text'].replace(r['units'][0]['name'],selected['name'])

def army_covers(f):
 return [dict(asset='vigil47.jpg',grid=[5,5],cell=5*{'AE':2,'QI':3,'SM':4}[f]+i,focus=[.5,.5]) for i in range(5)]
def extra_covers(f):
 if f in ('AE','QI','SM'):return army_covers(f)[1:]
 if f=='DRU':return []
 key={'CSM':'bl'}.get(f,f.lower())
 return [dict(asset='cover'+key+'.jpg',grid=[2,2],cell=i,focus=[.5,.22]) for i in range(4)]

def gallery():
 variants=json.loads((E/'assets/variants.json').read_text())
 return [dict(name=stock[f][0],art=a) for f in stock for a in (army_covers(f) if f in ('AE','QI','SM') else extra_covers(f))]+[dict(name=db['cards'][i]['name'],art=art)
         for n in range(5) for i,original in arts.items() if i in db['cards']
         for art in [original,*variants.get(i,[])][n:n+1]]
def library_cards():
 return [card(i) for i in library['armies']['DRU']['datasheets']]

def category(c):
 # Category labels come from the active army, including restricted entries.
 src=db['sources'][c['source_id']]['name']
 f=c['faction_id']
 if f!='DRU':
  label=stock[f][0]
  if summoned(int(c['id'])):label+=' · Changehost only'
  if int(c['id']) in library['armies'][f]['legends']:label+=' · Legends'
  return label
 return ('Aeldari ally' if src.startswith('Aeldari') else 'Drukhari')+(' · Legends' if 'Legends' in src else '')

def collection_data():
 data=public()
 for f,a in data.items():
  for u in a['units']:
   u['army']=f
   if f!='DRU' and (' · ' in category(card(u['id']))):u['category']=category(card(u['id']))
 for u in data['DRU']['units']:
  u['category']=category(card(u['id']))
  if u['id']>=4158:u['keywords']=[k for k in u['keywords'] if k!='Drukhari']
 return data

def drukhari_rules():
 f=library['armies']['DRU']
 cards=library_cards()
 return dict(pack=f['pack'],version=f['version'],effective=f['effective'],asOf=db['as_of'],faq=f['faq'],
  cards={int(c['id']):dict(c,category=category(c)) for c in cards},
  army=list({q['name']:q for q in db['supplements'] if q.get('faction_id')=='DRU' and q['name'] in
   ('Power from Pain','Strategic Commander','Aerialist Reactions','Corsairs and Travelling Players')}.values()),
  detachments=[dict(db['detachments'][k],tag=f['tags'].get(db['detachments'][k]['name'])) for k in f['detachments']])

def reference(f):
 if f=='DRU':return drukhari_rules()
 name,_,_,ids=stock[f]
 title=library['armies'][f].get('officialName',name)
 pack=checks.manifest.get('Official Faction Pack: '+title,checks.manifest['Official downloads'])[0]
 common={'AE':{'Battle Focus','Agile Manoeuvres','Disparate Paths'},
         'QI':{'Code Chivalric','Bondsman','Super-heavy Walker','Freeblades'},
         'SM':{'Space Marine Chapters','Combat Doctrines','Assault Doctrine','Devastator Doctrine','Tactical Doctrine','Transhuman Strategist'},
         'AC':{'Aegis of the Emperor','Daughters of the Abyss','Anathema Psykana','Aquila Commander','Martial Ka’tah'},
         'GK':{'Gate of Infinity'},'TS':{'Cabal of Sorcerers','Pact of Sorcery'},
         'CSM':{'Dark Pacts','Cult of the Dark Gods'},'QT':{'Harbingers of Dread','Super-heavy Walker','Dreadblades'}}
 notes=['Pin or manually select Legends only by agreement. Check current event restrictions.']
 if f=='SM':notes.append('Check Codex: Space Marines and current chapter restrictions. Separate supplement armies are outside this list.')
 if f=='AE':notes.append('Check Devoted of Ynnead requirements and allied profiles. For a Phantom Titan, choose No limit or budget for the Titan plus a Warlord.')
 if f=='AC':notes.append('Check the current Custodes Codex. The official public downloads do not include every Codex rule.')
 if f=='AC':notes.append('Anathema Psykana Characters can lead the army only with Null Maiden Vigil. A compulsory Warlord still takes priority. Ares and Orion profiles use the 11th Edition Wahapedia pages.')
 if f=='GK':notes.append('Thunderhawk Gunship · Grey Knights Faction Pack v1.3, pp. 7–8. The printed sheet omits Frame.')
 if f=='QT':notes.append('Imperial Armour · Chaos Knights Faction Pack v1.3, pp. 7–24. The Lancer names Tank Shock. Confirm whether your event allows Crushing Impact before claiming a free use.')
 if f=='TS':notes.append('Scintillating Legions require Changehost of Deceit. Allow up to 500 points in Incursion or 1,000 in Strike Force. Choose a Thousand Sons Warlord.')
 return dict(pack=pack,asOf=db['as_of'],faq=notes,
  cards={i:dict(card(i),category=category(card(i))) for i in ids},
  army=[q for q in db['supplements'] if q['faction_id']==f and q['name'] in common[f]|{'Strategic Commander'}],
  detachments=orders.menu(db,f))

def public():
 return {f:dict(name=name,cover=pic,det=det,library=orders.menu(db,f),defaults=orders.defaults(f,det),title=titles[f],units=[unit_info(i,num) for i,num in units.items()]) for f,(name,det,pic,units) in stock.items()}
def require(test,msg):
 if not test:raise ValueError(msg)
# Resolve the same embarkation constraints during search and on the final manifest.
RAID_BOATS=(4162,657,656)
def passenger(i,n,leaders):
 if 'infantry' not in flags(i) or 'jump pack' in flags(i):return ''
 if i>=4158:return 'h' if 'harlequins' in flags(i) and n+leaders<=6 else ''
 if i in (644,646,4156) and n==10 and leaders<=1:return 's'
 size=n*(3 if i==651 else 1)+leaders
 return 'v' if size<=6 else 'r' if size<=11 else ''
def board(pool,boat):
 for kind in {4162:'h',657:'xvs',656:'rxvs'}[boat]:
  if kind in pool:
   value=pool[kind].pop()
   if not pool[kind]:del pool[kind]
   if kind=='s' and boat==657:pool.setdefault('x',[]).append(value)
   return kind,value
 return None,None
def raid_manifest(us):
 boats=[u for i in RAID_BOATS for u in us if int(u['sheet_id'])==i]
 if not boats:return
 for retry in (False,True):
  if retry:
   for u in us:
    if u['target']=='auto':u.pop('joins',None)
  pool={}
  for v in us:
   if v.get('joins'):continue
   leaders=[u for u in us if u.get('joins')==v['id']]
   kind=passenger(int(v['sheet_id']),v['models'],sum(l['models'] for l in leaders))
   if kind:pool.setdefault(kind,[]).append([v]+leaders)
  manifest=[board(pool,int(b['sheet_id'])) for b in boats]
  if all(k for k,g in manifest):break
 require(all(k for k,g in manifest),'Every dedicated transport needs an eligible passenger. Check attachments and sizes.')
 for b,(kind,g) in zip(boats,manifest):
  split=kind=='s' and int(b['sheet_id'])==657
  if kind=='x':g=g[:1]
  b['passengers']=[u['id'] for u in g]
  label='Second half (5)' if kind=='x' else 'First half (5) plus any attached Leader' if split else 'Start embarked'
  b['gear'].append(label+' • '+', '.join('#'+u['id']+' '+u['name'] for u in g))
  g[0]['gear'].append(label+' in '+b['name']+' #'+b['id'])
  if split:g[0]['gear'].append('Split before attaching Leaders. Record the five models in each half. Deploy the other half separately unless assigned a transport.')
def pain_tracker(us,names):
 pairs=[('Archon','Kabalite Warriors'),('Succubus','Wyches'),('Haemonculus','Wracks')]
 keywords=set().union(*(flags(int(u['sheet_id'])) for u in us if not u.get('allied')))
 active=[a+' + '+b for a,b in pairs if {a.lower(),b.lower()}<=keywords] if 'Realspace Raiders' in names else []
 note='Start with '+str(2+2*len(active))+' Pain tokens. Base 2.'
 if active:note+=' Alliance of Agony adds 2 per pair: '+', '.join(active)+'.'
 return dict(title='Power from Pain',instructions=note+' Track gains and spending as they happen.',columns=['Gained','Spent','Empowered unit','Balance'])

def enhancement_key(e):
 return e['name'].split(' • ')[0]

# Capacity and exclusions for dedicated transports outside the original six armies.
CARRIERS={599:12,2541:6,3920:11,3921:6,87:12,129:6,1991:12,2568:7,2720:6,2723:12}
def seat_cost(boat,i):
 kw=flags(i)
 if 'infantry' not in kw:return 999
 if boat==2541:return 1 if 'harlequins' in kw else 999
 if boat in (3920,3921):return 1 if i in (2543,3914,3918,3916,3915,3917,2542) else 999
 if 'jump pack' in kw:return 999
 if boat==599:
  if 'ynnari' in kw and 'asuryani' not in kw and i not in (2542,2543):return 999
  return 2 if 'wraith construct' in kw else 1
 if 'terminator' in kw or 'gravis' in kw and boat!=2568 or 'centurion' in kw and boat in (129,1991,2720):return 999
 return 2 if 'gravis' in kw else 1

def embark(us):
 # Match whole attached units, reassigning earlier riders when a later
 # transport has only one eligible passenger.
 assigned={}
 def match(boat,seen):
  i=int(boat['sheet_id'])
  for v in us:
   k=v['id']
   if v.get('joins') or k in seen:continue
   group=[v]+[l for l in us if l.get('joins')==k]
   if sum(seat_cost(i,int(w['sheet_id']))*w['models'] for w in group)>CARRIERS[i]:continue
   seen.add(k)
   if k not in assigned or match(assigned[k],seen):
    assigned[k]=boat
    boat['passengers']=[w['id'] for w in group]
    boat['gear']=[g for g in boat['gear'] if not g.startswith('Embark ')] + ['Embark '+', '.join(w['name'] for w in group)]
    return True
  return False
 for b in us:
  if int(b['sheet_id']) in CARRIERS:require(match(b,set()),'Choose a separate eligible passenger unit for '+b['name']+'. Check seats and attached Characters.')
def chapter(i):
 return next((k['keyword'] for k in card(i)['keywords'] if k.get('is_faction_keyword')=='true' and k['keyword']!='Adeptus Astartes'),None)

def plan(x):
 f=x['army'];name,det,pic,units=stock[f]
 unlimited=x.get('unlimited') is True
 limit=float('inf') if unlimited else x.get('limit')
 require(unlimited or type(limit) is int and limit>0,'Enter a positive whole number or choose No limit.')
 own={i:int(x.get('owned',{}).get(str(i),0)) for i in units}
 require(all(0<=v<=200 for v in own.values()),'Use model counts from 0 to 200.')
 pins={int(i) for i in x.get('pins',[])}
 require(pins<=units.keys(),'Choose units from this army.')
 rng=random.Random(int(x.get('seed',0)))
 groups=[[i] for i in units]
 if f=='AC' and x.get('shared',True):
  groups.remove([884]);groups.remove([1461]);groups.append([884,1461])
  require(not {884,1461}<=pins,'These vehicles share a hull. Disable shared vehicle in Collection to use both.')
 ally=int(x.get('ally',0))
 require(not ally or (f=='CSM' and ally in (1660,2567)),'Invalid allied Knight')
 if ally:require(int(x.get('knights',{}).get(str(ally),0))>=1,'The selected allied Knight is not in your collection.')
 surcharge=rates(ally,1)[1] if ally else 0
 manual=x.get('manual') is True
 edits=x.get('edits',{})
 if manual:
  require(not pins,'Use only selected squads in manual mode.')
  require(edits,'Choose a unit to begin your list.')
 required=collections.Counter()
 dets=orders.select(db,f,det,x,limit)
 names={q['name'] for q in dets}
 if f in ('AE','SM'):
  locked=pins|{int(slot.split('-')[0]) for slot in edits}
  require(locked<=units.keys(),'Check your selected army.')
  restricted=set()
  if f=='SM':
   chapters={chapter(i) for i in locked if chapter(i)}
   for d in dets:
    for rule in d.get('rules',[]):
     m=re.search(r'Your army can include (.+?) units, but it cannot include',rule['description'],re.I)
     if m:chapters.add(m[1].title())
   require(len(chapters)<=1,'Select units and detachments from a single Space Marine Chapter.')
   chosen_chapter=next(iter(chapters),next((chapter(i) for i in units if own[i] and chapter(i) and char(i)),None))
   restricted={i for i in units if chapter(i) and chapter(i)!=chosen_chapter}
  elif 'Devoted of Ynnead' not in names:
   restricted={i for i in units if 'ynnari' in flags(i) and 'asuryani' not in flags(i)}
  else:
   commanders=[i for i in units if card(i)['name'] in ('Yvraine','The Yncarne') and own[i]]
   require(commanders and (not manual or locked.intersection(commanders)),'Devoted of Ynnead requires Yvraine or The Yncarne as Warlord.')
   if not manual and not locked.intersection(commanders):pins.add(commanders[0])
  require(not restricted.intersection(locked),'Check Chapter restrictions or select Devoted of Ynnead for Ynnari.')
  for i in restricted|(CARRIERS.keys()-locked):own[i]=0
  if not manual:
   for boat in sorted(locked&CARRIERS.keys()):
    riders=[i for i in units if own[i] and i not in restricted and i not in library['armies'][f]['legends'] and min(rates(i,1))*seat_cost(boat,i)<=CARRIERS[boat] and own[i]>=min(rates(i,1))]
    require(riders,'Add a compatible passenger unit to your collection.')
    pins.add(min(riders,key=lambda i:(i not in locked,char(i),min(rates(i,1).values()))))
 pack='Houndpack Lance' in names
 det=dets[0]['name']
 raid=f=='DRU'
 wager='Reaper’s Wager' in names
 allowance=(250 if limit<=1000 else 500)*(2 if wager else 1)
 fee=ally_fee=0; chosen={}
 for slot,a in edits.items():
  i,seq=map(int,slot.split('-'))
  require(slot==f'{i}-{seq}' and (i in units or i==ally and ally) and 1<=seq<=6,'Reconfigure the selected unit.')
  if i in units:
   pins.add(i);required[i]=max(required[i],seq)
  else:require(seq==1,'Only one allied Knight.')
  prior=fee
  n=int(a['size']);require(n in rates(i,seq),'Unknown squad size.')
  fee+=equip(dict(base=0,models=n),card(i),int(a.get('kit',0)))
  if a.get('enh'):
   choices=orders.marks(i,flags(i),names)
   mark=a.get('mark') or (choices[0] if choices else '')
   e=next((q for q in orders.offers(i,card,flags,dets,mark,pack and i in orders.DOGS) if q['name']==a['enh']),None)
   require(e and sum(enhancement_key(v)==enhancement_key(e) for v in chosen.values())<orders.repeats(e),'Invalid or duplicate enhancement.')
   chosen[slot]=e;fee+=int(e['cost'])
  if raid and i>=4158:ally_fee+=fee-prior
  if a.get('target','auto') not in ('auto',''):
   j,num=map(int,a['target'].split('-'));require(j in units,'Invalid attachment.')
   pins.add(j);required[j]=max(required[j],num)
   if manual:require(a['target'] in edits,'Add the selected bodyguard or change the attachment.')
 require(len({v["name"] for v in chosen.values()})<=(2 if limit<=1000 else 4),'Enhancement limit reached.')
 require(not (f=='AC' and x.get('shared',True) and {884,1461}<=pins),'Only one shared vehicle can be configured.')
 if manual:
  for i,count in required.items():
   require(all(f'{i}-{j}' in edits for j in range(1,count+1)),'Each selected unit needs a size.')
  cost=fee+surcharge+sum(rates(i,j)[int(edits[f'{i}-{j}']['size'])] for i,k in required.items() for j in range(1,k+1))
  require(cost<=limit,f'{cost-limit} points over budget. Change a unit, its equipment or the points limit.')
 # Plan compulsory attachments before counting passengers. Reserve explicit
 # targets first, then match the most constrained Support slots first.
 legends=set(library['armies'][f].get('legends',[]))
 supports=[(i,f'{i}-{seq}') for i in sorted(pins) if support(i)
           for seq in range(1,max(required[i],1)+1)]
 locks=dict(edits)
 if supports:
  def candidates(i,slot):
   lock=edits.get(slot,{})
   target=lock.get('target','auto')
   result=[]
   for key in card(i)['leaders']:
    body=int(key)
    if body not in units or body in legends-pins:continue
    for j in range(1,copy_cap(body,limit,names)+1):
     dest=f'{body}-{j}'
     if manual and dest not in edits:continue
     if target not in ('auto',dest):continue
     if sum(int(edits.get(f'{body}-{n}',{}).get('size',min(rates(body,n)))) for n in range(1,j+1))>own[body]:break
     if target=='auto' and lock.get('enh') and (edits.get(dest,{}).get('enh') or any(a.get('target')==dest and a.get('enh') for a in edits.values())):continue
     if 'Pactbound Zealots' in names:
      marks=set(orders.marks(i,flags(i),names))&set(orders.marks(body,flags(body),names))
      for option in (lock,edits.get(dest,{})):
       if option.get('mark'):marks.intersection_update([option['mark']])
      if not marks:continue
     result.append((body not in pins or j>max(1,required[body]),j,min(rates(body,j).values()),body,dest))
   return sorted(result)
  choices=sorted(((slot,candidates(i,slot)) for i,slot in supports),key=lambda pair:len(pair[1]))
  assigned={}
  def match(slot,seen):
   for _,j,_,body,dest in targets[slot]:
    if dest in seen:continue
    seen.add(dest)
    if dest not in assigned or match(assigned[dest],seen):
     assigned[dest]=slot
     return True
   return False
  targets=dict(choices)
  for slot,_ in choices:
   require(match(slot,set()),card(int(slot.split('-')[0]))['name']+' needs a separate eligible bodyguard. Check marks and enhancements.')
  for dest,slot in assigned.items():
   body,j=map(int,dest.split('-'))
   pins.add(body);required[body]=max(j,required[body])
   locks[slot]=dict(edits.get(slot,{}),target=dest)
 if not manual:
  groups=[g for g in groups if not support(g[0]) or g[0] in pins]
 # Count only formation roots that fit the Rhino. Attached Leaders do
 # not provide a second passenger unit, even before automatic attachment.
 attached=collections.Counter()
 for slot,lock in locks.items():
  target=lock.get('target')
  if target and target!='auto':attached[target]+=int(lock.get('size',min(rates(int(slot.split('-')[0]),1))))
 def seats(rows):
  result=0
  for j,(i,n,_) in enumerate(rows,1):
   if i in orders.RHINOS:result-=1
   if i in orders.RIDERS:
    slot=f'{i}-{j}'
    if locks.get(slot,{}).get('target','auto') in ('auto','') and n+attached[slot]<=12:result+=1
  return result
 if not raid:
  # Pinning or choosing a Legends unit explicitly opts in to that sheet only.
  groups=[[i for i in g if i not in legends or i in pins] for g in groups]
  groups=[g for g in groups if g]
 if f=='TS':
  allowed='Changehost of Deceit' in names
  require(allowed or not any(summoned(i) for i in pins),'Scintillating Legions require Changehost of Deceit.')
  groups=[g for g in groups if allowed or not summoned(g[0])]
  groups.sort(key=lambda g:not summoned(g[0]))
  daemon_cap=500 if limit<=1000 else 1000
  daemon_fees=sum(gear(int(k.split('-')[0]),int(a['size']),card(int(k.split('-')[0])))[int(a.get('kit',0))][2]+int(chosen.get(k,{}).get('cost',0)) for k,a in edits.items() if summoned(int(k.split('-')[0])))
 if raid:
  require(not wager or not any(i>=4168 for i in pins),'Reaper’s Wager allows Harlequins only as allies.')
  groups=[g for g in groups if g[0] in pins or ('Legends' not in category(card(g[0])) and (not wager or g[0]<4168))]
  # Close the passenger search before considering unrelated vehicles.
  def priority(g):
   i=g[0]
   return i<4158,RAID_BOATS.index(i)+1 if i in RAID_BOATS else 0 if 'infantry' in flags(i) else 4
  groups.sort(key=priority)
  seats_needed=min(6,own[657])+min(6,own[656])+min(6,own[4162])
 def tokens(rows):
  if f=='GK':
   return sum((int(n+attached[f'{i}-{j}']<=6 and edits.get(f'{i}-{j}',{}).get('target','auto') in ('','auto')) if i in orders.RIDERS else -int(i in orders.RAZORS)) for j,(i,n,_) in enumerate(rows,1))
  if not raid or not seats_needed:return ''
  return ''.join(passenger(i,n,attached[f'{i}-{j}']) for j,(i,n,_) in enumerate(rows,1)
                 if edits.get(f'{i}-{j}',{}).get('target','auto') in ('','auto'))
 from functools import lru_cache
 @lru_cache(None)
 def capacity_after(count,riders,i,copies):
  count=(count or '')+riders
  if i in RAID_BOATS:
   pool={k:[True]*count.count(k) for k in set(count)}
   if not all(board(pool,i)[0] for _ in range(copies)):return None
   count=''.join(k*len(v) for k,v in pool.items())
  if i==4162 or i==656:return ''
  if i>=4158:return 'h'*min(count.count('h'),own[4162],6)
  v=min(own[657],6)
  r=min(own[656],6)
  if i==657:return 'r'*min(len(count),r)
  if count.count('v')>=v and len(count)>=r+v:return 'v'*(r+v)
  return ''.join(k*min(count.count(k),cap) for k,cap in [('v',v+r),('r',r),('s',v+r)])
 # Resolve mandatory reserves last, pinned Aircraft first. Fly alone does not qualify.
 aircraft={i for i in units if 'aircraft' in flags(i)}
 groups.sort(key=lambda g:0 if g[0] not in aircraft else 1 if g[0] in pins else 2)
 reserve_cap=500 if limit<=1000 else 1000 if limit<=2000 else limit if unlimited else limit//2
 dp={(surcharge+fee,False,(0,0) if f=='GK' else 0):(0,[])}
 for group in groups:
  allied=raid and group[0]>=4158
  if len(group)==1 and not own[group[0]] and group[0] not in RAID_BOATS and group[0] not in pins:continue
  options=[] if pins.intersection(group) else [(0,False,0,[])]
  for i in group:
   if pins.intersection(group) and i not in pins:continue
   cap=copy_cap(i,limit,names)
   if support(i) and not manual:cap=min(cap,max(required[i],1))
   if manual:
    if i not in required:continue
    require(required[i]<=cap,f"Limit of {cap} for {card(i)['name']} at this battle size.")
    cap=required[i]
   bias=rng.uniform(3,22)+(12 if 'battleline' in flags(i) or i in orders.RHINOS or orders.battleline(i,names) else 0)+(8 if char(i) else 0)
   for count in range(1,cap+1):
    if count<required[i]:continue
    costs=[rates(i,k+1) for k in range(count)]
    if i==4169:
     # Prefer the two published sizes. Preserve explicitly configured intermediate squads.
     for j,cost in enumerate(costs,1):
      if f'{i}-{j}' not in edits:costs[j-1]={n:p for n,p in cost.items() if n in (5,10)}
    if sum(min(c) for c in costs)>own[i]:break
    for sizes in ([tuple(int(edits[f'{i}-{j}']['size']) for j in range(1,count+1))] if manual else itertools.combinations_with_replacement(costs[0],count) if not edits and all(c==costs[0] for c in costs) else itertools.product(*costs)):
     if sum(sizes)>own[i] or any(int(edits.get(f'{i}-{j}',{}).get('size',n))!=n for j,n in enumerate(sizes,1)):continue
     rows=[(i,n,c[n]) for n,c in zip(sizes,costs)]
     options.append((sum(z[2] for z in rows),not allied and not summoned(i) and char(i) and can_lead(i,names),bias+sum(sizes)*.45-3*(count-1),rows))
  require(options,'Not enough models for a full unit of '+card(group[0])['name']+'.')
  nxt={}
  options=[(*o,seats(o[-1]),tokens(o[-1])) for o in options]
  if options:
   unique={}
   for o in options:
    key=o[0],o[1],o[4],o[5],len(o[3]) if group[0] in RAID_BOATS or pack else 0
    if key not in unique or unique[key][2]<o[2]:unique[key]=o
   options=list(unique.values())
  plane=group[0] in aircraft
  for (spent,leader,counted),(score,rows) in dp.items():
   reserved=sum(cost for i,n,cost in rows if i in aircraft) if plane else 0
   for add,isleader,weight,units2,capacity,riders in options:
    if plane and reserved+add>reserve_cap:continue
    count=counted
    if raid:
     if allied and spent+add-fee+ally_fee>allowance:continue
     count=capacity_after(counted,riders,group[0],len(units2))
     if count is None:continue
    if pack:count=min(3,counted+sum(v[0] in orders.DOGS for v in units2))
    if f=='TS' and summoned(group[0]) and spent+add-fee+daemon_fees>daemon_cap:continue
    if f in ('CSM','TS','AC'):
     count=min(6,counted+capacity)
    if f=='GK':
     # Keep independent balances for small squads and all passengers.
     small,all_seats=counted
     count=(min(6,small+riders),min(12,all_seats+capacity))
    k=(spent+add,leader or isleader or (pack and count>=3),count)
    if k[0]<=limit and (k not in nxt or nxt[k][0]<score+weight):nxt[k]=(score+weight,rows+units2)
  if plane and not nxt:raise ValueError(f'Aircraft must start in Strategic Reserves. Check the {reserve_cap} point ceiling and your remaining budget.')
  if not nxt and f=='TS' and summoned(group[0]):raise ValueError(f'Changehost of Deceit allows up to {daemon_cap} points of Scintillating Legions.')
  if raid and not nxt:
   if allied:raise ValueError(f'Check the {allowance} point ally limit and Starweaver passengers.')
   if group[0] in RAID_BOATS:raise ValueError('Allow points for eligible passengers in each dedicated transport.')
  # No budget means lower totals with identical eligibility cannot win.
  # Preserve separate allied / daemon totals while spending their own allowances.
  if unlimited and not (allied or (f=='TS' and summoned(group[0]))):
   best={}
   for key in nxt:
    state=key[1:]
    if state not in best or key[0]>best[state][0]:best[state]=key
   nxt={key:nxt[key] for key in best.values()}
  dp=nxt
 valid=[k for k in dp if k[1] and (raid or (min(k[2])>=0 if f=='GK' else k[2]>=(3 if pack else 0)))]
 if not valid and not manual and not supports:
  # A Support character with a bodyguard can be the only affordable Warlord.
  for i in units:
   if own[i] and support(i) and i not in legends:
    try:return plan(dict(x,pins=sorted(pins|{i})))
    except ValueError:continue
 if not valid and f=='AC' and 'Null Maiden Vigil' not in names and any(own[i] and char(i) and 'anathema psykana' in flags(i) for i in units):
  require(False,'No legal fit. To lead with an Anathema Psykana Character, choose Null Maiden Vigil under the roster. Otherwise include an eligible Custodes Character.')
 if pins & orders.RHINOS:require(valid,'Allow enough points and eligible passenger units for every dedicated transport and a Warlord.')
 if pack:require(valid,'Houndpack Lance needs three War Dog units within budget.')
 if manual:require(valid,'Add an eligible Character from your faction to lead this army.')
 require(valid,'No fit with a Warlord. Raise the limit, check your collection or remove a required unit.')
 total=max(valid,key=lambda k:(k[0],dp[k][0]));rows=dp[total][1]
 rows.sort(key=lambda z:(raid and z[0]>=4158,warlord_rule(card(z[0]))!='required',not char(z[0])))
 if ally:rows=rows+[(ally,1,surcharge)]
 d=dets[0]
 us=[]
 for pos,(i,count,cost) in enumerate(rows,1):
  u=card(i)
  us.append(dict(id=str(pos),sheet_id=sid(i),models=count,base=cost,name=u['name'],gear=[u.get('loadout') or 'Check the standard weapons on the model.'],lore=u.get('legend') or 'The warriors of this formation bear the campaign mark of '+titles[f]+'.',note='Use only weapons carried by the models. Check paid options before play.'))
 if raid:
  for u in us:
   i=int(u['sheet_id'])
   if i>=4158:u.update(allied=True,ally_rule=('Reaper’s Wager' if wager else 'Corsairs and Travelling Players')+' • Aeldari ally. Cannot be Warlord. Do not apply Drukhari-only effects.')
 if ally:
  us[-1].update(allied=True,faction_id='QT',ally_rule='Dreadblade. Use eligible datasheet abilities and ordinary Vehicle movement. This model gains neither Dark Pacts nor Focus of Hatred.')
  if ally==2567:
   rfile=json.loads((E/'references/bl-11.json').read_text(encoding='utf8'))
   compact=rfile['pages'][1]['items'][0]
   us[-1]['notes']=[compact]
 lord=us[0]['name']
 r=dict(edition=11,format='Incursion' if limit<=1000 else 'Strike Force',faction=name,faction_id=f,points=total[0],models=sum(z[1] for z in rows),units=us,disposition=d['force_disposition'].split(',')[0].strip(),detachments=[dict(name=det,dp=int(d['dp']))],title=titles[f],series='Muster   /   Collection field manual',source='Collection draft. Indexed base costs as of '+db['as_of']+'. Confirm current points, detachment restrictions, equipment and attachments before play. Extra wargear and enhancements are excluded.',briefing='Budget '+str(limit)+' points. '+str(limit-total[0])+' unspent. Confirm your weapons, mandatory assignments and Warlord eligibility before play. No paid upgrades included.',story=[dict(title=titles[f],text=lore[f]+'\n\nThe vox broke its silence. The first name on the order of battle was '+lord+'. The second transmission was a recitation of coordinates, repeated until the guns drowned it out.',after='Identify the route to your first objective. Check lines of sight from the actual models before deploying.')],trackers=[dict(title=det,instructions='Record your chosen effects, eligible units and remaining command points at the end of each round.',columns=['Active effect','Unit','Result','CP left'])])
 if f in ('AE','QI','SM'):
  r['cover']=army_covers(f)[0]
  r['army_rules']=[dict(name=q['name'],text=q['description']) for q in reference(f)['army']]
 elif f=='QT':r['cover']=arts.get(sid(1660))
 elif pic:r['cover']={'asset':pic}
 if raid:
  r['credits']='Unofficial field fiction. Text edition for the Drukhari.'
  r['army_rules']=[dict(name=q['name'],text=q['description']) for q in drukhari_rules()['army'] if not wager or q['name']!='Corsairs and Travelling Players']
  r['trackers'].append(pain_tracker(us,names))
 else:r['coverOptions']=[r['cover'],*extra_covers(f)]
 r['detachments']=[dict(name=t['name'],dp=int(t['dp'])) for t in dets]
 counter=collections.Counter()
 for u in us:
  i=int(u['sheet_id']);counter[i]+=1
  slot=u['slot']=f'{i}-{counter[i]}'
  equip(u,card(i),int(edits.get(slot,{}).get('kit',0)))
  if i in aircraft:
   u['reserve']=True
   u['gear'].append('Aircraft • start in Strategic Reserves (Core 23.01). Count any passengers too.')
  if support(i):u['support']=True
  if summoned(i):u['gear'].append('Changehost of Deceit • Scintillating Legions. Cannot be Warlord.')
  if i in legends or raid and 'Legends' in category(card(i)):u['gear'].append('Legends • confirm permission before play.')
  if i==4169 and 5<u['models']<10:u['gear'].append('Confirm intermediate size before play. The official table lists 5 and 10 models. The index charges the 10-model price for 6–9.')
  if i==924:
   pack_url=json.loads((ROOT/'sources.json').read_text(encoding='utf8'))['Official Faction Pack: Chaos Space Marines'][0]
   u['notes']=[dict(name='Dark Destiny • updated rule',meta='Rules update',
     text='Use Tactical Leader. The Chaos Space Marines pack v1.4 marks this replacement in red on p. 38, indicating a later change. Ignore the older Dark Destiny entry on that page that awards CP for a Dark Pact roll of 7+. Strategic Commander is separate.',
     source=pack_url+'#page=38')]
 orders.assign(us,locks,names,card,flags,dets,x.get('warlordSlot'))
 if f in ('AE','SM'):embark(us)
 name_warlord(r,x.get('warlordSlot'))
 if manual:require({u['slot'] for u in us if raid or not u.get('allied')}=={s for s in edits if int(s.split('-')[0])!=ally},'Check selected units.')
 attach(us,card,locks)
 for u in us:
  if u.get("support"):u["target"]=edits.get(u["slot"],{}).get("target","auto")
 if raid:raid_manifest(us)
 orders.embark(us,edits)
 spent=collections.Counter(enhancement_key(e) for e in chosen.values())
 groups={u['slot']:u.get('joins',u['id']) for u in us}
 used={groups[slot] for slot in chosen}
 require(len(used)==len(chosen),'Only one enhancement or upgrade per attached formation.')
 require(all(any(e['name']==chosen[u['slot']]['name'] for e in u['offers']) for u in us if u['slot'] in chosen),'Invalid enhancement bearer.')
 for u in us:
  slot=u['slot'];e=chosen.get(slot)
  if not e and not summoned(int(u['sheet_id'])) and not u.get('allied') and x.get('auto',not manual) and 'enh' not in edits.get(slot,{}) and groups[slot] not in used:
   e=max((e for e in u['offers'] if spent[enhancement_key(e)]<orders.repeats(e) and (spent[enhancement_key(e)] or len(spent)<(2 if limit<=1000 else 4)) and int(e['cost'])<=limit-r['points']),key=lambda a:int(a['cost']),default=None)
   if e:
    spent[enhancement_key(e)]+=1;used.add(groups[slot]);r['points']+=int(e['cost']);u['automatic']=True
  if e:u['enhancement']=dict(name=e['name'],points=int(e['cost']),upgrade=e.get('upgrade')=='true',unique=orders.repeats(e)==1)
  if e and int(u['sheet_id'])==936:u['gear'].append('The Dark Apostle bears '+e['name']+'.')
  u['total']=u['base']+u.get('enhancement',{}).get('points',0)
  u['note']='Follow the selected equipment above. Check individual bearers and declare attack modes before rolling.'
 r['briefing']=f"Budget {limit} points. {limit-r['points']} unspent. {sum('joins' in u for u in us)} attached Leaders or Support units. Selected equipment and enhancements are included in the totals."
 r['source']='Indexed costs from 30 December 2026. Confirm current points and any changes to the active Codex or faction pack before play.'
 if limit>2000:
  r['format']='Custom'
  summary='No points limit' if unlimited else str(limit)+' point budget'
  source=summary+'. Agreed game using Strike Force copy limits, 3 DP, 4 enhancements and Strike Force ally allowances. '+('Agree reserves before deploying.' if unlimited else 'Reserve ceiling is half your budget.')
  r['limits']=dict(source=source,points=r['points'] if unlimited else limit,dp=3,enhancements=4,copies=3,reserves=r['points'] if unlimited else reserve_cap)
  r['briefing']=source+' Confirm format rules with your opponent.'
  r['source']+=' '+source
 r['comparison']=compare(x.get('export',''),r)
 rr,selected,calc,choices,warnings=resolve(r,db)
 tabletop.add_event(r,selected,choices,x,rr["units"])
 r["chapters"]=[tabletop.chapter(r)]+orders.guides(r,selected)
 require(not warnings,' '.join(warnings))
 orders.unit_tactics(r,selected,tabletop.core,flags)
 r['layout']=x.get('layout') if x.get('layout') in ('phone','print') else 'classic'
 r['compact']=x.get('compact') is True
 r['formations']=calc['formations']
 require(r['points']<=limit,'Exceeds your requested budget.')
 return r
def add_checks(r):
 status=checks.check()
 items=checks.relevant(status,r['faction_id'],any(u.get('allied') for u in r['units']))
 r['sources']=[dict(name=q['name'],text=q['status'],source=q['url']) for q in items]
 r['source']+=' Checked '+status['date']+'. Matching files do not prove that newer publications are absent. '+r['comparison']
 if r['faction_id']=='AC':r['source']+=' Custodes Codex requires a separate check.'
lock=threading.Lock()
class Handler(BaseHTTPRequestHandler):
 def send(self,data,mime='application/json',code=200):
  self.send_response(code);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)))
  if mime=='application/pdf':
   name='Datasheets' if self.path=='/datasheets' else 'Field-Manual'
   self.send_header('Content-Disposition',f'attachment; filename="{name}.pdf"')
  self.end_headers();self.wfile.write(data)
 def do_GET(self):
  url=self.path.split('?')[0]
  if url=='/':return self.send((ROOT/'index.html').read_bytes(),'text/html; charset=utf-8')
  if url in ('/status','/refresh'):return self.send(json.dumps(checks.check(url=='/refresh')).encode())
  if url=='/guide.json' or re.fullmatch(r'/guide[0-9]{1,3}\.webp',url):
   page=E/'assets'/url[1:]
   if page.is_file():return self.send(page.read_bytes(),'application/json' if url.endswith('.json') else 'image/webp')
  if url=='/learn.pdf':
   data=(ROOT/'learn.pdf').read_bytes()
   disposition='attachment' if self.path.endswith('?download=1') else 'inline'
   self.send_response(200)
   self.send_header('Content-Type','application/pdf')
   self.send_header('Content-Length',str(len(data)))
   self.send_header('Content-Disposition',f'{disposition}; filename="Muster-How-to-Play.pdf"')
   self.end_headers();return self.wfile.write(data)
  if url=='/desktop':return self.send(b'{}')
  if url=='/gallery':return self.send(json.dumps(gallery()).encode())
  if url in ('/rules-'+f+'.json' for f in stock):return self.send(json.dumps(reference(url[7:-5])).encode())
  if url=='/drukhari.json':return self.send(json.dumps(drukhari_rules()).encode())
  if url=='/data':return self.send(json.dumps(collection_data()).encode())
  if re.fullmatch(r'/[a-zA-Z0-9]+\.(jpg|png|ttf)',url):
   p=E/'assets'/('fonts' if url.endswith('ttf') else '')/url[1:]
   if p.exists():return self.send(p.read_bytes(),{'.jpg':'image/jpeg','.png':'image/png','.ttf':'font/ttf'}[p.suffix])
  self.send_error(404)
 def do_POST(self):
  try:
   require(self.headers.get_content_type()=='application/json','Expected JSON.')
   n=int(self.headers['Content-Length']);require(0<n<524288,'Request too large.')
   r=plan(json.loads(self.rfile.read(n)))
   if self.path=='/plan':return self.send(json.dumps(r).encode())
   if self.path=='/tts':return self.send(json.dumps(tabletop.export(r,db,resolve),ensure_ascii=False).encode())
   require(self.path in ('/pdf','/datasheets'),'Unknown action')
   add_checks(r)
   with lock,tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'manual.pdf';build(r,db,ROOT,p,draft=True,datasheets=self.path=='/datasheets');data=p.read_bytes()
   self.send(data,'application/pdf')
  except Exception as e:
   if not isinstance(e,ValueError):traceback.print_exc()
   self.send(json.dumps({'error':str(e)}).encode(),code=400)
if __name__=='__main__':ThreadingHTTPServer(('0.0.0.0' if '--cloud' in sys.argv else '127.0.0.1',3000),Handler).serve_forever()
