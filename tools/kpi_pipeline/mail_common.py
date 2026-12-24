import re, json
F="font-family:'Segoe UI',Calibri,Arial,sans-serif;"
def num(v):
    m=re.search(r'-?\d+(\.\d+)?',v or ''); return float(m.group()) if m else None
def live(r): return r['st']=='C' and 'production' in r.get('cs','').lower() and 'not moved' not in r.get('cs','').lower()
TOWER_NAME={'ME':'Major Accounts – ME','INDIA':'Major Accounts – India','EMERGING':'Emerging Accounts','STRATEGIC':'Strategic Accounts','PROCESSING':'Processing Accounts'}
FILES={'ME':'Major_Accounts_ME','INDIA':'Major_Accounts_India','EMERGING':'Emerging_Accounts','STRATEGIC':'Strategic_Accounts','PROCESSING':'Processing_Accounts'}
def tstats(rs):
    rated=[r for r in rs if num(r['dd']) is not None]; red=[r for r in rated if num(r['dd'])>2]
    rag='RED' if rated and len(red)/len(rated)>=.25 else 'AMBER' if red else 'GREEN'
    f=lambda kind,sts: sum(r['kind']==kind and r['st'] in sts for r in rs)
    return dict(n=len(rs),impl=sum(r['kind']=='IMPL' for r in rs),cr=sum(r['kind']=='CR' for r in rs),
        done=sum(r['st']=='C' for r in rs),blocked=sum(r['st'] in ('OH','AF') for r in rs),live=sum(live(r) for r in rs),
        ut=sum(r['ut']=='Results Shared' for r in rs),red=len(red),rated=len(rated),rag=rag,
        crrel=f('CR',['C']),crblk=f('CR',['OH','AF']),prel=f('IMPL',['C']),pblk=f('IMPL',['OH','AF']))
