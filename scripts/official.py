"""Read public English tables and compare them with the active Muster library."""
import hashlib
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
import app

SOURCES = app.checks.manifest
BASE = SOURCES['Official points'][0]
VERSION = 'v1.7'
PRICE = re.compile(r'(\d[\d,]*) pts?$', re.I)


def key(s):
    k=re.sub('[^a-z0-9]', '', s.lower())
    return 'vyper' if k=='vypers' else k


def cost(s):
    match = PRICE.search(s)
    return int(match[1].replace(',', '')) if match else None


def enh_key(name):
    value = key(re.sub(r'^the |\s*\((?:upgrade|aura|psychic|one per army)\)', '', name.split(' • ')[0], flags=re.I))
    return 'panoplyofthecursedknight' if value=='panoplyofthecursedknights' else value


def tables(lines):
    """Keep each price scoped to its faction, datasheet, repeat tier or detachment."""
    lines = [x for x in lines if not x.startswith('LEADER:')]
    units, dets = {}, {}
    unit = None
    for j, line in enumerate(lines):
        if re.fullmatch(r'YOUR .*COSTS?', line):
            tier = re.match(r'YOUR (\d+)', line)
            first = int(tier[1]) if tier else 1
            if first == 1:
                name = key(lines[j-1])
                if name in units:
                    raise ValueError('Repeated unit heading '+name)
                unit = units[name] = dict(tiers={}, gear={}, leaders=set())
            sizes = unit['tiers'][first] = {}
            k = j+1
            while k+1 < len(lines) and re.fullmatch(r'\d+ models?', lines[k]) and cost(lines[k+1]) is not None:
                sizes[int(lines[k].split()[0])] = cost(lines[k+1])
                k += 2
        elif unit and line in ('LEADER','SUPPORT'):
            unit['leaders'] = {key(v) for v in lines[j+1].split(',')}
        elif unit and line == 'WARGEAR OPTIONS':
            k = j+1
            while k+1 < len(lines) and cost(lines[k+1]) is not None:
                unit['gear'][key(lines[k])] = cost(lines[k+1])
                k += 2
        elif re.match(r'^\d+\s*DP\b', line):
            k = j+1
            options = set()
            while k < min(j+9,len(lines)) and lines[k] != 'ENHANCEMENTS':
                if lines[k] in ('PRIORITY ASSETS','PURGE THE FOE','RECONNAISSANCE','TAKE AND HOLD','DISRUPTION'):
                    options.add(key(lines[k]))
                k += 1
            marks = {}
            k += 1
            while k+1 < len(lines) and cost(lines[k+1]) is not None:
                marks[enh_key(lines[k])] = cost(lines[k+1])
                k += 2
            dets[key(lines[j-1])] = (int(line[0]), options, marks)
    if not units:
        raise ValueError('No price rows parsed')
    return units, dets


def compare(lines, ids, detachments):
    units, dets = tables(lines)
    changes, gaps = [], []
    version = next((s for s in lines[:30] if re.fullmatch(r'v[\d.]+',s)), None)
    if not version:
        gaps.append('No publication version')
    elif version != VERSION:
        changes.append(f'Edition of price table {VERSION} → {version}')
    names = {key(app.card(i)['name']) for i in ids}
    for i in ids:
        c = app.card(i)
        name = c['name']
        row = units.get(key(name))
        if not row or not row['tiers'].get(1) or not all(row['tiers'].values()):
            gaps.append(name+' missing or unreadable')
            continue
        tiers = row['tiers']
        for n in range(1,7):
            official = tiers[max(t for t in tiers if t <= n)]
            local = app.rates(i,n)
            # The official Voidscarred price table names endpoints only.
            if i in (4169,2532) and set(official)=={5,10}:
                local = {k:v for k,v in local.items() if k in (5,10)}
            if local != official:
                changes.append(f'{name} copy {n}, models and points {local} → {official}')
                break
        gear = {key(p['description']):int(p['cost']) for p in c['prices'] if p['description'].lower().startswith('per ')}
        if gear != row['gear']:
            changes.append(f'{name} equipment {gear} → {row["gear"]}')
        local = {key(app.card(int(x))['name']) for x in c.get('leaders',[])}
        actual = row['leaders'] & names
        if local & names != actual:
            changes.append(f'{name} bodyguards {sorted(local & names)} → {sorted(actual)}')
    for d in detachments:
        name = d['name']
        record = dets.get(key(name))
        if not record or not record[1] or not record[2]:
            gaps.append(name+' detachment missing or unreadable')
            continue
        dp, choices, marks = record
        local = {key(x) for x in d['force_disposition'].split(',')}
        if int(d['dp']) != dp or local != choices:
            changes.append(f'{name} {d["dp"]} DP {sorted(local)} → {dp} DP {sorted(choices)}')
        expected = {enh_key(e['name']):int(e['cost']) for e in d['enhancements']}
        for e in sorted(set(expected)|set(marks)):
            if expected.get(e) != marks.get(e):
                changes.append(f'{name} / {e} {expected.get(e)} → {marks.get(e)}')
    return changes, gaps


