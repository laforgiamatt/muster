"""Exercise each faction with a detachment. Deliberately minimal layout fixtures, not legal roster examples."""
from manual import *
from roster import parse
import tempfile
def run():
    db=load()
    with tempfile.TemporaryDirectory() as temp:
        base=Path(temp);passed=[];failed=[]
        for fid,faction in db['factions'].items():
            ds=[d for d in db['detachments'].values() if d['faction_id']==fid and int(d['dp'])<=3]
            if not ds:continue
            try:
                candidates=[c for c in db['cards'].values() if c['faction_id']==fid and any(key(k.get('keyword'))=='character' for k in c.get('keywords',[])) and c.get('profiles') and c.get('prices') and c.get('is_support')!='true']
                unit,price=next((c,z['cost']) for c in candidates for z in c['prices'] if z.get('cost','').isdigit() and z.get('description')=='1 model' and 0<int(z['cost'])<=2000)
                d=ds[0];p=base/(fid+'.pdf')
                t='Sample ('+price+' points)\n'+faction['name']+'\n'+d['name']+' ('+d['dp']+' Detachment Points)\nStrike Force (2000 points)\nCHARACTERS\n'+unit['name']+' ('+price+' points)\n • Warlord'
                r=parse(t,db)
                assert r['faction_id']==fid and r['units'][0]['name']==unit['name']
                b=build(r,db,base,p,draft=True)
                assert all(x in b.nums for x in ['u1','army','orders','missions','score'])
                passed.append(fid)
            except Exception as e:
                failed.append((fid,str(e)))
        print('Layout samples passed',len(passed),passed)
        if failed:raise ValueError(failed)
if __name__=='__main__':run()
