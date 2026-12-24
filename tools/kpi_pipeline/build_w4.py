"""Build the Week-4 deck from the Week-3 deck: tower tables + title + dashboards."""
import sys, os, copy, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pptx import Presentation
from pptx.util import Emu
from lxml import etree
import deck_model as dm
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
P='{http://schemas.openxmlformats.org/presentationml/2006/main}'
src, model, out, asof = sys.argv[1:5]   # asof like 24-Dec-2026
REL=json.load(open(model))
G,GF='D9F2D0','1B5E20'; Y,YF='FCF3CF','8C5319'; B,BF='C4EDFC','1F4E78'; R,RF='F7D9DC','8B1E24'; GR,GRF='F2F2F2','424242'
STC={'C':(G,GF),'IP':(Y,YF),'YTS':(B,BF),'OH':(R,RF),'AF':(R,RF)}
def num(v):
    m=re.search(r'-?\d+(\.\d+)?',v or ''); return float(m.group()) if m else None
def set_cell(tc, text, fill=None, color='30343B', bold=None):
    tx=tc.find(A+'txBody'); ps=tx.findall(A+'p')
    for p in ps[1:]: tx.remove(p)
    p=ps[0]; runs=p.findall(A+'r')
    if not runs:
        raise ValueError('cell without run')
    for r in runs[1:]: p.remove(r)
    for br in p.findall(A+'br'): p.remove(br)
    r=runs[0]; r.find(A+'t').text=text
    rPr=r.find(A+'rPr'); sf=rPr.find(A+'solidFill')
    if sf is None: sf=etree.SubElement(rPr,A+'solidFill'); rPr.insert(0,sf)
    for c in list(sf): sf.remove(c)
    etree.SubElement(sf,A+'srgbClr').set('val',color)
    if bold is not None: rPr.set('b','1' if bold else '0')
    tcPr=tc.find(A+'tcPr'); old=tcPr.find(A+'solidFill')
    if old is not None: tcPr.remove(old)
    if fill:
        f=etree.Element(A+'solidFill'); etree.SubElement(f,A+'srgbClr').set('val',fill)
        # solidFill must follow ln* elements
        lns=[e for e in tcPr if e.tag in (A+'lnL',A+'lnR',A+'lnT',A+'lnB',A+'lnTlToBr',A+'lnBlToTr',A+'cell3D')]
        idx=list(tcPr).index(lns[-1])+1 if lns else 0
        tcPr.insert(idx,f)
def kpi_fmt(col, v, r):
    if col=='ut': return (G,GF) if v=='Results Shared' else (R,RF)
    if col=='auto':
        x=num(v)
        if x is None: return (GR,GRF)
        return (R,RF) if x<50 else (Y,YF) if x<80 else (G,GF)
    if col=='appr': return (R,RF) if 'Parallel' in v else (G,GF)
    if col=='dd':
        x=num(v)
        if x is None: return (None,'30343B')
        return (G,GF) if x<=1 else (Y,YF) if x<=2 else (R,RF)
    if col=='uat':
        x=num(v)
        if x is None: return (GR,GRF)
        return (G,GF) if x<=3 else (Y,YF) if x<=5 else (R,RF)
    if col=='prd':
        x=num(v)
        if x is None: return (GR,GRF)
        return (G,GF) if x<=1 else (Y,YF) if x<=3 else (R,RF)
prs=Presentation(src)
# title slide date
for sh in prs.slides[0].shapes:
    if sh.has_text_frame and re.search(r'\d+(st|nd|rd|th) Dec 2026',sh.text_frame.text):
        d=int(asof.split('-')[0]); suf='th' if 11<=d<=13 else {1:'st',2:'nd',3:'rd'}.get(d%10,'th')
        for p in sh.text_frame.paragraphs:
            for i,r in enumerate(p.runs): r.text=f'{d}{suf} Dec 2026' if i==0 else ''
# tower tables
for si,s in enumerate(prs.slides,1):
    if si<5: continue
    title=next((sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.startswith('Quality ')),None)
    tb=[sh for sh in s.shapes if sh.has_table]
    if not title or not tb: continue
    tw=dm.tower_of(title); kind='IMPL' if 'Implementation' in title else 'CR'; kpi='KPI' in title
    rows=[r for r in REL if r['tw']==tw and r['kind']==kind]
    tbl=tb[0].table._tbl; trs=tbl.findall(A+'tr')
    protos=[copy.deepcopy(trs[1]), copy.deepcopy(trs[2] if len(trs)>2 else trs[1])]
    for tr in trs[1:]: tbl.remove(tr)
    for i,r in enumerate(rows):
        tr=copy.deepcopy(protos[i%2]); tbl.append(tr); tcs=tr.findall(A+'tc')
        bg='F2F2F2' if i%2==0 else None
        base=[str(i+1),r['prod'],r['cust']]
        for j,v in enumerate(base): set_cell(tcs[j],v,bg)
        sf,sc=STC[r['st']]; set_cell(tcs[3],r['rel'],sf,sc,True)
        if kpi:
            cols=['req','defects','exe','ut','auto','appr','dd','uat','prd','learn']
            for j,c in enumerate(cols,4):
                v=r[c]; f=kpi_fmt(c,v,r)
                if f is None: set_cell(tcs[j],v,bg)
                else:
                    fl,fc=f; set_cell(tcs[j],v,fl if fl else bg,fc)
        else:
            for j,c in enumerate(['cs','risk','mit','date'],4): set_cell(tcs[j],r[c],bg)
    # keep table frame height consistent with rows
    tb[0].height=Emu(sum(int(tr.get('h')) for tr in tbl.findall(A+'tr')))
    print(si,tw,kind,'KPI' if kpi else 'STATUS',len(rows),'rows')
prs.save(out)
