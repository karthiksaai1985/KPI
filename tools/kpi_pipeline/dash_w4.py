"""Regenerate dashboard slides 2-4 (overall / Impl / CR) from the release model, reusing the slide's own shapes as prototypes."""
import sys, os, copy, json, re
from pptx import Presentation
from lxml import etree
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
P='{http://schemas.openxmlformats.org/presentationml/2006/main}'
src, model, out, asof, datajson = sys.argv[1:6]
REL=json.load(open(model))
TW=['ME','INDIA','EMERGING','STRATEGIC','PROCESSING']
def num(v):
    m=re.search(r'-?\d+(\.\d+)?',v or ''); return float(m.group()) if m else None
PROD={'Payment Gateway':'PG','Lusis Tango':'Tango'}
SHORT={'M2P API changes':'M2P API','Phase-2':'Phase 2','UAEDDS and Payout':'UAEDDS & Payout','Critical security vulnerability Release':'Critical Security Release',
       'Bulk Profile Update Changes':'Bulk Profile Update','Emirates ID exemption ADPAY':'Emirates ID exemption','Aani pay on MPAY':'Aani Pay on MPAY','Mastercard & Visa ATM Acquirer Reconciliation':'ATM Acquirer Recon'}
def label(r):
    rel=SHORT.get(r['rel'],r['rel']); rel=rel if len(rel)<=48 else rel[:46]+'…'
    return f"{PROD.get(r['prod'],r['prod'])} – {r['cust']} – {rel} ({'Impl' if r['kind']=='IMPL' else 'CR'})"
def stats(rs):
    n=len(rs); st=lambda *k: sum(r['st'] in k for r in rs)
    dd=[num(r['dd']) for r in rs]; uat=[num(r['uat']) for r in rs]; prd=[num(r['prd']) for r in rs]
    rag=lambda xs,g,a:(sum(x is not None and x>a for x in xs),sum(x is not None and g<x<=a for x in xs),sum(x is not None and x<=g for x in xs),sum(x is None for x in xs))
    hot=sorted([r for r in rs if (num(r['dd']) or 0)>2],key=lambda r:-num(r['dd']))
    exe=[num(r['exe']) or 0 for r in rs]
    return dict(n=n,impl=sum(r['kind']=='IMPL' for r in rs),cr=sum(r['kind']=='CR' for r in rs),C=st('C'),IP=st('IP'),YTS=st('YTS'),OH=st('OH'),AF=st('AF'),
        avg=round(sum(exe)/n) if n else 0, ut=sum(r['ut']=='Results Shared' for r in rs), auto=sum((num(r['auto']) or 0)>0 for r in rs),
        par=sum('Parallel' in r['appr'] for r in rs), skip=sum('Skip' in r['appr'] for r in rs),
        dd=rag(dd,1,2), uat=rag(uat,3,5), prd=rag(prd,1,3), hot=[(r['dd'],label(r)) for r in hot],
        rated=sum(x is not None for x in dd), red=sum(x is not None and x>2 for x in dd))
def set_paras(el, texts):
    ps=el.findall('.//'+A+'p')
    for p,t in zip(ps,texts):
        rs=p.findall(A+'r')
        for r in rs[1:]: p.remove(r)
        rs[0].find(A+'t').text=t
    return el
def set_fill(el,color):
    sp=el.find(P+'spPr'); sf=sp.find(A+'solidFill'); sf[0].set('val',color)
def geom(el,x=None,y=None,w=None,h=None):
    off=el.find('.//'+A+'off'); ext=el.find('.//'+A+'ext')
    if x is not None: off.set('x',str(int(x)))
    if y is not None: off.set('y',str(int(y)))
    if w is not None: ext.set('cx',str(int(w)))
    if h is not None: ext.set('cy',str(int(h)))
def g(el,k):
    off=el.find('.//'+A+'off'); ext=el.find('.//'+A+'ext')
    return dict(x=int(off.get('x')),y=int(off.get('y')),w=int(ext.get('cx')),h=int(ext.get('cy')))[k]
