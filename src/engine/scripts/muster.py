"""Arithmetic and generic Core 25 checks. Supply roster JSON, one file per army."""
from collections import Counter
import json, sys
from pathlib import Path

def check(data):
    def require(condition, message):
        if not condition:
            raise ValueError(message)
    def quantity(number, minimum=0):
        require(type(number) is int and number >= minimum, 'Invalid quantity '+repr(number))
        return number
    require(data['edition']==11,'Requires Warhammer 40,000 11th Edition')
    rules=data.get('limits')
    if rules:
        require(rules.get('source'),'Name the official format or agreed narrative exception.')
        cap,dp,enhcap,count=[quantity(rules[k]) for k in ('points','dp','enhancements','copies')]
        reserve_cap=quantity(rules.get('reserves',cap//2))
    else:
        formats={'Incursion':(1000,2,2,2),'Strike Force':(2000,3,4,3)}
        require(data['format'] in formats,'Provide sourced limits for '+data['format']+' in the JSON roster')
        cap,dp,enhcap,count=formats[data['format']]
        reserve_cap=cap//2
    ds=data['detachments']
    require(len(set(d['name'].casefold() for d in ds))==len(ds),'Repeated detachment')
    spent=sum(quantity(d['dp']) for d in ds)
    require(spent<=dp or (not rules and cap==1000 and len(ds)==1 and spent==3),'Detachment Point limit')
    rows=data['units']
    units={u['id']:u for u in rows}
    require(len(units)==len(rows) and all(isinstance(k,str) and k for k in units),'Use unique nonempty string IDs')
    require(data.get('warlord') in units,'No matching Warlord ID')
    lord=units[data['warlord']]
    require(lord.get('character') and not (lord.get('allied') or lord.get('barred')),'Invalid Warlord')
    if any(u.get('must_lead') and not u.get('barred') and not u.get('allied') for u in rows):
        require(lord.get('must_lead'),'Compulsory Warlord missing')
    prices={};copies=Counter();limits={};groups=set();paid=Counter();emax={}
    leaders=Counter();reserves=set();groupid={};models=0
    for u in rows:
        i=u['id']; key=u.get('datasheet',u['name']).casefold().strip()
        copies[key]+=1
        limit=1 if u.get('epic') else count*(2 if u.get('dedicated') or u.get('battleline') else 1)
        limits[key]=min(limits.get(key,limit),limit)
        require(copies[key]<=limits[key], 'Datasheet limit for '+key)
        models+=quantity(u['models'],1)
        groupid[i]=root=u.get('joins',i)
        require(root in units and 'joins' not in units[root], 'Broken or nested attachment at '+i)
        if u.get('support'):require('joins' in u,'Support must attach')
        if 'joins' in u:leaders[root]+=1
        if u.get('reserve'):reserves.add(root)
        prices[i]=quantity(u['base'])
        if u.get('enhancement'):
            e=u['enhancement'];name=e['name'].split(' • ')[0].casefold()
            require(root not in groups,'Two enhancements in one formation')
            groups.add(root)
            require(not u.get('epic') and (e.get('upgrade') or u.get('character')),'Check bearer '+i)
            prices[i]+=quantity(e['points']);paid[name]+=1
            emax[name]=min(emax.get(name,3),3 if e.get('upgrade') and not e.get('unique') else 1)
            require(paid[name]<=emax[name],'Too many copies of '+name)
    require(len(paid)<=enhcap,'Too many enhancements')
    total=sum(prices.values())
    require(total==data['points'] and models==data['models'],'Computed %d points and %d models. Reconcile totals.'%(total,models))
    require(total<=cap,'Above battle size limit')
    reserve=sum(v for i,v in prices.items() if groupid[i] in reserves)
    require(reserve<=reserve_cap,'Above ordinary starting reserve allowance. Check documented exceptions.')
    return dict(points=total,models=models,formations=len(set(groupid.values())),dp=spent,
                reserve=reserve,prices=prices,warlord=lord['name'],review_multi_attach=[i for i,n in leaders.items() if n>1])

if __name__=='__main__':
    if len(sys.argv)<2:sys.exit('Usage: python muster.py list.json ...')
    for path in sys.argv[1:]:
        try:print(path,check(json.loads(Path(path).read_text(encoding='utf-8'))))
        except (KeyError,ValueError,TypeError) as exc:sys.exit('Review '+path+' | '+str(exc))
    print('Check current prices, loadouts, attachment and faction permissions separately.')
