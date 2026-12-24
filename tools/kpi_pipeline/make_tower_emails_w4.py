"""Simple leadership email per tower, Week 4. Usage: make_tower_emails_w4.py model decks_dir out_dir preview_dir"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from email.message import EmailMessage
from email.utils import formatdate
from email.policy import SMTP
from mail_common import *
model, decks, outdir, prevdir = sys.argv[1:5]
REL=json.load(open(model))
CONTENT = {
 'ME': dict(
   hi=['3 Network International releases closed SIT this week: Chargeback Issuing Dashboard, ORA Bank Acquiring MIS Report and R3 Drop-2 MIS Report (Issuing, 4 banks).',
       '3 more NI dashboards entered SIT: Chargeback Acquiring (45% executed), Recon Acquiring (20%) and Recon Issuing (41%).',
       'PineLabs (ENBD) COF and Tokenization moved to 74% execution (from 7%); NeoLeap Migration is at 82 of 118 requirements tested.'],
   q=['The tower SIT RAG moved to Red (Amber last week): 4 of 10 rated releases are above 2 defects per requirement – NI Chargeback Issuing Dashboard (7.00), Chargeback Acquiring Dashboard (6.00), Recon Issuing Dashboard (3.00) and NeoLeap Migration (2.25, up from 1.95). None of them has unit test results.',
      'Unit test results are shared on 6 of 12 releases; the 2 NI MIS reports that shared them closed SIT with no defects.'],
   d=['NI Settlement R3 Drop-2 moved to 29-Dec (from 24-Dec), with 1 ADCB voucher still to be released; the 3 new NI dashboards and PineLabs COF and Tokenization are also due 29-Dec.',
      'Al Rajhi Vulnerability Report Enhancement moved to 31-Dec (from 25-Dec) and NeoLeap Migration to 29-Jan-2027 (from 31-Dec).',
      'Al Rajhi Branding & URL Revamp still has no SIT ETA, and PineLabs (WIO) AaniPay remains on hold pending bank approval.'],
   asks=[('Network International:', 'mandate unit test results and a Dev code-quality review on the Recon dashboards before the next drop, and release the last ADCB voucher so Settlement R3 Drop-2 meets 29-Dec.'),
         ('NeoLeap:', 'prioritise the Merchant and Bank portal fixes; 213 defects are logged against 82 requirements tested and there are no unit test results.'),
         ('Al Rajhi:', 'escalate the bank API URL for Branding & URL Revamp and close the Admin / Merchant portal retest so Vulnerability Report Enhancement meets 31-Dec.'),
         ('PineLabs:', 'escalate the WIO AaniPay transaction approval with the bank, and hold COF and Tokenization to 29-Dec.')]),
 'INDIA': dict(
   hi=['2 new SBI CRs entered SIT for the Gen 7 API compliance upgrade: CR_187 EIS Gen7 API migration (16% executed) and PCMS Gen 7 API migration (58%).',
       'SBI Phase 4 started execution (6 of 37 requirements tested); SBI Phase 3 is at 49 of 177.',
       'IndusInd M2P API moved to 92% execution (from 86%) and HDFC Recon 5.6 to 95% (from 93%).'],
   q=['6 of 15 rated releases are red on SIT defect density: IndusInd M2P (4.39), SBI Phase 2 (4.27), IPPB Recon Phase 2 (3.71), Kotak CMS Phase 2 (2.71), HDFC Recon 5.6 (2.44), SBI Phase 3 (2.14); none have unit test results.',
      'Unit test results are shared on only 2 of 16 releases.',
      'UAT leakage is red on Kotak Recon Phase 1 (21%) and amber on HDFC Recon 5.6 (4%).'],
   d=['SBI Phase 2, 3 and 4 are due 28-Dec (Phase 4 is at 5%); SBI CR_187 is due 31-Dec and PCMS Gen 7 API migration 06-Jan-2027.',
      'IndusInd M2P API is due 12-Jan-2027 and IPPB Recon Phase 2 15-Jan-2027; HDFC Recon 5.6 still shows a milestone of 20-09-2027, please confirm.',
      'SBI CR_222 moved to On Hold for the Gen & API changes and lost its 23-Dec ETA; CR-216 is Awaiting for Fix with no SIT ETA.'],
   asks=[('SBI:', 'confirm the Gen 7 API change plan (CR_222 on hold, 2 new CRs in SIT) and escalate defect-fix priority: Phase 2 and Phase 3 are red on SIT DD, CR_169, CR_155 and BLAZE API are on hold, and CR-216 awaits confirmation.'),
         ('Scope confirmation:', 'IPPB Raise Complaint API Changes (On Hold) and SBI CR_215 (Awaiting for Fix) dropped out of this week\'s lead decks while still open; please confirm whether they are closed or deferred.'),
         ('IndusInd M2P:', 'secure bank HSM and LDAP readiness and the pending bug fixes to hold 12-Jan.'),
         ('Code quality:', 'mandate unit test results before SIT drops; none of the 6 red-SIT-DD releases has them.')]),
 'EMERGING': dict(
   hi=['No release is red on SIT defect density.',
       'CBI MOTO Limits moved to 7 of 10 requirements tested (44% executed); CBI Monitoring Changes is at 87%.'],
   q=['Unit test results are not shared on any of the 3 releases, and there is no automation.'],
   d=['CBI MOTO Limits moved to 07-Jan-2027 (from 24-Dec); its API is still pending.'],
   asks=[('CBI Monitoring Changes:', 'get a committed fix release from Dev; 7 defects are open and SIT is on hold.'),
         ('ICICI Passport Number Phase 1:', 'confirm the Dedupe functionality release date; SIT has been on hold since Phase 1 completed on 24-Sep.'),
         ('CBI MOTO Limits:', 'agree priority for the pending API so the 07-Jan SIT ETA holds.'),
         ('Code quality:', 'mandate unit test results from Dev before SIT drops; none are shared across the tower.')]),
 'STRATEGIC': dict(
   hi=['OAB Critical Security Release closed SIT (100% executed) after reopening last week.',
       'FAB UAEDDS & Payout moved to 86% execution (from 80%); a new CR, FAB Transaction Link Identifier, entered SIT at 32%.',
       'Automation is in place on 12 of 19 releases and unit test results on 8 of 19.'],
   q=['6 of 18 rated releases are red on SIT defect density: FAB UAEDDS & Payout (7.00), OAB Critical Security Release (6.00, closed at this level), Benefit WebLogic-15c (5.75), Emirates ID (5.75), Aani Pay (4.00), NI Migration (2.27).',
      'UAT leakage is red on QNB Alahli Phase 1.3 (29%) and FAB UAEDDS & Payout (13%), and amber on Emirates ID (4%).',
      '11 of 19 releases run SIT and UAT in parallel, including the new Transaction Link Identifier.'],
   d=['ADCB Jawyan and Benefit WebLogic-15c are due today (24-Dec), both at 75% execution; the ADCB lead deck still shows Jawyan at 30-11-2026 and 12 / 11 requirements.',
      'FAB UAEDDS & Payout (moved from 20-Dec), FAB Transaction Link Identifier, and OAB Click to Pay and Omannet Ph-2 (19% executed) are due 28-Dec.',
      'QNB Phase 1.3 moved to 31-Dec (from 20-Dec), QNB Phase-2.1 is due 31-Dec and DU Phase 1 Migration moved to 03-Jan-2027; ADCB Dispute 1 & 2 is now On Hold due to UAT.'],
   asks=[('FAB (Magnati):', 'secure a dedicated SIT cycle, additional VDIs and BA support. UAEDDS & Payout (SIT DD 7.00, 13% UAT leakage) and Transaction Link Identifier are due 28-Dec in parallel with UAT, and 3 CRs remain on hold for GITEX.'),
         ('OAB:', 'provide deployment access so Click to Pay and Omannet Ph-2 can move from 19% to SIT close by 28-Dec, and the Samsung/Apple Pay sandbox accounts blocking OABSD-188.'),
         ('QNB Alahli and ADCB:', 'deliver the SIT defect fixes for QNB Phase 1.3 and Phase-2.1 and for Jawyan (due today), update the Jawyan milestone in the lead deck, and resolve the build sync for Dispute 1 & 2 and Cobadge.'),
         ('Bank dependencies and parallel SIT/UAT:', 'DU MPGS connectivity (Phase-2 on hold) and the K-NET Payment Orchestrator payload; enforce an SIT sign-off gate before UAT drops.')]),
 'PROCESSING': dict(
   hi=['Ujjivan YSP integration closed SIT and moved to production; 6 releases are now live.',
       'A new Switch CR entered SIT: PSB OTP for Cash Withdrawal (test case preparation in progress).',
       'KVB V7 Migration moved to 55% execution (from 45%), with Onus ATM testing started.'],
   q=['2 of 15 rated releases are red on SIT defect density: Bandhan ATM Acquirer Reconciliation (6.50, no unit test results, 0% automation) and PSB Bulk Profile Update (4.80, SIT and UAT in parallel, no unit test results).',
      'None of the 5 CMS CRs (4 PSB, Ujjivan PGK) or Bandhan has unit test results; Tango has them on 8 of 11.'],
   d=['SADAD Mandate Release is due tomorrow (25-Dec) at 83%; Bandhan is due 28-Dec at 37%; PSB OTP is due 14-Jan-2027 and KVB V7 Migration 15-Jan-2027.',
      'KVB PBF File Automation is now On Hold awaiting PBF files from the bank (it was due 24-Dec).',
      'Ujjivan PGK indent moved to Awaiting for Fix (the dispatch upload API is not pushing status to the bank) and lost its 21-Dec ETA; all 4 PSB CRs still have no SIT ETA.'],
   asks=[('PSB and Ujjivan:', 'get committed fix dates and SIT ETAs from Dev for the 4 PSB CRs and Ujjivan PGK indent, all Awaiting for Fix.'),
         ('Code quality:', 'mandate unit test results for Bandhan and the CMS CRs before SIT drops; Bandhan is at SIT DD 6.50.'),
         ('KVB:', 'obtain the PBF files from the bank, and bank connectivity and ATM availability for V7 Migration (2 of 12 requirements tested against 15-Jan).'),
         ('SADAD:', 'close the AMEX and MC mandate tests to hold 25-Dec.')]),
}
F2="font-family:Calibri,'Segoe UI',Arial,sans-serif;font-size:11pt;color:#30343B;line-height:1.45;"
P=f'<p style="{F2}margin:0 0 12px 0;">'
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def ul(items): return f'<ul style="{F2}margin:0 0 12px 0;padding-left:22px;">'+''.join(f'<li style="margin-bottom:3px;">{esc(x)}</li>' for x in items)+'</ul>'
for tw,fname in FILES.items():
    c=tstats([r for r in REL if r['tw']==tw]); k=CONTENT[tw]; name=TOWER_NAME[tw]
    deck=os.path.join(decks,f'{fname}_IQA_KPI_Dec2026_Week4.pptx')
    intro=f'Here is the quality and SIT delivery status for {name} for the fourth week of December (data as of 24-Dec-2026), and where we need your support.'
    line=(f'{c["n"]} releases in SIT ({c["impl"]} Implementation, {c["cr"]} CR) | {c["done"]} completed SIT | {c["live"]} live in production | '
          f'{c["blocked"]} blocked | unit tests shared {c["ut"]} of {c["n"]} | SIT DD red {c["red"]} of {c["rated"]} (SIT RAG {c["rag"].title()})')
    subject=f'{name} | Quality & SIT Delivery Status | December 2026 – Week 4'
    html='\n'.join([f'<html><head><meta charset="utf-8"></head><body style="{F2}">',f'{P}Hi all,</p>',f'{P}{esc(intro)}</p>',
        f'{P}<b>Highlights</b></p>',ul(k['hi']),f'{P}<b>Quality focus</b></p>',ul(k['q']),f'{P}<b>Dates at risk</b></p>',ul(k['d']),
        f'{P}<b>This week:</b> {esc(line)}</p>',f'<p style="{F2}margin:16px 0 6px 0;font-size:12pt;"><b>YOUR SUPPORT NEEDED</b></p>',
        f'<ol style="{F2}margin:0 0 12px 0;padding-left:22px;">'+''.join(f'<li style="margin-bottom:4px;"><b>{esc(a)}</b> {esc(b)}</li>' for a,b in k['asks'])+'</ol>',
        f'{P}Release-level detail is in the attached deck.</p>',f'{P}Regards,<br>[Your name]<br>IQA – {esc(name)}</p>','</body></html>'])
    plain='\n'.join(['Hi all,','',intro,'','Highlights']+['- '+x for x in k['hi']]+['','Quality focus']+['- '+x for x in k['q']]+
        ['','Dates at risk']+['- '+x for x in k['d']]+['','This week: '+line,'','YOUR SUPPORT NEEDED']+
        [f'{i}. {a} {b}' for i,(a,b) in enumerate(k['asks'],1)]+['','Release-level detail is in the attached deck.','','Regards,','[Your name]',f'IQA – {name}'])
    msg=EmailMessage(policy=SMTP); msg['Subject']=subject; msg['Date']=formatdate(localtime=False); msg['X-Unsent']='1'
    msg.set_content(plain); msg.add_alternative(html,subtype='html')
    msg.add_attachment(open(deck,'rb').read(),maintype='application',subtype='vnd.openxmlformats-officedocument.presentationml.presentation',filename=os.path.basename(deck))
    out=os.path.join(outdir,f'{fname}_Email_Dec2026_Week4.eml'); open(out,'wb').write(msg.as_bytes())
    open(os.path.join(prevdir,f'{fname}_email.html'),'w').write(html)
    print(os.path.basename(out),len(plain.split()),'words |',line)