prs=Presentation(src)
DATA={}
for si,kind in ((2,None),(3,'IMPL'),(4,'CR')):
    s=prs.slides[si-1]; tree=s.shapes._spTree
    els={sh.name:sh._element for sh in s.shapes}
    allrs=[r for r in REL if kind is None or r['kind']==kind]
    T=stats(allrs); DATA[kind or 'ALL']={'ALL':T}
    nid=[max(sh.shape_id for sh in s.shapes)+1]
    def add(proto,name):
        e=copy.deepcopy(proto); c=e.find('.//'+P+'cNvPr'); c.set('id',str(nid[0])); c.set('name',name); nid[0]+=1; tree.append(e); return e
    # prototypes from the TOTAL row (always has all elements) and any chip/caption
    shapes=list(s.shapes)
    def byname(nm): return next(sh._element for sh in shapes if sh.name==nm)
    rowtop=lambda key: g(byname('Row bg '+key),'y')
    RH=g(byname('Row bg TOTAL'),'h')
    def in_row(sh,key):
        y=rowtop(key); return sh.top>=y and sh.top<y+RH and sh.left>=2790865 and not sh.name.startswith(('Row bg','Connector','Empty row'))
    tot=[sh for sh in shapes if in_row(sh,'TOTAL')]
    def pick(pred): return copy.deepcopy(next(sh._element for sh in tot if pred(sh)))
    pr_rel=pick(lambda sh: sh.left==2790865)
    pr_bar={k:pick(lambda sh,k=k: sh.name=='Bar TOTAL '+k) for k in ('C','IP','YTS','OH','AF') if any(x.name=='Bar TOTAL '+k for x in tot)}
    pr_mix=pick(lambda sh: sh.has_text_frame and ' done ' in sh.text_frame.text)
    pr_avg=pick(lambda sh: sh.left==6784264)
    pr_2l=pick(lambda sh: sh.left==7737234)
    pr_par=pick(lambda sh: sh.left==9733933)
    pr_chip={k:pick(lambda sh,k=k: sh.name=='Chip TOTAL c7 '+k) for k in 'RAG'}
    cand=[sh for sh in shapes if sh.has_text_frame and re.match(r'^\d+ (NA|not released)$',sh.text_frame.text)]
    pr_cap=copy.deepcopy(cand[0]._element)
    pr_allnr=copy.deepcopy(next(sh._element for sh in shapes if sh.has_text_frame and sh.text_frame.text=='All not released'))
    pr_hot=pick(lambda sh: sh.left==15088718)
    nohot=[sh for sh in shapes if sh.has_text_frame and sh.text_frame.text=='No SIT DD red']
    pr_nohot=copy.deepcopy(nohot[0]._element) if nohot else None
    bar0=g(byname('Bar TOTAL C') if 'Bar TOTAL C' in els else pr_bar[list(pr_bar)[0]],'x'); barW=2693637; gap=27432
    chipx={c:{k:g(pr_chip[k],'x')+off for k in 'RAG'} for c,off in (('dd',0),('uat',12233845-10781700),('prd',13636573+ (12233845-12184428) -10781700))}
    colx={'dd':10732283,'uat':12184428,'prd':13636573}; colw=1452145
    for key in TW+['TOTAL']:
        rs=allrs if key=='TOTAL' else [r for r in allrs if r['tw']==key]
        if key!='TOTAL' and any(sh.name=='Empty row '+key for sh in shapes):
            assert not rs, (si,key,'now has releases'); continue
        assert rs, (si,key,'empty row needed')
        st=stats(rs); DATA[kind or 'ALL'][key]=st
        for sh in [sh for sh in shapes if in_row(sh,key)]: tree.remove(sh._element)
        y=rowtop(key)
        e=add(pr_rel,f'Releases {key}'); geom(e,y=y)
        if kind is None: set_paras(e,[f"{st['impl']} | {st['cr']}",f"{st['n']} total"])
        else: set_paras(e,[str(st['n']),f"{round(100*st['n']/T['n'])}% of total"])
        ks=[k for k in ('C','IP','YTS','OH','AF') if st[k]]
        avail=barW-gap*(len(ks)-1); x=bar0
        for k in ks:
            w=avail*st[k]/st['n']; proto=pr_bar[k] if k in pr_bar else pr_bar['OH']
            e=add(proto,f'Bar {key} {k}'); geom(e,x=x,y=y+128016,w=w); set_paras(e,[str(st[k])])
            if k not in pr_bar: set_fill(e,'F7D9DC')
            x+=w+gap
        e=add(pr_mix,f'Mix {key}'); geom(e,y=y+457200)
        set_paras(e,[f"{st['C']} done · {st['IP']} in progress · {st['YTS']} not started · {st['OH']+st['AF']} blocked"])
        e=add(pr_avg,f'Avg {key}'); geom(e,y=y); set_paras(e,[f"{st['avg']}%"])
        e=add(pr_2l,f'UT {key}'); geom(e,x=7737234,y=y); set_paras(e,[f"{round(100*st['ut']/st['n'])}%",f"{st['ut']} of {st['n']}"])
        e=add(pr_2l,f'Auto {key}'); geom(e,x=8690204,y=y,w=1043729); set_paras(e,[f"{round(100*st['auto']/st['n'])}%",f"{st['auto']} of {st['n']}"])
        e=add(pr_par,f'Par {key}'); geom(e,y=y); set_paras(e,[f"{st['par']} | {st['skip']}"])
        for col,capword in (('dd','NA'),('uat','not released'),('prd','not released')):
            r_,a_,g_,na=st[col]
            if r_+a_+g_==0:
                e=add(pr_allnr,f'{col} {key} none'); geom(e,x=colx[col],y=y,w=colw,h=RH); continue
            cy=y+128016 if na else y+246888
            for k,v in zip('RAG',(r_,a_,g_)):
                e=add(pr_chip[k],f'Chip {key} {col} {k}'); geom(e,x=chipx[col][k],y=cy); set_paras(e,[str(v)])
            if na:
                e=add(pr_cap,f'Cap {key} {col}'); geom(e,x=colx[col],y=y+457200,w=colw); set_paras(e,[f'{na} {capword}'])
        if st['hot']:
            e=add(pr_hot,f'Hot {key}'); geom(e,y=y)
            tx=e.find('.//'+P+'txBody'); ps=tx.findall(A+'p'); proto_p=copy.deepcopy(ps[0])
            for p in ps: tx.remove(p)
            for dd,lab in st['hot'][:2]:
                p=copy.deepcopy(proto_p); rs=p.findall(A+'r'); rs[0].find(A+'t').text=f'DD {dd}  '; rs[1].find(A+'t').text=lab; tx.append(p)
        else:
            e=add(pr_nohot if pr_nohot is not None else pr_hot,f'Hot {key}'); geom(e,x=15088718,y=y)
            if pr_nohot is None:
                tx=e.find('.//'+P+'txBody'); ps=tx.findall(A+'p')
                for p in ps[1:]: tx.remove(p)
                rs=ps[0].findall(A+'r'); ps[0].remove(rs[0]); rs[1].find(A+'t').text='No SIT DD red'
    # tiles + subtitle
    def txt(nm,texts): set_paras(byname(nm),texts)
    tb=[sh for sh in s.shapes if sh.name.startswith('TextBox')]
    def tile_vals(idx):  # TextBox (label, value, sub) after each Tile
        pass
    order=[sh for sh in s.shapes]
    def after(tilename,k):
        i=[j for j,sh in enumerate(order) if sh.name==tilename][0]
        texts=[sh for sh in order[i+1:i+6] if sh.name.startswith('TextBox')]
        return texts[k]._element
    def stcol(name,color): set_fill(byname(name),color)
    rag=lambda pct,lo,hi:'8B1E24' if pct<lo else '8C5319' if pct<hi else '1B5E20'
    sub=byname('Dashboard subtitle')
    if kind is None:
        set_paras(sub,[f"{T['n']} releases in SIT bucket  ·  {T['impl']} Implementation + {T['cr']} CR  ·  5 towers  ·  data as of {asof}"])
        set_paras(after('Tile 1',1),[str(T['n'])]); set_paras(after('Tile 1',2),[f"{T['impl']} Impl  ·  {T['cr']} CR"])
    else:
        nm='Implementation' if kind=='IMPL' else 'CR'
        set_paras(sub,[f"{T['n']} {nm} releases in SIT bucket  ·  5 towers  ·  data as of {asof}"])
        tws=sum(1 for t in TW if any(r['tw']==t for r in allrs))
        set_paras(after('Tile 1',1),[str(T['n'])]); set_paras(after('Tile 1',2),[f"across {tws} of 5 towers"])
    set_paras(after('Tile 2',1),[str(T['IP'])]); set_paras(after('Tile 2',2),[f"{T['C']} completed  ·  {T['YTS']} yet to start"])
    bl=T['OH']+T['AF']; set_paras(after('Tile 3',1),[str(bl)]); set_paras(after('Tile 3',2),[f"{round(100*bl/T['n'])}% of releases blocked"])
    stcol('Tile 3 status','8B1E24' if bl/T['n']>=0.25 else '8C5319' if bl else '1B5E20')
    up=round(100*T['ut']/T['n']); set_paras(after('Tile 4',1),[f'{up}%']); set_paras(after('Tile 4',2),[f"{T['ut']} of {T['n']} releases"]); stcol('Tile 4 status',rag(up,50,80))
    ap=round(100*T['auto']/T['n']); set_paras(after('Tile 5',1),[f'{ap}%']); set_paras(after('Tile 5',2),[f"{T['auto']} of {T['n']} releases"]); stcol('Tile 5 status',rag(ap,50,80))
    set_paras(after('Tile 6',1),[str(T['red'])]); set_paras(after('Tile 6',2),[f"of {T['rated']} rated releases"]); stcol('Tile 6 status','8B1E24' if T['red'] else '1B5E20')
prs.save(out)
json.dump(DATA,open(datajson,'w'),indent=1,ensure_ascii=False)
print({k:(v['ALL']['n'],v['ALL']['red'],v['ALL']['rated']) for k,v in DATA.items()})
