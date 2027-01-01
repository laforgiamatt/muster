"""Test the Pages artifact in a phone viewport before publishing."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch()
    page = b.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
    page.on('pageerror', lambda exc: print('Browser error',exc))
    page.on('console', lambda msg: print(msg.text[:200]) if msg.type=='error' else None)
    page.goto('http://127.0.0.1:8090/')
    page.tap('#guideOpen')
    page.wait_for_function("document.querySelector('#guideSheet img')?.naturalWidth > 0")
    page.tap('#guideClose')
    page.wait_for_function("valid",timeout=120000)
    assert page.evaluate('document.body.scrollWidth<=390')
    for faction in ['GK','TS','CSM','QT','AC']:
        page.select_option('#army',faction)
        page.wait_for_function("valid && current.faction_id === document.querySelector('#army').value")
    with page.expect_download(timeout=180000) as pdf:
        page.tap('#download')
    assert pdf.value.path().read_bytes().startswith(b'%PDF-')
    with page.expect_download(timeout=180000) as sheets:
        page.tap('#datasheets')
    assert sheets.value.suggested_filename.endswith('Datasheets.pdf')
    assert sheets.value.path().read_bytes().startswith(b'%PDF-')
    assert sheets.value.path().stat().st_size < pdf.value.path().stat().st_size
    page.tap('#manualMode')
    for i, points in [(2518,165),(1453,345),(1453,525),(1446,805)]:
        page.select_option('#pickUnit',str(i))
        page.tap('#addUnit')
        page.wait_for_function(f'valid && current.points === {points}')
    assert page.input_value('#lordChoice')=='1446-1' and page.is_disabled('#lordChoice')
    assert page.evaluate('document.body.scrollWidth<=390')
    page.get_by_role('button',name='Game history',exact=True).tap()
    page.tap('#record')
    assert 'Trajann Valoris (Warlord)' in page.input_value('#pieces0')
    page.fill('#force1','Test army')
    page.fill('#pieces1','5 models')
    page.tap('#saveGame')
    page.wait_for_selector('#matches summary')
    page.reload()
    page.get_by_role('button',name='Game history',exact=True).tap()
    assert 'Test army' in page.inner_text('#matches')
    b.close()
