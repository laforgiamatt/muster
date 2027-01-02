"""Detachment selection, bearer checks and muster-time grants for the collection."""
from collections import Counter
import re
TAGS={
 'Wych Cult':{'Exhibition of Slaughter'},'Kabal':{'Kabalite Agonysts'},'Covens':{'Tools of Torment'},
 'Shield Host':{'Emissaries Imperatus','Emperor’s Chosen','Dread Host','Shadowkeepers','Solar Watch','Aquilan Shield'},
 'Nightmare':{'Nightmare Hunt','Murdertalon Raiders'},
 'Rubricae':{'Rubricae Phalanx','Ritual of Regeneration'},
 'Mutant':{'Servants of Change'}}
DOGS={2564,2562,2566,2565,2563,1663}
RIDERS={929,936,928,966,2570,1032,1472,1034,1020}
RHINOS={956,1022,2524,395,396,2768}
RAZORS={395,2768}
MARKS=['Chaos Undivided','Khorne','Tzeentch','Slaanesh','Nurgle']
def need(test,msg):
 if not test:raise ValueError(msg)
def setup(db,factions):
 for f in ('CSM','TS','GK','AC'):
  for i in factions[f][3]:
   kw={k.get('keyword','').lower() for k in db['cards'][str(i).zfill(9)]['keywords']}
   if 'infantry' not in kw or 'terminator' in kw:continue
   if f=='CSM' and kw&{'jump pack','mutilators','obliterators','possessed'}:continue
   if f=='AC' and 'anathema psykana' not in kw:continue
   if f=='TS' and 'thousand sons' not in kw:continue
   RIDERS.add(i)
 for d in db['detachments'].values():
  if d['faction_id'] not in factions:continue
  name=d['name']
  # Official December faction packs supersede conflicting indexed fields.
  for q in d['stratagems']:
   if name=='Soulforged Warpack' and q['name'] in {'UNSTOPPABLE RAMPAGE','PREDATORY PURSUIT'}:
    q['description']=q['description'].replace('HERETIC ASTARTES VEHICLE or','HERETIC ASTARTES DAEMON VEHICLE or')
   if d['faction_id']=='TS' and q['name'] in {'MULTITUDINOUS LIMBS','PRISMATIC DISPLACEMENT','TEMPORAL INSTABILITY'}:
    q['phase']='Movement phase'
  d['tag']=next((t for t,v in TAGS.items() if name in v),'')
  d['restrictions']=('Only one '+d['tag']+' detachment. ' if d['tag'] else '')+{
   'Pactbound Zealots':'Record a mark for each eligible unit. Match Leaders and passengers. Psykers cannot select Khorne.',
   'Hunting Warpack':'The December update removes Unique War Dogs. Its summary also repeats old tag wording. Confirm at events.',
   'Houndpack Lance':'Include at least three War Dog units. Designate three as Characters with Strategic Commander. All War Dogs gain Battleline.',
   'Renegade Warband':'Lose Dark Pacts. Cults of the Dark Gods is unavailable. Heretic Astartes ranged weapons gain Assault.',
   'Iconoclast Fiefdom':'Optional Damned allies are outside this collection.',
   'Changehost of Deceit':'Scintillating Legions may take up to 500 / 1,000 points and cannot provide your Warlord.',
   'Null Maiden Vigil':'Prosecutor Squads gain Battleline.',
   'Warpmeld Pact':'Tzaangors gain Battleline. Tzaangor models in those units gain +1 OC while the unit is not Battle-shocked.',
   'Servants of Change':'Tzaangors gain Battleline.',
   'Cult of the Arkifane':'Heretic Astartes vehicles gain Daemon and Soul Forge. Apply the detachment save.'
  }.get(name,'')
  if name=='Realspace Raiders':
   for rule in d['rules']:
    if rule['name']=='Alliance of Agony':
     rule['description']=rule['description'].split('Designer’s Note:')[0].rstrip()+'\nThe three combinations grant up to six bonus tokens in addition to the two starting tokens in the December 2026 faction pack (page 7).'
  for e in d['enhancements']:
   if e['name']=='Towering Arrogance':
    e['name']+=' • '+name
   if name=='Nightmare Hunt' and e['name']=='Sorrowscent Vulture':
    e['description']=e['description'].split(' In the Declare Battle Formations step')[0]
    e.pop('support_leader',None)
   if e['name']=="Emperor's Light":e['description']+=' Melee • 3 attacks • WS 2+ • S5 • AP -2 • D2 • Extra Attacks.'
   if e['name']=='Auriferous Orb':e['description']+=' 12" • 3 attacks • BS 2+ • S1 • AP 0 • D1 • Anti-non-Monster/Vehicle 2+, Devastating Wounds, Blinding Light. After shooting in your Shooting phase, select one enemy unit hit by the Orb. Its attacks suffer -1 to hit until your next turn starts.'
