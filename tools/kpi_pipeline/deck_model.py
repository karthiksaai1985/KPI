"""Read a built KPI deck's tower tables into a release list."""
import re
from pptx import Presentation
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
TOWERS=[('ME','Major Accounts – ME'),('INDIA','Major Accounts – India'),('EMERGING','Emerging Accounts'),('STRATEGIC','Strategic Accounts'),('PROCESSING','Processing Accounts')]
FILL2ST={'D9F2D0':'C','FCF3CF':'IP','C4EDFC':'YTS','F7D9DC':'OH'}
def fill(c):
    tcPr=c._tc.tcPr
    if tcPr is None: return ''
    s=tcPr.find(A+'solidFill')
    return s[0].get('val') if s is not None and len(s) else ''
def tower_of(title):
    for k,n in TOWERS:
        if n.split('–')[-1].strip().split()[0] in title and (k!='ME' or 'ME' in title.split('–')[-1] or 'M.E' in title): 
            pass
    t=title
    if 'Major Accounts' in t: return 'ME' if re.search(r'–\s*ME\b',t) else 'INDIA'
    for k in ('Emerging','Strategic','Processing'):
        if k in t: return k.upper()
def read(path):
    p=Presentation(path); rel={}
    order=[]
    for si,s in enumerate(p.slides,1):
        title=next((sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.startswith('Quality ') and ('Status' in sh.text_frame.text or 'KPI' in sh.text_frame.text)),None)
        tb=[sh for sh in s.shapes if sh.has_table]
        if not title or not tb or si<5: continue
        tw=tower_of(title); kind='IMPL' if 'Implementation' in title else 'CR'
        t=tb[0].table; kpi='KPI' in title
        for r in list(t.rows)[1:]:
            c=[x.text.strip() for x in r.cells]
            if not c[3]: continue
            key=(tw,kind,c[2],c[3])
            d=rel.setdefault(key,dict(tw=tw,kind=kind,prod=c[1],cust=c[2],rel=c[3]))
            if key not in order: order.append(key)
            d['st']=FILL2ST.get(fill(r.cells[3]),'?')
            if kpi:
                d.update(req=c[4],defects=c[5],exe=c[6],ut=c[7],auto=c[8],appr=c[9],dd=c[10],uat=c[11],prd=c[12],learn=c[13])
            else:
                d.update(cs=c[4],risk=c[5],mit=c[6],date=c[7])
    return [rel[k] for k in order]
