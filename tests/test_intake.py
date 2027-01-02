import runpy
from pathlib import Path

extend=runpy.run_path(str(Path(__file__).resolve().parents[1]/'.github/scripts/new_units.py'))['extend']
for count in (1,237,2000):
    entries={str(i):'Datasheet '+str(i) for i in range(count)}
    body=extend('Prior notes',entries)
    assert body.startswith('Prior notes') and len(body)<65536
    assert extend(body,entries)==body
    if count<=237:assert body.count('<!-- unit-')==count
print('Bulk submission checklists fit, keep notes and deduplicate')
