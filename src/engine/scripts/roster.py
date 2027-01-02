"""Import roster exports, reconcile with explicitly named 11e datasheets and plan illustrations."""
from catalog import ROOT,load,key,clean
from pathlib import Path
import json,re,html,copy
from collections import Counter
from muster import check
ALIASES={'blacklegion':'CSM','hereticastartes':'CSM','adeptusastartes':'SM','chaosspacemarines':'CSM',
         'custodes':'AC','astramilitarum':'AM','tau':'TAU','chaosdaemons':'CD','sistersofbattle':'AS',
         'emperorschildren':'EC','darkangels':'SM','blacktemplars':'SM','bloodangels':'SM','spacewolves':'SM',
         'salamanders':'SM','whitescars':'SM','ultramarines':'SM','ravenGuard'.lower():'SM','crimsonfists':'SM',
         'imperialfists':'SM','deathwatch':'SM','ironhands':'SM','harlequins':'AE','ynnari':'AE'}
def names(db):
    return {**ALIASES,**{key(r['name']):k for k,r in db['factions'].items()},**{key(k):k for k in db['factions']}}
def match(u,fid,db):
    if 'profile' in u:
        c=u['profile']
        if not c.get('profiles') or not c.get('link') or not c.get('rules') or not c.get('faction_id'):raise ValueError('Custom sheet needs profiles, rules, faction_id and link for '+u['name'])
        return dict(c,name=u['name'],id=c.get('id','custom-'+key(u['name'])))
    if u.get('sheet_id'):
        c=db['cards'][str(u['sheet_id']).zfill(9)]
        if key(u.get('datasheet',u['name']))!=key(c['name']):raise ValueError('Wrong sheet_id for '+u['name']+'. Use datasheet to specify its canonical name.')
        return c
    label=key(u.get('datasheet',u['name']))
    opts=[c for c in db['cards'].values() if key(c['name'])==label]
    wanted=u.get('faction_id',fid)
    local=[x for x in opts if x['faction_id']==wanted]
    if not local and u.get('allied') and 'faction_id' not in u:local=opts
    if len(local)!=1:raise ValueError('Resolve '+u['name']+' in '+wanted+' with datasheet, sheet_id, allied + faction_id, or a sourced profile. Candidates '+str([(x['id'],x['faction_id']) for x in opts]))
    return local[0]
def detmatch(d,fid,db):
    if d.get('profile'):return d['profile']
    opts=[x for x in db['detachments'].values() if x['faction_id']==fid and key(x['name'])==key(d['name'])]
    if len(opts)!=1:raise ValueError('Check detachment name and faction for '+d['name']+'. Provide a sourced detachment profile for new releases.')
    return opts[0]
def findenh(name,ds):
    opts=[e for d in ds for e in d.get('enhancements',[]) if key(name.split('(')[0])==key(e['name'].split('(')[0])]
    if len(opts)==1:return opts[0]
def size(c,cost,gear):
    options=[]
    for r in c.get('prices',[]):
        m=re.fullmatch(r'(\d+) models?',r.get('description',''),re.I)
        if m and r.get('cost','').strip()==str(cost): options.append(int(m[1]))
    if len(set(options))==1:return options[0]
    comps=c.get('composition',[])
    if comps and all(re.match(r'^\d+ ',r['description']) for r in comps):return sum(int(x['description'].split()[0]) for x in comps)
    raise ValueError('Confirm model count on '+c['name']+' at '+str(cost)+' points. Use the JSON form for split costs or understrength squads.')
def read_text(path):
    if path.suffix.lower()=='.pdf':
        import fitz
        with fitz.open(path) as pdf:return '\n'.join(p.get_text(sort=True) for p in pdf)
    return path.read_text(encoding='utf-8-sig')
