"""Search a dated offline snapshot by rule name or phrase."""
import argparse, re, json
from pathlib import Path
import fitz

base=Path(__file__).resolve().parents[1]/'references'
ap=argparse.ArgumentParser()
ap.add_argument('phrase')
ap.add_argument('--army',choices=['ac','gk','bl','ts'])
a=ap.parse_args()
def clean(s):
    return ' '.join(re.sub(r'[\x00-\x1f]+',' ',s.replace('‑','-').replace('’',"'")).split())
needle=clean(a.phrase).casefold()
if len(needle)<2:ap.error('Enter a rule name or a short phrase')
print('11th Edition   /   snapshot 30 Dec 2026   /   Apply current official rulings first.')
for f in ['11th-edition.md','official/universal-1.1.pdf','official/core-11.pdf']:
    if f.endswith('.pdf'):
        with fitz.open(base/f) as d:rows=[p.get_text() for p in d]
    else:rows=(base/f).read_text(encoding='utf8').splitlines()
    for n,row in enumerate(rows,1):
        line=clean(row);pos=line.casefold().find(needle)
        if pos>=0:
            print(f,('page' if f.endswith('.pdf') else 'line'),n,'|',line[max(0,pos-130):pos+len(needle)+290])
for army in ['core']+([a.army] if a.army else ['ac','gk','ts','bl']):
    data=json.loads((base/(army+'-11.json')).read_text(encoding='utf8'))
    for page in data['pages']:
        for item in page['items']:
            row=clean(re.sub(r'<.*?>',' ',item['name']+' '+item['meta']+' '+item['text']))
            if needle in row.casefold() or needle in clean(page['title']).casefold():
                print(data['topic'],'/',page['title'],'|',row,'\n',item['source'])