SUPPLEMENTS=['Angelic Inheritors', 'Black Spear Task Force', 'Champions of Fenris', 'Darkflight Pursuit', 'Deathwatch Support', 'Encarmine Speartip', 'Fist of the God-Emperor', 'Inner Circle Task Force', 'Marshal’s Household', 'Saga of the Beastslayer', 'Saga of the Great Wolf', 'Vow-sworn Crusaders', 'Wrath of the Doomed', 'Wrath of the Rock']
def menu(db,f):
 return [d for d in db['detachments'].values() if d['faction_id']==f and (f!='SM' or d['name'] not in SUPPLEMENTS)]
def defaults(f,det):return [det]+(['Might of the Moritoi'] if f=='AC' else [])
def select(db,f,det,x,limit):
 names=x.get('detachments',defaults(f,det))
 catalog={q['name']:q for q in menu(db,f)}
 need(isinstance(names,list) and 1<=len(names)<=3 and all(isinstance(n,str) and n in catalog for n in names),'Select one to three detachments belonging to this faction.')
 need(len(set(names))==len(names),'Select each detachment only once.')
 ds=[catalog[n] for n in names]
 dp=sum(int(d['dp']) for d in ds)
 need(dp<=(2 if limit<=1000 else 3) or len(ds)==1 and dp==3,'Exceeds the detachment budget. A 3 DP Incursion choice must stand alone.')
 for tag,group in TAGS.items():
  need(len(group.intersection(names))<=1,'Only one '+tag+' detachment is allowed.')
 return ds
def battleline(i,names):
 return i in DOGS and 'Houndpack Lance' in names or i==4252 and 'Null Maiden Vigil' in names or i==1034 and bool({'Warpmeld Pact','Servants of Change'}&names)
def marks(i,kw,names):
 if 'Pactbound Zealots' not in names or 'heretic astartes' not in kw:return []
 fixed=[m for m in MARKS if m.lower() in kw]
 return fixed or [m for m in MARKS if m!='Khorne' or 'psyker' not in kw]
def permits(e,c,kw,mark,dog):
 if 'epic hero' in kw or e['faction_id']!=c['faction_id']:return False
 if e.get('upgrade')!='true' and 'character' not in kw and not (dog and 'war dog' in kw):return False
 if any(r['name']=='A Class of Their Own' for r in c['rules']):return False
 # The first sentence names the bearer. Exclusions apply to both printed and selected keywords.
 s,_,excluded=e['description'].lower().split('.')[0].partition('(excluding ')
 if c['faction_id'] in ('AE','QI','SM'):
  # Match complete bearer phrases before the rule text.
  words=s.split(' only')[0].split(' with ')[0].replace(' model','').replace(' unit','').strip()
  kw=kw|{c['name'].lower()}
  if c['name'].startswith('Ynnari '):kw.add(c['name'][7:].lower())
  if not words or 'epic hero' in kw:return False
  for alt in words.split(' or '):
   parts=alt.split('/')
   prefix=parts[0].rsplit(' ',1)[0] if ' ' in parts[0] else ''
   for j,part in enumerate(parts):
    phrase=(prefix+' '+part if j and prefix=='adeptus astartes' else part).strip()
    tokens=phrase.split()
    while tokens:
     n=next((n for n in range(len(tokens),0,-1) if ' '.join(tokens[:n]) in kw),0)
     if not n:break
     tokens=tokens[n:]
    if not tokens:return True
  return False
 if c['faction_id']=='DRU':
  if s.startswith('cronos/talos'):return int(c['id']) in (663,664)
  bearer=s.split(' model only')[0].split(' or ')
  if int(c['id'])>=4158:return 'harlequins' in bearer and 'harlequins' in kw
  return bool(set(bearer)&kw)
 if e['detachment']=='Pactbound Zealots' and mark not in marks(None,kw,{'Pactbound Zealots'}):return False
 if mark:kw=kw|{mark.lower()}
 if any(k in excluded and k in kw for k in ('terminator','jump pack','damned','khorne')):return False
 if 'deep strike' in s and not any(r['name']=='Deep Strike' for r in c['rules']):return False
 for phrase,alternatives in (
  ('sorcerer or infernal master',{'sorcerer','infernal master'}),
  ('sorcerer/exalted sorcerer',{'sorcerer','exalted sorcerer'}),
  ('dark apostle or damned',{'dark apostle','damned'}),
  ('thousand sons or lord of change',{'thousand sons','lord of change'}),
  ('infantry/mounted',{'infantry','mounted'}),
  ('spawn',{'chaos spawn','spawn'})):
  if phrase in s:
   if not alternatives&kw:return False
   s=s.replace(phrase,'')
 for word in ('adeptus custodes','heretic astartes','grey knights','thousand sons','chaos knights',
              'anathema psykana','dreadnought','trusted sentinel','shield-captain','grav-assault',
              'transport','chaos lord','jump pack','dark apostle','daemon','terminator','infantry',
              'walker','purgation squad','interceptor squad','war dog','knight abominant','titanic',
              'knight tyrant','huntsman','executioner','tzaangor shaman','psyker','warpsmith','exalted sorcerer'):
  if word in s and word not in kw:return False
 return all(m.lower() not in s or m==mark for m in MARKS[1:] if e['detachment']=='Pactbound Zealots')
