"""Build an illustrated, linked field manual or plan its editorial and art pass."""
from chapters import *
from roster import load,read,resolve,key
import argparse, copy, sys, os, random
from collections import defaultdict

def unique(items):return list(dict.fromkeys(s for s in items if s))
def archive(faction,n):return json.loads((ROOT/'references'/(faction+'-11.json')).read_text(encoding='utf8'))['pages'][n]
def initials(r):return next(u for u in r['units'] if u['id']==r['warlord'])
def plan_art(raw,r,base):
    assets=json.loads((ROOT/'assets/portraits.json').read_text())
    variants=json.loads((ROOT/'assets/variants.json').read_text())
    remaining={}
    rng=random.SystemRandom()
    # Consume once so the browser's asset preparation and PDF pass agree.
    covers=r.pop('coverOptions',None)
    if covers:r['cover']=rng.choice(covers)
    r.setdefault('title','The muster')
    for u in r['units']:
        sheet=u.get('sheet_id') or u['card']['id']
        if 'art' in u or sheet not in assets:continue
        # Draw without replacement for duplicate squads within this PDF.
        if not remaining.get(sheet):
            remaining[sheet]=[assets[sheet],*variants.get(sheet,[])]
            rng.shuffle(remaining[sheet])
        u['art']=remaining[sheet].pop()
    if 'cover' not in r and initials(r).get('art'):r['cover']=initials(r)['art']
def prepare(raw,r,db,warnings,target,base):
    target.mkdir(exist_ok=True,parents=True)
    (target/'art').mkdir(exist_ok=True)
    out=target/'roster.json'
    if out.exists():raise ValueError('Choose a new preparation folder to preserve existing edits.')
    notes=['# '+r['faction']+' • '+r['title'],'','Match the original export line by line. Check current official costs, datasheets, FAQs, detachment permissions and Warlord. Resolve every open item before release.','',*['- '+x for x in warnings],'','## Art direction','','Commission an original painted portrait, square, no labels or writing. Use the same palette and insignia throughout. Keep heads and weapons inside the middle 80%. Check the actual equipment before accepting the art. A contact sheet may be used with grid and cell settings.','']
    sheets={}
    def relative(art):
        art={'file':art} if isinstance(art,str) else dict(art)
        if 'file' in art:art['file']=os.path.relpath((base/art['file']).resolve(),target)
        return art
    data=copy.deepcopy(raw)
    data.update(title=r['title'],faction_id=r['faction_id'])
    if r.get('cover'):data['cover']=relative(r['cover'])
    else:
        data['cover']={'file':'art/cover.jpg'}
        notes.append('- art/cover.jpg • Square campaign painting. '+r['faction']+' led by '+initials(r)['name']+'. Keep the upper margin clear.')
    for u,v in zip(r['units'],data['units']):
        c=u['card']
        if 'profile' not in v:v['sheet_id']=c['id']
        if u.get('art'):v['art']=relative(u['art'])
        else:
            file='art/'+key(c['name'])+'-'+key(c['id'])+'.jpg'
            v['art']={'file':file}
            if file not in sheets:
                notes.append('- '+file+' • '+r['faction']+' • '+c['name']+' • '+', '.join(u.get('gear',[])))
                sheets[file]=True
    for q in data.get('story',[])+data.get('chapters',[]):
        if q.get('art'):q['art']=relative(q['art'])
    data.setdefault('story',[])
    data.setdefault('trackers',[])
    data.setdefault('chapters',[])
    notes+=['','## Editorial pass','','Write a force briefing, two original linked scenes, one gameplay note per unit and an army tracker. Match the rules below to the latest official wording. Check every model count, weapon variant, chosen enhancement and attachment. Do not give an ally the host army rule.','']
    supplemental=unique(q['name'] for q in db.get('supplements',[]) if q['faction_id']==r['faction_id'])
    notes+=['Check the faction pack for tables, modes and restrictions that do not appear on a unit. Search the following terms with find.py --type ability and include only those that apply.',', '.join(supplemental),'']
    for u in r['units']:
        c=u['card']
        notes+=['### '+u['id']+' • '+u['name'],('Write original unit lore.' if not c.get('legend') else 'Check and adapt the indexed background.'),c['link'],db['sources'].get(c.get('source_id'),{}).get('errata_link',''), 'Weapons in index • '+', '.join(unique(w.get('name') for w in c.get('weapons',[]))), 'Rules • '+', '.join(unique(a.get('name') for a in c.get('rules',[]))), '']
    out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    (target/'brief.md').write_text('\n'.join(notes),encoding='utf8')
    print('Prepared',out,'and brief.md. New unit images needed:',len(sheets))

