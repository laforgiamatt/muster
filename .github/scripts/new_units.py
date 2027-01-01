"""Compare collection literals without importing or checking out untrusted code."""
import ast
import base64
import json
import os
from pathlib import Path
import re
import subprocess


def stock(source):
    if len(source) > 500000:
        raise ValueError("Unexpected app size")
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'stock':
            return {int(i) for faction in ast.literal_eval(node.value).values() for i in faction[3]}
    raise ValueError('Missing collection literal')


def key(name):
    return re.sub(r'[\W_]', '', name.casefold())


def additions(old, new, cards, text):
    known = {key(cards[str(i).zfill(9)]['name']) for i in old}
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
    for k, name in units.items():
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
    try:
        entry = api('contents/src/app.py?ref='+sha)
    except subprocess.CalledProcessError:
        # Older forks still have the collection at the repository root.
        entry = api('contents/app.py?ref='+sha)
    source = base64.b64decode(entry['content'])
    cards = json.loads(Path('src/engine/references/catalog.json').read_text())['cards']
    units = additions(stock(Path('src/app.py').read_bytes()), stock(source), cards,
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
    api('issues', {'title':f'Unit data and images for PR #{number}',
                   'body':extend(f'{tag}\nIntake checklist for #{number}. Mark withdrawn proposals in the notes.',units)})


if __name__ == '__main__':
    main()
