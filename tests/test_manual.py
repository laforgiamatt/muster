"""Run from the project root with python tests/test_manual.py."""
import runpy
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import app
from fixture_models import plan

for faction,first,second,mandatory in [
    ('GK',374,380,False),('AC',1446,2518,True),('CSM',924,929,True),
    ('TS',1031,1032,True),('QT',1660,2567,False)]:
    edits={f'{i}-1':dict(size=1) for i in (first,second)}
    x=dict(army=faction,limit=2000,manual=True,edits=edits,warlordSlot=f'{second}-1')
    r=plan(x)
    assert {u['slot'] for u in r['units']}==set(edits)
    assert r['warlordRequired']==mandatory
    assert next(u['slot'] for u in r['units'] if u['id']==r['warlord'])==f'{first if mandatory else second}-1'
    assert r['points']==sum(app.rates(i,1)[1] for i in (first,second))
    if faction=='CSM':
        assert '1660-1' not in plan(dict(x,ally=1660))['warlordOptions']
    try:
        plan(dict(x,limit=100))
        raise AssertionError('over budget')
    except ValueError:
        pass
    print(faction,'OK')

assert app.warlord_rule(dict(rules=[dict(description='This model '+s+' be your Warlord.') for s in ['must','cannot']]))=='barred'
bot=runpy.run_path('.github/scripts/new_units.py')
source=(app.E/'references/model-library-11.json').read_text()
old=bot['stock'](source)
new=bot['stock'](source.replace('1446,','1446,999999,',1))
units=bot['additions'](old,new,app.db['cards'],'New unit: Trajann Valoris\nNew unit: Example Squad\n<!--\nNew unit: Ignore\n-->')
assert set(units.values())=={'Datasheet 999999','Example Squad'}
body=bot['extend']('',units).replace('[ ]','[x]')
assert bot['extend'](body,units)==body
assert not bot['additions'](old,old,app.db['cards'],'')
print('intake OK')

# A promotion already in use must survive adding earlier-sorted War Dogs.
dogs={s:dict(size=1) for s in ['2564-1','2564-2','2566-1','2566-2']}
for new in (False,True):
    if new:
        dogs['2562-1']=dict(size=1)
    r=plan(dict(army='QT',manual=True,limit=2000,edits=dogs,
                    warlordSlot='2566-1',detachments=['Houndpack Lance']))
    assert len(r['warlordOptions'])==3
    assert next(u for u in r['units'] if u['id']==r['warlord'])['slot']=='2566-1'

def warlord_keywords(u):
    return [a for a in u['card']['keywords'] if a.get('keyword')=='Warlord']

r=plan(dict(army='CSM',limit=1000,manual=True,warlordSlot='929-2',
                edits={'929-1':dict(size=1),'929-2':dict(size=1)}))
first,second=app.resolve(r,app.db)[0]['units']
assert not warlord_keywords(first) and len(warlord_keywords(second))==1
assert not warlord_keywords(dict(card=app.card(929)))
bags=app.tabletop.export(r,app.db,app.resolve)['ObjectStates'][0]['ContainedObjects']
assert 'Warlord • #2 Chaos Lord' in bags[0]['Description']
for bag in bags[1:3]:
    assert ['Warlord' in obj['Nickname'] for obj in bag['ContainedObjects']]==[False,True]

for i,size,model in [(936,3,'DARK APOSTLE ONLY'),(928,2,'FABIUS BILE ONLY')]:
    r=plan(dict(army='CSM',manual=True,limit=1000,edits={f'{i}-1':dict(size=size)}))
    assert warlord_keywords(app.resolve(r,app.db)[0]['units'][0])[0]['model']==model
assert len(bot['additions'](old,old,app.db['cards'],'New unit: First\r\nNew unit: Second\r\n'))==2
assert app.copy_cap(2566,1000,{'Houndpack Lance'})==4
assert app.copy_cap(1453,1000,set())==2
print('Promotion, keyword scope, export and CRLF tests passed')

from manual import plan_art
from voices import write_voices
from pathlib import Path
from copy import deepcopy
variants=__import__('json').loads((app.ROOT/'engine/assets/variants.json').read_text())
original=__import__("json").loads(Path(__file__).with_name("original-models.json").read_text())
for faction,(_,_,_,units) in app.stock.items():
    if faction=="DRU":
        assert not app.extra_covers(faction)
        continue
    for i in units:
        if str(i) not in original.get(faction,{}) and not app.arts.get(app.sid(i)):continue
        assets=[app.arts[app.sid(i)],*variants[app.sid(i)]]
        assert len({(q['asset'],q['cell']) for q in assets})==5
        assert all(((app.ROOT/'engine/assets')/q['asset']).is_file() for q in assets)
    raw=plan(dict(army=faction,limit=2000))
    r=app.resolve(raw,app.db)[0]
    plan_art(raw,r,app.ROOT)
    covers=raw['coverOptions']
    assert len({(a['asset'],a.get('cell',0)) for a in covers})==5
    assert covers[1:]==app.extra_covers(faction)
    assert all((app.E/'assets'/a['asset']).is_file() for a in covers)
    chosen=r['cover']
    assert chosen in covers and 'coverOptions' not in r
    plan_art(r,r,app.ROOT)
    assert r['cover']==chosen
    write_voices(r)
    assert all('—' not in u['voice'] or u['voice'].split('—')[-1].strip() in [v['name'] for v in r['units']] for u in r['units'])
    assert len({(u['art']['asset'],u['art']['cell']) for u in r['units']})==len(r['units'])
print('All five factions have illustrated units and roster-specific speakers')
