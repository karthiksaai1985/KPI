import json,re,collections,datetime
W3=json.load(open('w3_model.json')); W4=json.load(open('w4_model.json'))
def num(v):
    m=re.search(r'-?\d+(\.\d+)?',v or ''); return float(m.group()) if m else None
k=lambda r:(r['cust'],r['rel'])
A={k(r):r for r in W3}
def live(r): return r['st']=='C' and 'production' in r.get('cs','').lower() and 'not moved' not in r.get('cs','').lower()
print('closed:',[r['rel'] for r in W4 if r['st']=='C' and A.get(k(r),{}).get('st')!='C'])
print('new:',[r['rel'] for r in W4 if k(r) not in A])
print('status chg:',[(r['rel'][:30],A[k(r)]['st'],r['st']) for r in W4 if k(r) in A and A[k(r)]['st']!=r['st']])
print('date chg:',[(r['rel'][:30],A[k(r)]['date'],r['date']) for r in W4 if k(r) in A and A[k(r)]['date']!=r['date']])
for tw in ['ME','INDIA','EMERGING','STRATEGIC','PROCESSING',None]:
    t=[r for r in W4 if tw is None or r['tw']==tw]
    rated=[r for r in t if num(r['dd']) is not None]; red=[r for r in rated if num(r['dd'])>2]
    rag='RED' if rated and len(red)/len(rated)>=.25 else 'AMBER' if red else 'GREEN'
    f=lambda kind,sts: sum(r['kind']==kind and r['st'] in sts for r in t)
    print(tw, len(t), 'CRrel',f('CR',['C']),'CRblk',f('CR',['OH','AF']),'Prel',f('IMPL',['C']),'Pblk',f('IMPL',['OH','AF']),'live',sum(live(r) for r in t),rag,f'{len(red)}/{len(rated)}','UT',sum(r['ut']=='Results Shared' for r in t),'par',sum('Parallel' in r['appr'] for r in t))
    print('   red:',sorted([(num(r['dd']),r['rel'][:28],r['ut'][:4]) for r in red],reverse=True))
print('uat:',[(r['rel'][:25],r['uat']) for r in W4 if (num(r['uat']) or 0)>3])
d=lambda s: datetime.datetime.strptime(s,'%d-%m-%Y').date()
for r in sorted([r for r in W4 if r['date']],key=lambda r:d(r['date'])):
    if d(r['date'])<=datetime.date(2027,1,3): print('  ',r['date'],r['tw'][:5],r['cust'],'|',r['rel'][:40],r['st'],r['exe'])
