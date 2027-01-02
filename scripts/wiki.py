"""Validate the handbook and render GitHub Wiki links. No network access."""
from pathlib import Path
import argparse
import re
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'src'))
import app

source = root/'docs/wiki'
base = 'https://github.com/laforgiamatt/muster/wiki/'
local = re.compile(r'\]\(([\w-]+)\.md(#[^)]*)?\)')


def reference(army):
    lines = [
        '<!-- collection -->',
        '## Detachment reference',
        '',
        '**Default selection** · ' + ' + '.join(army['defaults']),
        '',
        '| Detachment | DP | Force Disposition options | Exclusion group |',
        '| --- | ---: | --- | --- |',
    ]
    for row in sorted(army['library'], key=lambda r:r['name']):
        lines.append('| {} | {} | {} | {} |'.format(row['name'],row['dp'],row['force_disposition'],row['tag'] or '—'))
    lines += ['', 'Choose at most one entry with the same named exclusion group. Other restrictions still apply. Expand a detachment in Muster to read its full conditions.',
              '', '## Searchable units', '', '| Unit | Models per unit |', '| --- | ---: |']
    for unit in army['units']:
        label=unit['name']+(' · Legends' if 'Legends' in unit.get('category','') else '')
        lines.append(f"| {label} | {' / '.join(str(n) for n in unit['rates'])} |")
    lines += ['', 'New collections start empty. Equipped costs appear in the builder. Check [official updates](Rules-and-collection.md) before play.',
              '<!-- /collection -->']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh',action='store_true',help='refresh generated tables in docs/wiki')
    parser.add_argument('--output',type=Path,help='write rendered pages to this directory')
    args=parser.parse_args()
    pages={p.stem:p.read_text(encoding='utf8') for p in source.glob('*.md')}
    for army in app.collection_data().values():
        slug=army['name'].replace(' ','-')
        text=pages[slug]
        updated,n=re.subn('<!-- collection -->.*?<!-- /collection -->',lambda _:reference(army),text,flags=re.S)
        if n!=1:
            sys.exit(f'Expected one collection table in {slug}')
        if text!=updated:
            if not args.refresh:
                sys.exit(f'{slug} is stale. Run python scripts/wiki.py --refresh')
            (source/(slug+'.md')).write_text(updated,encoding='utf8')
            pages[slug]=updated
    for name,text in pages.items():
        if not text.strip() or not re.fullmatch('[A-Za-z0-9_-]+',name):
            sys.exit('Invalid page '+name)
        for target,anchor in local.findall(text):
            if target not in pages:
                sys.exit(f'{name} links to missing page {target}')
        if name not in ('Home','_Sidebar'):
            for index in ('Home','_Sidebar'):
                if f']({name}.md)' not in pages[index]:
                    sys.exit(f'Add {name} to {index}')
    if args.output:
        args.output.mkdir(parents=True,exist_ok=True)
        for name,text in pages.items():
            rendered=local.sub(lambda m:']('+base+m[1]+(m[2] or '')+')',text)
            (args.output/(name+'.md')).write_text(rendered,encoding='utf8')
    print(f'Checked {len(pages)-1} pages, sidebar and faction tables.')


if __name__=='__main__':
    main()