def parse(text,db):
    text=html.unescape(text).replace('\\','').replace('\xa0',' ')
    if re.search(r'\b(8th|9th|10th)\s+(?:ed\b|edition)',text,re.I):raise ValueError('This export identifies a different edition. Reconcile with current 11e data first.')
    lines=[s.strip(' \t*#') for s in text.splitlines() if s.strip()]
    sizes={'incursion':'Incursion','strikeforce':'Strike Force','onslaught':'Onslaught'}
    amt=re.compile(r'^(.+?)\s*[\[(]([\d,]+)\s*(?:points?|pts?)[\])]$',re.I)
    fmt=next((s for s in lines if key(s.split('(')[0].split('[')[0]) in sizes),None)
    facs=names(db)
    fs=[s for s in lines if key(s) in facs and len(s)>2]
    if not fmt or not fs:raise ValueError('Confirm army faction and battle size. Use a standard app export or transcribe the list into the example JSON format.')
    faction=fs[-1] if len(fs)>1 and all(facs[key(q)]=='SM' for q in fs) else fs[0]
    fid=facs[key(faction)]
    candidates=[x for x in db['detachments'].values() if x['faction_id']==fid]
    header=lines[:lines.index(fmt)+1]
    for j,s in enumerate(lines):
        if re.fullmatch(r'CHARACTERS|BATTLELINE|OTHER DATASHEETS|DEDICATED TRANSPORTS|ALLIED UNITS|EPIC HEROES',s,re.I):
            header=lines[:j];break
    dlines=[re.sub(r'\s*\(\d+\s*(?:detachment points?|dp)\)','',s,flags=re.I) for s in header]
    choices=[d for d in candidates if any(re.search(r'(?:^|, | and | \+ | & )'+re.escape(d['name']).replace('’',"[’']").replace("–","[-–]")+r'(?:$|,| and | \+ | & )',s,re.I) for s in dlines)]
    if not choices:raise ValueError('No detachment match. Check the official spelling or use the structured roster.')
    limits=[int(m[1]) for l in header if (m:=re.search(r'\((\d+)\s*(?:Detachment Points?|DP)\)',l,re.I))]
    if limits and sum(int(d['dp']) for d in choices)!=limits[0]:raise ValueError('Detachment point mismatch. Check every named detachment.')
    dispo=next((s for s in header if s.lower() in ('priority assets','take and hold','disruption','purge the foe','reconnaissance')),None)
    result=dict(edition=11,faction=faction,faction_id=fid,format=sizes[key(re.split('[([]',fmt)[0])],source='Roster export supplied for this book. Costs are the listed values.',as_of=db['as_of'],disposition=dispo or 'Open choice',detachments=[dict(name=d['name'],dp=int(d['dp'])) for d in choices],units=[])
    total=None;u=None;allies=False
    category=re.compile('^(?:CHARACTERS|BATTLELINE|OTHER DATASHEETS|DEDICATED TRANSPORTS|ALLIED UNITS|EPIC HEROES|FORTIFICATIONS|ALLIED DATASHEETS)$',re.I)
    for s in lines:
        if 'exported with' in s.lower(): break
        if category.match(s):allies=s.upper().startswith('ALLIED');u=None;continue
        if s==fmt:continue
        m=amt.fullmatch(s)
        if m and not re.match(r'^[•◦▪+\-]|^enhancement',s,re.I):
            n,p=m[1].strip(),int(m[2].replace(',',''))
            if total is None and s in header and not result['units'] and not any(key(x['name'])==key(n) for x in db['cards'].values()):
                total=p;result['title']=n;continue
            u=dict(id=str(len(result['units'])+1),name=n,base=p,gear=[])
            if allies:u['allied']=True
            c=match(u,fid,db)
            if c['faction_id']!=fid:u.update(allied=True,faction_id=c['faction_id'])
            result['units'].append(u)
        elif u:
            word=re.sub(r'^[\s•◦▪+\-]+','',s).strip()
            if key(word)=='warlord':
                if 'warlord' in result:raise ValueError('Two Warlords marked')
                result['warlord']=u['id']
            elif word.lower().startswith('enhancement'):
                n=word.split(':',1)[-1].strip()
                e=findenh(n,choices)
                if not e or not e.get('cost','').isdigit():raise ValueError('Confirm separate enhancement cost for '+n)
                p=int(e['cost'])
                u['enhancement']=dict(name=e['name'],points=p,upgrade=e.get('upgrade')=='true',unique='one per army' in n.lower())
                u['base']-=p
            elif word:u['gear'].append(word)
    for u in result['units']:
        c=match(u,fid,db);u['models']=size(c,u['base'],u['gear'])
    if not result['units'] or not result.get('warlord'):raise ValueError('No units or no marked Warlord. Confirm the export before proceeding.')
    result['points']=total if total is not None else sum(u['base']+u.get('enhancement',{}).get('points',0) for u in result['units'])
    result['models']=sum(u['models'] for u in result['units'])
    return result