def offers(i,card,flags,ds,mark,dog=False):
 c=card(i);kw=flags(i)
 return [e for d in ds for e in d['enhancements'] if permits(e,c,kw,mark,dog)]
def repeats(e):return 3 if e.get('upgrade')=='true' and 'one per army' not in e['name'].lower() else 1
def mod(u,new):
 u.setdefault('grants',[]).append(new)
def modify_card(u,c):
 for k in u.get('grants',[]):
  if not any(q.get('keyword','').lower()==k.lower() for q in c['keywords']):c['keywords'].append(dict(keyword=k))
 if u.get('packLeader'):
  c['rules'].append(dict(name='Strategic Commander',type='Faction',description='At the start of the battle round, if a model with this ability is your WARLORD, gain 1CP.'))
 if u.get('renegade'):
  c['rules']=[q for q in c['rules'] if q.get('name')!='Dark Pacts']
 if u.get('dreadLord'):
  for m in c['profiles']:m['OC']=str(int(m['OC'])+2)
  u['gear'].append('Tyrannical Court • OC includes +2.')
 if u.get('flare'):u['gear'].append('Flare Shields • 4+ invulnerable save against ranged attacks.')
 if 'Soul Forge' in u.get('grants',[]):
  for m in c['profiles']:
   m['inv_sv']='5';m['inv_sv_descr']='Soul Forge Boons'
 if u.get('renegade') or u.get('raider'):
  for w in c['weapons']:
   if w.get('range')!='Melee' and 'assault' not in w.get('description','').lower():w['description']='Assault '+w.get('description','')
def pact_marks(us,edits,flags,names):
 # Propagate a locked Mark to an unlocked attachment partner. Allocate
 # distinct passenger groups to locked Rhinos before assigning defaults.
 if 'Pactbound Zealots' not in names:return {}
 groups={};rides=[];allowed={}
 for u in us:
  slot=u['slot'];i=int(u['sheet_id']);lock=edits.get(slot,{})
  opts=marks(i,flags(i),names)
  if not opts:continue
  if lock.get('mark'):
   need(lock['mark'] in opts,'Invalid Mark of Chaos for '+u['name'])
   opts=[lock['mark']]
  target=lock.get('target')
  root=target if target and target!='auto' else slot
  groups.setdefault(root,[]).append(slot)
  allowed[root]=[m for m in allowed.get(root,MARKS) if m in opts]
  need(allowed[root],'Attached units must share a compatible Mark of Chaos.')
  if i in RHINOS:rides.append(slot)
 riders=[k for k in groups if all(int(s.split('-')[0]) in RIDERS for s in groups[k]) and sum(u['models'] for u in us if u['slot'] in groups[k])<=12]
 rides.sort(key=lambda k:len(allowed[k]))
 def match(n,available):
  if n==len(rides):return {}
  k=rides[n]
  for v in sorted(available,key=lambda t:len(allowed[t])):
   shared=[m for m in allowed[k] if m in allowed[v]]
   if not shared:continue
   rest=match(n+1,[a for a in available if a!=v])
   if rest is not None:return {k:shared[0],v:shared[0],**rest}
  return None
 fixed=match(0,riders)
 need(fixed is not None,'Each dedicated transport needs its own eligible unit with the same Mark of Chaos. Check locked Marks and attachments.')
 return {slot:fixed.get(k,allowed[k][0]) for k,g in groups.items() for slot in g}
