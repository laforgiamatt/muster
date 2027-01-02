"""New army restrictions, official leader corrections and paid equipment."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import app

for leader,unit in ((583,587),(1346,1154),(2707,1154)):
    assert app.sid(unit) in app.card(leader)['leaders']
for i,cost in ((614,20),(859,15),(118,50),(1183,35),(2568,10),(2722,10),(4185,15)):
    assert max(k[2] for k in app.gear(i,min(app.rates(i,1)),app.card(i)))==cost
for f in ['AE','SM','QI']:
    pool={str(i):min(app.rates(i,1)) for i in app.stock[f][3]}
    for limit in [1000,2000]:
        args=dict(army=f,owned=pool,limit=limit,auto=False)
        roster=app.plan(args)
        edits={u['slot']:dict(size=u['models'],kit=u['kit']) for u in roster['units']}
        exact=app.plan(dict(args,manual=True,edits=edits))
        assert 0<roster['points']==exact['points']<=limit
        assert len(roster['coverOptions'])==5
        assert all(int(u['sheet_id']) not in app.library['armies'][f]['legends'] for u in roster['units'])
    if f=='SM':
        assert len({app.chapter(int(u['sheet_id'])) for u in roster['units']}-{None})<=1
    if f=='AE':
        try:app.plan(dict(args,pins=[3914]))
        except ValueError:pass
        else:raise AssertionError('Ynnari without Devoted')
        r=app.plan(dict(args,pins=[3914],detachments=['Devoted of Ynnead']))
        assert next(int(u['sheet_id']) for u in r['units'] if u['id']==r['warlord']) in (2542,2544)
print('New army and equipment checks passed')

for points,unlimited in [(2500,False),(10000,False),(0,True)]:
    opts=dict(army='AE',owned={'631':1,'582':1},auto=False,limit=points,unlimited=unlimited)
    auto=app.plan(dict(opts,pins=[631]))
    exact=app.plan(dict(opts,manual=True,edits={'582-1':dict(size=1),'631-1':dict(size=1)}))
    assert auto['points']==exact['points']>2100 and exact['format']=='Custom'
    assert 'inf ' not in str(exact)
print('Custom points and unlimited Titan lists passed')
for faction in app.stock:
    sources=app.checks.relevant({'items':[{'name':n} for n in app.checks.manifest]},faction,False)
    assert sources and (faction!='SM' or not any('Chaos Space Marines' in s['name'] for s in sources))
