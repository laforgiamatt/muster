"""Run 'python scripts/selftest.py' to exercise the example rosters and PDF round trip."""
from copy import deepcopy
import json, sys, tempfile, subprocess
from pathlib import Path
from muster import check
from proof import inspect
base=Path(__file__).resolve().parents[1]
def reject(a):
    try:check(a)
    except ValueError:return
    raise AssertionError('Invalid fixture accepted')
with tempfile.TemporaryDirectory() as tmp:
    for name,count in [('ac',4),('gk',5),('bl',7),('ts',6)]:
        file=base/'examples'/(name+'.json')
        r=json.loads(file.read_text(encoding='utf8'))
        assert check(r)['formations']==count
        path=Path(tmp)/(name+'.pdf')
        subprocess.run([sys.executable,str(base/'scripts/starter.py'),str(file),str(path)],check=True)
        assert not inspect(path)
        for field,value in [('points',r['points']+1),('edition',10),('models',0)]:
            b=deepcopy(r);b[field]=value;reject(b)
        if name=='gk':
            a=deepcopy(r);a.update(format='Incursion',points=980,models=27);a['units'].pop()
            assert check(a)['dp']==3
            a['detachments']=[dict(name='Test A',dp=2),dict(name='Test B',dp=1)]
            reject(a)
        if name=='bl':
            a=deepcopy(r);a['warlord']='9';reject(a)
        if name=='ac':
            a=deepcopy(r);a['units'][4]['enhancement']=a['units'][3]['enhancement'];a['points']+=30
            reject(a)
print('Examples, exclusions, DP exception and PDF inspection passed.')

output=subprocess.check_output([sys.executable,str(base/'scripts/lookup.py'),'Warp Rift Firepower','--army','bl'],text=True)
assert 'Obliterators' in output and 'in your Shooting phase' in output and 'Thousand Sons /' not in output
print('Rule lookup passed.')

for army,phrase,expected in [('ts','Cabal of Sorcerers','seven casters'),('bl','Super-heavy Walker','inactive under 22.02')]:
    result=subprocess.check_output([sys.executable,str(base/'scripts/lookup.py'),phrase,'--army',army],text=True)
    assert any(expected in line for line in result.splitlines() if ' / ' in line and '|' in line)
print('Reviewed rulings passed.')

from manual import build
from roster import read,resolve,parse,load,match
from audit import audit
import fitz
db=load(); examples=base/'examples'
def must_fail(f):
    try:f()
    except (KeyError,ValueError):return
    raise AssertionError('Unexpected acceptance of invalid input')
raw=read(examples/'necrons.txt',db)
data,ds,calc,choices,warnings=resolve(raw,db)
assert not warnings and (calc['points'],calc['models'],calc['dp'])==(275,19,3)
assert len(data['units'])==4
must_fail(lambda:parse('10th edition\n'+(examples/'necrons.txt').read_text(),db))
must_fail(lambda:match(dict(name='Overlord'),'GK',db))
must_fail(lambda:match(dict(name='Unknown new sheet'),'NEC',db))
bad=deepcopy(raw);bad['units'][0].update(sheet_id=data['units'][1]['card']['id'])
must_fail(lambda:resolve(bad,db))
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)
    must_fail(lambda:build(raw,db,examples,dest/'unready.pdf'))
    for k in ['gk','ac','bl','ts','nec']:
        src=examples/(k+'.json')
        raw=read(src,db);pdf=dest/(k+'.pdf')
        b=build(raw,db,examples,pdf)
        audit(pdf,len(raw['units']))
        with fitz.open(pdf) as f:
            text=' '.join(' '.join(p.get_text().split()) for p in f)
            assert 'ART PROOF' not in text
            assert ('The Salt Meridian' in text)==(k=='nec')
            assert ('Cabal of Sorcerers' in text)==(k=='ts')
            assert ('Knight Desecrator' in text)==(k=='bl')
            assert ('Gate of Infinity' in text)==(k=='gk')
            assert ('Trajann Valoris' in text)==(k=='ac')
            assert 'The Thirteenth Toll alone' not in text
            if k=='nec':
                assert 'Voidscythe' not in text
                assert 'Gauss reaper' not in text
            assert len([p for p in b.pages if p.dest.startswith('primary')])==5
            for p in b.pages:
                if p.dest=='cover':continue
                for obj in p.items:
                    if obj[0]=='para':assert obj[3]+obj[4]<746,(p.dest,obj[3],obj[4])
print('All five complete examples, dossier coverage, controls, chapter boundaries and import tests passed.')
