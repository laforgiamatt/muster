from app import *
import fitz
for f in stock:
 for limit in (1000,2000):
  r=plan(dict(army=f,limit=limit))
  try:
   with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'test.pdf';build(r,db,ROOT,p,True)
    with fitz.open(p) as doc:
     assert not any('ART PROOF' in q.get_text() for q in doc)
     assert sum(len(list(q.widgets())) for q in doc)>100
  except Exception:raise
