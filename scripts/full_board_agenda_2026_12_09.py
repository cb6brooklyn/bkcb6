"""Builds event-2026-12-09-full-board.html from the application pages."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def rd(s):
    return open(os.path.join(ROOT, s, 'index.html')).read()

def okb(a):
    m = re.search(r'<div class="okb[^"]*">.*?</ol></div>', a, re.S).group(0)
    return re.sub(r'<p class="what">.*?</p>', '', m, flags=re.S)

def summ(a):
    return re.search(r'<p class="pf-sum">(.*?)</p>', a, re.S).group(1).strip()

def bl(a):
    return re.search(r'<div class="bl">(.*?)</div>', a).group(1)

PROC = {
 'sla': ('How a liquor license application moves',
   '<ol class="pr"><li><b>30-day notice.</b> The applicant notifies CB6 at least 30 days before applying to the NYS Liquor Authority (SLA).</li>'
   '<li><b>CB6 committee.</b> The Business Affairs &amp; Licenses Committee hears the applicant and the public and votes on a recommendation.</li>'
   '<li><b>CB6 Full Board.</b> The board votes and sends CB6\'s recommendation to the SLA.</li>'
   '<li><b>SLA decides.</b> The SLA grants or denies the license. CB6\'s recommendation is advisory.</li></ol>'),
 'ulurp': ('How a rezoning (ULURP) moves',
   '<ol class="pr"><li><b>City Planning certifies</b> the application as complete. That starts the public review clock.</li>'
   '<li><b>CB6</b> has 60 days to hold a public hearing and vote. The committee recommends and the Full Board votes.</li>'
   '<li><b>Brooklyn Borough President</b> has 30 days to make a recommendation.</li>'
   '<li><b>City Planning Commission</b> has 60 days to hold a hearing and vote.</li>'
   '<li><b>City Council</b> has 50 days to vote. The local Council Member\'s position usually decides it.</li>'
   '<li><b>Mayor</b> has 5 days to veto. The Council can override.</li></ol>'
   '<p class="pn">CB6\'s and the Borough President\'s votes are advisory. The dates for each step are in the timeline above.</p>'),
 'lpc': ('How a Landmarks application moves',
   '<ol class="pr"><li><b>Filed with Landmarks.</b> Work in a historic district that needs a Certificate of Appropriateness goes to the Landmarks Preservation Commission (LPC).</li>'
   '<li><b>CB6 committee.</b> The Landmarks, Land Use &amp; Housing Committee hears the applicant and the public and votes on a recommendation.</li>'
   '<li><b>CB6 Full Board.</b> The board votes and sends CB6\'s recommendation to the LPC.</li>'
   '<li><b>LPC decides.</b> The LPC holds a public hearing and approves, approves with changes, or denies. CB6\'s recommendation is advisory.</li></ol>'),
}

ITEMS = [
 ('A. Business Affairs &amp; Licenses', '/cb6-business-affairs-licenses-committee-logo.png', '#0b5b63',
  'Motion anticipated on the following application to the State Liquor Authority for a new on-premises liquor license:',
  [('661sackett', '661 Sackett Street', 'Dice Bar LLC (Dice) · between 4th and 5th Avenues', '/assets/agency-logos/nysla.png', 'SLA · New on-premises liquor license', 'sla')]),
 ('B. Landmarks, Land Use &amp; Housing', '/cb6-landmarks-land-use-housing-committee-logo.png', '#953f28',
  'Motion anticipated on the following application to the Department of City Planning (ULURP Nos. 270102ZMK and N270103ZRK) for a zoning map amendment and a zoning text amendment:',
  [('424hoyt', '424 Hoyt Street', 'Between 4th and 5th Streets · rezone M1-4 to M1-4/R8X', '/site-icons/agencies/dcp.png', 'ULURP · Rezoning', 'ulurp')]),
 (None, None, '#953f28',
  'Motion anticipated on the following applications to the Landmarks Preservation Commission for a Certificate of Appropriateness:',
  [('240berkeley', '240 Berkeley Place', 'Park Slope Historic District', '/site-icons/agencies/lpc-seal.png', 'LPC · Certificate of Appropriateness', 'lpc'),
   ('138kane', '138 Kane Street', 'Cobble Hill Historic District', '/site-icons/agencies/lpc-seal.png', 'LPC · Certificate of Appropriateness', 'lpc')]),
]

n = 0
body = ''
for head, logo, col, intro, apps in ITEMS:
    if head:
        body += f'<div class="cmt" style="--c:{col}"><img src="{logo}" alt=""><h3>{head}</h3></div>'
    body += f'<p class="intro">{intro}</p>'
    for slug, addr, sub, alogo, ty, proc in apps:
        n += 1
        a = rd(slug)
        pt, pb = PROC[proc]
        body += (f'<div class="it" id="{slug}" style="--c:{col}"><div class="ih"><span class="num">{n}</span><img src="{alogo}" alt="">'
                 f'<div><span class="ty">{ty}</span><strong>{addr}</strong><span class="sb">{sub}</span></div></div>'
                 f'<p class="sum">{summ(a)}</p>{okb(a)}'
                 f'<details class="pd"><summary>{pt}</summary>{pb}</details>'
                 f'<a class="go" href="/{slug}/">Application page, presentation and comment form &rarr;</a></div>')

css_okb = open(os.path.join(ROOT, '138kane', 'index.html')).read()
css_okb = re.search(r'(\.okb\{.*?\.okb\.tl \.what\{display:none\})', css_okb, re.S).group(1)

ZOOM = 'https://zoom.us/webinar/register/WN_7NWuHZp-S364GrIM68kMkw'
ICS = ('BEGIN:VCALENDAR\\nVERSION:2.0\\nBEGIN:VEVENT\\nDTSTART;TZID=America/New_York:20261209T183000\\nDTEND;TZID=America/New_York:20261209T210000\\n'
       'SUMMARY:CB6 Full Board Meeting\\nLOCATION:Van Alen Institute, 303 Bond Street, Brooklyn\\nDESCRIPTION:Register for Zoom: ' + ZOOM + '\\nEND:VEVENT\\nEND:VCALENDAR')

html = f'''<!DOCTYPE html>
<html lang="en">
<head><meta name="apple-itunes-app" content="app-id=6813967208">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CB6 Full Board Meeting | Wed Dec 9, 2026</title>
<meta name="description" content="Brooklyn Community Board 6 Full Board meeting, Wednesday December 9, 2026 at 6:30pm at Van Alen Institute, 303 Bond Street and on Zoom. Agenda, status and process for each item.">
<meta property="og:title" content="CB6 Full Board Meeting | Wed Dec 9, 6:30pm">
<meta property="og:description" content="Agenda: 661 Sackett Street liquor license, 424 Hoyt Street rezoning, 240 Berkeley Place and 138 Kane Street Landmarks applications.">
<meta property="og:image" content="https://bkcb6.app/flyer-cb6-full-board-2026-12-09.png">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:url" content="https://bkcb6.app/event-2026-12-09-full-board.html">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{font-family:'DM Sans',sans-serif;background:#f8f7f4;color:#0d1b4b}}
.top-bar{{background:#0d1b4b;border-bottom:3px solid #f47920;padding:10px 16px;display:flex;gap:10px;align-items:center}}
.top-bar h1{{font-size:.92rem;font-weight:700;color:#fff}}.top-bar h1 span{{color:#f47920}}
.top-bar a.back{{color:#9aa3c0;font-size:.8rem;text-decoration:none;font-family:'DM Mono',monospace;margin-left:auto}}
.wrap{{max-width:900px;margin:0 auto;padding:18px 16px 28px}}
.event{{background:#fff;border:1.5px solid #f47920;border-radius:10px;overflow:hidden}}
.event-head{{display:flex;gap:14px;align-items:flex-start;padding:16px 18px 12px;border-bottom:1px solid #e5e2db}}
.cal{{flex-shrink:0;width:64px;border:1.5px solid #f47920;border-radius:8px;overflow:hidden;text-align:center;background:#fff}}
.cal .m{{background:#f47920;color:#fff;font-size:.62rem;font-family:'DM Mono',monospace;letter-spacing:.06em;padding:3px 0}}
.cal .d{{font-size:1.7rem;font-weight:700;line-height:1.15;padding:3px 0 1px}}.cal .w{{font-size:.62rem;padding-bottom:5px}}
.event-head h2{{font-size:1.05rem;line-height:1.3}}.event-head .when{{font-size:.85rem;color:#4a4a5a;margin-top:4px}}
.actions{{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}}
.btn{{display:inline-block;padding:6px 11px;border-radius:6px;font-size:.78rem;font-weight:700;text-decoration:none;border:1.5px solid #f47920;color:#0d1b4b;background:#fff}}
.btn.primary{{background:#f47920;color:#fff}}
.note{{padding:10px 18px;background:#fbf3ea;border-bottom:1px solid #e5e2db;font-size:.84rem;line-height:1.45;color:#222}}
.ag{{padding:14px 18px 4px}}
.ag ol.rm{{list-style:none;font-size:.86rem;line-height:1.7;color:#222}}
.ag ol.rm b{{font-family:'DM Mono',monospace;font-weight:500;color:#6b6760;display:inline-block;width:34px}}
.items{{padding:4px 16px 14px}}
.cmt{{display:flex;align-items:center;gap:10px;margin:14px 0 4px;padding-bottom:6px;border-bottom:2px solid var(--c)}}
.cmt img{{width:40px;height:40px;border-radius:8px;border:1px solid #ddd}}
.cmt h3{{font-size:.98rem;color:var(--c)}}
.intro{{font-size:.8rem;line-height:1.45;color:#555;margin:8px 0 8px}}
.it{{background:#fff;border:1px solid #ddd8cc;border-left:4px solid var(--c);border-radius:8px;padding:12px 12px 10px;margin:0 0 10px;scroll-margin-top:70px}}
.ih{{display:flex;gap:10px;align-items:center}}
.ih .num{{flex-shrink:0;width:24px;height:24px;border-radius:50%;background:var(--c);color:#fff;font:700 .76rem/24px 'DM Sans',sans-serif;text-align:center}}
.ih img{{width:42px;height:42px;border-radius:8px;border:1px solid #ddd;flex-shrink:0}}
.ih .ty{{display:block;font:600 .62rem/1.3 'DM Mono',monospace;letter-spacing:.05em;text-transform:uppercase;color:var(--c)}}
.ih strong{{display:block;font-size:1rem}}.ih .sb{{display:block;font-size:.76rem;color:#666}}
.sum{{font-size:.84rem;line-height:1.45;color:#222;margin:8px 0 0}}
{css_okb}
.okb{{margin:10px 0 4px;padding:10px 12px}}
.okb h3{{font-size:1.05rem}}
.stg li{{cursor:default}}
.stg li.p{{background:#fdf1dc;margin:0 -12px;padding:6px 4px;border-radius:8px;border-top-color:transparent}}
.stg li.p+li{{border-top-color:transparent}}
.stg .lg{{width:40px;height:40px}}
details.pd{{margin-top:8px;border-top:1px solid #ece8de;padding-top:6px}}
details.pd>summary{{list-style:none;cursor:pointer;font-size:.82rem;font-weight:700;color:#0d1b4b}}
details.pd>summary::-webkit-details-marker{{display:none}}
details.pd>summary:after{{content:' \\25BE'}}details.pd[open]>summary:after{{content:' \\25B4'}}
ol.pr{{margin:8px 0 0 18px;font-size:.8rem;line-height:1.45;color:#222}}ol.pr li{{margin-bottom:4px}}
.pn{{font-size:.76rem;color:#555;margin-top:4px}}
.go{{display:inline-block;margin-top:8px;font-size:.8rem;font-weight:700;color:#0d1b4b;text-decoration:none;border-bottom:1.5px solid var(--c)}}
.foot{{padding:10px 16px;font-size:.66rem;font-family:'DM Mono',monospace;color:#888;text-align:center}}.foot a{{color:#0d1b4b}}
@media(max-width:520px){{.event-head{{padding:12px 12px 10px;gap:10px}}.cal{{width:56px}}.cal .d{{font-size:1.4rem}}.items{{padding:4px 10px 12px}}}}
</style>
</head>
<body>
<div class="top-bar"><h1>BK<span>CB6</span> Full Board Meeting</h1><a class="back" href="/calendar.html">&larr; Calendar</a></div>
<div class="wrap"><div class="event">
<div class="event-head"><div class="cal"><div class="m">DEC</div><div class="d">9</div><div class="w">Wed</div></div>
<div><h2>CB6 Full Board Meeting</h2><div class="when">Wednesday, December 9, 2026 · 6:30 PM<br>Van Alen Institute, 303 Bond Street, and on Zoom</div>
<div class="actions"><a class="btn primary" href="{ZOOM}" target="_blank" rel="noopener">Register for Zoom</a><a class="btn" id="ics" href="#" download="cb6-full-board-2026-12-09.ics">Add to your calendar</a><a class="btn" href="/agenda-cb6-full-board-2026-12-09-v2.jpg" target="_blank">Printed agenda</a></div></div></div>
<div class="note">The committees heard these applications and made recommendations. The Full Board votes on each one, and CB6 sends its recommendation to the agency that decides.</div>
<div class="ag"><ol class="rm"><li><b>I.</b>Adoption of minutes</li><li><b>II.</b>Chairperson's report</li><li><b>III.</b>District Manager's report</li><li><b>IV.</b>Committee reports (below)</li><li><b>V.</b>New/Other business</li><li><b>VI.</b>Community session</li><li><b>VII.</b>Adjournment</li></ol></div>
<div class="items">{body}</div>
</div></div>
<div class="foot">Brooklyn Community Board 6 · 250 Baltic Street · <a href="https://bkcb6.app">bkcb6.app</a></div>
<script>(function(){{var a=document.getElementById("ics");if(a)a.href="data:text/calendar;charset=utf-8,"+encodeURIComponent("{ICS}".replace(/\\\\n/g,"\\r\\n"));}})();</script>
</body></html>
'''
open(os.path.join(ROOT, 'event-2026-12-09-full-board.html'), 'w').write(html)
print('items', n)
