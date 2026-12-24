"""Split the main deck into one deck per tower (divider + 4 status/KPI slides). Usage: split_towers.py deck outdir WeekN"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pptx import Presentation
from mail_common import FILES
deck,outdir,wk=sys.argv[1:4]
RANGES={'ME':range(5,10),'INDIA':range(10,15),'EMERGING':range(15,20),'STRATEGIC':range(20,25),'PROCESSING':range(25,30)}
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
for tw,rng in RANGES.items():
    prs=Presentation(deck); sl=prs.slides._sldIdLst; ids=list(sl)
    for i,el in enumerate(ids,1):
        if i not in rng:
            prs.part.drop_rel(el.get(R)); sl.remove(el)
    out=os.path.join(outdir,f'{FILES[tw]}_IQA_KPI_Dec2026_{wk}.pptx'); prs.save(out)
    titles=[next((sh.text_frame.text[:45] for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip()),'') for s in prs.slides]
    assert len(titles)==5; print(os.path.basename(out),titles)