def assign(us,edits,names,card,flags,ds,warlord=None):
 assigned=pact_marks(us,edits,flags,names)
 pack='Houndpack Lance' in names
 dogs=[u for u in us if int(u['sheet_id']) in DOGS and pack]
 priority=lambda u:bool(edits.get(u['slot'],{}).get('commander') or edits.get(u['slot'],{}).get('enh') and any(e['name']==edits[u['slot']]['enh'] and e['upgrade']!='true' for d in ds for e in d['enhancements']))
 need(sum(priority(u) for u in dogs)<=3,'Only three War Dogs can be promoted.')
 for u in sorted(dogs,key=lambda u:(priority(u),u['slot']==warlord),reverse=True)[:3]:
  mod(u,'Character');u['packLeader']=True;u['gear'].append('Houndpack Character • Strategic Commander')
 for u in us:
  i=int(u['sheet_id']);kw=flags(i);lock=edits.get(u['slot'],{})
  u['marks']=marks(i,kw,names)
  u['mark']=assigned.get(u['slot']) or lock.get('mark') or (u['marks'][0] if u['marks'] else '')
  need(not u['mark'] or u['mark'] in u['marks'],'Invalid Mark of Chaos. Check the unit and detachment.')
  if u['mark']:mod(u,u['mark']);u['gear'].append('Mark • '+u['mark'])
  if battleline(i,names):mod(u,'Battleline')
  if 'Cult of the Arkifane' in names and 'vehicle' in kw and not u.get('allied'):
   mod(u,'Soul Forge');mod(u,'Daemon')
  if 'Renegade Warband' in names and not u.get('allied'):u['renegade']=True
  if 'Renegade Raiders' in names and not u.get('allied'):u['raider']=True
  if 'Grav-Assault Force' in names and 'grav-assault' in kw:u['flare']=True
  if 'Lords of Dread' in names and 'character' in kw:u['dreadLord']=True
  u['offers']=offers(i,card,flags,ds,u['mark'],u.get('packLeader',False))
  if u['marks']:u['markOffers']={m:offers(i,card,flags,ds,m) for m in u['marks']}
  if dogs and i in DOGS:
   u['canPromote']=True
   u['promotionOffers']=offers(i,card,flags,ds,u['mark'],True)
def embark(us,edits):
 rides=[u for u in us if int(u['sheet_id']) in RHINOS]
 # Plan the complete manifest before writing it. A Leader can be riding in
 # the first vehicle when a later one needs a separate passenger.
 rides.sort(key=lambda v:int(v['sheet_id']) not in RAZORS)
 def load():
  used=set()
  manifest=[]
  for ride in rides:
   capacity=6 if int(ride['sheet_id']) in RAZORS else 12
   choices=[]
   for v in us:
    if v['id'] in used or v.get('joins') or v['mark']!=ride['mark']:continue
    group=[v]+[l for l in us if l.get('joins')==v['id']]
    if sum(a['models'] for a in group)<=capacity and all(int(a['sheet_id']) in RIDERS for a in group):choices.append(group)
   if not choices:return None
   group=max(choices,key=lambda g:sum(a['models'] for a in g))
   used.add(group[0]['id'])
   manifest.append((ride,group))
  return manifest
 manifest=load()
 if manifest is None:
  detached=[]
  for v in us:
   if v.get('joins') and not v.get('support') and edits.get(v['slot'],{}).get('target','auto')=='auto':
    detached.append((v,v.pop('joins')))
  manifest=load()
  need(manifest is not None,'Each dedicated transport needs a separate eligible passenger. Check marks, attachments, squad sizes and the budget.')
  for v,target in detached:
   v['joins']=target
   trial=load()
   if trial is None:del v['joins']
   else:manifest=trial
 for ride,group in manifest:
  ride['passengers']=[u['id'] for u in group]
  ride['gear'].append('Start embarked • '+', '.join('#'+v['id']+' '+v['name'] for v in group))
  for v in group:v['gear'].append('Embarked in '+ride['name']+' #'+ride['id'])
