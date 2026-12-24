"""Week-4 (data as of 24-Dec-2026) release model = Week-3 deck model + Dec24 source decks + decisions."""
import json, re, difflib, os, datetime
HERE=os.path.dirname(os.path.abspath(__file__)); SP=os.path.dirname(HERE)
REPORT=datetime.date(2026,12,24)
W3=json.load(open(os.path.join(SP,'w3_model.json')))
SRC=json.load(open(os.path.join(SP,'src24_rows.json')))
AF3={('Network International','Settlement R3 Drop-2'),('Al Rajhi','Vulnerability Report Enhancement')}
n=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
for r in W3:
    if r['st']=='OH' and (r['cust'],r['rel']) in AF3 or (r['st']=='OH' and (r['rel'].startswith('CR-216') or 'CR_215' in r['rel'] or r['rel'] in ('Jawyan Touch point Prepaid','Phase-2.1','Phase1.3') or r['cust']=='PSB')):
        r['st']='AF'
ALIAS={'GITEX and Payout':'UAEDDS and Payout','FAB NI Migration':'NI Migration','Dispute 1 & 2':'ADCB Dispute 1 & 2','Implementation':'NeoLeap Migration Project'}
def find(cust,rel):
    rel=ALIAS.get(rel,rel); best=None;bs=0
    for w in W3:
        if not (n(w['cust'])[:4]==n(cust)[:4] or n(cust)[:5] in n(w['cust'])): continue
        s=difflib.SequenceMatcher(None,n(w['rel']),n(rel)).ratio()
        if s>bs: bs,best=s,w
    return best if bs>=0.9 else None
NEW={}  # (cust,rel)->dict for new releases
NEWMETA={'ORA Bank Acquiring MIS Report':('ME','IMPL','Recon','Network International'),
 'R3 Drop-2 MIS Report - Issuing 4 banks':('ME','IMPL','Recon','Network International'),
 'Chargeback Acquiring Dashboard':('ME','IMPL','Recon','Network International'),
 'Recon Acquiring Dashboard':('ME','IMPL','Recon','Network International'),
 'Recon Issuing Dashboard':('ME','IMPL','Recon','Network International'),
 'PSB_OTP For Cash Withdrawal':('PROCESSING','CR','Lusis Tango','PSB'),
 'FAB_Transaction Link Identifier':('STRATEGIC','CR','Payment Gateway','FAB(Magnati)'),
 'FSS_DCMS_SBI_CR_187_EIS_Gen7_API_Migration':('INDIA','CR','CMS','SBI'),
 'PCMS _ Gen 7 API migration':('INDIA','CR','CMS','SBI')}
def newkey(rel):
    for k in NEWMETA:
        if n(k)[:18]==n(rel)[:18]: return k
seen=set()
for x in SRC:
    c=x['cells']
    if len(c)<8 or not c[3] or c[3]=='NA': continue
    k=newkey(c[3])
    if k:
        tw,kind,prod,cust=NEWMETA[k]
        d=NEW.setdefault(k,dict(tw=tw,kind=kind,prod=prod,cust=cust,rel=k,new=True,srcfill=x['fills'][3]))
    else:
        d=find(c[2],c[3])
        if d is None: raise SystemExit('unmatched '+c[2]+' | '+c[3])
        seen.add(id(d))
    if len(c)==8: d.update(cs=c[4],risk=c[5],mit=c[6],date=c[7],srcfill=x['fills'][3])
    else: d.update(req=c[4],defects=c[5],exe=c[6],ut=c[7],auto=c[8],appr=c[9],dd=c[10],uat=c[11],prd=c[12],learn=c[13])
DROPPED=[r for r in W3 if id(r) not in seen]
REL=[r for r in W3 if id(r) in seen]
# insert new releases after last row of same tower/kind/customer
for k,d in NEW.items():
    idx=[i for i,r in enumerate(REL) if r['tw']==d['tw'] and r['kind']==d['kind'] and r['cust']==d['cust']] or [i for i,r in enumerate(REL) if r['tw']==d['tw'] and r['kind']==d['kind']]
    REL.insert(idx[-1]+1,d)
def get(cust,rel):
    m=[r for r in REL if r['cust']==cust and r['rel'].startswith(rel)]
    assert len(m)==1,(cust,rel,len(m)); return m[0]
