"""Build a portable roster index from a local Wahapedia 11th Edition data export."""
import csv,json,re,html,unicodedata,sys
from pathlib import Path
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
def key(s):
    return re.sub('[^a-z0-9]','',unicodedata.normalize('NFKD',str(s)).lower()).replace('armor','armour').replace('armourur','armour')
def clean(s):
    s=re.sub(r'<(?:br\b[^>]*|/p|/tr|/li|/div|/h\d)>','\n',s,flags=re.I)
    s=re.sub(r'</td>', '  ',s,flags=re.I)
    s=html.unescape(re.sub('<[^>]*>','',s))
    s=s.translate(str.maketrans({'‑':'-','‐':'-','−':'-','″':'"','”':'"','①':'1','②':'2','③':'3','★':'*','◦':'•','◆':'•','►':'•','▪':'•'}))
    return '\n'.join(' '.join(line.split()) for line in s.splitlines() if line.strip())
def compile_data(folder):
    def rows(name):
        with (Path(folder)/(name+'.csv')).open(encoding='utf-8-sig',newline='') as stream:
            for row in csv.DictReader(stream,delimiter='|',quoting=csv.QUOTE_NONE):
                yield {k:clean(v) for k,v in row.items() if k and v}
    factions={r['id']:r for r in rows('Factions')}
    sources={r['id']:r for r in rows('Source') if r.get('edition')=='11'}
    cards={r['id']:r for r in rows('Datasheets') if r.get('source_id') in sources and r.get('virtual')!='true'}
    abilities=defaultdict(list)
    for r in rows('Abilities'):abilities[r['id']].append(r)
    for table,field in [('models','profiles'),('models_cost','prices'),('wargear','weapons'),('keywords','keywords'),('unit_composition','composition'),('options','options'),('abilities','rules')]:
        for row in rows('Datasheets_'+table):
            sheet=cards.get(row.pop('datasheet_id'))
            if not sheet: continue
            if field=='rules' and row.get('ability_id'):
                refs=abilities[row['ability_id']]
                if refs:
                    ability=next((a for a in refs if a.get('faction_id')==sheet['faction_id']),refs[0])
                    row.update({k:ability[k] for k in ('name','description') if k in ability})
            sheet.setdefault(field,[]).append(row)
    for r in rows('Datasheets_leader'):
        if r['leader_id'] in cards and r['attached_id'] in cards: cards[r['leader_id']].setdefault('leaders',[]).append(r['attached_id'])
    det={r['id']:r for r in rows('Detachments') if r.get('dp','').isdigit() and not r.get('type')}
    for table,field in [('Detachment_abilities','rules'),('Stratagems','stratagems'),('Enhancements','enhancements')]:
        for r in rows(table):
            if r.get('detachment_id') in det:
                det[r['detachment_id']].setdefault(field,[]).append(r)
    supplements=[q for a in abilities.values() for q in a if q.get('faction_id') in factions and q.get('name') and q.get('description')]
    date=next(rows('Last_update'))['last_update'].split()[0]
    return dict(edition=11,as_of=date,attribution='Powered by Wahapedia • 11th Edition data export',factions=factions,sources=sources,cards=cards,detachments=det,supplements=supplements)
def load(path=None):
    obj=json.loads(Path(path or ROOT/'references/catalog.json').read_text(encoding='utf8'))
    if obj['edition']!=11: raise ValueError('Use an 11th Edition export.')
    return obj
if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit('Usage: python scripts/catalog.py DIRECTORY_WITH_11E_CSVs new-index.json')
    result=compile_data(sys.argv[1])
    if not result['cards'] or not result['detachments']:sys.exit('Empty 11th Edition dataset')
    Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print(result['as_of'],len(result['cards']),'datasheets,',len(result['detachments']),'detachments')
