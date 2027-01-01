"""Run from the project root with python test_manual.py."""
import runpy
from pathlib import Path
import app

for faction,first,second,mandatory in [
    ('GK',374,380,False),('AC',1446,2518,True),('CSM',924,929,True),
    ('TS',1031,1032,True),('QT',1660,2567,False)]:
    edits={f'{i}-1':dict(size=1) for i in (first,second)}
    x=dict(army=faction,limit=2000,manual=True,edits=edits,warlordSlot=f'{second}-1')
    r=app.plan(x)
    assert {u['slot'] for u in r['units']}==set(edits)
    assert r['warlordRequired']==mandatory
    assert next(u['slot'] for u in r['units'] if u['id']==r['warlord'])==f'{first if mandatory else second}-1'
    assert r['points']==sum(app.rates(i,1)[1] for i in (first,second))
    if faction=='CSM':
        assert '1660-1' not in app.plan(dict(x,ally=1660))['warlordOptions']
    try:
        app.plan(dict(x,limit=100))
        raise AssertionError('over budget')
    except ValueError:
        pass
    print(faction,'OK')

assert app.warlord_rule(dict(rules=[dict(description='This model '+s+' be your Warlord.') for s in ['must','cannot']]))=='barred'
bot=runpy.run_path('.github/scripts/new_units.py')
source=Path('app.py').read_text()
old=bot['stock'](source)
new=bot['stock'](source.replace('1446:1','1446:2,999999:1')+'\nraise Exception()')
units=bot['additions'](old,new,app.db['cards'],'New unit: Trajann Valoris\nNew unit: Example Squad\n<!--\nNew unit: Ignore\n-->')
assert set(units.values())=={'Datasheet 999999','Example Squad'}
body=bot['extend']('',units).replace('[ ]','[x]')
assert bot['extend'](body,units)==body
assert not bot['additions'](old,old,app.db['cards'],'')
print('intake OK')