# ---- status decisions (source text wins over fill; conflicts flagged) ----
ST={('Network International','Chargeback Issuing'):'C',('Network International','ORA Bank'):'C',('Network International','R3 Drop-2 MIS'):'C',
    ('Network International','Chargeback Acquiring'):'IP',('Network International','Recon Acquiring'):'IP',('Network International','Recon Issuing'):'IP',
    ('Network International','Settlement R3'):'AF',
    ('OAB','Critical security'):'C',('Ujjivan','Ujjivan - YSP'):'C',('KVB','KVB - PBF'):'OH',('Ujjivan','PGK indent'):'AF',
    ('SBI','FSS_PCMS_SBI_CR_222'):'OH',('ADCB','ADCB Dispute'):'OH',('PSB','PSB_OTP'):'IP',('FAB(Magnati)','FAB_Transaction'):'IP',
    ('SBI','FSS_DCMS_SBI_CR_187'):'IP',('SBI','PCMS _ Gen 7'):'IP',('FAB(Magnati)','UAEDDS'):'IP'}
for (c,r),s in ST.items(): get(c,r)['st']=s
# keep release naming / earlier user overrides
get('ADCB','Jawyan')['date']='24-12-2026'; get('ADCB','Jawyan')['req']='11 / 12'
get('QNB Alahli','Phase-2.1')['req']='4 / 6'
OVR={('Network International','Chargeback Issuing'):dict(cs='Chargeback Issuing Dashboard SIT Completed'),('Network International','Recon Issuing'):dict(mit='NA')}
# ---- normalisation per Rules.txt ----
MON={m:i for i,m in enumerate(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'],1)}
def ndate(s):
    s=(s or '').strip()
    m=re.match(r'^(\d{1,2})-([A-Za-z]{3})-(\d{2,4})$',s)
    if m: y=int(m[3]); y=y+2000 if y<100 else y; return f'{int(m[1]):02d}-{MON[m[2].lower()]:02d}-{y}'
    m=re.match(r'^(\d{1,2})-(\d{1,2})-(\d{4})$',s)
    if m:
        a,b=int(m[1]),int(m[2])
        if b>12: a,b=b,a
        return f'{a:02d}-{b:02d}-{m[3]}'
    return ''
def num(v):
    m=re.search(r'-?\d+(\.\d+)?',v or ''); return float(m.group()) if m else None
for r in REL:
    r['date']=ndate(r.get('date')) if r['st'] not in ('OH','C') else ''
    r['req']=re.sub(r'\s*/\s*',' / ',r['req'].strip())
    r['ut']={'Shared':'Results Shared','Not Shared to SIT':'Not Shared'}.get(r['ut'],r['ut'])
    dd=num(r['dd'])
    if dd is None and num(r['exe'])==100 and num(r['defects'])==0: dd=0.0
    r['dd']=f'{dd:.2f}' if dd is not None else 'N/A'
    u=r['uat'].strip()
    if u=='0': u='0%'
    par='Parallel' in r['appr']
    if r['st']=='C' and num(u) is None: u='0%'
    elif par and u=='Not Released': u='0%'
    elif not par and r['st']!='C' and u=='0%': u='Not Released'
    r['uat']=u
    if r['auto'].strip() in ('','NA'): r['auto']='N/A'
for (c,rl),o in OVR.items(): get(c,rl).update(o)
def flags():
    f=[]
    for r in REL:
        if r['st'] in ('IP','YTS','AF') and not r['date']: f.append(f"No ETA/milestone: {r['cust']} – {r['rel']} ({r['st']})")
    return f
if __name__=='__main__':
    import collections
    print(len(REL),collections.Counter((r['tw'],r['kind']) for r in REL),collections.Counter(r['st'] for r in REL))
    print('DROPPED',[(r['cust'],r['rel'][:30],r['st']) for r in DROPPED])
    for r in REL: print(f"{r['tw'][:4]} {r['kind'][:2]} {r['st']:3} {r['cust'][:14]:14} {r['rel'][:32]:32} {r['req']:9} {r['exe']:5} {r['ut'][:4]} {r['auto']:4} {r['appr'][:9]} dd {r['dd']:5} uat {r['uat'][:8]:8} prd {r['prd'][:8]:8} d {r['date']}")
    print('\n'.join(flags()))
    json.dump(REL,open(os.path.join(SP,'w4_model.json'),'w'),indent=0,ensure_ascii=False)
