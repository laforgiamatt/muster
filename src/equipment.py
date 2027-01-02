import itertools
import re,collections
def need(ok,m):
 if not ok:raise ValueError(m)
def gear(i,n,c):
 base=c['loadout']
 if i==4169:base=base.splitlines()[0]
 options=[('Standard issue',base,0)]
 def add(label,text,points=0):options.append((label,text,points))
 def swap(a,b):add(b,base.replace(a,b))
 if i==614:
  for what in ['suncannon','scattershield']:
   add('Heavy wraithcannon for '+what,base.replace(what,'heavy wraithcannon'),10)
  add('Two heavy wraithcannons','2 heavy wraithcannons and titanic feet.',20)
 if i==859:add('Rapid-fire battle cannon',base.replace('thermal cannon','rapid-fire battle cannon; Questoris heavy stubber'),15)
 if i==2270:add('Sergeant with Vengor Launcher',base+' Replace the Sergeant’s Superfrag Rocket Launcher with 1 Vengor Launcher.',5)
 if i==1668:
  for count in sorted({1,n-1,n}):
   add(str(count)+' Las Fusil',str(n)+' Bolt Pistols and Ceramite Fists. '+str(count)+' Las Fusil'+(' and '+str(n-count)+' Bolt Sniper Rifle' if count<n else '')+'.'+(' Sergeant carries a Las Fusil.' if count in (1,n) else ''),count*5)
 if i==2568:
  for w,cost in [('Bellicatus Missile Array',5),('Ironhail Skytalon Array',5),('Orbital Comms Array',10),('Shield Dome',0)]:add(w,base+' Also equipped with '+w+'.',cost)
 if i==4247:add('Multi-meltas',base.replace('Onslaught Gatling Cannon','Multi-melta'),5*n)
 if i==2717:add('Macro Plasma Incinerator',base.replace('Heavy Onslaught Gatling Cannon','Macro Plasma Incinerator'),10)
 if i==2722:
  options=[]
  add('Macro Plasma Incinerator',base.replace('Heavy Laser Destroyer','Macro Plasma Incinerator'))
  add('Heavy Laser Destroyer',base,10)
 if i==118:
  for count in range(1,n+1):
   add(str(count)+' Storm Shield',str(count)+' models each carry 1 Storm Shield and 1 Thunder Hammer.'+(' Remaining models each carry Twin Lightning Claws.' if count<n else ''),count*10)
 if i==1183:
  options=[]
  for missiles in range(n//5+1):
   for fists in range(n+1):
    add(str(fists)+' Chainfists · '+str(missiles)+' Cyclones',str(n)+' Storm Bolters'+('; '+str(n-fists)+' Power Fist' if fists<n else '')+('; '+str(fists)+' Chainfist' if fists else '')+('; '+str(missiles)+' Cyclone Missile Launcher on separate non-Sergeants' if missiles else '')+'.',fists*5+missiles*10)
 if i==4185:
  options=[]
  add('Victrix Honour Guard',base.splitlines()[-1])
  add('Include Chapter Ancient',base.splitlines()[0]+' '+base.splitlines()[-1],15)
  add('Include Chapter Champion',' '.join(base.splitlines()[1:]))
  add('Ancient and Champion',base,15)
 if i==634:
  swap('splinter pistol','blast pistol')
  swap('huskblade','agoniser')
 if i==656:swap('dark lance','disintegrator cannon')
 if i==657:swap('twin splinter rifle','splinter cannon')
 if i==665:
  options=[]
  for k in range(4):
   label=' + '.join(str(count)+' '+gun for count,gun in [(k,'dark lance'),(3-k,'disintegrator cannon')] if count)
   add(label,label+'; bladevanes.',5*k)
 if i==662:
  for weapon in ('dark lance','haywire blaster','blaster','heat lance','shredder'):
   for k in range(1,5):
    load=f'Solarite: shardcarbine. {k} Scourges: {weapon}.'+(f' {4-k} Scourges: splinter cannon.' if k<4 else '')+' All: close combat weapon.'
    add(f'{k} × {weapon}',load,5*k if weapon in ('dark lance','haywire blaster') else 0)
 if i==663:
  for k in range(1,n+1):
   add(f'{k} × twin haywire blaster',f'{k} with twin haywire blaster.'+(' One with twin splinter cannon.' if n>k else '')+' Each has 2 macro-scalpels.',5*k)
 if i in (1453,1450,4255,4251):
  if i in (1453,1450):swap('Guardian Spear','Castellan Axe')
  for label,text,_ in options[:]:add(label+' + Vexilla',text+' One bearer also has a Vexilla.')
 if i==1461:swap('Twin Lastrum Bolt Cannon','Twin Neutronium Cascade Projectors')
 if i==1454:swap('Salvo Launcher','Hurricane Bolter')
 if i==1479:
  for gun in ['Adrathic Desolator','Arachnus Storm Cannon','Iliastus Accelerator Culverin']:add(gun,gun+', Caestus Fist, Twin Neutronium Cascade Projectors and Spiculus Bolt Launcher.')
 if i==884:add('Additional weapons',base+' Storm Bolter and Hunter-killer Missile.')
 if i==389:
  for melee in ['Nemesis daemon greathammer','Nemesis greatsword','Dreadfists']:
   for guns in ['Gatling psilencer and heavy incinerator','Heavy psycannon and heavy incinerator','Heavy psycannon and gatling psilencer']:
    add(melee+' • '+guns,melee+', '+guns+'.',15 if 'psycannon' in guns else 0)
 if i==382:
  for w in ['incinerator','psilencer','psycannon','storm bolter']:
   for medic in (True,False):
    if not medic and w=='storm bolter':continue
    text=f'{n} Nemesis force weapons, {n-1-int(medic)} storm bolters, 1 {w} and 1 Ancient’s banner'+(' with 1 Apothecary’s narthecium on a different model.' if medic else '.')
    add(w+(' + banner and medic' if medic else ' + banner'),text,5 if w=='psycannon' else 0)
 if i in (388,387,381,383):
  for k in range(1,(4 if i==388 else (2 if i==383 else 1)*(n//5))+1):
   for w in ['incinerator','psilencer','psycannon']:
    add(f'{k} × {w}',f'{k} × {w} and close combat weapon. {n-k} × storm bolter and Nemesis force weapon.'+(' All have Purifying Flame.' if i==383 else ''),5*k if i==388 and w=='psycannon' else 0)
 if i==1020:
  for gun in ['warpflamer','inferno boltgun']:
   for cannon in (False,True):
    add(gun+(' + soulreaper' if cannon else '')+' + icon','Aspiring Sorcerer with '+('warpflame' if gun=='warpflamer' else 'inferno bolt')+f' pistol, Malefic Curse and force weapon. {n-1-int(cannon)} × {gun}'+(', 1 soulreaper cannon' if cannon else '')+f', {n-1} close combat weapons and 1 Icon of Flame.')
 if i==1035:
  for gun in ['heavy warpflamer','soulreaper cannon']:add(gun+' + missile rack',f'Sorcerer with inferno combi-bolter, Malefic Curse and force weapon. {n-2} inferno combi-bolters, 1 {gun}, 1 hellfyre missile rack and {n-1} Prosperine khopeshes.')
 if i==1034:
  for kit in ['Tzaangor blades','autopistol and chainsword']:add(kit+' + banner and horn','Every model has '+kit+'. One herd banner and one brayhorn on different models.')
 if i==1660:swap('reaper chainsword','warpstrike claw')
 if i in (2562,2564,2566):swap('diabolus heavy stubber','havoc multi-launcher' if i==2564 else 'daemonbreath meltagun')
 if i==2570:
  add('Assault + icon',f'{n} bolt pistols, {n} Astartes chainswords, {n} close combat weapons and 1 Chaos icon.')
  add('Bolters + icon',base+' One Chaos icon.')
 if i==939:
  add('Chaos familiar',base+' Chaos familiar.')
  add('Combi-weapon + familiar',base.replace('combi-bolter','combi-weapon')+' Chaos familiar.')
 if i==929:swap('daemon hammer','accursed weapon');swap('plasma pistol','power fist')
 if i==947:
  swap('combi-bolter','combi-weapon')
  add('Reaper and fists',f'1 Reaper autocannon, {n-1} combi-weapons, 3 power fists, 1 chainfist and {n-4} accursed weapons.')
 if i==966:
  for gun in ['lascannon','autocannon','heavy bolter','reaper chaincannon','missile launcher']:add('4 × '+gun,'Champion with plasma gun and power fist. 4 Havoc '+gun+'s and 4 close combat weapons.')
 if i==954:
  for gun in ['twin lascannon','Helbrute plasma cannon','twin autocannon']:swap('multi-melta',gun)
 if i==2572:
  for gun in ['lascannons','heavy bolters']:add('2 '+gun,base+' 2 '+gun+'.')
 if i in (956,1022):
  prefix='Inferno ' if i==1022 else ''
  bolter=prefix+'combi-bolter';weapon=prefix+'combi-weapon'
  for extra in ('',bolter,weapon):
   for main,havoc in [(bolter,'Havoc launcher'),('','Havoc launcher'),(bolter,'')]:
    if not extra and not havoc:continue
    title=' + '.join(x for x in (main,extra,havoc) if x)
    if title.lower()==bolter.lower() or any(o[0]==title for o in options):continue
    add(title,title+' and armoured tracks.')
 # Expanded faction sheets. Keep kit zero free so automatic lists never omit a surcharge.
 if i==1447:
  options=[]
  for w in ('Guardian Spear','Castellan Axe'):add(w,w)
  for w in ('Pyrithite Spear','Eternity-pattern Paragon Blade'):add(w+' + shield',w+' and Praesidium Shield.',35)
 if i==1360:
  guns=['gatling psilencer','heavy incinerator','heavy psycannon','sublimator']
  options=[]
  for hand in ['dreadfists','Nemesis daemon greathammer','Nemesis flail','Nemesis greatsword','Nemesis mace']:
   for n_guns in range(3):
    for pair in itertools.combinations(guns,n_guns):
     for frag in ([],['fragstorm grenade launcher']):
      text=', '.join([hand,*pair,*frag])
      add(text,text,15*sum(g in guns[2:] for g in pair))
 if i==384:
  for k in range(1,2*(n//5)+2):
   for w in ('incinerator','psilencer','psycannon'):
    for med in (0,1):
     text=[f'{n} Nemesis force weapons',f'{k} × {w}',f'{n-k-med} storm bolters','Ancient’s banner on a '+w+' bearer']
     if med:text.append('Apothecary’s narthecium on a separate Paladin')
     add(f'{k} × {w} + banner'+(' + medic' if med else ''),', '.join(text),5*k if w=='psycannon' else 0)
 if i in (398,969,1030,967,1028,1658):
  if i==398:
   sets=[['twin assault cannon','twin heavy plasma cannon','twin lascannon'],['typhoon missile launcher','twin heavy bolter','twin multi-melta'],['','2 hurricane bolters']]
   fixed='2 stormstrike missile launchers, armoured hull'
  if i in (969,1030):
   extras=['Hades lascannon','heavy reaper autocannon','electroscourge']
   sets=[['Hades battle cannon','ectoplasma destructor'],['2 excruciator cannons','2 '+('pyraflux ' if i==1030 else '')+'magma cutters'],['heavy missile launcher',*extras],['heavy baleflamer',*extras]]
   fixed='shearing claws'
  if i in (967,1028):
   sets=[['2 Hades autocannons','2 ectoplasma cannons'],['Forgefiend jaws','1 ectoplasma cannon and '+('Forgefiend claws' if i==1028 else 'armoured limbs')]]
   fixed=''
  if i==1658:
   extras=['daemonbreath thermal cannon','despoiler gatling cannon and heavy darkflamer','despoiler battle cannon and diabolus heavy stubber']
   sets=[['daemonbreath meltagun','diabolus heavy stubber'],['reaper chainsword',*extras],['warpstrike claw',*extras],['','havoc missile pod','ruinspear rocket pod','hellstorm autocannons']]
   fixed='titanic feet'
  options=[]
  for parts in itertools.product(*sets):
   if parts.count('electroscourge')>1:continue
   text=', '.join(filter(None,parts))
   price=20*text.count('2 hurricane bolters')+10*text.count('Hades lascannon')+15*text.count('heavy reaper autocannon')+10*text.count('2 ectoplasma cannons')+5*text.count('1 ectoplasma cannon')+25*text.count('despoiler gatling cannon')+10*text.count('despoiler battle cannon')
   add(text,', '.join(filter(None,[text,fixed])),price)
 if len(options)==1 and c.get('options') and i not in (4169,):
  # Offer literal single-model swaps only when the printed source weapon is present.
  for entry in c['options']:
   rule=entry['description'] if isinstance(entry,dict) else entry
   match=re.fullmatch(r"This model[’']s (.+?) can be replaced with (?:one of the following:\s*)?(.+)",rule,re.S)
   if not match or match[1].lower() not in base.lower():continue
   for replacement in match[2].strip('.').splitlines():
    if len(replacement)>85 or '*' in replacement or '(' in replacement:continue
    new=re.sub(r'^1 ','',replacement) if '1 '+match[1] in base else replacement
    add(replacement,re.sub(re.escape(match[1]),new,base,count=1,flags=re.I))
 # Keep earlier kit numbers stable for saved rosters. Each swap is independent.
 if i==1197:
  add('Turbo-laser and missiles',base.replace('Thunderhawk heavy cannon','turbo-laser destructor').replace('Thunderhawk cluster bombs','hellstrike missile battery'))
 if i==1099:
  for label,text,_ in options[1:3]:
   add(label+' + helios',text.replace('Acastus ironstorm missile pod','helios defence missiles'))
 if i==1663:
  claw='siege claw and rad cleanser'
  g,v,l,b='graviton pulsar','volkite veuglaire','lightning lock','conversion beam cannon'
  # First nine preserve the two original single-arm menu orders.
  pairs=[(g,v),(claw,v),(l,v),(b,v),(v,v),(g,claw),(g,g),(g,l),(g,b)]
  pairs.extend(itertools.combinations_with_replacement([claw,l,b],2))
  options=[]
  for a,z in pairs:
   add(a+' + '+z,'This model is equipped with: '+a+'; '+z+'; armoured feet.')
 return options

def norm(s):return re.sub('[^a-z0-9]','',s.lower())
def equip(u,c,k):
 i=int(c["id"])
 opts=gear(int(c['id']),u['models'],c)
 need(0<=k<len(opts),'Choose a listed loadout.')
 label,text,price=opts[k]
 u.update(kits=opts,kit=k,gear=[text],gearPts=price)
 parts=[q['description'] for q in c.get('composition',[])]
 if len(parts)==2 and parts[0].startswith('1 '):
  remaining=re.sub(r'^\d+(?:-\d+)? ',str(u['models']-1)+' ',parts[1])
  u['gear'].insert(0,parts[0]+' and '+remaining)
 if price:
  u['base']+=price
  u['gear'].append(f'Includes {price} points of paid weapons.')
  u['price_source']='Indexed squad cost plus '+str(price)+' points for '+label+'.'
 names=list(dict.fromkeys(w['name'] for w in c.get('weapons',[])))
 selected=[w for w in names if norm(re.split(r' [–-] ',w)[0]) in norm(text)]
 # A shorter name embedded in an equipped weapon does not equip the alternative.
 for long,short in (('Haywire blaster','Blaster'),('Twin torturer’s tools','Torturer’s tool'),('Paired monstrous weapons','Monstrous weapons')):
  if i in (662,650,651) and long in selected and short in selected:selected.remove(short)
 if i==1479 and 'Dual Caestus Fists' in selected:selected.remove('Caestus Fist')
 if i==1099 and 'lascannon' not in text.split('2 twin magna')[0] and 'Lascannon' in selected:selected.remove('Lascannon')
 if i==2572 and '2 lascannons' not in text:selected.remove('Lascannon')
 if selected:u['weapons']=selected
 u['exclude_rules']=[q['name'] for q in c['rules'] if q['type']=='Wargear' and norm(q['name'].split(' (')[0]) not in norm(text)]
 u['note']='Check individual bearers before rolling. The roster equipment above determines which profiles apply.'
 return price

def attach(us,card,edits):
 taken=set()
 def slot(u,target):return (target,u.get('support',False))
 by={u['slot']:u for u in us}
 for u in us:
  allowed=card(int(u['sheet_id'])).get('leaders',[])
  u['targets']=[v['slot'] for v in us if v['sheet_id'] in allowed and v.get('mark')==u.get('mark')]
  target=edits.get(u['slot'],{}).get('target','auto')
  u['target']=target
  if target and target!='auto':
   need(target in u['targets'] and slot(u,target) not in taken,'Bodyguard unavailable or already assigned.')
   u['joins']=by[target]['id'];taken.add(slot(u,target))
 enhanced={v.get('joins',v['id']) for v in us if edits.get(v['slot'],{}).get('enh')}
 for u in sorted(us,key=lambda v:(not v.get('support'),len(v['targets']))):
  if u['target']=='auto':
   free=[by[t] for t in u['targets'] if slot(u,t) not in taken and not (edits.get(u['slot'],{}).get('enh') and by[t]['id'] in enhanced)]
   if free:
    v=max(free,key=lambda z:z['models']);u['joins']=v['id'];taken.add(slot(u,v['slot']))
    if edits.get(u['slot'],{}).get('enh'):enhanced.add(v['id'])
 for u in us:
  need(not u.get('support') or u.get('joins'),u['name']+' needs an eligible bodyguard. One Support and one Leader can join each unit.')
def compare(text,r):
 if not text.strip():return ''
 if len(text)>24000:return 'Comparison unavailable. Shorten the roster export.'
 if re.search(r'\b(?:[1-9]|10)(?:th|st|nd|rd)?[- ]+(?:ed\b|edition)',text,re.I):return 'Wrong edition. Use an 11th Edition export.'
 def clean(a):return norm(a).replace('armor','armour')
 expected=collections.defaultdict(list)
 for u in r['units']:expected[clean(u['name'])].append(u['total'])
 actual=collections.defaultdict(list);extras=[];issues=[];header=None;started=False;format_seen=False
 for ix,line in enumerate([q.strip().replace('\\','') for q in text.splitlines() if q.strip()]):
  m=re.fullmatch(r'(.+?)\s*[\[(]([0-9][0-9,]{0,7})\s*(?:points?|pts?)[])]',line,re.I)
  if not m:continue
  name=clean(m[1]);cost=int(m[2].replace(',',''))
  if name in ('strikeforce','incursion','onslaught'):
   format_seen=True
   if name!=clean(r['format']):issues.append('Different battle size')
  elif name in expected:
   actual[name].append(cost);started=True
  elif ix==0 and not started and re.search(r'(?:Incursion|Strike Force|Onslaught)\s*[(\[]',text,re.I):
   header=cost
  else:extras.append(m[1][:70])
 if header is not None and header!=r['points']:issues.append(f"Declared total {header} vs {r['points']} points")
 if extras:issues.append('Extra or unrecognized lines • '+', '.join(extras[:6]))
 missing=[]
 for name,values in expected.items():
  if sorted(values)!=sorted(actual[name]):
   label=next(u['name'] for u in r['units'] if clean(u['name'])==name)
   missing.append(label+' ('+str(sum(values))+' vs '+(str(sum(actual[name])) if actual[name] else 'absent')+')')
 if missing:issues.append('Missing or differently priced entries • '+', '.join(missing))
 if issues:return '. '.join(issues)
 return ('Declared total and unit costs match.' if header is not None else 'Unit costs match. No declared total checked.')+' Gear, edition and app version are not authenticated.'