def guides(r,ds):
 us=r['units']
 def unit(u):return '#'+u['id']+' '+u['name']
 def entry(n,t,m='',link=''):return dict(name=n,text=t,meta=m,source=link)
 def page(n,caption,items):return dict(title=n,caption=caption,items=items)
 formations=[];manifest=[];enh=[];bytime={};match=[]
 for u in us:
  if u.get('joins'):continue
  g=[u]+[a for a in us if a.get('joins')==u['id']]
  detail=[]
  for a in g:
   detail.append(unit(a)+' × '+str(a['models'])+(' • Warlord' if a['id']==r['warlord'] else '')+(' • '+a['enhancement']['name'] if 'enhancement' in a else '')+(' • '+a['mark'] if a['mark'] else ''))
  formations.append(entry(unit(u),'\n'.join(detail),str(sum(a['total'] for a in g))+' pts'))
  if 'passengers' in u:
   load=[a for a in us if a['id'] in u['passengers']]
   if r['faction_id']=='DRU':
    manifest.append(entry(unit(u),u['gear'][-1],'Capacity '+('11' if int(u['sheet_id'])==656 else '6')))
    continue
   manifest.append(entry(unit(u),'Start with '+', '.join(map(unit,load))+' embarked. Keep attached units together.',str(sum(a['models'] for a in load))+(' / 6 seats' if int(u['sheet_id']) in RAZORS else ' / 12 seats')))
 for u in us:
  if u.get('reserve'):manifest.append(entry(unit(u),'Aircraft starts in Strategic Reserves. Add any passengers to this cost. Fly or Hover alone does not require reserves.',str(u['total'])+' pts'))
 manifest.extend([entry('Declare in secret','Record passengers first, then Strategic Reserves. Reveal both players’ plans together. A Dedicated Transport left empty at this step is destroyed. Count the full cost of embarked units and attachments in reserves.','Core 18–20'),
 entry('Starting reserves','Your ordinary starting ceiling is '+('500' if r['format']=='Incursion' else '1,000')+' points. Record formation numbers from the preceding page, including transports. Follow the mission’s arrival restrictions.','Event play'),
 entry('Deployment order','Defender places first. Alternate deployments. Resolve redeployments before rolling for the first turn. Mark units with special deployment rules before placing them.','Setup')])
 for j,d in enumerate(ds):
  for e in d['enhancements']:
   chosen=[u for u in us if u.get('enhancement',{}).get('name')==e['name']]
   eligible=[u for u in us if any(q['name']==e['name'] for q in u['offers'])]
   note=('Equipped • '+', '.join(map(unit,chosen)) if chosen else 'Potential bearers • '+(', '.join(map(unit,eligible)) or 'None in this roster with current selections'))
   enh.append(entry(e['name'],d['name']+'\n'+note+'\n'+e['description'],str(e['cost'])+' pts'+(' • Upgrade' if e['upgrade']=='true' else ''),'orders'+(str(j) if j else '')))
  for q in d['stratagems']:
   phase=q.get('phase') or 'Special timing'
   bytime.setdefault(phase,[]).append(q['cp_cost']+' CP • '+q['name']+' • '+q.get('turn','')+' • '+d['name'])
 for m in r['matches']:
  match.append(entry('Against '+m['opponent'],'Your primary • '+m['own']+'\nOpponent • '+m['other']+'\n'+m['score'],'Maps '+str(m['page'])+'–'+str(m['page']+2),r['mapURL']+'#page='+str(m['page'])))
 return [page('Formation costs','Leaders and bodyguards are costed together here. Count each formation once.',formations),
 page('Deployment manifest','Review before deploying. Record changes on the muster roll.',manifest),
 page('Enhancement guide','Options only unless equipped. Check formation limits and available points before changing.',enh),
 page('Stratagem timing','Detachment options by phase. Consult Orders for exact triggers and targets.',[entry(k,'\n'.join(v),'Open orders','orders') for k,v in sorted(bytime.items())]),
 page('Your matchups',r['disposition']+' • Check at Command end in rounds 2–4 and turn end in round 5 unless specified.',match)]

