"""Offline-in-browser counterpart of the Muster HTTP routes."""
import json
from pathlib import Path
import app

def sources(*args):
    return dict(offline=True,date="30 Dec 2026 snapshot", items=[
        dict(name=name,url=row[0],status="Snapshot only • open source to verify")
        for name,row in app.checks.manifest.items()])

app.checks.check = sources

prepared=None

def handle(route, payload):
    global prepared
    if route == "/gallery":
        return json.dumps(app.gallery())
    if route == "/data":
        return json.dumps(app.collection_data())
    if route in ('/pdf','/datasheets') and prepared and prepared[0]==payload:
        roster=prepared[1]
        prepared=None
    else:
        roster=app.plan(json.loads(payload))
    if route=='/prepare':
        from manual import plan_art
        plan_art(roster,roster,app.ROOT)
        prepared=(payload,roster)
        return json.dumps(sorted({a['asset'] for a in [roster.get('cover'),*[v.get('art') for v in roster['units']]] if a}))
    if route == "/plan":
        return json.dumps(roster)
    if route == "/tts":
        return json.dumps(app.tabletop.export(roster,app.db,app.resolve))
    if route not in ("/pdf","/datasheets"):
        raise ValueError("Unknown request")
    app.add_checks(roster)
    path=Path("/tmp/manual.pdf")
    try:
        app.build(roster,app.db,app.ROOT,path,draft=True,datasheets=route=="/datasheets")
        return path.read_bytes()
    finally:
        path.unlink(missing_ok=True)
