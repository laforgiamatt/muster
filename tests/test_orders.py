"""Exercise legal combinations, restrictions, keywords and transport manifests."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from app import *
from fixture_models import plan, COUNTS
def roster(f,names,limit=2000,**opts):
 return plan(dict(army=f,limit=limit,detachments=names,**opts))
def reject(*args,**kwargs):
 try:roster(*args,**kwargs)
 except ValueError:return
 raise AssertionError(args)
def edit(i,n=1,**kw):return {str(i)+'-1':dict(size=n,**kw)}
def verify_orders():
 r=roster('DRU',['Realspace Raiders'],pins=[4158])
 tts=str(tabletop.export(r,db,resolve))
 assert 'Dreadblade' not in tts and 'Aerialist Reactions' in tts and 'Corsairs and Travelling Players' in tts
 for f in stock:
  count=0
  ds=orders.menu(db,f)
  for n in (1,2,3):
   for group in itertools.combinations(ds,n):
    if sum(int(d['dp']) for d in group)>3:continue
    tags=[d['tag'] for d in group if d['tag']]
    names=[d['name'] for d in group]
    if len(tags)!=len(set(tags)):
     reject(f,names);continue
    for budget in ([1000,2000] if n==1 else [2000]):
     r=roster(f,names,budget,opponent='Reconnaissance')
     assert set(r['choices'])=={s.strip() for d in group for s in d['force_disposition'].split(',')}
     assert len(r['chapters'])==6
     assert sum(u['total'] for u in r['units'])==r['points']<=budget
     cards=tabletop.export(r,db,resolve)['ObjectStates'][0]['ContainedObjects'][3]['ContainedObjects']
     for d in group:
      assert all(any(x['Nickname'].startswith(q['name']+' •') for x in cards) for q in d['stratagems']+d['enhancements'])
    count+=1
  print(f,len(ds),'detachments',count,'combinations')
 reject('AC',['Solar Watch','Shadowkeepers'])
 reject('CSM',['Nightmare Hunt','Murdertalon Raiders'])
 reject('TS',['Rubricae Phalanx','Ritual of Regeneration'])
 reject('GK',['Hallowed Conclave','Fires of Purgation'],1000)
 reject('CSM',['Warpbane Task Force'])
 reject('CSM',['Pactbound Zealots'],edits=edit(939,mark='Khorne'))
 reject('QT',['Houndpack Lance'],owned={'2562':0,'2566':0})
 for f,i,d in [('CSM',956,'Veterans of the Long War'),('TS',1022,'Grand Coven')]:
  r=roster(f,[d],edits={str(i)+'-2':dict(size=1)})
  payload=[u['passengers'] for u in r['units'] if u.get('passengers')]
  assert len(payload)==2 and not set(payload[0])&set(payload[1])
  for g in payload:assert 0<sum(u['models'] for u in r['units'] if u['id'] in g)<=12
 r=roster('QT',['Houndpack Lance','Hunting Warpack'],2000,owned={'1660':0,'2567':0})
 assert sum(u.get('packLeader',False) for u in r['units'])==3
 r=roster('CSM',['Pactbound Zealots'],edits=edit(929,mark='Nurgle',enh='Orbs of Unlife'))
 assert any(u.get('enhancement',{}).get('name')=='Orbs of Unlife' for u in r['units'])
 r=roster('GK',['Fires of Purgation'],owned={'388':10},edits={f'388-{j}':dict(size=5,enh='Boons of Deimos') for j in [1,2]})
 assert sum(u.get('enhancement',{}).get('name')=='Boons of Deimos' for u in r['units'])==2
 print('Muster restrictions passed')
if __name__=='__main__':verify_orders()

def errata_tests():
 ds={d['name']:d for f in stock for d in orders.menu(db,f)}
 for name in ('UNSTOPPABLE RAMPAGE','PREDATORY PURSUIT'):
  q=next(s for s in ds['Soulforged Warpack']['stratagems'] if s['name']==name)
  assert 'HERETIC ASTARTES DAEMON VEHICLE or' in q['description']
 for name in ('PRISMATIC DISPLACEMENT','MULTITUDINOUS LIMBS','TEMPORAL INSTABILITY'):
  q=next(s for d in orders.menu(db,'TS') for s in d['stratagems'] if s['name']==name)
  assert q['phase']=='Movement phase'
 q=next(e for e in ds['Nightmare Hunt']['enhancements'] if e['name']=='Sorrowscent Vulture')
 assert not q.get('support_leader') and 'Warp Talons' not in q['description']
 r=roster('CSM',['Pactbound Zealots'],500,edits=edit(956,mark='Khorne'))
 ride=next(u for u in r['units'] if u.get('passengers'))
 assert all(u['mark']=='Khorne' for u in r['units'] if u['id'] in ride['passengers'])
 opts=dict(owned={'4255':0,'1446':0},edits=edit(2518,enh='Superior Creation')|edit(1450,3,enh='Celeritous Sentries'))
 r=roster('AC',['Auric Champions','Honoured Companions'],**opts)
 assert r['units'][0].get('joins')!=next(u['id'] for u in r['units'] if u['slot']=='1450-1')
 opts['edits']['2518-1']['target']='1450-1'
 reject('AC',['Auric Champions','Honoured Companions'],**opts)
 print('Errata, attachment locks and matched Rhino marks passed.')
if __name__=='__main__':errata_tests()
