"""Summarize a trusted main-branch audit and maintain one bot-owned review issue."""
import json
import os
from pathlib import Path
import re
import subprocess

MARKER = '<!-- muster-official-audit-v1 -->'


def report(data, run):
    problems = []
    rows = []
    for name, entry in data.items():
        changes, gaps = entry['changes'], entry['unavailable']
        rows.append(f"| {name} | {entry['units']} | {entry['detachments']} | {len(changes)} | {len(gaps)} |")
        for label, entries in (('Review',changes), ('Incomplete',gaps)):
            for message in entries:
                clean = re.sub(r'[@`<>\r\n]', ' ', message)
                problems.append(f'- **{name} · {label}** `{clean[:500]}`')
    table = ['[Workflow run]('+run+') · [Review guide](https://github.com/laforgiamatt/muster/wiki/Checking-points)',
             '', '| Official source | Units | Detachments | Differences | Incomplete |',
             '|---|---:|---:|---:|---:|', *rows, '',
             'Black Legion uses Chaos Space Marines. Drukhari allies use Aeldari.',
             'Public PDF checks cover link and content changes. The Custodes Codex needs manual review.',
             'Unavailable sources do not establish a price or rule change. No game data was overwritten.','']
    return bool(problems), '\n'.join(table + (problems or ['All configured comparisons passed.']))[:55000]


def notify(failed, body):
    repo = os.environ['GITHUB_REPOSITORY']
    def api(path, payload=None):
        args=['gh','api','repos/'+repo+'/'+path]
        if payload:
            args += ['--method','PATCH' if path.startswith('issues/') else 'POST','--input','-']
        return json.loads(subprocess.check_output(args,input=json.dumps(payload).encode() if payload else None))
    if api('commits/main')['sha'] != os.environ['GITHUB_SHA']:
        print('Superseded by a newer main commit')
        return
    page = 1
    issue = None
    while not issue:
        batch=api(f'issues?state=open&creator=github-actions%5Bbot%5D&per_page=100&page={page}')
        issue=next((x for x in batch if x['user']['login']=='github-actions[bot]' and (x.get('body') or '').startswith(MARKER)),None)
        if len(batch)<100:
            break
        page += 1
    if failed:
        payload=dict(title='Review official Warhammer points and rules checks',body=MARKER+'\n'+body)
        api('issues/'+str(issue['number']) if issue else 'issues',payload)
    elif issue:
        api('issues/'+str(issue['number']),dict(state='closed',body=MARKER+'\n'+body))


if __name__=='__main__':
    path=Path('audit.json')
    run=f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}"
    if path.is_file():
        failed,body=report(json.loads(path.read_text()),run)
    else:
        failed,body=True,'Audit did not finish. [Inspect the run]('+run+').'
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as stream:
        stream.write(body+'\n')
    if os.environ.get('GH_TOKEN') and os.environ.get('GITHUB_REF')=='refs/heads/main':
        notify(failed,body)
    if failed:
        print('::error::Official comparison failed or was incomplete. See the run summary for sources and differences.')
    raise SystemExit(int(failed))