def read(path,db):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.suffix.lower()=='.json' else parse(read_text(path),db)
def warlord_rule(c):
    """Core 25. A prohibition takes precedence over a compulsory assignment."""
    result=''
    for ability in c.get('rules',[]):
        text=' '.join(clean(ability.get('description') or '').lower().replace('’',"'").split())
        if re.search(r"\b(?:cannot|can not|can't|must not) be (?:selected as |chosen as |nominated as )?your warlord\b",text):
            return 'barred'
        if re.search(r'\bmust be (?:selected as |chosen as |nominated as )?your warlord\b',text):
            result='required'
    return result

def resolve(r,db):
    r=copy.deepcopy(r)
    fid=r.get('faction_id') or names(db).get(key(r['faction']))
    if not fid:raise ValueError('Set faction_id and provide missing data as profile entries.')
    r['faction_id']=fid;ds=[];warnings=[]
    for d in r['detachments']:
        card=detmatch(d,fid,db)
        if int(card['dp'])!=d['dp']:warnings.append('DP for '+d['name']+' differs from the snapshot.')
        ds.append(card)
    choices=list(dict.fromkeys(z.strip() for d in ds for z in d.get('force_disposition','').split(',') if z.strip()))
    if r.get('disposition','Open choice')!='Open choice' and choices and any(key(x) not in {key(n) for n in choices} for x in r['disposition'].split(' or ')): warnings.append('Reconcile Force Disposition with the selected detachments.')
    if not ds and not r.get('limits'):warnings.append('No detachment supplied.')
    for u in r['units']:
        c=copy.deepcopy(match(u,fid,db))
        if fid=='DRU' and u.get('allied'):
            c['keywords']=[a for a in c['keywords'] if a.get('keyword')!='Drukhari']
        if c['faction_id']!=fid and not u.get('allied'):raise ValueError('Verify the ally declaration for '+u['name'])
        if any(u.get(k) for k in ('grants','renegade','dreadLord','flare','raider')):
            from orders import modify_card
            modify_card(u,c)
        if u['id']==r.get('warlord'):
            # The keyword follows the Character model, never its companions.
            character=next((a for a in c['keywords'] if key(a.get('keyword',''))=='character'),None)
            if character and not any(key(a.get('keyword',''))=='warlord' for a in c['keywords']):
                c['keywords'].append(dict(character,keyword='Warlord'))
        u['datasheet']=c['name']
        kws={key(a.get('keyword','')) for a in c.get('keywords',[])}
        for flag,word in [('epic','epichero'),('character','character'),('battleline','battleline'),('dedicated','dedicatedtransport')]:
            if word in kws:u[flag]=True
        if c.get('is_support')=='true':u['support']=True
        prices=[x for x in c.get('prices',[]) if x.get('cost','').strip()==str(u['base'])]
        if not u.get('price_source') and c.get('prices'):
            if not prices:warnings.append(u['name']+' has a cost outside the indexed tiers. Check equipment and paid additions.')
            elif all(re.fullmatch(r'\d+ models?',x['description'],re.I) for x in prices) and u['models'] not in [int(x['description'].split()[0]) for x in prices]:
                warnings.append(u['name']+' • check model count versus indexed cost tier.')
        if u.get('price_source'):r.setdefault('sources',[]).append(dict(name=u['name']+' • cost',text=u['price_source']))
        mandate=warlord_rule(c)
        if mandate=='barred':u['barred']=True
        if mandate=='required' and not u.get('allied'):u['must_lead']=True
        if 'enhancement' in u:
            e=u['enhancement']
            record=e.get('profile') or findenh(e['name'],ds)
            if not record: warnings.append('Missing enhancement rules for '+e['name'])
            else:
                if str(e['points'])!=record.get('cost'):warnings.append('Check '+e['name']+' price.')
                u['enh_rule']=record
        if 'gear' in u and isinstance(u['gear'],str):u['gear']=[u['gear']]
        u['card']=c
    calc=check(r)
    units={u['id']:u for u in r['units']}
    for u in units.values():
        if u.get('joins') and units[u['joins']]['card']['id'] not in u['card'].get('leaders',[]) and not u.get('attachment_source'):warnings.append('Confirm attachment for '+u['name']+' with the current Leader rule.')
    for i in calc['review_multi_attach']:
        if sorted(bool(u.get('support')) for u in units.values() if u.get('joins')==i)==[False,True]:continue
        if not units[i].get('attachment_source'):warnings.append('Verify multiple Leaders on '+i+'.')
        else:r.setdefault('sources',[]).append(dict(name='Attachment • '+units[i]['name'],text=units[i]['attachment_source']))
    return r,ds,calc,choices,warnings
