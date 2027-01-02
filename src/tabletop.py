"""Portable Tabletop Simulator Saved Objects. No scripting or external model dependencies."""
import json,uuid,re,html
from pathlib import Path
REF=Path(__file__).resolve().parent/'engine/references'
event=json.loads((REF/'event.json').read_text(encoding='utf8'))
core=json.loads((REF/'core-11.json').read_text(encoding='utf8'))
link=json.loads((Path(__file__).with_name('sources.json')).read_text())['Official Warhammer Event Companion'][0]
def matchup(a,b):
 i,j=event['orders'].index(a),event['orders'].index(b)
 k=next(k for k,v in enumerate(event['raw']) if v[:2]==sorted([i,j]))
 names=event['raw'][k][2:]
 if i>j:names.reverse()
 return dict(opponent=b,own=names[0],other=names[1],score=event['steps_primary'][i][j],theirScore=event['steps_primary'][j][i],page=9+3*k)
def add_event(r,ds,choices,x,us):
 chosen=x.get('disposition') or choices[0]
 if chosen not in choices:raise ValueError('Force Disposition unavailable for the selected detachments.')
 r.update(disposition=chosen,choices=choices,matches=[matchup(chosen,b) for b in event['orders']],mapURL=link)
 enemy=x.get('opponent','')
 if enemy!='' and enemy not in event['orders']:raise ValueError('Unknown opposing disposition.')
 r['opponent']=enemy
 r['unlock']=[d['name']+' ('+str(d['dp'])+' DP) • '+d['force_disposition'] for d in ds]
 if r['format']=='Incursion' and len(ds)==1 and int(ds[0]['dp'])==3:
  r['unlock'].append('Incursion permits one 3 DP detachment when it is your only detachment.')
 lord=next(u for u in us if u['id']==r['warlord'])
 grants=[q['description'] for q in lord['card']['rules'] if 'warlord' in q.get('description','').lower() and 'cp' in q['description'].lower()]
 r['core_cp']='Both players gain 1 Core CP each Command phase. Each player can gain at most 1 additional CP per battle round, including Tactical discards.'
 r['cp']=r['core_cp']+' '+(' '.join(grants) if grants else 'No automatic Warlord CP bonus identified.')
timing='Score at the end of your Command phase in rounds 2–4 and at the end of your turn in round 5 unless the card specifies otherwise. Apply separate turn-end awards at their stated times.'
caps='Cap primary and secondary separately at 15 VP each per round and 45 each per battle. Count end-of-battle VP outside the round cap but within the 45 VP category cap. Each Fixed card caps at 20. Battle Ready adds 10 VP. Total maximum 100 VP.'
def chapter(r):
 items=[dict(name='Record one disposition',text='Your detachments unlock the options below. For a pickup game, choose one before each battle. For a Warhammer Event, record one after mustering and keep it for the entire event. Each player looks up the opposing symbol on their own card to find their primary.\n'+'\n'.join(r['unlock']),meta=r['disposition'],source=link+'#page=1')]
 if r['opponent']:
  m=next(x for x in r['matches'] if x['opponent']==r['opponent'])
  items.extend([dict(name='Your primary • '+m['own'],text=m['score']),dict(name='Opponent • '+m['other'],text=m['theirScore']),dict(name='Event layouts A / B / C',text='Use the organizer’s layout or randomly select one. See pages %d–%d.'%(m['page'],m['page']+2),source=link+'#page='+str(m['page']))])
 items.extend([dict(name='Choose secondaries separately',page_break=bool(r['opponent']),text='After determining Attacker and Defender, secretly choose two Fixed missions or Tactical play, then reveal together. Keep both Fixed cards all battle. For Tactical play, draw two at each Command start and discard scored cards. Once per battle at Command end you may spend 1 CP to replace one active Tactical. At your turn end you may discard one or more active Tacticals for 1 CP, subject to the extra CP limit.'),dict(name='When to score',text=timing+' '+caps),dict(name='Command points',text=r['cp'])])
 if r['opponent']:
  items.append(dict(name='Example • the final round',text='You have 22 primary VP entering round 5 and score 15 more during the round. Your card then awards 5 at the end of the battle. Enter 15 in round 5 and 5 in the End row for 42 primary VP. With 28 going into round 5, the same awards would reach the 45 VP cap.',source=link+'#page=4'))
 return dict(title='Event orders',caption='Chapter Approved 2026–27 • Warhammer Event Companion v1.4',items=items)
