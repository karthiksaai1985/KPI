"""Hi-fi leadership email, Week 4. Usage: make_hitech_w4.py model deck out.eml preview.html"""
import sys, os, json, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from email.message import EmailMessage
from email.utils import formatdate
from email.policy import SMTP
from mail_common import *
model, deck, out, prev = sys.argv[1:5]
REL=json.load(open(model)); TW=list(TOWER_NAME)
T=tstats(REL); S={t:tstats([r for r in REL if r['tw']==t]) for t in TW}
assert (T['n'],T['blocked'],T['red'],T['rated'],T['ut'],T['done'],T['live'])==(67,29,18,61,24,12,6), T
ASOF='24-Dec-2026'
SUBJECT='IQA Quality & SIT Delivery Status | December 2026 – Week 4 | 5 towers'
PRE=f"5 releases closed SIT this week · {T['blocked']} of {T['n']} blocked · 2 SIT dates due today · support needed on 5 items."
INTRO=(f"Here is the quality and SIT delivery status for the fourth week of December across our 5 towers (data as of {ASOF}), and where we need your support. "
       f"5 releases closed SIT this week and 9 new releases entered SIT, taking the bucket to {T['n']} (64 last week). "
       f"{T['blocked']} of {T['n']} releases are blocked (27 last week), and 2 SIT dates fall due today.")
HIGHLIGHTS=[('5 releases closed SIT this week','– NI Chargeback Issuing Dashboard, NI ORA Bank Acquiring MIS Report, NI R3 Drop-2 MIS Report (Issuing, 4 banks), OAB Critical Security Release and Ujjivan YSP integration.'),
 ('Ujjivan YSP integration moved to production','– 6 releases are now live, all in Processing.'),
 ('9 new releases entered SIT','– 5 NI Recon releases (2 MIS reports, 3 dashboards), SBI CR_187 EIS Gen7 API migration and PCMS Gen 7 API migration, PSB OTP for Cash Withdrawal and FAB Transaction Link Identifier.'),
 ('Execution moved forward','– PineLabs COF & Tokenization at 74% (from 7%), IndusInd M2P API at 92%, HDFC Recon 5.6 at 95% and KVB V7 Migration at 55%; SBI Phase 4 started execution (6 of 37 requirements).')]
QUALITY=[(f"Red SIT defect density rose to {T['red']} of {T['rated']} rated releases",'(15 of 57 last week) – new: NI Chargeback Acquiring Dashboard 6.00, NI Recon Issuing Dashboard 3.00 and NeoLeap Migration 2.25 (from 1.95); highest: FAB UAEDDS & Payout 7.00, NI Chargeback Issuing Dashboard 7.00 and Bandhan ATM Acquirer Recon 6.50.'),
 ('Major Accounts – ME moved to RED','– 4 of 10 rated releases are above 2 defects per requirement (3 NI dashboards and NeoLeap Migration), none with unit test results.'),
 (f"Unit test results are shared on only {round(100*T['ut']/T['n'])}% of releases",f"({T['ut']} of {T['n']}); 15 of the 18 red-SIT-DD releases have none."),
 ('UAT leakage is red on 3 releases','– QNB Phase 1.3 (29%), Kotak Recon Phase 1 (21%) and FAB UAEDDS & Payout (13%); 14 releases run SIT and UAT in parallel, 11 in Strategic.')]
DATES=[('2 SIT dates fall due today (24-Dec)','– ADCB Jawyan (Awaiting for Fix, 75% executed) and Benefit WebLogic-15c (75%, SIT DD 5.75); SADAD Mandate Release is due tomorrow at 83%.'),
 ('17 releases are due 28–31 Dec','– 8 on 28-Dec (SBI Phase 2, 3 and 4, FAB UAEDDS and Transaction Link Identifier, OAB Click to Pay and Omannet at 19%, Bandhan), 5 on 29-Dec (NI Settlement R3 Drop-2, 3 NI dashboards, PineLabs COF) and 4 on 31-Dec.'),
 ('Dates pushed out:','NeoLeap Migration to 29-Jan-2027 (from 31-Dec), CBI MOTO Limits to 07-Jan-2027 (from 24-Dec), DU Phase 1 Migration to 03-Jan-2027, QNB Phase 1.3 to 31-Dec (from 20-Dec), FAB UAEDDS to 28-Dec, NI Settlement R3 and PineLabs COF to 29-Dec, Al Rajhi Vulnerability to 31-Dec.'),
 ('7 releases have no SIT ETA','– Al Rajhi Branding, SBI CR-216, Ujjivan PGK indent and all 4 PSB Bulk CRs.')]
