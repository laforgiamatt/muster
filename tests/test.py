import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from app import *
from fixture_models import plan, COUNTS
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
