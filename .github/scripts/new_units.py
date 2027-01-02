"""Compare collection literals without importing or checking out untrusted code."""
import base64
import json
import os
from pathlib import Path
import re
import subprocess


LIBRARY='src/engine/references/model-library-11.json'


def stock(source):
    if len(source)>500000:
        raise ValueError('Unexpected library size')
    data=json.loads(source)
    return {int(i) for a in data['armies'].values() for i in a['datasheets']} | {
        int(i) for ids in data.get('pending',{}).values() for i in ids}


def key(name):
    return re.sub(r'[\W_]', '', name.casefold())


def additions(old, new, cards, text):
    known = {key(cards[str(i).zfill(9)]['name']) for i in old if str(i).zfill(9) in cards}
    units = {}
    for i in sorted(new-old):
        name = cards.get(str(i).zfill(9), {}).get('name', f'Datasheet {i}')
        units[key(name)] = name
    for name in re.findall(r'(?im)^\s*new unit:[ \t]*([^\r\n]{1,100})$', re.sub('<!--.*?-->', '', text.replace('\r\n','\n'), flags=re.S)):
        name = re.sub(r"[^\w ’'()–-]", '', name).strip()
        if key(name) and key(name) not in known:
            units.setdefault(key(name), name)
    return units


def extend(body, units):
    pending=[(k,name) for k,name in units.items() if f'<!-- unit-{k} -->' not in body]
    # Leave room for reviewer notes under the GitHub issue body limit.
    if len(body)+sum(340+len(k)+len(name) for k,name in pending)>60000:
        if not pending:return body
        header='\n\n### Bulk intake\nVerify sources, 11th Edition points and rules, weapons, attachments and Warlord eligibility. Check portrait permissions and mapping. Test both builders and both PDF layouts for each entry.\n'
        rows=''.join(f'\n- [ ] {name} <!-- unit-{k} -->' for k,name in pending)
        if len(body+header+rows)<=60000:return body+header+rows
        import hashlib
        digest=hashlib.sha256(rows.encode()).hexdigest()[:16]
        notice=f'\n\n- [ ] Review the full database diff on the linked pull request. Checklist exceeds the display limit. <!-- bulk-{digest} -->'
        if notice in body or len(body+notice)>65530:return body
        return body+notice
    for k, name in pending:
        marker = f'<!-- unit-{k} -->'
        if marker not in body:
            body += f"""

### {name} {marker}
- [ ] Verify 11th Edition source, points, sizes, stats and keywords
- [ ] Check weapons, enhancements, attachments, faction and Warlord requirements
- [ ] Supply permitted portrait, attribution and image mapping
- [ ] Test the builder, mobile view, manual and datasheet PDF"""
    return body


def api(path, payload=None):
    args = ['gh','api','repos/'+os.environ['GITHUB_REPOSITORY']+'/'+path]
    if payload:
        args += ['--method','PATCH' if path.startswith('issues/') else 'POST','--input','-']
    return json.loads(subprocess.check_output(args, input=json.dumps(payload).encode() if payload else None))


def main():
    event = json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text())
    if 'workflow_run' in event:
        run = event['workflow_run']
        if run['event'] != 'pull_request' or run['conclusion'] != 'success':
            return
        sha = run['head_sha']
        if not re.fullmatch('[0-9a-f]{40}',sha):
            raise ValueError('Invalid event SHA')
        for pr in api(f'commits/{sha}/pulls'):
            if pr['head']['sha']==sha and pr['state']=='open':
                compare(pr['number'])
    else:
        compare(int(event['inputs']['number']))


def compare(number):
    pr = api(f'pulls/{number}')
    if pr['base']['ref']!='main':
        return
    sha = pr['head']['sha']
    if not re.fullmatch('[0-9a-f]{40}',sha):
        raise ValueError('Invalid SHA')
    entry = api('contents/'+LIBRARY+'?ref='+sha)
    source = base64.b64decode(entry['content'])
    cards = json.loads(Path('src/engine/references/catalog.json').read_text())['cards']
    units = additions(stock(Path(LIBRARY).read_bytes()), stock(source), cards,
                      pr['title']+'\n'+(pr['body'] or ''))
    if not units:
        return
    tag = f'<!-- muster-intake-{number} -->'
    page = 1
    while True:
        issues = api(f'issues?state=all&per_page=100&page={page}')
        for issue in issues:
            body = issue.get('body') or ''
            if 'pull_request' not in issue and issue['user']['login']=='github-actions[bot]' and tag in body:
                updated = extend(body, units)
                if updated != body:
                    api('issues/'+str(issue['number']), {'body':updated,'state':'open'})
                return
        if len(issues)<100:
            break
        page += 1
    api('issues', {'labels':['artwork','rules'],'title':f'Unit data and images for PR #{number}',
                   'body':extend(f'{tag}\nIntake checklist for #{number}. See the [faction roadmap](https://github.com/laforgiamatt/muster/issues/38) for related work. Mark withdrawn proposals in the notes.',units)})


if __name__ == '__main__':
    main()