ASKS=[('Network International, ME:','mandate unit test results and a Dev code-quality review on the Recon dashboards. Chargeback Issuing closed SIT at DD 7.00, Chargeback Acquiring is at 6.00 and Recon Issuing at 3.00, none with unit test results; release the last ADCB voucher so Settlement R3 Drop-2 meets 29-Dec.'),
 ('Defect-fix turnaround:','get committed fix dates from Dev leads. 11 releases are Awaiting for Fix, including the 4 PSB CRs, SBI CR-216 and Ujjivan PGK indent with no SIT ETA, QNB Phase 1.3 (29% UAT leakage) and 2.1, ADCB Jawyan (due today) and Al Rajhi Vulnerability Report.'),
 ('FAB (Magnati), Strategic:','secure a dedicated SIT cycle, additional VDIs and BA support. UAEDDS & Payout (SIT DD 7.00, 13% UAT leakage) and the new Transaction Link Identifier are both due 28-Dec and run in parallel with UAT; three CRs remain on hold for GITEX.'),
 ('Code quality and parallel SIT/UAT:','mandate unit test results before SIT drops and an SIT sign-off gate before UAT. 15 of 18 red-SIT-DD releases have no unit test results, and 14 releases run in parallel (Benefit WebLogic-15c is at 5.75 and due today).'),
 ('Bank-side blockers:','escalate the KVB PBF files (now on hold), the SBI Gen 7 API changes holding CR_222, PineLabs (WIO) AaniPay approval, the Al Rajhi API URL, IDBI SIT confirmation, the K-NET payload, OAB Samsung/Apple Pay sandbox, DU MPGS connectivity and IndusInd HSM / LDAP.')]