def cover(b,r,calc):
    p=b.add('cover',r['title'],'Cover',kind='cover')
    p.box(0,0,612,792,b.ink)
    if r.get('cover'):p.img(r['cover'],0,0,612,596)
    else:
        lord=next(u for u in r['units'] if u['id']==r['warlord'])
        p.text(306,143,'COMMORRAGH    /    RAID ORDERS' if r['faction_id']=='DRU' else 'FIELD ORDERS','Cap',16,HONEY,.5,500)
        p.line(90,167,522,167,GOLD,.8)
        for j,(label,value) in enumerate([('Warlord',lord['name']),('Detachments','   /   '.join(d['name'] for d in r['detachments'])),('Force disposition',r['disposition'])]):
            p.text(306,225+126*j,label.upper(),'Cond',15,HONEY,.5,500)
            p.text(306,269+126*j,value,'Title',30,WHITE,.5,510)
    p.box(0,0,612,48,b.ink);p.box(0,47,612,1.8,GOLD)
    p.text(32,31,r['faction'].upper(),'Cap',16,HONEY,0,333)
    p.text(580,30,'11TH EDITION     /     '+('DRAFT' if b.draft else 'FIELD MANUAL'),'Cond',13.2,WHITE,1,210)
    p.box(0,593,612,3,GOLD)
    p.box(17,13,578,763,None,GOLD,.65)
    p.text(306,628,r.get('series','Warhammer 40,000   /   Unofficial field manual').upper(),'Cap',14,HONEY,.5,510)
    p.text(306,679,r['title'],'Title',39,WHITE,.5,535)
    p.line(90,696,522,696,GOLD,.7)
    p.text(306,722,('%s     /     %s points     /     %s models     /     %s DP'%(r['format'],calc['points'],calc['models'],calc['dp'])).upper(),'Cap',15,HONEY,.5,510)
    p.text(306,757,'Open the field index    ›','Italic',15,WHITE,.5,510);p.jump(0,0,612,792,'index')

def contents(b,r):
    p=b.add('index','Field index','Index','Tap a row or use the footer tabs. The page numbers also work in a printed copy.')
    b.pages.insert(1,b.pages.pop())
    core=next(q.dest for q in b.pages if q.section=='Core Stratagems')
    items=[('roster','Muster roll','Points, equipment and declared assignments'),('story','Chronicle',r['title']),('learn','Start playing','Dice, controlling a marker and reading cards'),('turn','Phases','Command to Fight, with reaction windows'),('fire','Resolve attacks','Wounds, saves, damage and casualties'),('ground','Positioning','Terrain, reserves and movement'),(core,'Core Stratagems','Timing, cost and targets'),('army','Army rules',r['faction']),('orders','Detachment orders','Selected rules and Stratagems'),('u1','Unit files',str(len(r['units']))+' roster entries with linked profiles'),('glossary','Keywords','Abilities and interactions'),('missions','Force Disposition','Paired primaries and map links'),('actions','Actions','Eligibility and completion'),('secondary','Secondary missions','Fixed and Tactical scoring'),('watch','Unit register','Strength, reserves and spent abilities'),('orderslog','Round orders','Choices, resources and reminders'),('score','Battle ledger','Score both armies across five rounds'),('report','Battle report','After-action notes and next chapter'),('aid','Table reference','A one-page play aid'),('sources','Source record','Official rules and index dates')]
    for j,tracker in enumerate(r.get('trackers',[])):items.insert(-4,('specific'+str(j),'Army tracker',tracker['title']))
    for j,ch in enumerate(r.get('chapters',[])):items.insert(9+j,('extra'+str(j),ch['title'],{'Formation costs':'Points for each attached formation','Deployment manifest':'Passengers and starting reserves','Enhancement guide':'Bearers, upgrades and restrictions','Stratagem timing':'Phase, turn and CP cost','Your matchups':'Your primary against each disposition'}.get(ch['title'],ch.get('caption','').split(' • ')[0])))
    items.insert(2,('map','Deployment',r.get('map',{}).get('title','Plan the battlefield and record key routes')))
    items.insert(8,('practice','Dice exercise','Try one volley and record results'))
    items.insert(9,('checklist','Turn checklist','Tick through five phases of play'))
    dy=573/len(items)
    for i,(d,t,v) in enumerate(items):
        y=111+i*dy;p.box(38,y,536,dy-1,WHITE if i%2 else WHITE2)
        p.text(48,y+dy*.5+4,t,'Strong',12.1,b.ink,0,153)
        p.text(211,y+dy*.5+4,v,'Body',11.6,MUTED,0,309)
        p.target(563,y+dy*.5+4,34,d);p.jump(38,y,536,dy-1,d)
    p.para(38,696,533,'Save a fresh copy for each game. Use a PDF reader that supports AcroForms. Tick boxes and enter scores by hand. Totals are manual. Linked rule headers open their published references.',11.3)
