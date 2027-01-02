"""Five faction expansion, core 19–25 and current points table regression cases."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import app
from voices import SCENES,EXTRA

def exact(f, models, limit=1000, **kw):
    return app.plan(dict(army=f,owned={str(i):n for i,n in models.items()},manual=True,
                         limit=limit,edits={f'{i}-1':dict(size=n) for i,n in models.items()},**kw))

def reject(reason,*args,**kw):
    try:exact(*args,**kw)
    except ValueError as exc:
        assert reason.lower() in str(exc).lower(),str(exc)
        return
    raise AssertionError(args)

def test_expansion():
    # Filtering a Legends alternative must leave its standard sibling available.
    pool=dict(army='AC',owned={'2518':1,'884':1,'1461':1},limit=1000,auto=False)
    def picked(**options):
        return {int(u['sheet_id']) for u in app.plan(dict(pool,**options))['units']}
    for shared in (True,False):
        assert picked(shared=shared)=={2518,1461}
    assert picked(shared=True,pins=[884])=={2518,884}
    assert picked(shared=False,pins=[884,1461])=={2518,884,1461}
    try:picked(shared=True,pins=[884,1461])
    except ValueError as exc:assert 'share a hull' in str(exc)
    else:raise AssertionError('Two vehicles were built from one hull')
    for f,n in dict(AC=36,GK=31,CSM=85,TS=34,QT=20,DRU=46).items():
        ids=app.stock[f][3]
        assert len(ids)>=n and not any(ids.values())
        data=app.reference(f)
        assert set(data['cards'])==set(ids)
        assert len(SCENES[f])>=4 and len(EXTRA[f])>=3
        for i,c in data['cards'].items():
            assert all(q.get('name') for q in c['rules']+c['profiles'])
            assert all(int(k) in ids for k in c.get('leaders',[]))
            for line in SCENES[f]+EXTRA[f]:
                assert '{' not in line.format(unit=c['name'],speaker=c['name'])
    reject('bodyguard','AC',{2520:1})
    reject('bodyguard','CSM',{1584:1,929:1})
    r=exact('CSM',{1584:1,929:1,2570:5})
    assert len([u for u in r['units'] if u.get('joins')])==2
    reject('bodyguard','CSM',{1584:1,4190:5,2570:5})
    reject('transport','GK',{374:1,395:1,396:1,381:10})
    r=exact('GK',{380:1,395:1,396:1,381:10,383:5})
    assert all(u.get('passengers') for u in r['units'] if int(u['sheet_id']) in (395,396))
    reject('transport','AC',{2518:1,2524:1})
    assert exact('AC',{2520:1,4252:4,2524:1},detachments=['Null Maiden Vigil'])
    reject('Changehost','TS',{2500:1,4124:1})
    change=['Changehost of Deceit']
    reject('500','TS',{2500:1,4124:1,4123:1},detachments=change)
    r=exact('TS',{2500:1,4124:1,4123:1},2000,detachments=change)
    assert r['warlordOptions']==['2500-1']
    reject('Aircraft','AC',{2518:1,1680:1})
    assert app.resolve(exact('AC',{2518:1,1680:1},2000),app.db)[2]['reserve']==580
    assert app.resolve(exact('AC',{2518:1,1564:1}),app.db)[2]['reserve']==0
    for i,high in [(1447,35),(1360,30),(384,25),(398,20),(967,15),(1028,15),(1030,30),(969,30),(1658,50)]:
        kits=app.gear(i,max(app.rates(i,1)),app.card(i))
        assert kits[0][2]==0 and max(x[2] for x in kits)==high,i
    assert {i for i in app.stock['QT'][3] if 'war dog' in app.flags(i)}==app.orders.DOGS
    print('Expansion, support, passengers, allied caps, reserves, lore and paid kits passed')


def audit_regressions():
    def auto(f,counts,pins=()):
        return app.plan(dict(army=f,limit=1000,owned={str(k):n for k,n in counts.items()},pins=pins,**({'detachments':['Null Maiden Vigil']} if f=='AC' else {})))
    # A mandatory formation occupies one vehicle even with two Rhinos available.
    for pins in ([],[2520]):
        r=auto('AC',{2520:1,4252:4,2524:2},pins)
        rides=[u for u in r['units'] if u.get('passengers')]
        assert len(rides)==1 and len(rides[0]['passengers'])==2
    r=auto('CSM',{929:1,1584:1,2570:5,956:3},[1584])
    loads=[u['passengers'] for u in r['units'] if u.get('passengers')]
    assert len(loads)==2 and sorted(map(len,loads))==[1,2] and len(set(sum(loads,[])))==3
    assert next(u for u in r['units'] if u.get('support')).get('joins')
    # Two paid enhancements cannot accidentally be grouped on the same bodyguard.
    options=dict(army='CSM',manual=True,limit=1000,owned={'929':1,'1584':1,'2570':5},
                 detachments=['Veterans of the Long War'],edits={'929-1':dict(size=1,enh='Eye of Abaddon'),
                 '1584-1':dict(size=1,enh='Mark of Legend'),'2570-1':dict(size=5)})
    r=app.plan(options)
    assert sum('joins' in u for u in r['units'])==1
    assert all('target' not in e for e in options['edits'].values())
    print('Support Warlord, mandatory passengers, multiple transports and enhancement conflicts passed')

def test_campaign_armies():
    for f,core in [('AC',{2518:1,4252:min(app.rates(4252,1))}),('TS',{2500:1,1020:5}),('GK',{380:1,381:5}),('CSM',{929:1,2570:5})]:
        for limit in (1000,2000):
            pool={str(i):min(app.rates(i,1)) for i in app.stock[f][3]}
            for owned in (pool,{str(i):n for i,n in core.items()}):
                args=dict(army=f,limit=limit,owned=owned,pins=list(core),auto=False)
                roster=app.plan(args)
                assert roster['points']<=limit and set(core)<={int(u['sheet_id']) for u in roster['units']}
                replay=dict(args,pins=[],manual=True,edits={u['slot']:dict(size=u['models'],kit=u['kit']) for u in roster['units']})
                assert app.plan(json.loads(json.dumps(replay)))['points']==roster['points']

def test_imperial_armour():
    for i in (2520,2088):
        models={i:1,4252:4}
        reject('Null Maiden Vigil','AC',models)
        for manual in (True,False):
            args=dict(army='AC',owned={str(k):v for k,v in models.items()},limit=1000,
                      manual=manual,edits={f'{k}-1':dict(size=v) for k,v in models.items()} if manual else {},
                      pins=[] if manual else [i],detachments=['Null Maiden Vigil'])
            assert app.plan(args)['warlordOptions']==[f'{i}-1']
            args['detachments']=['Lions of the Emperor']
            try:app.plan(args)
            except ValueError as e:assert 'Null Maiden' in str(e)
            else:raise AssertionError('Anathema Warlord without Vigil')
    assert exact('AC',{1446:1,2520:1,4252:4},detachments=['Null Maiden Vigil'])['warlordOptions']==['1446-1']
    for i in (1098,1100):
        assert [w['A'] for w in app.card(i)['weapons'] if 'chainsword' in w['name'].lower()]==['4','12']
    assert 'frame' not in app.flags(1197)
    for i,n in [(1099,6),(1197,4),(1663,15)]:
        kits=app.gear(i,1,app.card(i))
        assert len({text for _,text,_ in kits})==n
        assert all('following' not in text for _,text,_ in kits)
    for i in (1680,1564,1197,1662,1099,1094,1095,1096,1097,1098,1100,1663):
        assert app.db['sources'][app.card(i)['source_id']]['edition']=='11'

if __name__=='__main__':
    test_imperial_armour()
    test_expansion()
    audit_regressions()
    test_campaign_armies()