e=H.escape
def section(label,bg,fg,items):
    rows=''.join(f'<tr><td width="14" valign="top" style="padding:7px 0 0 0;"><span style="display:inline-block;width:7px;height:7px;border-radius:4px;background:#{fg};"></span></td><td style="{F}font-size:13px;color:#30343B;line-height:19px;padding:2px 0 5px 0;"><b>{e(a)}</b> {e(b)}</td></tr>' for a,b in items)
    return (f'<tr><td style="padding:18px 28px 0 28px;"><div style="padding-bottom:6px;"><span style="{F}display:inline-block;background:#{bg};color:#{fg};font-size:12px;font-weight:700;padding:2px 9px;border-radius:10px;white-space:nowrap;">{label}</span></div>'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{rows}</table></td></tr>')
def tile(label,val,sub,dot=None):
    d=f'<span style="display:inline-block;width:8px;height:8px;border-radius:4px;background:#{dot};"></span>&nbsp;' if dot else ''
    return (f'<td width="25%" valign="top" bgcolor="#F7F8F9" style="background:#F7F8F9;border:1px solid #E3E5E8;padding:10px 12px;"><div style="{F}font-size:11px;color:#595959;font-weight:600;">{d}{label}</div>'
            f'<div style="{F}font-size:26px;font-weight:700;color:#30343B;line-height:32px;">{val}</div><div style="{F}font-size:11px;color:#7F7F7F;">{sub}</div></td>')
TD=f"{F}font-size:13px;color:#30343B;padding:7px 8px;border-bottom:1px solid #E3E5E8;text-align:center;"
TH=f"{F}font-size:11px;font-weight:700;color:#FFFFFF;padding:7px 8px;text-align:center;line-height:14px;"
RAGC={'RED':('F7D9DC','8B1E24'),'AMBER':('FCF3CF','8C5319'),'GREEN':('D9F2D0','1B5E20')}
def trow(name,s,total=False):
    bg='background:#EDEEF0;' if total else ''; b='font-weight:700;' if total else ''
    blk=lambda v: f'<td style="{TD}{bg}{b}{"color:#8B1E24;font-weight:700;" if v else ""}">{v}</td>'
    pl=lambda v: f'<td style="{TD}{bg}{b}">{v}</td>'
    rb,rf=RAGC[s['rag']]
    return (f'<tr><td style="{TD}{bg}text-align:left;font-weight:700;">{e(name)}</td>'+pl(s['crrel'])+blk(s['crblk'])+pl(s['prel'])+blk(s['pblk'])+pl(s['live'])+
            f'<td style="{TD}{bg}"><span style="{F}display:inline-block;background:#{rb};color:#{rf};font-size:10px;font-weight:700;padding:2px 9px;border-radius:10px;white-space:nowrap;">{s["rag"]}</span><div style="{F}font-size:10px;color:#7F7F7F;padding-top:2px;">{s["red"]} of {s["rated"]} red</div></td></tr>')
asks=''
for i,(a,b) in enumerate(ASKS,1):
    bt='border-top:1px solid #F0C4C9;' if i>1 else ''
    asks+=(f'<tr><td width="34" valign="top" style="{bt}padding:11px 0 11px 14px;"><div style="{F}width:22px;height:22px;line-height:22px;border-radius:11px;background:#8B1E24;color:#FFFFFF;font-size:12px;font-weight:700;text-align:center;">{i}</div></td>'
           f'<td style="{bt}padding:11px 14px 11px 6px;{F}font-size:13px;color:#595959;line-height:19px;"><b style="color:#30343B;font-size:14px;">{e(a)}</b> {e(b)}</td></tr>\n')
html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>IQA Quality &amp; SIT Delivery Status – December 2026 Week 4</title></head>
<body style="margin:0;padding:0;background:#F3F4F6;">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{e(PRE)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#F3F4F6" style="background:#F3F4F6;"><tr><td align="center" style="padding:24px 12px;">
<table role="presentation" width="680" cellpadding="0" cellspacing="0" border="0" bgcolor="#FFFFFF" style="width:680px;max-width:680px;background:#FFFFFF;border:1px solid #E3E5E8;">
<tr><td bgcolor="#333333" style="background:#333333;padding:22px 28px;">
<div style="{F}font-size:11px;letter-spacing:2px;color:#BFBFBF;text-transform:uppercase;">IQA · Weekly quality &amp; SIT delivery status</div>
<div style="{F}font-size:23px;font-weight:700;color:#FFFFFF;padding-top:4px;">All Towers – December 2026, Week 4</div>
<div style="{F}font-size:12px;color:#D9D9D9;padding-top:3px;">Data as of {ASOF} &nbsp;|&nbsp; 5 towers &nbsp;|&nbsp; {T['n']} releases in SIT</div></td></tr>
<tr><td bgcolor="#C8102E" style="background:#C8102E;height:4px;line-height:4px;font-size:0;">&nbsp;</td></tr>
<tr><td style="padding:22px 28px 0 28px;{F}font-size:14px;color:#30343B;line-height:21px;">Hi all,<br><br>{e(INTRO)}</td></tr>
{section('Highlights','D9F2D0','1B5E20',HIGHLIGHTS)}
{section('Quality focus','FCF3CF','8C5319',QUALITY)}
{section('Dates at risk','F7D9DC','8B1E24',DATES)}
<tr><td style="padding:18px 22px 0 22px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="6" border="0"><tr>
{tile('Releases in SIT',T['n'],f"{T['impl']} Impl · {T['cr']} CR")}
{tile('Completed SIT',T['done'],f"{T['live']} moved to production",'1B5E20')}
{tile('Blocked',T['blocked'],f"{T['crblk']} CR · {T['pblk']} Project",'8B1E24')}
{tile('Unit tests shared',f"{round(100*T['ut']/T['n'])}%",f"{T['ut']} of {T['n']} releases",'8B1E24')}
</tr></table></td></tr>
<tr><td style="padding:20px 28px 0 28px;"><div style="{F}font-size:11px;letter-spacing:1px;color:#7F7F7F;text-transform:uppercase;padding-bottom:8px;">Tower snapshot</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border:1px solid #E3E5E8;"><tr bgcolor="#333333" style="background:#333333;"><td style="{TH}text-align:left;">Tower</td><td style="{TH}">CR<br>Released</td><td style="{TH}">CR<br>Blocked</td><td style="{TH}">Project<br>Released</td><td style="{TH}">Project<br>Blocked</td><td style="{TH}">Go-Live<br>Released</td><td style="{TH}">SIT RAG</td></tr>
{''.join(trow(TOWER_NAME[t],S[t]) for t in TW)}
{trow('All Towers',T,True)}
</table></td></tr>
<tr><td style="padding:22px 28px 0 28px;"><div style="{F}font-size:15px;font-weight:800;letter-spacing:1px;color:#8B1E24;text-transform:uppercase;padding-bottom:8px;">Your support needed</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#FDF3F4" style="background:#FDF3F4;border:2px solid #8B1E24;">
{asks}</table></td></tr>
<tr><td style="padding:20px 28px 24px 28px;{F}font-size:14px;color:#30343B;line-height:21px;">
Tower-level and release-level detail is in the attached deck.<br><br>Regards,<br><b>[Your name]</b><br><span style="color:#7F7F7F;">IQA – Quality Assurance</span></td></tr>
<tr><td bgcolor="#F7F8F9" style="background:#F7F8F9;border-top:1px solid #E3E5E8;padding:10px 28px;{F}font-size:10px;color:#7F7F7F;line-height:15px;">Source: {os.path.basename(deck)} (data as of {ASOF}). Released = SIT completed; Go-Live Released = moved to production. SIT RAG is per tower from SIT defect density: Red when 25% or more of rated releases are above 2 defects per requirement, Amber when any are.</td></tr>
</table></td></tr></table></body></html>'''
plain=['Hi all,','',INTRO,'']
for t,items in (('HIGHLIGHTS',HIGHLIGHTS),('QUALITY FOCUS',QUALITY),('DATES AT RISK',DATES)):
    plain+= [t]+[f'- {a} {b}' for a,b in items]+['']
plain+=[f"AT A GLANCE: {T['n']} releases in SIT ({T['impl']} Impl, {T['cr']} CR) | {T['done']} completed SIT ({T['live']} in production) | {T['blocked']} blocked | unit tests shared {T['ut']} of {T['n']}",'','TOWER SNAPSHOT (CR released / CR blocked / Project released / Project blocked / Go-live / SIT RAG)']
plain+=[f"- {TOWER_NAME[t]}: {S[t]['crrel']} / {S[t]['crblk']} / {S[t]['prel']} / {S[t]['pblk']} / {S[t]['live']} / {S[t]['rag']} ({S[t]['red']} of {S[t]['rated']} red)" for t in TW]
plain+=[f"- All Towers: {T['crrel']} / {T['crblk']} / {T['prel']} / {T['pblk']} / {T['live']} / {T['rag']} ({T['red']} of {T['rated']} red)",'','YOUR SUPPORT NEEDED']
plain+=[f'{i}. {a} {b}' for i,(a,b) in enumerate(ASKS,1)]+['','Tower-level and release-level detail is in the attached deck.','','Regards,','[Your name]','IQA – Quality Assurance']
msg=EmailMessage(policy=SMTP); msg['Subject']=SUBJECT; msg['Date']=formatdate(localtime=False); msg['X-Unsent']='1'
msg.set_content('\n'.join(plain)); msg.add_alternative(html,subtype='html')
msg.add_attachment(open(deck,'rb').read(),maintype='application',subtype='vnd.openxmlformats-officedocument.presentationml.presentation',filename=os.path.basename(deck))
open(out,'wb').write(msg.as_bytes()); open(prev,'w').write(html)
print('ok',{t:(S[t]['rag'],S[t]['red'],S[t]['rated']) for t in TW})
