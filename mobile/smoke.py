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
    b.close()
