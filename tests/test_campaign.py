import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 for dev in ['Pixel 5','iPhone SE','Desktop Chrome','Desktop Safari']:
  b=pw.chromium.launch(executable_path='/usr/bin/chromium') if dev in ['Pixel 5','Desktop Chrome'] else pw.webkit.launch()
  t=b.new_page(**pw.devices[dev],service_workers='block')
  t.set_default_timeout(35000)
  t.on('pageerror',lambda e:print(str(e)))
  t.route('**/usage',lambda r:r.abort())
  t.goto('http://127.0.0.1:'+sys.argv[1]+'/')
  t.wait_for_function('db&&army')
  if t.is_visible('#guestContinue'):t.click('#guestContinue')
  def open_register():
   if not t.is_visible('#sampleCampaign'):t.click('#moreTools')
   t.click('#sampleCampaign')
   t.click('#toll summary')
   t.wait_for_function("document.querySelector('#toll img').naturalWidth>0")
   assert t.evaluate("$('toll').scrollWidth<=$('toll').clientWidth+2")
  open_register()
  assert '0 / 3' in t.inner_text('#tollTotal')
  t.evaluate("localStorage.setItem('muster.keep','sample')")
  for i,x in enumerate([65,11,65,1,0,2,70,2,5,0,0,0]):
   t.locator('#toll input').nth(i).fill(str(x))
  assert 'Imperium wins on Echo leads' in t.inner_text('#tollTotal')
  t.locator('#toll textarea').first.fill('<b>Battle</b>')
  t.reload()
  t.wait_for_function('db&&army')
  if t.is_visible('#guestContinue'):t.click('#guestContinue')
  open_register()
  assert t.locator('#toll textarea').first.input_value()=='<b>Battle</b>'
  assert 'Imperium wins on Echo leads' in t.inner_text('#tollTotal')
  t.locator('#toll input').nth(1).fill('12')
  assert '2 / 3' in t.inner_text('#tollTotal')
  t.locator('#toll input').nth(1).fill('1')
  assert 'Campaign draw' in t.inner_text('#tollTotal')
  t.once('dialog',lambda d:d.accept())
  t.click('#tollReset')
  assert '0 / 3' in t.inner_text('#tollTotal')
  assert t.evaluate("localStorage.getItem('muster.keep')")=='sample'
  print(dev,'passed')
  b.close()