def object_state(name,title,description='',contents=None,color=(.86,.75,.49)):
 obj=dict(GUID=uuid.uuid4().hex[:6],Name=name,Nickname=title,Description=description,Transform=dict(posX=0,posY=2,posZ=0,rotX=0,rotY=180,rotZ=0,scaleX=1,scaleY=1,scaleZ=1),ColorDiffuse=dict(r=color[0],g=color[1],b=color[2]),Locked=False,Grid=True,Snap=True,Autoraise=True,Sticky=True,Tooltip=True,Hands=False,XmlUI='',LuaScript='',LuaScriptState='')
 if contents is not None:obj['ContainedObjects']=contents
 if name=='Counter':obj['Counter']={'value':0}
 return obj
def note(title,body):return object_state('Notecard',title,body)
def bag(title,items):return object_state('Bag',title,'Search this bag to choose a reference or marker.',items)
def export(r,db,resolve):
 from manual import rulename,ruletext,plus
 rr,ds,_,_,_=resolve(r,db)
 us=rr['units']
 def caption(u):return '#'+u['id']+' '+u['name']
 def rule(q):return q['name']+'\n'+html.unescape(re.sub('<[^>]*>','',q['text']))
 title=r['faction']+' • '+str(r['points'])+' pts • '+r['disposition']
 lines=[title,r['format'],'Collection draft • Confirm points and loadouts before play.',*r['unlock'],'Warlord • '+next(caption(u) for u in us if u['id']==r['warlord']),*[d['name']+' • '+str(d['dp'])+' DP' for d in ds]]
 units=[];army={q['name']:q['text'] for q in r.get('army_rules',[])};tokens=[]
 for u in us:
  c=u['card'];name=caption(u);label=name+' • '+str(u['models'])+(' model • ' if u['models']==1 else ' models • ')+str(u['total'])+' pts'
  if u['id']==r['warlord']:
   name+=' • Warlord'
   label+=' • Warlord'
  if u.get('joins'):label+=' • Leads #'+u['joins']
  if u.get('allied'):label+=' • Dreadblade' if r['faction_id']=='CSM' else ' • Aeldari ally'
  lines.append(label+'\n'+' / '.join(u['gear'])+('\n'+u['enhancement']['name'] if 'enhancement' in u else ''))
  stats=['M / T / Sv / Inv / W / Ld / OC']+[m['name']+' • '+' / '.join((plus(m.get(k)) if k=='inv_sv' else str(m.get(k,'–'))) for k in ['M','T','Sv','inv_sv','W','Ld','OC']) for m in c['profiles']]
  for m in c['profiles']:
   if m.get('inv_sv_descr'):stats.append(m['name']+' • Inv '+plus(m['inv_sv'])+' '+m['inv_sv_descr'])
  weapons=['Range / A / BS or WS / S / AP / D']+[w['name']+' • '+' / '.join((plus(w.get(k)) if k=='BS_WS' else str(w.get(k,'–'))+(chr(34) if k=='range' and str(w.get(k)).isdigit() else '')) for k in ['range','A','BS_WS','S','AP','D'])+' '+w.get('description','') for w in c.get('weapons',[]) if w['name'] in u.get('weapons',[])]
  rules=[]
  for q in c['rules']:
   if q.get('name') in u.get('exclude_rules',[]):continue
   if q['type']=='Faction':
    if not u.get('allied'):army[rulename(q)]=ruletext(q)
    continue
   body=ruletext(q)
   if q.get('name')=='Unearthly Power':body='At the start of the battle round, choose one Crimson King ability until the next battle round starts.'
   if q.get('name')=='Warp Rift Firepower':body='Once per battle, when selected to shoot in your Shooting phase, gain Indirect Fire on ranged weapons until phase end.'
   rules.append(rulename(q)+' • '+body)
  for key in ('damaged_description','transport','leader_footer'):
   if c.get(key):rules.append(c[key])
  if u.get('enh_rule'):rules.append(u['enh_rule']['name']+' • '+ruletext(u['enh_rule']))
  if u.get('ally_rule'):
   rules.append(u['ally_rule'])
   if r['faction_id']=='CSM' and not u.get('notes'):rules.append(rule(json.loads((REF/'bl-11.json').read_text(encoding='utf8'))['pages'][1]['items'][0]))
  for q in u.get('notes',[]):rules.append(rule(q))
  keywords=', '.join(q.get('keyword','')+(' ('+q['model']+')' if q.get('model') else '') for q in c['keywords'] if q.get('keyword'))
  units.append(note(name,'\n'.join([lines[-1],*stats,*weapons,keywords,*rules])))
  tokens.append(object_state('BlockSquare',label,'Unit reminder only. Use your own models and the correct bases.\n'+'\n'.join(stats+u['gear'])))
 orders=[note(n,t) for n,t in army.items()]
 if r['faction_id']=='AC':
  for q in json.loads((REF/'ac-11.json').read_text(encoding='utf8'))['pages'][1]['items']:orders.append(note(q['name'],rule(q)))
 if r['faction_id']=='TS':
  data=json.loads((REF/'ts-11.json').read_text(encoding='utf8'))['pages']
  orders=[q for q in orders if q['Nickname']!='Cabal of Sorcerers']
  for q in [data[0]['items'][i] for i in (0,2,3)]+data[1]['items']:orders.append(note(q['name'],rule(q)))
 for d in ds:
  if d.get('restrictions'):orders.append(note(d['name']+' • Muster',d['restrictions']))
  for e in d['enhancements']:orders.append(note(e['name']+' • '+e['cost']+' pts',d['name']+' • Option only unless listed on a bearer. '+e['description']))
  for q in d['rules']:orders.append(note(d['name']+' • '+q['name'],ruletext(q)))
  for q in d.get('stratagems',[]):orders.append(note(q['name']+' • '+q['cp_cost']+' CP',q['description']))
 strat=[note(q['name']+' • '+q['meta'],rule(q)) for p in core['pages'] if p['group']=='core' for q in p['items']]
 primary=[]
 for m in r['matches']:
  primary.append(note('vs '+m['opponent']+' • '+m['own'],timing+'\nYou • '+m['own']+'\n'+m['score']+'\nOpponent • '+m['other']+'\n'+m['theirScore']+'\nLayouts A/B/C • '+link+'#page='+str(m['page'])))
 second=[note(n,t+'\nFixed • '+f+'\nTactical • '+a+'\n'+tip) for n,t,f,a,tip in event['dual']]
 second.extend(note(n+' • '+v,t+'\n'+body+'\n'+tip) for n,v,t,body,tip in event['tactical'])
 second.extend([note('Cleanse','When drawn with Plunder active, you may draw a replacement and shuffle Cleanse back. In your Shooting phase, use one eligible unit per objective other than home. Each acting unit must control its objective at turn end. 2 VP for one, 5 VP for two or more.'),note('Plunder','When drawn with Cleanse active, you may draw a replacement and shuffle Plunder back. Once per turn in your Shooting phase, select one eligible unit within a terrain area outside your territory. Complete immediately. Score 5 VP at turn end.')])
 tracking=[object_state('Counter',player+' • '+kind,caps if kind!='CP' else r['core_cp'] if player=='Opponent' else r['cp']) for player in ('You','Opponent') for kind in ('CP','Primary VP','Secondary VP','End of battle primary VP','End of battle secondary VP','Battle Ready VP')]
 tracking.append(object_state('Counter','Battle round','Advance at the beginning of each battle round.'))
 refs=[note(q['name'],q['text']) for q in chapter(r)['items']]+[note(n,t) for n,t in event['actions']]
 outer=bag('Muster • '+title,[note('Roster • '+title,'\n\n'.join(lines)),bag('Unit cards',units),bag('Unit reminders',tokens),bag('Army and detachment orders',orders),bag('Core Stratagems',strat),bag('Primary pairings',primary),bag('Secondary references • 18',second),bag('CP and VP counters',tracking),bag('Mission and actions',refs)])
 outer['Description']='Draft player aid • '+title+'\nSearch to unpack. Manual counters. No LCT automation. Check current rules and points.'
 # Assign unique IDs within a save, including nested bags.
 used=set()
 def assign(obj):
  while obj['GUID'] in used:obj['GUID']=uuid.uuid4().hex[:6]
  used.add(obj['GUID'])
  for child in obj.get('ContainedObjects',[]):assign(child)
 assign(outer)
 return {'SaveName':'Muster • '+title,'GameMode':'','ObjectStates':[outer]}
