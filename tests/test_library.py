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
    variants=json.loads((app.E/'assets/variants.json').read_text())
    for f,(name,_,_,units) in app.stock.items():
        assert re.fullmatch(r'[A-Z][A-Za-z0-9]{0,11}', f) and 0<len(units)<=1000
        for label in [name,*models[f]['units'].values()]:
            assert len(label)<=150 and label[0].isalnum() and re.fullmatch(r"[\w ’'.,:()&+–—‑/\-]+", label) and '_' not in label, label
        assert models[f]==dict(name=name,units={str(i):app.card(i)['name'] for i in units})
        owned={}
        for i in units:
            c=app.card(i)
            assert all(c.get(k) for k in ('rules','profiles','prices','keywords','composition','loadout')), (name,i)
            assert c.get('weapons') or i in (87,2459)
            assert 1<=i<=999999 and all(app.rates(i,j) for j in range(1,7)), (name,i)
            owned[str(i)]=min(app.rates(i,1))
            for size in app.rates(i,1):
                for k,(_,_,price) in enumerate(app.gear(i,size,c)):
                    assert app.equip(dict(models=size,base=0),c,k)==price>=0,(name,i,k)
            if 'dedicated transport' in app.flags(i):
                assert i in app.orders.RHINOS or i in app.RAID_BOATS or i in app.CARRIERS, (name,i,'add passenger validation')
            if f!='DRU':
                key=app.sid(i)
                choices=[app.arts[key],*variants[key]]
                assert len(choices)==len({(c['asset'],c['cell']) for c in choices})==5
                for c in choices:
                    assert 0<=c['cell']<c['grid'][0]*c['grid'][1]
                    for suffix in ('','.webp'):
                        assert (ROOT/'dist'/(c['asset']+suffix)).is_file()
            if app.sid(i) in app.arts:
                art=app.arts[app.sid(i)]['asset']
                assert (ROOT/'dist'/art).is_file() and (ROOT/'dist'/(art+'.webp')).is_file(),art
        remaining=set(units)
        with tempfile.TemporaryDirectory() as temp:
            while remaining:
                pin=min(remaining)
                args=dict(army=f,owned=owned,shared=False,limit=2000,auto=False)
                if app.summoned(pin):args['detachments']=['Changehost of Deceit']
                # Rotate the inventory to cover uncommon and Legends sheets without
                # repeatedly exporting a full army of the same high-scoring units.
                baseline={'AC':[2518,4252],'GK':[380,381],'CSM':[929,2570,952,4191],
                          'TS':[2500,1020],'QT':[1660],'AE':[582,589,2536,2542,3918],'SM':[73,1157],'QI':[855],'DRU':[634,644,4164]}[f]
                if pin==631:
                    assert min(app.rates(pin,1).values())>2000
                    try:app.plan(dict(args,pins=[pin]))
                    except ValueError:pass
                    else:raise AssertionError('Over-budget Phantom Titan')
                    remaining.remove(pin)
                    continue
                if f=='AE' and 'ynnari' in app.flags(pin) and 'asuryani' not in app.flags(pin):args['detachments']=['Devoted of Ynnead']
                pins=[pin]
                if f!='DRU':
                    budget=1050-min(app.rates(pin,1).values())
                    for i in sorted(remaining-{pin}):
                        cost=min(app.rates(i,1).values())
                        if i in app.CARRIERS or f=='SM' and app.chapter(i) or f=='AE' and 'ynnari' in app.flags(i) and 'asuryani' not in app.flags(i):continue
                        if cost>budget or app.summoned(i) or app.support(i) or i in app.orders.RHINOS:continue
                        if len(pins)>=10:break
                        pins.append(i)
                        budget-=cost
                    args['owned']={str(i):owned[str(i)] for i in set(baseline+pins)}
                    if app.support(pin):
                        for k in app.card(pin)['leaders']:args['owned'][str(int(k))]=owned[str(int(k))]
                try:auto=app.plan(dict(args,pins=pins))
                except Exception as exc:raise AssertionError((f,pins)) from exc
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


def scenario():
    """A newly registered commander should work before artwork arrives."""
    i=999999
    key=app.sid(i)
    assert key not in app.db['cards'] and i not in app.stock['AC'][3]
    app.db['cards'][key]=dict(app.card(2518),id=key,name='Library test commander')
    app.stock['AC'][3][i]=0
    try:
        roster=app.plan(dict(army='AC',limit=500,owned={str(i):1,'1450':2},pins=[i,1450]))
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'new.pdf'
            app.build(roster,app.db,app.ROOT,path,True,datasheets=True)
            with fitz.open(path) as doc:
                text=' '.join(p.get_text() for p in doc).upper()
                assert 'LIBRARY TEST COMMANDER' in text and 'ADEPTUS CUSTODES' in text
                assert 'DRUKHARI' not in text
    finally:
        del app.db['cards'][key],app.stock['AC'][3][i]


if __name__=='__main__':
    scenario()
    audit()
