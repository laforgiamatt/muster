"""Run with python tests/test_buttons.py [port] against a local Muster build."""
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

def check(browser, port, width):
    page = browser.new_page(viewport={"width":width,"height":820})
    page.set_default_timeout(6000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("window.open=()=>{throw Error('Popup blocked')}")
    page.goto(f'http://127.0.0.1:{port}/')
    page.wait_for_function("db && army")
    counts = json.loads((Path(__file__).resolve().parents[1]/'tests/original-models.json').read_text())
    page.evaluate("""counts => {
    storage=counts
    localStorage.musterV1=JSON.stringify(storage)
    selectArmy()
}""",counts)
    page.wait_for_function("valid")
    page.click('#guideOpen')
    page.wait_for_selector('#guideSheet img')
    page.locator('#guideSheet a').first.click()
    assert page.locator('#guidePages').evaluate('e=>e.selectedIndex') == 1
    page.click('#guideNext')
    page.click('#guidePrev')
    page.click('#guideZoom')
    assert page.text_content('#guideZoom') == 'Fit'
    page.click('#guideZoom')
    page.click('#guideMode')
    assert 'take the relay' in page.inner_text('#guideText').lower()
    page.click('#guideMode')
    for i in range(page.locator('#guidePages option').count()):
        page.select_option('#guidePages',index=i)
        page.wait_for_function("document.querySelector('#guideSheet img').naturalWidth===1224")
        assert not page.inner_text('#guideError')
    assert page.is_disabled('#guideNext')
    page.screenshot(path=f'/tmp/reader{width}.png')
    with page.expect_download() as d:
        page.click('#reader a[download]')
    assert d.value.path().read_bytes() == (Path(__file__).resolve().parents[1]/'src/learn.pdf').read_bytes()
    page.click('#guideClose')
    page.click('#guideOpen')
    page.keyboard.press('Escape')
    if page.is_visible('#moreTools'):
        page.click('#moreTools')
        assert page.is_visible('#extraTools')
    for button in page.locator('.tools button:visible:not(#guideOpen):not(#quit):not(#moreTools)').all():
        button.click()
        page.wait_for_selector('dialog[open]')
        print(width, button.inner_text(), page.locator('dialog[open] h2').first.inner_text())
        page.keyboard.press('Escape')
        page.wait_for_selector('dialog[open]',state='detached')
    with page.expect_download(timeout=120000) as sheets:
        page.click('#datasheets')
    assert sheets.value.suggested_filename.endswith('Datasheets.pdf')
    assert sheets.value.path().read_bytes().startswith(b'%PDF-')
    assert page.is_enabled('#download')
    assert not errors, errors
    page.close()

if __name__ == '__main__':
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        for w in (1280,390):
            check(b,sys.argv[1] if len(sys.argv)>1 else 3000,w)
        b.close()
