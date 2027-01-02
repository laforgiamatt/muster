"""Check each available army, repeated units, and the allied Knight."""
import tempfile
from pathlib import Path
import fitz
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import app
from fixture_models import plan

def test_datasheets():
    with tempfile.TemporaryDirectory() as folder:
        for army in app.stock:
            opts = dict(army=army,limit=2000)
            if army == 'CSM':
                opts.update(ally=1660)
            roster=plan(opts)
            pdf=Path(folder)/f'{army}.pdf'
            app.build(roster,app.db,app.ROOT,pdf,draft=True,datasheets=True)
            with fitz.open(pdf) as doc:
                text=''.join(p.get_text() for p in doc)
                names=[title.split('   ',1)[1] for _,title,_ in doc.get_toc() if '   /   ' not in title]
                assert names==[u['name'] for u in roster['units']], names
                assert text.count('ROSTER EQUIPMENT')==len(names)
                assert 'ORDERS FOR THIS UNIT' not in text
                assert 'Open unit register' not in text
                assert 'datasheets' in doc.metadata['title']
                assert all('UNIT FILES' in p.get_text() for p in doc)
                assert all(not list(p.widgets()) for p in doc)
                print(army, len(names),'units',len(doc),'pages')
if __name__=='__main__':
    test_datasheets()
