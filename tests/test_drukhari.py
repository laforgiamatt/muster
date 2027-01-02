"""Validate the 11th Edition reference against every non-virtual Drukhari card."""
import sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import app

def test_drukhari():
 data=app.drukhari_rules()
 cards=data['cards']
 assert {int(k) for k,c in app.db['cards'].items() if c['faction_id']=='DRU'}==set(cards)
 assert Counter(c['category'] for c in cards.values())=={'Drukhari':23,'Drukhari · Legends':7,'Aeldari ally':14,'Aeldari ally · Legends':2}
 assert len(data['detachments'])==9
 assert sum(len(d['stratagems']) for d in data['detachments'])==45
 assert sum(len(d['enhancements']) for d in data['detachments'])==30
 assert {d['tag'] for d in data['detachments']}=={None,'Wych Cult','Kabal','Covens'}
 assert len(data['army'])==4
 for c in cards.values():
  assert all(c.get(k) for k in ('profiles','weapons','composition','prices','keywords','loadout','rules'))
  assert all(int(k) in cards for k in c.get('leaders',[]))
  assert all(q.get('description') for q in c['rules'])
 assert all(any(k['keyword'].lower()=='frame' for k in cards[i]['keywords']) for i in (656,657,665))
 assert all(cards[i]['profiles'][0]['M']=='-' and cards[i]['profiles'][0]['OC']=='-' for i in (660,661))
 assert all(any(q['name']=='Strategic Commander' for q in cards[i]['rules']) for i in (634,4155))
 assert 'Hand of the Archon' in cards[657]['transport']
 assert 'DRU' in app.stock
 assert {u['id'] for u in app.collection_data()['DRU']['units']}==set(cards)

def test_raids():
 def exact(sizes,**extra):
  edits={f'{i}-1':dict(size=n) for i,n in sizes.items()}
  return app.plan(dict(dict(army='DRU',manual=True,limit=1000,owned={str(i):n for i,n in sizes.items()},edits=edits),**extra))
 def reject(sizes,**options):
  try:exact(sizes,**options)
  except ValueError:return
  raise AssertionError(sizes)
 for i in app.stock['DRU'][3]:
  sizes={634:1,i:min(app.rates(i,1))}
  if i==4162:sizes[4164]=5
  if i in (656,657):sizes[644]=10
  r=exact(sizes)
  assert {int(u['sheet_id']) for u in r['units']}==set(sizes)
  assert r['points']==sum(app.rates(j,1)[n] for j,n in sizes.items())
  assert all(not u.get('allied') for u in r['units'] if u['id']==r['warlord'])
 wager=['Reaper’s Wager']
 reject({4158:1,4164:5})
 reject({634:1,4164:12,4165:1})
 reject({634:1,4169:6},detachments=wager)
 reject({634:1,4162:1})
 reject({641:1,657:1,650:10},edits={'641-1':dict(size=1,target='650-1'),'657-1':dict(size=1),'650-1':dict(size=10)})
 r=exact({634:1,4164:12,4165:1},detachments=wager)
 troupe=next(u for u in r['units'] if u['name']=='Troupe')
 assert len([q for q in troupe['tactics'] if q.startswith(wager[0]+'/')])==6
 assert not any(q['name']=='Corsairs and Travelling Players' for q in r['army_rules'])
 assert exact({634:1,4169:8})['points']==205
 assert exact({634:1,665:1},edits={'634-1':dict(size=1),'665-1':dict(size=1,kit=3)})['points']==205
 r=app.plan(dict(army='DRU',limit=500,owned={'634':1,'657':2,'644':10,'666':1},pins=[657],
                 edits={'634-1':dict(size=1,target='644-1'),'657-2':dict(size=1)}))
 assert len([u for u in r['units'] if u.get('passengers')])==2
 assert all(int(u['sheet_id'])!=666 for u in r['units'])
 assert len(app.plan(dict(army='DRU',limit=500,owned={'634':1,'666':1},pins=[666]))['units'])==2
 # Named exceptions to the normal copy cap apply to both builders.
 for i in (4158,4159,4161):
  reject({634:1,i:2},edits={'634-1':dict(size=1),f'{i}-1':dict(size=1),f'{i}-2':dict(size=1)})
  r=app.plan(dict(army='DRU',limit=1000,owned={'634':1,str(i):2}))
  assert sum(int(u['sheet_id'])==i for u in r['units'])==1
 for leader,target,n in ((634,2471,4),(4197,4171,5),(4198,4171,5)):
  sizes={634:1,leader:1,target:n}
  edits={f'{i}-1':dict(size=v) for i,v in sizes.items()}
  edits[f'{leader}-1']['target']=f'{target}-1'
  r=exact(sizes,edits=edits)
  assert next(u for u in r['units'] if u['slot']==f'{leader}-1').get('joins')
 names=['Kabalite Cartel','Kabalite Agonysts']
 for d,points in zip(names,[100,95]):
  r=exact({634:1},limit=2000,detachments=names,edits={'634-1':dict(size=1,enh='Towering Arrogance • '+d)})
  assert r['points']==points
 reject({634:2},limit=2000,detachments=names,edits={f'634-{j}':dict(size=1,enh='Towering Arrogance • '+d) for j,d in enumerate(names,1)})
 for sizes,expected in [({634:1},2),({634:1,644:20},4),({4155:1,644:10,640:1,646:10,641:1,650:5},8)]:
  r=app.plan(dict(army='DRU',limit=1000,owned={str(i):n for i,n in sizes.items()},pins=list(sizes)))
  assert r['trackers'][1]['instructions'].startswith(f'Start with {expected} Pain tokens')
 for i,n,kit,yes,no in [(662,5,8,'Haywire blaster','Blaster'),(650,5,0,'Twin torturer’s tools','Torturer’s tool'),
                        (651,3,0,'Paired monstrous weapons','Monstrous weapons'),(4169,5,0,'Power sword','Witch staff')]:
  u=dict(models=n,base=0)
  app.equip(u,app.card(i),kit)
  assert yes in u['weapons'] and no not in u['weapons']
 r=app.plan(dict(army='DRU',limit=500,owned={'634':1,'4169':9},pins=[4169]))
 assert next(u for u in r['units'] if int(u['sheet_id'])==4169)['models']==5

if __name__=='__main__':
 test_drukhari()
 test_raids()
 print('Drukhari catalogue, exact rosters, allies, transports and Legends passed')