def muster(b,r,calc):
    units=r['units']
    by={u['id']:u['name'] for u in units}
    for j in range(0,len(units),10):
        p=b.add('roster' if not j else 'roster'+str(j),'Muster roll','Muster',r['format']+'   /   '+str(calc['points'])+' points   /   '+str(calc['models'])+' models   /   '+str(calc['formations'])+' formations with declared attachments')
        p.bar(111,'Warlord   /   #'+r['warlord']+' '+calc['warlord'],str(calc['dp'])+' DP   •   '+str(calc['reserve'])+' pts in reserve')
        p.text(39,158,'   /   '.join(d['name'] for d in r['detachments']) or 'No detachment recorded','Strong',12,b.accent,0,534)
        for x,s in [(44,'ID'),(78,'Unit and assignment'),(414,'Size'),(470,'Points'),(533,'Page')]:p.small(x,182,s,48 if x!=78 else 290)
        for i,u in enumerate(units[j:j+10],j+1):
            y=190+47*(i-j-1);dest='u'+str(i)
            p.box(38,y,536,46,WHITE if i%2 else WHITE2)
            p.text(45,y+26,str(i).zfill(2),'Cap',13,b.accent)
            p.text(78,y+18,u['name'],'Strong',13,b.ink,0,326)
            info=['Warlord'] if u['id']==r['warlord'] else []
            if u.get('joins'):info.append('Leads '+by[u['joins']])
            if u.get('allied'):info.append('Allied')
            if u.get('enhancement'):info.append(u['enhancement']['name'])
            p.text(78,y+35,'   /   '.join(info) or u['card'].get('role','Unit'),'Body',11,MUTED,0,326)
            p.text(423,y+26,u['models'],'Body',12,b.ink,.5);p.text(494,y+26,calc['prices'][u['id']],'Strong',12,b.ink,.5)
            p.target(557,y+26,30,dest);p.jump(38,y,536,46,dest)
        y=199+47*len(units[j:j+10])
        if j==0 and r.get('briefing') and y+height(r['briefing'],536,12.6)<694:p.para(38,y,536,r['briefing'],12.6,'Body')
        p.text(38,725,'Force Disposition    /    '+r.get('disposition','Open choice'),'Strong',12,b.accent,0,536);p.jump(38,707,536,26,'missions')

def story(b,r):
    parts=r.get('story') or [dict(title=r['title'],text=initials(r)['card'].get('legend') or r['faction'])]
    for i,scene in enumerate(parts):
        f=Flow(b,'story' if i==0 else 'story'+str(i),scene['title'],'Chronicle',r['faction']+'    /    '+str(i+1).zfill(2)+'    /    '+('Field fiction' if r.get('story') else 'Unit background'))
        pic=scene.get('art',r['units'][(i+1)%len(r['units'])].get('art'))
        p=f.p
        if pic:p.img(pic,38,110,536,212,.5,.32);p.box(38,322,536,3,GOLD);p.y=347
        f.text(scene['text'],15,'Story')
        if scene.get('after'):f.card('At the table',scene['after'],'Play note')
def rulename(q):
    return ' '.join(x for x in [q.get('name','Ability'),q.get('parameter')] if x)
def ruletext(q):
    s=q.get('description','')
    if q.get('name')=='Harbingers of Dread':
        # December Chaos Knights Faction Pack, p. 25, overrides the index.
        s=s.replace('DEATHLY TERROR (AURA)N/A','DEATHLY TERROR (AURA)')
        s=s.replace('DELIRIUM (AURA)\nWhile an enemy unit is within','DELIRIUM (AURA)\nWhile an enemy unit is below half-strength and within')
        for i,n in enumerate(['DESPAIR (AURA)','DOOM','DARKNESS','DISMAY (AURA)','DELIRIUM (AURA)','DOMINION'],1):
            s=s.replace('\n'+n+'\n','\n'+str(i)+'   /   '+n+'\n')
    if q.get('type')=='Core':s=re.sub(r'^[^\n]*\d+\.\d+\n','',s)
    return ((q['model']+'   /   ') if q.get('model') else '')+s
