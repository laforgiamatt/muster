"""Collection eligibility by datasheet, independently of the keyword matcher."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from app import card, db, flags, orders, stock
from fixture_models import plan
original=__import__('json').loads(Path(__file__).with_name('original-models.json').read_text())

# Core 25.04. The Moritoi upgrades each override the usual three-copy allowance.
UPGRADES={
 'Elixir of the Corpse Courts':{663,664},
 'Memento Moritoi (one per army)':{1557,1479},'Augury Uplink (one per army)':{1557,1479},
 'Celeritous Sentries':{4251,1450,4255},'Auric Eagle':{2518,4251,1450,4252,4255,1454},
 'Anti-gravitic Mobility':{1461},'Combat Deployment':{1461},
 'Precognicient Volleys':{388},'Boons of Deimos':{388},
 'Predestined Coordinates':{387},'Astral Overlap':{387},
 'Thicket of Bladed Bone':set(),'Soul-Spoor Auspicator':{2566},'Snarling Rivalry':{2562}}
MARKS={'Eye of Tzeentch':'Tzeentch','Intoxicating Elixir':'Slaanesh',
       'Orbs of Unlife':'Nurgle','Talisman of Burning Blood':'Khorne'}
DEFAULT={'DRU':{634,641,639,652},'AC':{2518},'GK':set(),'CSM':{929,936,939},'TS':{1472,1036},'QT':{1660,2567}}
RESTRICTED={
 **UPGRADES,
 **dict.fromkeys(["Oblivion Knight","Huntress' Eye","Lightning Descent","Leonine Ferocity",
                  "Sally Forth","Warp-fuelled Thrusters","Invigorated Mechatendrils",
                  "Conduit of Chaos","Sorrowscent Vulture","Crown of Worms","Pact of Destruction",
                  "Eye of Oblivion","Shadowcowl Talisman","Pact of Cursed Pinions",
                  "Incandaeum","Bray Lord","Walking Rampart","Occulus Infernum",
                  "Pterrorshade Rookery","Hate-Filled Dominion"],set()),
 **dict.fromkeys(['Warmaster’s Gift','Falsehood','Night’s Shroud','Bastion Plate',
                  'Living Carapace','Greyveil Hex'],{929}),
 **dict.fromkeys(['Amulet of Tainted Vigour','Cultist’s Brand','Incendiary Goad','Warped Foresight'],{936}),
 **dict.fromkeys(['Fratricidal Trophies','Eye of the Warp','Akshur’s Binding Runes','Tzagulla'],{939}),
 **dict.fromkeys(['Diabolic Savant','Tome of True Names','Warpmeld Dagger','Diamond of Distortion',
                  'Flowing Flesh','The Stave Abominus','The Perplexing Cloak','Eruption of Vitality',
                  'Curse of Life','Unravelled Fates'],{1472}),
 'Octagram of Conjuration':{2567}}

def test_bearers():
 seen=set()
 entries=[(f,d,e) for f in stock if f in original or f=="DRU" for d in orders.menu(db,f) for e in d['enhancements']]
 assert len(entries)==209 and len({d['name'] for _,d,_ in entries})==65
 for f,d,e in entries:
  name=e['name'];seen.add(name)
  assert (e['upgrade']=='true')==(name in UPGRADES),name
  copies=3 if name in UPGRADES and d['name']!='Might of the Moritoi' else 1
  assert orders.repeats(e)==copies,name
  for mark in orders.MARKS if name in MARKS else ['']:
   expected=RESTRICTED.get(name,DEFAULT[f])
   if f=='DRU':
    if d['name'] in ('Spectacle of Spite','Exhibition of Slaughter') or name=='Eye of Spite':expected={639}
    if d['name'] in ('Kabalite Cartel','Kabalite Agonysts') or name=='Labyrinthine Cunning':expected={634}
    if d['name']=='Covenite Coterie' or name in ('Gnarlskin Experimentor','Crucible of Malediction'):expected={641}
    if name in ('Archraider','Webway Walker'):expected=DEFAULT[f]|{4158,4159,4161}
    if name=='Reaper’s Cowl':expected={4158,4159,4161}
   if name in MARKS:
    expected=({929,936} if mark=='Khorne' else DEFAULT[f]) if MARKS[name]==mark else set()
   if d['name']=='Houndpack Lance':expected=set()
   actual={i for i in stock[f][-1] if (f=='DRU' or str(i) in original[f]) and e in orders.offers(i,card,flags,[d],mark)}
   assert actual==expected,(name,mark,actual,expected)
  if f=='QT':
   for i in (2562,2564,2566):
    eligible=i in UPGRADES[name] if name in UPGRADES else name not in (
      'Octagram of Conjuration','Throne Tyrannicus','Pterrorshade Rookery','Hate-Filled Dominion')
    assert (e in orders.offers(i,card,flags,[d],'',True))==eligible,(name,i)
 assert set(RESTRICTED)|set(MARKS)<=seen

def test_library_bearers():
 def check(f,model,yes,no):
  i=next(int(i) for i,c in db['cards'].items() if c['faction_id']==f and c['name']==model)
  offered={e['name'] for e in orders.offers(i,card,flags,orders.menu(db,f),'')}
  assert set(yes)<=offered and not set(no)&offered,(model,offered)
 check('TS','Infernal Master',['Bray Lord'],['Walking Rampart','Incandaeum'])
 check('TS','Sorcerer',['Bray Lord','Walking Rampart'],['Incandaeum'])
 check('TS','Exalted Sorcerer',['Walking Rampart','Incandaeum'],['Bray Lord'])
 check('TS','Lord of Change',['Nethershriek Mind-eater'],['Lord of Forbidden Lore'])
 check('TS','Chaos Spawn',['Thicket of Bladed Bone'],['Unravelled Fates'])
 check('CSM','Chaos Lord with Jump Pack',['Shadowcowl Talisman','Night’s Shroud'],['Falsehood','Bastion Plate'])
 check('CSM','Warpsmith',['Crown of Worms'],['Greyveil Hex'])
 check('CSM','Cultist Firebrand',['Cultist’s Brand'],['Mark of Legend','Amulet of Tainted Vigour'])
 check('QT','Knight Tyrant',['Pterrorshade Rookery'],['Octagram of Conjuration'])

def test_upgrade_costs():
 def purgators(count):
  return plan(dict(army='GK',limit=2000,detachments=['Fires of Purgation'],owned={'388':count*5},
                   edits={f'388-{i+1}':dict(size=5,enh='Boons of Deimos') for i in range(count)}))
 roster=purgators(3)
 assert [u['total']-u['base'] for u in roster['units'] if 'enhancement' in u]==[20]*3
 try:purgators(4)
 except ValueError as err:assert 'duplicate enhancement' in str(err)
 else:raise AssertionError('Accepted four copies of an upgrade')
 try:
  plan(dict(army='AC',limit=2000,detachments=['Might of the Moritoi'],
            edits={f'{i}-1':dict(size=1,enh='Memento Moritoi (one per army)') for i in (1557,1479)}))
 except ValueError as err:assert 'duplicate enhancement' in str(err)
 else:raise AssertionError('Accepted two copies of a one-per-army upgrade')

if __name__=='__main__':
 test_upgrade_costs()
 test_bearers()
 test_library_bearers()
 print('Enhancement bearer and upgrade checks passed')