# Evaluate roster facts only. Board state and timing remain on the source card.
def stratagem_targets(q,keywords):
 import re
 text=q['description'].partition('TARGET:')[2].partition('EFFECT:')[0].lower()
 if text.strip()=='that unit.' and 'drukhari or harlequins unit' in q['description'].lower():
  return bool({'drukhari','harlequins'}&keywords)
 if text.strip()=='that transport.':return 'transport' in keywords
 if text.startswith(' one drukhari transport from'):return {'drukhari','transport'}<=keywords
 if text.startswith(' one archon warlord from'):return {'archon','warlord'}<=keywords
 if not text or text.startswith(' that enemy'):return False
 for exclusion in re.findall(r'excluding ([^)]+)',text):
  if any(k in keywords for k in re.split(r'/| and ',exclusion.replace(' units','').replace('monsters','monster').replace('vehicles','vehicle'))):return False
 subject=re.split(r'\b(?:units?|models?)\b',text)[0].strip()
 subject=re.sub(r'^(?:up to two |one of those |one |that |two or more )','',subject)
 subject=re.sub(r'^(?:friendly |engaged |unengaged )+','',subject).split(' (')[0]
 subject=subject.replace('jump pack','jump packs')
 # Slash and comma groups are alternatives, space-separated terms are conjunctive.
 alternatives={
 'heretic astartes terminator, obliterators or mutilators':['terminator','obliterators','mutilators'],
 'heretic astartes psyker/daemon':['psyker','daemon'],
 'unengaged thousand sons psyker/scintillating legions':['thousand sons psyker','scintillating legions'],
 'thousand sons psyker/scintillating legions':['thousand sons psyker','scintillating legions'],
 'adeptus custodes infantry/mounted':['adeptus custodes infantry','adeptus custodes mounted'],
 'infantry/mounted mutant':['infantry mutant','mounted mutant'],
 'infantry/mounted thousand sons psyker':['infantry thousand sons psyker','mounted thousand sons psyker']}
 def matches(s):
  while s:
   token=next((k for k in sorted(keywords,key=len,reverse=True) if k and (s==k or s.startswith(k+' '))),None)
   if not token:return False
   s=s[len(token):].strip()
  return True
 if ' or one titanic chaos knights unit' in text and 'titanic' in keywords:return True
 if 'or heretic astartes mounted unit' in text and 'mounted' in keywords:return True
 if 'war dog units' in text and 'war dog' in keywords:return True
 if 'and one friendly thousand sons psyker unit' in text and 'psyker' in keywords:return True
 return bool(subject) and any(matches(term) for term in alternatives.get(subject,re.split(' or |/',subject)))

def unit_tactics(r,ds,core,flags):
 from catalog import clean
 filters={'Epic Challenge':{'character'},'Smokescreen':{'smoke'},'Explosives':{'grenades','explosives'},'Crushing Impact':{'monster','vehicle'}}
 omit={'Rapid Ingress':'aircraft','Fire Overwatch':'titanic'}
 cards={}
 for page in core['pages']:
  for q in page['items']:
   if ' CP' in q.get('meta',''):
    cards[q['name']]=dict(title=q['name'],source='Core',meta=q['meta'],text=clean(q['text']))
 core_names=list(cards)
 for u in r['units']:
  root=u.get('joins') or u['id']
  formation=[v for v in r['units'] if (v.get('joins') or v['id'])==root]
  def tags(v):
   return (flags(int(v['sheet_id']))-({'drukhari'} if v.get('allied') else set()))|({'warlord'} if v['id']==r['warlord'] else set())|{v['name'].lower(),*(s.lower() for s in v.get('grants',[]))}
  keywords=set().union(*(tags(v) for v in formation))
  picks=[name for name in core_names if (name not in filters or filters[name]&keywords) and omit.get(name) not in keywords]
  if not u.get('allied') or r['faction_id']=='DRU':
   for d in ds:
    if u.get('allied') and d['name']!='Reaper’s Wager':continue
    for q in d['stratagems']:
     target=q['description'].partition('TARGET:')[2].partition('EFFECT:')[0].lower()
     if not stratagem_targets(q,tags(u) if ' model ' in target or ' model.' in target else keywords):continue
     if '2+ models' in target and sum(v['models'] for v in formation)<2:continue
     if 'two or more war dog' in target and sum('war dog' in tags(v) for v in r['units'])<2:continue
     name=d['name']+'/'+q['id']
     cards[name]=dict(title=q['name'],source=d['name'],meta=q['cp_cost']+' CP · '+q.get('phase',''),text=q['description'])
     picks.append(name)
  u['tactics']=picks
  u['formation']=', '.join('#'+v['id']+' '+v['name'] for v in formation)
 r['tactics']=cards
