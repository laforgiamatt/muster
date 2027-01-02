"""Explicit inventory for historical roster and PDF regression cases."""
import json
from pathlib import Path
import app

COUNTS = json.loads(Path(__file__).with_name('original-models.json').read_text())

def plan(x):
    return app.plan(dict(x, owned={**COUNTS[x['army']], **x.get('owned', {})},
                         knights={**COUNTS['QT'], **x.get('knights', {})}))
