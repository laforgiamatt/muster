"""Run against the generated Pages tree, without contacting the production service."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.request import urlopen

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = 'https://laforgiamatt.github.io/muster/'
DEVICES = {'chromium': ['Pixel 5', 'Desktop Chrome'], 'webkit': ['iPhone SE', 'Desktop Safari']}


def check_files(home):
    for name, pages in [('guide.pdf', 41), ('table-kit.pdf', 5)]:
        with urlopen(home + 'campaign/' + name, timeout=20) as response:
            assert response.headers.get_content_type() == 'application/pdf'
            pdf = response.read()
        assert pdf.startswith(b'%PDF-')
        assert pdf == (ROOT / 'mobile/campaign' / name).read_bytes()
        reader = PdfReader(BytesIO(pdf))
        assert len(reader.pages) == pages
        assert all(p.mediabox.width > 0 and p.mediabox.height > 0 for p in reader.pages)


def exercise(browser, device, config, home):
    t = browser.new_page(**config, service_workers='block')
    errors = []
    t.on('pageerror', lambda error: errors.append(str(error)))
    t.route('https://**/*', lambda route: route.abort())
    t.goto(home)

    def open_register():
        t.wait_for_function("typeof sampleCampaign === 'function'")
        if t.is_visible('#guestContinue'):
            t.click('#guestContinue')
        if not t.is_visible('#sampleCampaign'):
            t.click('#moreTools')
        t.click('#sampleCampaign')
        t.click('#toll summary')
        t.wait_for_function("document.querySelector('#toll img').naturalWidth > 0")
        assert t.evaluate("$('toll').scrollWidth <= $('toll').clientWidth + 2")
        links = t.locator('#toll a').evaluate_all('links => links.map(a => a.href)')
        assert links == [PUBLIC + 'campaign/guide.pdf', PUBLIC + 'campaign/table-kit.pdf',
                         home + 'tolldial.jpg'], links
        assert t.locator('#toll img').evaluate('img => img.src') == links[-1]

    open_register()
    assert '0 / 3' in t.inner_text('#tollTotal')
    t.evaluate("localStorage.setItem('muster.keep','sample')")
    for i,x in enumerate([65,11,65,1,0,2,70,2,5,0,0,0]):
        t.locator('#toll input').nth(i).fill(str(x))
    assert 'Imperium wins on Echo leads' in t.inner_text('#tollTotal')
    t.locator('#toll textarea').first.fill('<b>Battle</b>')
    t.reload()
    open_register()
    assert t.locator('#toll textarea').first.input_value()=='<b>Battle</b>'
    assert 'Imperium wins on Echo leads' in t.inner_text('#tollTotal')
    t.locator('#toll input').nth(1).fill('12')
    assert '2 / 3' in t.inner_text('#tollTotal')
    t.locator('#toll input').nth(1).fill('1')
    assert 'Campaign draw' in t.inner_text('#tollTotal')
    t.once('dialog',lambda d:d.dismiss())
    t.click('#tollReset')
    assert 'Campaign draw' in t.inner_text('#tollTotal')
    assert t.locator('#toll textarea').first.input_value()=='<b>Battle</b>'
    t.once('dialog',lambda d:d.accept())
    t.click('#tollReset')
    assert '0 / 3' in t.inner_text('#tollTotal')
    assert t.evaluate("localStorage.getItem('muster.keep')")=='sample'
    assert not errors, errors
    t.context.close()
    print(device, 'passed')


def main():
    with TemporaryDirectory() as folder:
        Path(folder, 'muster').symlink_to(ROOT / 'dist', target_is_directory=True)
        handler = partial(SimpleHTTPRequestHandler, directory=folder)
        with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            try:
                home = f'http://127.0.0.1:{server.server_port}/muster/'
                check_files(home)
                with sync_playwright() as pw:
                    for name in [os.environ['BROWSER']] if 'BROWSER' in os.environ else DEVICES:
                        options = {}
                        if name == 'chromium' and os.getenv('CHROMIUM_PATH'):
                            options['executable_path'] = os.environ['CHROMIUM_PATH']
                        browser = getattr(pw, name).launch(**options)
                        for device in DEVICES[name]:
                            exercise(browser, device, pw.devices[device], home)
                        browser.close()
            finally:
                server.shutdown()


if __name__ == '__main__':
    main()