def sources():
    pages = {}
    for f,(name,_,_,ids) in app.stock.items():
        army = app.library['armies'][f]
        source = army.get('officialName', name)
        pages.setdefault(source, ([], []))[1].extend(app.orders.menu(app.db,f))
        for i in ids:
            override = army.get('alliedSources',{}).get(app.card(i)['source_id'],source)
            pages.setdefault(override, ([], []))[0].append(i)
    return pages


def document_checks(page):
    page.goto(SOURCES['Official downloads'][0],wait_until='domcontentloaded')
    links = page.locator('a[href*=".pdf"]')
    page.wait_for_function("""() => document.querySelectorAll('a[href*=".pdf"]').length >= 10""")
    docs = {key(label):url for label,url in links.evaluate_all('els=>els.map(e=>[e.textContent,e.href])')}
    changes, gaps = [], []
    expected = {name.removeprefix('Official '):pair for name,pair in SOURCES.items()
                if name.startswith('Official ') and pair[0].endswith('.pdf')}
    expected['Faction Pack: Drukhari'] = expected.pop('Drukhari faction pack 1.3')
    expected['Faction Pack: Aeldari'] = ('https://assets.warhammer-community.com/eng_09-12_warhammer_40000_faction_pack_aeldari-zpmzj7sm3z-unipcf0jh5.pdf',
                                       'f58f57058bc5d94542f32113b5139dbc4b213b52054b8499d5d2eb10f8cedcc8')
    for source in sources():
        title = 'Faction Pack: '+source
        if title not in expected:
            if key(title) in docs:
                changes.append(title+' available, add a reviewed baseline')
            elif source not in ('Adeptus Custodes','Space Marines'):
                gaps.append(title+' has no baseline')
    for title,(url,digest) in expected.items():
        if key(title) not in docs:
            gaps.append(title+' missing from downloads')
        elif docs[key(title)] != url:
            changes.append(title+' has a replacement link on the official downloads page')
        else:
            result = app.checks.probe((title if title.startswith('Official') else 'Official '+title,(url,digest)))
            if result['status'].startswith('File changed'):
                changes.append(title+' file changed')
            elif result['status'] != 'Matches saved file':
                gaps.append(title+' '+result['status'])
    return changes, gaps


def read(page, name):
    slug = re.sub('[^a-z0-9-]', '', name.lower().replace(' ','-'))
    page.goto(BASE+'/'+slug,wait_until='domcontentloaded')
    page.wait_for_function("() => document.body.innerText.includes('YOUR ')")
    switch = page.locator('[role=switch]').first
    if switch.count() and switch.get_attribute('aria-checked') != 'true':
        switch.evaluate('s=>s.click()')
        page.wait_for_function("() => document.querySelector('[role=switch]')?.getAttribute('aria-checked')==='true'")
        page.wait_for_timeout(800)
    lines = [x.strip() for x in page.locator('body').inner_text().splitlines()
             if x.strip() not in ('','▲','▼','▲▼')]
    if key(name) not in map(key,lines[:30]):
        raise ValueError('Unexpected faction')
    return lines


def sync_check():
    """Compare public IDs and names only, never account or group records."""
    expected = {f:dict(name=name,units={str(i):app.card(i)['name'] for i in ids})
                for f,(name,_,_,ids) in app.stock.items()}
    changes, gaps = [], []
    for label, url in [('Pages','https://laforgiamatt.github.io/muster/models.json'),
                       ('Accounts','https://muster-battle-log.aquatickite129.chatgpt.site/models.json')]:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'Cache-Control':'no-cache'}),timeout=15) as response:
                live = json.loads(response.read(500001))
            if live != expected:
                changes.append(label+' library differs from the active IDs or names')
        except (ValueError, OSError):
            gaps.append(label+' metadata unavailable')
    return changes, gaps


def check_source(browser, name, ids, ds):
    """Use a clean browser context after a timeout. Never retry away a price difference."""
    for attempt, delay in enumerate((0, 5, 30), start=1):
        if delay:
            time.sleep(delay)
        page = browser.new_page()
        try:
            page.set_default_timeout(35000 if attempt == 3 else 22000)
            if name == 'Public rules PDFs':
                return document_checks(page)
            return compare(read(page, name), ids, ds)
        except Exception as exc:
            print(name, 'attempt', attempt, type(exc).__name__, str(exc)[:170], flush=True)
            failure = type(exc).__name__
        finally:
            page.close()
    return [], [f'Source or parser unavailable after 3 attempts ({failure})']


def audit():
    from playwright.sync_api import sync_playwright
    results = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
        for name, (ids, ds) in {**sources(),'Public rules PDFs':([],[])}.items():
            diff, gaps = check_source(browser, name, ids, ds)
            results[name] = dict(units=len(ids), detachments=len(ds), changes=diff, unavailable=gaps)
            print(name,results[name],flush=True)
        browser.close()
    # A push can arrive before Pages has finished deploying.
    import os
    if os.environ.get('GITHUB_EVENT_NAME') in ('schedule','workflow_dispatch'):
        diff,gaps = sync_check()
        results['Published model lists'] = dict(units=0,detachments=0,changes=diff,unavailable=gaps)
    return results


if __name__ == '__main__':
    Path('audit.json').write_text(json.dumps(audit(),ensure_ascii=False))
