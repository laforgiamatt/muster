"""Explicit inventory for historical roster and PDF regression cases."""
import json
from pathlib import Path
import app

COUNTS = json.loads(Path(__file__).with_name('original-models.json').read_text())

COUNTS['DRU']=dict.fromkeys(map(str,app.stock['DRU'][3]),0)|{str(i):n for i,n in [(634,1),(641,1),(644,20),(656,2),(657,1),(646,10),(665,2),(650,10),(662,5),(663,2),(4164,12),(4158,1)]}

def plan(x):
    return app.plan(dict(x, owned={**COUNTS[x['army']], **x.get('owned', {})},
                         knights={**COUNTS['QT'], **x.get('knights', {})}))

# Small, independent test collections for the three later factions.
COUNTS['AE']={'582':1,'589':20,'2542':1,'593':10}
COUNTS['SM']={'73':1,'1157':20,'1183':10}
COUNTS['QI']={'855':1,'1482':3}