def item(f,q):
    f.card(q['name'],clean(q['text']),q.get('meta',''),q.get('source'))
def army(b,r,db,ds,choices):
    fid=r['faction_id'];link=db['factions'].get(fid,{}).get('link')
    f=Flow(b,'army','Army rules','Command','Check the named ability on each unit. A model must meet its own eligibility conditions.')
    army_rules={};ts=False
    for u in r['units']:
        if u.get('allied'):continue
        for q in u['card'].get('rules',[]):
            if q.get('type')=='Faction':army_rules[(rulename(q),ruletext(q))]=u['card'].get('link')
    if r.get('army_rules') is not None:
        for q in r['army_rules']:item(f,q)
    else:
        for (name,desc),src in army_rules.items():
            if name=='Cabal of Sorcerers' and fid=='TS':
                ts=True;continue
            f.card(name,desc,'Faction',asset('pack_chaos_knights')+'#page=25' if name=='Harbingers of Dread' else link or src)
        if ts:
            data=archive('ts',0)['items']
            for i in (0,2,3):item(f,data[i])
            f.card('Who can attempt a Ritual?', 'Read the Psyker model keyword and ability on each sheet. In a Rubric squad check the Aspiring Sorcerer. In a Scarab Occult squad check the Scarab Occult Sorcerer. A qualifying attached Leader remains a separate caster. Check range from the casting model. A failed attempt spends that Ritual for the army this turn.','Caster eligibility')
            for q in archive('ts',1)['items']:item(f,q)
        if fid=='AC' and any(key(name)=='martialkatah' for name,desc in army_rules):
            for q in archive('ac',1)['items']:item(f,q)
        if not army_rules and not r.get('rules'):f.card('Army selection','Check the faction pack for the rules available to this force. No army-wide ability is printed on the selected sheets.','Scope',link)
    for q in r.get('rules',[]):item(f,q)
    if any(u.get('allied') and 'profile' not in u and u['card']['id']=='000001660' for u in r['units']) and fid=='CSM':
        compact=archive('bl',1)['items']
        item(f,compact[0]);f.card('Allied Knight Desecrator','Use normal Vehicle movement under 17.01. The faction grant of Super-heavy Walker is inactive under 22.02. Check any separate Core grant or explicit mission exception. The Dreadblade gains neither Dark Pacts nor a second army’s faction abilities.','Dreadblade',compact[1]['source'])
    f=Flow(b,'orders','Detachment orders','Orders','Check the target, timing, restrictions and cost before you spend CP.')
    f.card('Force Disposition', 'Recorded choice   /   '+r.get('disposition','Open choice')+'\nAvailable from the selected detachments   /   '+(', '.join(choices) or 'Check the format')+'. Match the two players’ choices on the primary chart.','Open pairing chart','missions')
    for i,d in enumerate(ds):
        if i:f=Flow(b,'orders'+str(i),d['name'],'Orders','Check each keyword and bearer. A detachment rule can affect only eligible units.')
        src=d.get('link') or link
        f.card(d['name'],'Disposition   /   '+d.get('force_disposition','Check the detachment pack')+'\n'+d.get('restrictions',''),str(d['dp'])+' DP',src)
        for q in d.get('rules',[]):f.card(rulename(q),ruletext(q),'Detachment',src)
        for q in d.get('stratagems',[]):
            f.card(q['name'],q['description'],str(q.get('cp_cost','?'))+' CP   /   '+q.get('turn','Stratagem'),src,11.5)
    for i,ch in enumerate(r.get('chapters',[])):
        f=Flow(b,'extra'+str(i),ch['title'],'Supplement',ch.get('caption','Supplementary briefing'))
        if ch.get('art'):
            f.p.img(ch['art'],38,110,536,190);f.p.y=315
        if ch.get('text'):f.text(ch['text'])
        for q in ch.get('items',[]):
            if q.get('page_break'):f.new()
            item(f,q)
        if ch.get('table'):f.table(**ch['table'])
def plus(s):
    return s+'+' if str(s).isdigit() else s or '–'
