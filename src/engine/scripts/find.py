"""Look up an indexed 11th Edition sheet, detachment or referenced ability across every faction."""
import argparse,json
from roster import names,load,key
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('query',nargs='?',default='')
p.add_argument('--faction')
p.add_argument('--type',choices=['unit','detachment','ability','factions'],default='unit')
p.add_argument('--full',action='store_true');p.add_argument('--catalog')
a=p.parse_args();db=load(a.catalog)
fid=names(db).get(key(a.faction)) if a.faction else None
if not fid and a.faction:p.error('Use --type factions to find a faction code')
if a.type=='factions':
    for k,v in db['factions'].items():
        counts=[sum(q['faction_id']==k for q in db[t].values()) for t in ('cards','detachments')]
        if counts[0]:print(k,v['name'],'•',*counts,'sheets / detachments')
    p.exit()
items=[]
for typ in ('cards','detachments'):
    for rid,c in db[typ].items():
        if fid and c['faction_id']!=fid:continue
        if a.type=='ability':
            for cat in ('rules','stratagems','enhancements'):
                for q in c.get(cat,[]):
                    if key(a.query) in key(q.get('name','')):
                        items.append((c['faction_id'],rid,c['name']+' / '+q['name'],q))
        elif (typ=='cards')==(a.type=='unit') and (key(a.query) in key(c['name']) or a.query==rid):
            items.append((c['faction_id'],rid,c['name'],c))
if a.type=='ability':
    for q in db.get('supplements',[]):
        if (not fid or q['faction_id']==fid) and key(a.query) in key(q['name']):
            items.append((q['faction_id'],q['id'],'Faction index / '+q['name'],q))
for faction,ident,name,rec in items:
    if a.full:print(json.dumps(rec,ensure_ascii=False,indent=2))
    else:print(faction,ident,name,'•',db['sources'].get(rec.get('source_id'),{}).get('name',''))
if not items:p.error('No match. Try a shorter name or check current official releases.')
