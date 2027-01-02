from pathlib import Path
import hashlib,sys,tempfile,io,zipfile,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'desktop'))
import refresh

def fake_archive(extra=None):
    buf=io.BytesIO()
    paths=['app.py','orders.py','checks.py','equipment.py','tabletop.py','index.html','engine/scripts/manual.py','engine/references/catalog.json','engine/references/model-library-11.json']
    with zipfile.ZipFile(buf,'w') as z:
        for p in paths+(extra or []):z.writestr(refresh.PREFIX+p,'3.99.0' if p.endswith('.html') else '')
    return buf.getvalue()

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    cache=root/'releases'
    prior=root/'saved.json'
    prior.write_text('unchanged')
    data=fake_archive()
    def fetch(url,*args):
        if 'api.github' in url:return json.dumps(dict(tag_name='v3.99.0',draft=False,prerelease=False,assets=[dict(browser_download_url='https://github.com/laforgiamatt/muster/releases/download/v3.99.0/Muster-3.99.0-Windows-x64.zip',digest='sha256:'+hashlib.sha256(data).hexdigest())]))
        return data
    for bad,digest in [(data,'bad'),(fake_archive(['engine/../../outside']),None)]:
        try:refresh.stage(bad,digest or 'sha256:'+hashlib.sha256(bad).hexdigest(),root,'3.99.0')
        except ValueError:pass
        else:raise AssertionError('Unsafe package accepted')
    selected=refresh.select(cache,root,fetch)
    assert selected==cache/'3.99.0'
    def offline(*args):raise OSError()
    assert refresh.select(cache,root,offline)==selected
    (selected/'.failed').touch()
    assert refresh.select(cache,root,offline)==root
    assert prior.read_text()=='unchanged'
    print('Desktop update integrity, failure isolation and offline fallback passed')