def unitfile(b,r,u,n,calc,db,sheets=False):
    c=u['card'];link=c.get('link')
    info=[str(calc['prices'][u['id']])+' points',str(u['models'])+(' model' if u['models']==1 else ' models'),c.get('role','')]
    if u['id']==r['warlord']:info.append('Warlord')
    if u.get('allied'):info.append('Allied')
    f=Flow(b,'u'+str(n),u['name'],'Unit files','    /    '.join(unique(info)))
    p=f.p;p.box(38,110,169,169,b.ink,GOLD)
    if u.get('art'):p.img(u['art'],39,111,167,167)
    else:
        p.text(122,149,('RAID' if r['faction_id']=='DRU' else 'FILE')+'   /   '+str(n).zfill(2),'Cond',16,HONEY,.5,147)
        p.text(122,209,str(calc['prices'][u['id']])+' pts','Title',32,WHITE,.5,147)
        p.text(122,250,'ALLIED' if u.get('allied') else r['faction'].upper(),'Cap',14,HONEY,.5,147)
    p.jump(38,110,169,169,link)
    p.small(222,123,'File '+str(n).zfill(2)+'   /   '+('Field fiction' if u.get('voice') else c['name']),352)
    lore=u.get('lore') or c.get('legend') or u.get('note') or r['faction']
    if u.get('voice'):
        frag,more=u['voice'],lore
    else:
        frag,more=split_text(lore,350,135,13.3,'Story')
    p.para(222,134,350,frag,13.3,'Story')
    p.y=294
    rows=[];notes=[]
    for m in c['profiles']:
        rows.append([m.get('name',u['name']),m.get('M','–'),m.get('T','–'),m.get('Sv','–'),plus(m.get('inv_sv')),m.get('W','–'),m.get('Ld','–'),m.get('OC','–'),m.get('base_size','–')])
        for k in ('inv_sv_descr','base_size_descr'):
            if m.get(k):notes.append(m.get('name',c['name'])+'   /   '+m[k])
    f.table(['Profile','M','T','Sv','InSv','W','Ld','OC','Base'],rows,[177,44,32,40,40,35,42,34,92])
    if notes:f.text('\n'.join(unique(notes)),11.3)
    actual=' • '.join(u.get('gear') or []) or 'No choices recorded. Confirm the equipment on the models.'
    if actual=='Fixed equipment' and c.get('loadout'):actual=c['loadout']
    if u.get('joins'):actual+='\nAttached to #'+u['joins']+' • '+next(v['name'] for v in r['units'] if v['id']==u['joins'])+'.'
    if u.get('enhancement'):actual+='\n'+u['enhancement']['name']+' • '+str(u['enhancement']['points'])+' points included.'
    if sheets:
        f.card('Roster equipment',actual,'Unit '+str(n)+' of '+str(len(r['units'])),link,11.4)
    else:f.card('Roster equipment',actual,'Open unit register','watch'+(str((n-1)//9*9) if n>9 else ''),11.4)
    rows=[];weapons=c.get('weapons',[])
    if 'weapons' in u:
        select=set(map(key,u['weapons']));have={key(a['name']) for a in weapons}
        if select-have:raise ValueError('Unknown weapon for '+u['name']+' • '+str(select-have))
        weapons=[a for a in weapons if key(a['name']) in select]
    for w in weapons:
        ran=w.get('range','–')
        if ran.isdigit():ran+='"'
        rows.append([w['name'],ran,w.get('A','–'),plus(w.get('BS_WS')),w.get('S','–'),w.get('AP','–'),w.get('D','–'),w.get('description','–')])
    if rows:
        heading=('Equipped weapon profiles' if 'weapons' in u else 'Profile library   /   Use only equipped weapons. Alternative profiles are listed for reference.')
        f.table(['Weapon','Range','A','Skill','S','AP','D','Abilities'],rows,[157,49,40,41,33,35,49,132],10.6,heading)
    composition=' • '.join(row.get('description','') for row in c.get('composition',[]))
    f.card('Unit composition',composition+'\n'+c.get('loadout',''),'Default equipment',link,11.1)
    options=[o['description'] if isinstance(o,dict) else o for o in c.get('options',[])]
    f.card('Wargear options',('\n'.join('• '+o for o in options) if options else 'No alternatives in the index. Check the current datasheet.')+'\nOnly the roster equipment above is selected. Verify points and options before changing it.','Check current sheet',link,11)
    if u.get('formation'):f.card('Attached formation',u['formation'],'Roster IDs')
    if u.get('tactics'):
        entries=[r['tactics'][k] for k in u['tactics']]
        text='Check timing, distance, CP, other targets and restrictions at play. Unit keywords can change when a Leader is lost.'
        for q in entries:
            text+='\n'+q['title']+' • '+q['meta']+' • '+q['source']
        f.card('Stratagem matches',text,'Check live conditions',None,10.7)
    if u.get('note'):f.card('On the table',u['note'],'Play note')
    if more:f.card('Unit background',more,'Continued',link,12.9,'Story')
    if u.get('enh_rule'):f.card(u['enh_rule']['name'],ruletext(u['enh_rule']),'Selected enhancement',link)
    if c.get('damaged_description'):f.card('Damaged',c['damaged_description'],str(c.get('damaged_w',''))+' wounds remaining',link)
    if c.get('transport'):f.card('Transport',c['transport'],'Capacity',link)
    if c.get('leader_footer'):f.card('Attachment restrictions',c['leader_footer'],'Leader',link)
    if c.get('leaders'):
        valid=[v['name'] for v in r['units'] if v['card']['id'] in c['leaders']]
        if valid:f.card('Bodyguards in the roster',', '.join(unique(valid))+'. Check Wargear and Leader restrictions. Check the selected attachment under Roster equipment.','Eligibility only',link)
    groups=defaultdict(list)
    for kw in c.get('keywords',[]):
        if kw.get('keyword'):groups['Faction' if kw.get('is_faction_keyword')=='true' else kw.get('model','All models')].append(kw['keyword'])
    if groups:f.card('Keywords','\n'.join(k+'   /   '+', '.join(v) for k,v in groups.items()),'Unit profile' if sheets else 'Open glossary',link if sheets else 'glossary',11.25)
    abilities=[];core=[]
    for q in c.get('rules',[]):
        name=rulename(q);typ=q.get('type','Unit')
        if q.get('name') in u.get('exclude_rules',[]):continue
        if typ=='Faction':
            if not u.get('allied'):abilities.append(name)
            continue
        if typ=='Core':core.append(q);continue
        desc=ruletext(q)
        if c['id']=='000001031' and name=='Unearthly Power' and 'profile' not in u:
            desc='At the start of the battle round, choose one Crimson King ability. Magnus has it until the start of the next battle round.'
        if typ=='Primarch' and c['id']=='000001031':typ='Crimson King'
        if c['id']=='000000965' and name=='Warp Rift Firepower' and 'profile' not in u:
            desc='Once per battle, in your Shooting phase when this unit is selected to shoot, it can use this ability. Until the end of that phase its ranged weapons have Indirect Fire.'
        if not typ.isascii():typ='Datasheet'
        if typ.startswith('Wargear'):typ='If equipped'
        if desc:f.card(name,desc,typ,link,11.45)
    if abilities:f.card('Faction abilities',' • '.join(abilities),'Faction' if sheets else 'Open army rules',link if sheets else 'army')
    if u.get('allied'):f.card('Allied contingent',u.get('ally_rule','Apply the ally permission and the model’s own eligible rules. No host or native faction ability is assumed.'),'Check eligibility',link if sheets else 'army')
    for q in core:f.card(rulename(q),ruletext(q),'Core ability',CORE,11.4)
    for q in u.get('notes',[]):item(f,q)
    if not sheets and f.p.y<502:
        p=f.p;y=min(522,p.y+18)
        p.bar(y,'Orders for this unit','Record one priority per round')
        for j in range(5):
            row=y+30+j*34
            p.text(48,row+20,str(j+1).zfill(2),'Cap',13,b.accent)
            p.field(72,row,460,28,'plan%d_%d'%(n,j),u['name']+' • round '+str(j+1),11,74)
            p.field(546,row+6,15,15,'done%d_%d'%(n,j),u['name']+' • resolved in round '+str(j+1),check=True)

def sources(b,r,db,warnings):
    f=Flow(b,'sources','Source record','Reference','Tap a dark heading to open the source. Each unit portrait also opens its indexed datasheet.')
    f.card('Edition and scope',r.get('source','Roster provided by player')+'\n'+r['faction']+'   /   '+r.get('as_of',db['as_of'])+'   /   Unofficial play aid. Use current official rules, errata and applicable mission instructions in a dispute. The index and list arithmetic alone do not certify a legal army.','Warhammer Community',URL['gw'])
    f.card('Core rules','Learn to play, unit types, terrain, keywords and Core Stratagems. The training pages condense these rules for use during a game.','Official PDF',CORE)
    f.card('Chapter Approved 2026–27','The scoring ledger, secondary objectives and primary map index use this event format. Use the event organiser’s pack for local changes.','Event Companion',EVENT)
    ids=unique(u['card'].get('source_id') for u in r['units'])
    for i in ids:
        q=db['sources'].get(i,{})
        if q.get('errata_link'):f.card(q['name'],'Version '+q.get('version','see source')+'   /   '+q.get('type','Official publication')+'. Check the linked publication and its latest updates before play.','Official publication',q['errata_link'])
    if r.get('limits'):f.card('Format limits',r['limits']['source'],r['format'])
    for q in r.get('sources',[]):item(f,q)
    f.card('Powered by Wahapedia','11th Edition data export dated '+db['as_of']+'. Secondary reference for indexed profiles, rules, costs and unit background. Technical rules text remains the property of its owners. Independent fan publication, unaffiliated with Games Workshop.','Data export','https://wahapedia.ru/wh40k11ed/the-rules/data-export/')
    f.card('Illustrations and chronicle',r.get('credits','Original illustrative artwork created with generative tools. The fiction is unofficial. Pictures do not determine loadouts, line of sight or base sizes.'),'Credits')
    if warnings:f.card('Review log','\n'.join(warnings),'Open checks' if b.draft else 'Index differences')
def aid(b,r,calc):
    f=Flow(b,'aid','Beside the dice','Quick reference','Tap a heading to open the longer rule or the relevant record sheet.')
    f.card('Before the first turn',calc['warlord']+' leads the force. Check attachments, reserves, deployment and your selected secondary mode. Force Disposition   /   '+r.get('disposition','Open choice')+'.','Muster','roster')
    f.card('One player turn','Command   /   Movement   /   Shooting   /   Charge   /   Fight\nCheck start effects, CP and Battle-shock. At each scoring window, count only the models in range. Watch for enemy reactions.','Round order','turn')
    f.card('Resolve one attack','Roll to hit. Compare S with T. Set allocation order, then roll one save die per wound. Resolve lowest first. A die passing InSv or meeting Sv with AP saves. An unmodified 1 fails.','Attack sequence','fire')
    f.table(['S vs T','Double or more','Higher','Equal','Lower','Half or less'],[['Wound','2+','3+','4+','5+','6+']],[92,116,76,72,76,104])
    f.card('Spend and record','Read the CP cost, phase, target and restrictions before rolling. Mark one-use abilities and changes in strength. Save a separate copy for each game.','Unit register','watch')
    f.card('Close the round','Cap primary and secondary at 15 VP each per round. Add end-of-battle points separately. Cap each category at 45 VP per battle and each Fixed card at 20.','Score sheet','score')
    if f.n!=1:raise ValueError('Shorten the quick reference')
def summary_sheet(b,r,u,n,calc):
    c=u['card']
    info=f"#{n}   /   {u['models']} models   /   {calc['prices'][u['id']]} points"+('   /   WARLORD' if u['id']==r['warlord'] else '')
    f=Flow(b,'u'+str(n),u['name'],'Unit files',info)
    p=f.p
    if b.r.get('layout')!='print' and not u.get('art'):
        p.para(38,112,530,u.get('voice') or r['faction'],11.8,'Story')
        p.y=171
    elif b.r.get('layout')!='print':
        p.img(u['art'],38,109,92,92)
        p.para(143,112,420,u.get('voice') or r['faction'],11.8,'Story')
        p.y=211
    p.small(38,p.y+10,'Quick reference   /   See detailed sheets for full rules and alternatives',530)
    p.y+=20
    profiles=[[m.get('name',u['name']),m.get('M','–'),m.get('T','–'),m.get('Sv','–'),plus(m.get('inv_sv')),m.get('W','–'),m.get('Ld','–'),m.get('OC','–')] for m in c['profiles']]
    f.table(['Profile','M','T','Sv','InSv','W','Ld','OC'],profiles,[225,47,41,47,47,41,46,42],10)
    selected=set(map(key,u.get('weapons',[])))
    rows=[[w['name'],w.get('range','–'),w.get('A','–'),plus(w.get('BS_WS')),w.get('S','–'),w.get('AP','–'),w.get('D','–'),w.get('description','–')] for w in c.get('weapons',[]) if not selected or key(w['name']) in selected]
    if rows:f.table(['Weapon','Range','A','Skill','S','AP','D','Abilities'],rows,[157,49,40,41,33,35,49,132],9.3)
    def block(title,body):
        if not body:return
        p.small(38,p.y+10,title,536)
        p.y=p.para(38,p.y+14,536,body,10.5)+7
    block('Roster equipment',' • '.join(u.get('gear',[])+[u['enhancement']['name']] if u.get('enhancement') else u.get('gear',[])))
    block('Formation',u.get('formation'))
    block('Abilities',', '.join(unique([rulename(q) for q in c.get('rules',[]) if q.get('name') not in u.get('exclude_rules',[]) and not (u.get('allied') and q.get('type')=='Faction')])))
    block('Keywords',', '.join(unique([k.get('keyword') for k in c.get('keywords',[])])))
    if f.n!=1:raise ValueError('Use full sheets for this exceptionally large weapon list.')
    if p.y>735:
        # A summary is a single sheet. Fit its body between the title and footer.
        p.fit_body=619/(p.y-105)

def build(raw,db,base,path,draft=False,*,datasheets=False):
    r,ds,calc,choices,warnings=resolve(raw,db);plan_art(raw,r,base)
    if r.get('series')=='Muster   /   Collection field manual':
        from voices import write_voices
        write_voices(r)
    b=Book(r,base,draft)
    missing=[]
    for obj,k,unit in [(r,'cover','cover')]+[(u,'art',u['name']) for u in r['units']]+[(c,'art',c['title']) for c in r.get('story',[])+r.get('chapters',[]) if 'art' in c]:
        if (r['faction_id']=='DRU' or r.get('series')=='Muster   /   Collection field manual') and not obj.get(k):continue
        if not obj.get(k) or not b.artpath(obj[k])[0].is_file():
            missing.append(unit);obj[k]=None
    if missing:warnings.append('Images needed for '+', '.join(missing))
    if not r.get('story') or not all(q.get('text','').strip() for q in r['story']):warnings.append('Add a roster-specific story before release.')
    if not r.get('briefing'):warnings.append('Add a tactical briefing before release.')
    if not r.get('trackers'):warnings.append('Add an army-specific tracker before release.')
    if not draft:
        for u in r['units']:
            if not u.get('gear') and not u.get('equipment_open'):warnings.append('Record equipment or explicitly mark open choices for '+u['name'])
            if not (u.get('lore') or u['card'].get('legend')):warnings.append('Write unit background for '+u['name'])
    if warnings and not draft:raise ValueError('Resolve the following items or use --draft. '+' | '.join(warnings))
    if warnings:print('Proof • '+' / '.join(warnings))
    if datasheets:
        for n,u in enumerate(r['units'],1):
            if r.get('compact'):summary_sheet(b,r,u,n,calc)
            else:unitfile(b,r,u,n,calc,db,sheets=True)
        b.render(path,None)
        return
    cover(b,r,calc);muster(b,r,calc)
    if r.get('briefing') and not any(x[0]=='para' for x in b.pages[1].items):
        Flow(b,'briefing','Orders of battle','Muster').text(r['briefing'],13)
    story(b,r);mapboard(b,r);rules_chapters(b,r,calc,choices);exercises(b,r);army(b,r,db,ds,choices)
    for n,u in enumerate(r['units'],1):unitfile(b,r,u,n,calc,db)
    glossary(b);events(b,r,choices);logs(b,r,calc);aid(b,r,calc);sources(b,r,db,warnings);contents(b,r)
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    b.render(path,[('Index','index'),('Roster','roster'),('Play','learn'),('Orders','army'),('Units','u1'),('Mission','missions'),('Log','watch'),('Aid','aid')])
    print(path,r['faction'],calc['points'],'pts •',len(b.pages),'pages •',len(b.fields),'form fields')
    return b
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('list',type=Path);a.add_argument('output',type=Path,nargs='?');a.add_argument('--catalog',type=Path)
    a.add_argument('--draft',action='store_true');a.add_argument('--prepare',type=Path)
    opts=a.parse_args()
    if bool(opts.output)==bool(opts.prepare):a.error('Use an output PDF path or --prepare DIRECTORY.')
    if opts.output and opts.output.suffix.lower()!='.pdf':a.error('Choose an output ending in .pdf')
    if opts.output and opts.output.resolve()==opts.list.resolve():a.error('Choose a new output path.')
    try:
        db=load(opts.catalog);raw=read(opts.list,db);base=opts.list.resolve().parent
        if opts.prepare:
            r,ds,calc,choices,warnings=resolve(raw,db);plan_art(raw,r,base);prepare(raw,r,db,warnings,opts.prepare,base)
        else:build(raw,db,base,opts.output,opts.draft)
    except (ValueError,KeyError,FileNotFoundError) as err:sys.exit('Check input • '+str(err))
