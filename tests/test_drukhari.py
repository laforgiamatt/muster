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
 assert 'DRU' not in app.stock
 assert {u['id'] for u in app.collection_data()['DRU']['units']}==set(cards)

if __name__=='__main__':test_drukhari()
