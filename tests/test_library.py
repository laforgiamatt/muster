"""Run both planners and exports on synthetic inventory, never on a user's collection."""
import json
import re
from pathlib import Path
import sys
import tempfile
import zipfile

import fitz

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'scripts')]
import app
import official


def audit():
    models=json.loads((ROOT/'dist/models.json').read_text())
    assert set(models)==set(app.stock)
    covered=[i for ids,_ in official.sources().values() for i in ids]
    assert sorted(covered)==sorted(i for *_,units in app.stock.values() for i in units)
    with zipfile.ZipFile(ROOT/'dist/engine.zip') as mobile:
        for filename in ('model-library-11.json','catalog.json'):
            name='engine/references/'+filename
            assert mobile.read(name)==(app.ROOT/name).read_bytes()
    for f,(name,_,_,units) in app.stock.items():
        assert re.fullmatch(r'[A-Z][A-Za-z0-9]{0,11}', f) and 0<len(units)<=1000
        for label in [name,*models[f]['units'].values()]:
            assert len(label)<=150 and label[0].isalnum() and re.fullmatch(r"[\w ’'.,:()&+–—‑/\-]+", label) and '_' not in label, label
        assert models[f]==dict(name=name,units={str(i):app.card(i)['name'] for i in units})
        owned={}
        for i in units:
            c=app.card(i)
            assert all(c.get(k) for k in ('rules','profiles','prices','keywords','composition','loadout','weapons')), (name,i)
            assert 1<=i<=999999 and all(app.rates(i,j) for j in range(1,7)), (name,i)
            owned[str(i)]=min(app.rates(i,1))
            for size in app.rates(i,1):
                for k,(_,_,price) in enumerate(app.gear(i,size,c)):
                    assert app.equip(dict(models=size,base=0),c,k)==price>=0,(name,i,k)
            if 'dedicated transport' in app.flags(i):
                assert i in app.orders.RHINOS or i in app.RAID_BOATS, (name,i,'add passenger validation')
            if app.sid(i) in app.arts:
                art=app.arts[app.sid(i)]['asset']
                assert (ROOT/'dist'/art).is_file() and (ROOT/'dist'/(art+'.webp')).is_file(),art
        remaining=set(units)
        with tempfile.TemporaryDirectory() as temp:
            while remaining:
                pin=min(remaining)
                args=dict(army=f,owned=owned,shared=False,limit=2000,auto=False)
                auto=app.plan(dict(args,pins=[pin]))
                edits={u['slot']:dict(size=u['models'],kit=u['kit']) for u in auto['units']}
                exact=app.plan(dict(args,manual=True,edits=edits))
                assert {u['slot'] for u in exact['units']}==set(edits)
                assert exact['points']==auto['points']<=2000
                assert app.tabletop.export(exact,app.db,app.resolve)['ObjectStates']
                used={int(u['sheet_id']) for u in exact['units']}
                assert pin in used and used<=units.keys()
                for u in exact['units']:
                    if 'dedicated transport' in app.flags(int(u['sheet_id'])):assert u.get('passengers')
                path=Path(temp)/'test.pdf'
                for mode,roster in [('manual',auto),('detailed',exact),('compact',exact)]:
                    app.build(dict(roster,compact=mode=='compact'),app.db,app.ROOT,path,True,datasheets=mode!='manual')
                    with fitz.open(path) as doc:
                        assert len(doc)>=len(edits)
                        if mode=='compact':assert len(doc)==len(edits)
                        if mode=='manual':assert any(list(p.widgets()) for p in doc)
                remaining-=used
        print(name,len(units),'entries covered')


if __name__=='__main__':
    audit()
