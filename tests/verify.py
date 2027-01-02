import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from app import *
from fixture_models import plan, COUNTS
from equipment import gear
import fitz
def edit(i,n,k=0,e='',target='auto'):
 return {f'{i}-1':dict(size=n,kit=k,enh=e,target=target)}
for f,(_,_,_,us) in stock.items():
 for i in us:
  v=COUNTS[f].get(str(i),0)
  for n in rates(i,1):
   if n>v:continue
   for k in range(len(gear(i,n,card(i)))):
    r=plan(dict(army=f,limit=2000,edits=edit(i,n,k)))
    u=next(a for a in r['units'] if a['slot']==f'{i}-1')
    assert u['kit']==k and u['models']==n and u.get('weapons'),(i,k,n)
 print('Kit checks',f)
for f in stock:
 for budget in (500,1000,1500,2000):
  for seed in range(4):
   r=plan(dict(army=f,limit=budget,seed=seed))
   assert sum(u['total'] for u in r['units'])==r['points']<=budget
   assert len(set(u['joins'] for u in r['units'] if 'joins' in u))==sum('joins' in u for u in r['units'])
 print('Budget checks',f)
for f,edits in [('GK',edit(389,1,2)|edit(388,5,12)),('AC',edit(1557,1,0,'Memento Moritoi (one per army)')|edit(1446,1,target='4255-1')),('CSM',edit(929,1,1,'Eye of Abaddon')),('TS',edit(1020,5,2)|edit(1472,1,0,'Umbralefic Crystal')),('QT',edit(1660,1,1,'Tyrant’s Shadow'))]:
 r=plan(dict(army=f,limit=1500,edits=edits,ally=1660 if f=='CSM' else 0))
 add_checks(r)
 with tempfile.TemporaryDirectory() as t:
  p=Path(t)/'test.pdf'
  build(r,db,ROOT,p,True)
  with fitz.open(p) as pdf:
   s=' '.join(' '.join(q.get_text().split()) for q in pdf)
   assert 'ART PROOF' not in s and 'OFFICIAL POINTS' in s
   assert sum(len(list(q.widgets())) for q in pdf)>100
   for u in r['units']:
    if 'joins' in u:assert 'Attached to #'+u['joins'] in s
    if 'enhancement' in u:assert u['enhancement']['name'] in s
from equipment import compare
r=plan(dict(army='AC',limit=1000))
def sample(total):
 return f'Battle ({total} points)\nAdeptus Custodes\nIncursion (1000 points)\n'+''.join(f"{u['name']} ({u['total']} points)\n" for u in r['units'])
assert 'Declared total and unit costs match' in compare(sample(1000),r)
assert 'Extra or unrecognized' in compare(sample(1000)+'Chaos Lord (95 points)',r)
assert '2000 vs 1000' in compare(sample(2000),r)
assert 'Wrong edition' in compare('10th Edition\n'+sample(1000),r)
assert 'Missing' in compare(sample(1000).replace('165 points','160 points'),r)
for opts in [dict(army='AC',pins=[884,1461]),dict(army='AC',pins=[4251]),dict(army='TS',edits=edit(1031,1,0,'Umbralefic Crystal')),dict(army='GK',edits=edit(380,1,target='381-1')),dict(army='CSM',edits=edit(929,1,target='2570-1')|edit(936,3,target='2570-1'))]:
 try:plan(dict(opts,limit=1000))
 except ValueError:continue
 raise AssertionError(opts)
print('Export mismatches and invalid formations rejected.')
assert plan(dict(army='AC',limit=1500,edits=edit(1461,1,1)))['points']<=1500
try:plan(dict(army='CSM',limit=1500,ally=1660,knights={'1660':0}))
except ValueError:pass
else:raise AssertionError('Unavailable ally accepted')
print('Coronus swap and allied inventory checks passed.')
for a in tabletop.event['orders']:
 for b in tabletop.event['orders']:
  m=tabletop.matchup(a,b)
  n=tabletop.matchup(b,a)
  assert (m['own'],m['score'],m['page'])==(n['other'],n['theirScore'],n['page'])
for f in stock:
 for a in plan(dict(army=f,limit=1000))['choices']:
  r=plan(dict(army=f,limit=1000,disposition=a,opponent='Reconnaissance'))
  cards=tabletop.export(r,db,resolve)['ObjectStates'][0]['ContainedObjects']
  assert len(cards[1]['ContainedObjects'])==len(r['units'])
  assert len(cards[5]['ContainedObjects'])==5 and len(cards[6]['ContainedObjects'])==18
  assert tabletop.matchup(a,'Reconnaissance')['own'] in r['chapters'][0]['items'][1]['name']
try:plan(dict(army='CSM',limit=1000,disposition='Reconnaissance'))
except ValueError:pass
else:raise AssertionError('Locked disposition accepted')
print('Pairings, disposition locks and TTS bags passed.')
# Snapshot cross-check against Core 25 and the faction detachment tables.
presets={
 'AC':([('Lions of the Emperor',1),('Might of the Moritoi',1)],['Disruption','Take and Hold']),
 'GK':([('Warpbane Task Force',3)],['Take and Hold','Purge the Foe']),
 'TS':([('Grand Coven',3)],['Priority Assets','Purge the Foe']),
 'CSM':([('Veterans of the Long War',2)],['Take and Hold']),
 'QT':([('Traitoris Lance',2)],['Purge the Foe'])}
for f,(detachments,options) in presets.items():
 for budget in (1000,2000):
  for a in options:
   r=plan(dict(army=f,limit=budget,disposition=a,opponent='Purge the Foe',ally=1660 if f=='CSM' else 0))
   assert [(d['name'],d['dp']) for d in r['detachments']]==detachments
   assert set(r['choices'])==set(options)
   export=tabletop.export(r,db,resolve)
   ids=set()
   def visit(obj):
    assert obj['GUID'] not in ids
    ids.add(obj['GUID'])
    for child in obj.get('ContainedObjects',[]):visit(child)
   visit(export['ObjectStates'][0])
   bags=export['ObjectStates'][0]['ContainedObjects']
   assert len(bags[7]['ContainedObjects'])==13
   assert 'outside the round cap' in bags[7]['ContainedObjects'][1]['Description']
   if f=='CSM':
    knight=bags[1]['ContainedObjects'][-1]['Description']
    assert 'Against ranged attacks only' in knight and 'Dreadblade' in knight
   if f=='TS':assert 'only detachment' in str(r['unlock']) or budget==2000
print('Six presets, both formats, unique object IDs, end-of-battle counters and Dreadblade save passed.')
