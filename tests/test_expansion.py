"""Five faction expansion, core 19–25 and current points table regression cases."""
from pathlib import Path
import sys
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
    assert exact('AC',{2520:1,4252:4,2524:1})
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

if __name__=='__main__':test_expansion()
