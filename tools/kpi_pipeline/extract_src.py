import sys, json, glob, os, re
from pptx import Presentation
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
def fill(c):
    tcPr=c._tc.tcPr
    if tcPr is None: return ''
    s=tcPr.find(A+'solidFill')
    if s is None or not len(s): return ''
    e=s[0]; return e.get('val') or ''
rows=[]
for f in sorted(glob.glob(os.path.join(sys.argv[1],'*.pptx'))):
    p=Presentation(f)
    for si,s in enumerate(p.slides,1):
        title=''
        for sh in s.shapes:
            if sh.has_text_frame and sh.text_frame.text.strip() and ('Status' in sh.text_frame.text or 'KPI' in sh.text_frame.text) and len(sh.text_frame.text)<120:
                title=sh.text_frame.text.strip().replace('\n',' ')
        for sh in s.shapes:
            if not sh.has_table: continue
            t=sh.table; hdr=[c.text.strip().replace('\n',' ') for c in t.rows[0].cells]
            for r in list(t.rows)[1:]:
                rows.append(dict(file=os.path.basename(f),slide=si,title=title,hdr=hdr,cells=[c.text.strip().replace('\n',' ') for c in r.cells],fills=[fill(c) for c in r.cells]))
json.dump(rows,open(sys.argv[2],'w'),indent=0)
print(len(rows))
