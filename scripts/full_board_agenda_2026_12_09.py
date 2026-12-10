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
   '<ol class="pr"><li><b>City Planning certifies</b> the application as complete. That starts the public review.</li>'
   '<li><b>CB6</b> holds a public hearing and votes. The committee recommends and the Full Board votes.</li>'
   '<li><b>Brooklyn Borough President</b> makes a recommendation.</li>'
   '<li><b>City Planning Commission</b> holds a hearing and votes.</li>'
   '<li><b>City Council</b> votes. The local Council Member\'s position usually decides it.</li>'
   '<li><b>Mayor</b> signs off, the last step.</li></ol>'
   '<p class="pn">CB6\'s and the Borough President\'s votes are advisory. The dates for each step are in the timeline above.</p>'),
 'lpc': ('How a Landmarks application moves',
   '<ol class="pr"><li><b>Filed with Landmarks.</b> Work in a historic district that needs a Certificate of Appropriateness goes to the Landmarks Preservation Commission (LPC).</li>'
   '<li><b>CB6 committee.</b> The Landmarks, Land Use &amp; Housing Committee hears the applicant and the public and votes on a recommendation.</li>'
   '<li><b>CB6 Full Board.</b> The board votes and sends CB6\'s recommendation to the LPC.</li>'
   '<li><b>LPC decides.</b> The LPC holds a public hearing and approves, approves with changes, or denies. CB6\'s recommendation is advisory.</li></ol>'),
}

ITEMS = [
 ('A. Business Affairs &amp; Licenses', '/cb6-business-affairs-licenses-committee-logo.png', '#0b5b63',
  'Committee motion to approve the following application to the State Liquor Authority for a new on-premises liquor license:',
  [('661sackett', '661 Sackett Street (between 4th and 5th Avenues), Dice Bar LLC (Dice)', '', '/assets/agency-logos/nysla.png', 'SLA · New on-premises liquor license', 'sla')]),
 ('B. Landmarks, Land Use &amp; Housing', '/cb6-landmarks-land-use-housing-committee-logo.png', '#d96b27',
  'Committee motion to conditionally approve the following application to the Department of City Planning (ULURP Nos. 270102ZMK and N270103ZRK) for a <a style="color:inherit;text-decoration:underline" href="/424hoyt/#usegroups">zoning map amendment and a zoning text amendment</a>:',
  [('424hoyt', '424 Hoyt Street (between 4th and 5th Streets), to rezone the site from <a style="color:inherit;text-decoration:underline" href="/424hoyt/#usegroups">M1-4 to M1-4/R8X</a>', '', '/site-icons/agencies/dcp.png', 'ULURP · Rezoning', 'ulurp')]),
 (None, None, '#953f28',
  'Committee motion to approve the following application to the Landmarks Preservation Commission for a <a style="color:inherit;text-decoration:underline" href="/historicdistricts/#coa">Certificate of Appropriateness</a>:',
  [('240berkeley', '240 Berkeley Place (Park Slope Historic District), to raise a portion of the roof, modify the parapet and install rooftop mechanical equipment', '', '/site-icons/agencies/lpc-seal.png', 'LPC · Certificate of Appropriateness', 'lpc')]),
 (None, None, '#953f28',
  'Committee motion to disapprove the following application to the Landmarks Preservation Commission for a <a style="color:inherit;text-decoration:underline" href="/historicdistricts/#coa">Certificate of Appropriateness</a>:',
  [('138kane', '138 Kane Street (Cobble Hill Historic District), for a rear and rooftop addition', '', '/site-icons/agencies/lpc-seal.png', 'LPC · Certificate of Appropriateness', 'lpc')]),
]

MOTION = {'424hoyt': ('Motion to conditionally approve the Rezoning of 424 Hoyt Street, ULURP# 270102ZMK from a M1-4 to a M1-4/R8X with the following conditions to the proposal:',
  ['Regardless of the final zoning district, provide affordable art spaces.',
   '<s>All housing that can be built if zoning floor area exceeds nearby R7-2 floor area must be deeply affordable at 30% AMI. And all of these units must be a minimum of 1-bedroom, no studios.</s>',
   'Any school proposed as part of the zoning floor area must be tuition-free and have District 15 enrollment preference.',
   'All commercial and community facility spaces that can be built if zoning floor area exceeds <s>R7-2</s> <strong style="font-weight:700">R7X</strong> zoning floor area must be targeted for the low-income community.',
   'A signed Community Benefits Agreement signed by Arts Gowanus, CB6, Fifth Avenue Committee and the local Council member detailing size and number/percentage of low income art studio must be executed prior to final zoning approval.'])}
VOTE = {'661sackett': ('Approved by the Full Board, Dec 9', 1), '424hoyt': ('Approved with conditions by the Full Board, Dec 9', 1),
        '240berkeley': ('Approved by the Full Board, Dec 9', 1), '138kane': ('Approved by the Full Board, Dec 9', 1)}
# what the Full Board did with the motion, where it was more than a plain vote on it
NOTE = {'424hoyt': 'Approved as amended at the Full Board. The second condition was struck, and R7-2 became R7X in the fourth.',
        '138kane': 'The Full Board voted down the motion to disapprove, then voted to approve the application.'}
def note(s):
    return '<span class="mt"><b>Full Board vote</b>' + NOTE[s] + '</span>' if s in NOTE else ''
def mot(s):
    if s not in MOTION: return ''
    h, li = MOTION[s]
    return '<span class="mt"><b>Motion</b>' + h + '<span class="ml">' + ''.join('<span>' + x + '</span>' for x in li) + '</span></span>'
n = 0
body = ''
CC = {'A': '#0b5b63', 'B': '#953f28'}
for head, logo, col, intro, apps in ITEMS:
    if head:
        if body: body += '</div></section>'
        k = 0
        hc = CC[head[0]]
        body += f'<section class="cm" style="--h:{hc}"><h3 class="cmt"><img src="{logo}" alt="">{head}</h3><div class="cb">'
    for slug, addr, sub, alogo, ty, proc in apps:
        n += 1; k += 1
        a = rd(slug)
        pt, pb = PROC[proc]
        tc = '#111' if col == '#d96b27' else col
        vt, vy = VOTE[slug]
        vb = f'<span class="vt {"y" if vy else "no"}">{"&#10003;" if vy else "&#10005;"} {vt}</span>'
        body += (f'<details class="it" id="{slug}" style="--c:{col};--t:{tc}"><summary><span class="sx">{vb}<span class="mo">{re.sub(r'^(Committee motion to (?:conditionally )?(?:dis)?approve)', r'<b>\g<1></b>', intro)}</span>'
                 f'<span class="ad"><span class="num">{k}.</span><span>{addr}</span></span>{mot(slug)}{note(slug)}</span></summary>'
                 f'<div class="in">{okb(a)}'
                 f'<details class="pd"><summary>{pt}</summary>{pb}</details>'
                 f'<a class="go" href="/{slug}/">Application page &rarr;</a></div></details>')
body += '</div></section>'

import json
COORD = {'661sackett': (40.67801, -73.9822), '424hoyt': (40.6770884, -73.9947977),
         '240berkeley': (40.6741127, -73.9731243), '138kane': (40.686676, -73.9988245)}
PINLBL = {'661sackett': ('661 Sackett Street', 'Dice Bar LLC (Dice): new on-premises liquor license', 'right'),
          '424hoyt': ('424 Hoyt Street', 'Rezoning from M1-4 to M1-4/R8X', 'bottom'),
          '240berkeley': ('240 Berkeley Place', 'Park Slope Historic District: raise a portion of the roof, modify the parapet and install rooftop mechanical equipment', 'bottom'),
          '138kane': ('138 Kane Street', 'Cobble Hill Historic District: rear and rooftop addition', 'right')}
PINS = []
for head, logo, col, intro, apps in ITEMS:
    for slug, addr, sub, alogo, ty, proc in apps:
        PINS.append({'id': slug, 'addr': PINLBL[slug][0], 'what': PINLBL[slug][1], 'dir': PINLBL[slug][2], 'logo': alogo, 'color': col,
                     'lat': COORD[slug][0], 'lng': COORD[slug][1], 'vote': VOTE[slug][0], 'ok': VOTE[slug][1]})
PINS_JS = json.dumps(PINS)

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
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://cdn.apple-mapkit.com/mk/5.x.x/mapkit.js"></script><script src="/assets/mapkit-leaflet.js"></script>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{font-family:'DM Sans',sans-serif;background:#f8f7f4;color:#0d1b4b}}
.top-bar{{background:#0d1b4b;border-bottom:3px solid #f47920;padding:10px 16px;display:flex;gap:10px;align-items:center}}
.top-bar h1{{font-size:.92rem;font-weight:700;color:#fff}}.top-bar h1 span{{color:#f47920}}
.top-bar a.back{{color:#9aa3c0;font-size:.8rem;text-decoration:none;font-family:'DM Mono',monospace;margin-left:auto}}
.wrap{{max-width:640px;margin:0 auto;padding:18px 16px 28px}}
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
.ag ol.rm{{list-style:none;font-size:1rem;line-height:1.7;color:#222}}
.ag ol.rm b{{font-family:'DM Mono',monospace;font-weight:500;color:#6b6760;display:inline-block;width:46px}}
.items{{padding:4px 16px 14px}}
.ban{{display:block;width:100%;height:auto}}
p.when{{padding:12px 18px;font-size:.92rem;line-height:1.5;color:#222;border-bottom:1px solid #e5e2db}}
p.when a{{color:#0d1b4b;font-weight:700}}
.ag h2{{font:500 .7rem/1.3 'DM Mono',monospace;letter-spacing:.06em;text-transform:uppercase;color:#6b6760;margin-bottom:6px}}
.ag{{padding:14px 18px 14px}}
.items{{padding:2px 0 6px 0}}
section.cm{{border:1.5px solid var(--h);border-radius:10px;overflow:hidden;margin:8px 0 14px;background:#fff}}
h3.cmt{{display:flex;align-items:center;gap:10px;background:var(--h);color:#fff;font-size:1.05rem;padding:8px 12px;margin:0}}
h3.cmt img{{width:34px;height:34px;border-radius:6px;background:#fff}}
.cb{{padding:10px 10px 2px}}
details.it{{background:color-mix(in srgb,var(--c) 11%,#fff);border:1px solid color-mix(in srgb,var(--c) 35%,#fff);border-left:6px solid var(--c);border-radius:8px;padding:0 10px;margin:0 0 10px;scroll-margin-top:20px}}
details.it>summary{{list-style:none;cursor:pointer;display:flex;gap:6px;padding:10px 0}}
.sx{{display:block}}
.mt{{display:block;margin-top:8px;padding:9px 11px;background:#fff;border:1px solid color-mix(in srgb,var(--c) 40%,#fff);border-radius:8px;font-size:.88rem;font-weight:400;line-height:1.45;color:#222}}
.mt b{{display:block;font:500 .66rem 'DM Mono',monospace;letter-spacing:.05em;text-transform:uppercase;color:#6b6760;margin-bottom:3px}}
.ml span{{display:block;padding-left:14px;text-indent:-12px;margin-top:5px}}.ml span:before{{content:'\\2013  '}}
.vt{{display:inline-block;font-size:.84rem;font-weight:700;line-height:1.2;color:#fff;border-radius:999px;padding:5px 11px;margin-bottom:8px}}
.vt.y{{background:#166534}}.vt.no{{background:#b42318}}
.mo{{display:block;font-size:.9rem;font-weight:400;line-height:1.4;color:#222;margin-bottom:6px}}
.ad{{display:flex;gap:6px;font-size:1.04rem;font-weight:700;line-height:1.35;color:var(--t)}}
details.it>summary::-webkit-details-marker{{display:none}}
details.it>summary:after{{content:'+';margin-left:auto;padding-left:8px;font:700 1.1rem/1.2 'DM Sans',sans-serif;color:var(--c)}}
details.it[open]>summary:after{{content:'\\2212'}}
details.it .in{{padding:0 0 12px}}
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
.key{{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center;padding:10px 18px 9px;font-size:.8rem;line-height:1.3;color:#222}}
.key span{{display:flex;align-items:center;gap:6px}}
.key img{{width:24px;height:24px;border-radius:4px;background:#fff}}
#map{{height:440px;width:100%;background:#eee;border-top:1px solid #e5e2db;border-bottom:1px solid #e5e2db}}
.pin{{position:relative;width:100%;height:100%;cursor:pointer}}
.pin img{{display:block;width:100%;height:100%;background:#fff;border:2px solid #fff;border-radius:6px;box-shadow:0 1px 4px rgba(0,0,0,.45);object-fit:contain}}
.pin .pl{{position:absolute;white-space:nowrap;background:#fff;border:1.5px solid var(--c);border-radius:4px;color:#0d1b4b;font:700 .74rem/1.3 'DM Sans',sans-serif;padding:2px 7px}}
.pin .pl.top{{bottom:calc(100% + 4px);left:50%;transform:translateX(-50%)}}
.pin .pl.bottom{{top:calc(100% + 4px);left:50%;transform:translateX(-50%)}}
.pin .pl.right{{left:calc(100% + 5px);top:50%;transform:translateY(-50%)}}
.pin .pl.left{{right:calc(100% + 5px);top:50%;transform:translateY(-50%)}}
.mtg{{background:#fff;border:2px solid #fff;border-radius:6px;box-shadow:0 1px 4px rgba(0,0,0,.45)}}
.pp{{font-family:'DM Sans',sans-serif;font-size:.85rem;line-height:1.4;max-width:240px}}
.pp .v{{display:inline-block;margin:5px 0 2px;padding:3px 9px;border-radius:999px;color:#fff;font-size:.74rem;font-weight:700}}
.pp a{{display:block;margin-top:5px;font-weight:700;color:#0d1b4b}}
@media(max-width:520px){{#map{{height:400px}}.pin .pl{{font-size:.68rem;padding:1px 5px}}.key{{padding:9px 12px 8px}}}}
.foot{{padding:10px 16px;font-size:.66rem;font-family:'DM Mono',monospace;color:#888;text-align:center}}.foot a{{color:#0d1b4b}}
@media(max-width:520px){{.event-head{{padding:12px 12px 10px;gap:10px}}.cal{{width:56px}}.cal .d{{font-size:1.4rem}}.items{{padding:4px 10px 12px}}}}
</style>
</head>
<body>
<div class="top-bar"><h1>BK<span>CB6</span> Full Board Meeting</h1><a class="back" href="/calendar.html">&larr; Calendar</a></div>
<div class="wrap"><div class="event">
<img class="ban" src="/flyer-cb6-full-board-2026-12-09.png" alt="CB6 Full Board Meeting, December 9, 6:30 PM, Van Alen and Zoom">
<p class="when">Wednesday, December 9, 2026, 6:30 PM · <b>Van Alen Institute</b>, 303 Bond Street, and on <a href="{ZOOM}" target="_blank" rel="noopener">Zoom</a></p>
<div class="key"><span><img src="/flyer-cb6-full-board-2026-12-09.png" alt="" style="width:60px;height:20px;border-radius:2px">Meeting</span><span><img src="/assets/agency-logos/nysla.png" alt="">Liquor license application (1)</span><span><img src="/site-icons/agencies/dcp.png" alt="">Rezoning (1)</span><span><img src="/site-icons/agencies/lpc-seal.png" alt="">Landmarks applications (2)</span></div>
<div id="map"></div>
<div class="ag"><h2>Agenda</h2><ol class="rm"><li><b>I.</b>Adoption of minutes</li><li><b>II.</b>Chairperson's report</li><li><b>III.</b>District Manager's report</li><li><b>IV.</b>Committee reports:</li></ol>
<div class="items">{body}</div>
<ol class="rm"><li><b>V.</b>New/Other business</li><li><b>VI.</b>Community session</li><li><b>VII.</b>Adjournment</li></ol></div>
</div></div>
<div class="foot">Brooklyn Community Board 6 · 250 Baltic Street · <a href="https://bkcb6.app">bkcb6.app</a></div>
<script>
var MEETING={{lat:40.680056,lng:-73.989233}};
var PINS={PINS_JS};
var map=L.map('map',{{scrollWheelZoom:false,zoomSnap:.25}});
L.tileLayer('https://{{s}}.basemaps.cartocdn.com/rastertiles/voyager/{{z}}/{{x}}/{{y}}{{r}}.png?key=cb1_2hyw_1_9cda1572a3817275ed412c0e',{{attribution:'&copy; CARTO &copy; OpenStreetMap',subdomains:'abcd',maxZoom:19}}).addTo(map);
fetch('/cb6_boundary.geojson').then(function(r){{return r.json();}}).then(function(g){{
  L.geoJSON(g,{{interactive:false,style:{{color:'#0d1b4b',weight:2,fill:false,dashArray:'5 4'}}}}).addTo(map);
}}).catch(function(){{}});
var SM=document.getElementById('map').clientWidth<600,SA=SM?32:42;
var MW=SM?114:150,MH=Math.round(MW/3);
L.marker([MEETING.lat,MEETING.lng],{{icon:L.icon({{iconUrl:'/flyer-cb6-full-board-2026-12-09.png',iconSize:[MW,MH],iconAnchor:[-7,MH+7],popupAnchor:[MW/2+7,-MH-7],className:'mtg'}}),zIndexOffset:1000}}).addTo(map)
 .bindPopup('<div class="pp"><strong>Van Alen Institute</strong><br>303 Bond Street<br>Wednesday, December 9, 6:30 PM<a href="{ZOOM}" target="_blank" rel="noopener">Register for Zoom &#8599;</a></div>');
L.circleMarker([MEETING.lat,MEETING.lng],{{radius:6,color:'#fff',weight:2,fillColor:'#f47920',fillOpacity:1}}).addTo(map);
var pts=[[MEETING.lat,MEETING.lng]];
function openItem(id){{var d=document.getElementById(id);if(!d)return;d.open=true;map.closePopup();d.scrollIntoView({{behavior:'smooth',block:'start'}});}}
PINS.forEach(function(p){{
  var s=SM?p.addr.replace(' Street',' St').replace(' Place',' Pl'):p.addr;
  L.marker([p.lat,p.lng],{{icon:L.divIcon({{className:'',html:'<div class="pin" style="--c:'+p.color+'"><img src="'+p.logo+'" alt=""><span class="pl '+p.dir+'">'+s+'</span></div>',iconSize:[SA,SA],iconAnchor:[SA/2,SA/2],popupAnchor:[0,-SA/2]}})}}).addTo(map)
   .bindPopup('<div class="pp"><strong>'+p.addr+'</strong><br>'+p.what+'<br><span class="v" style="background:'+(p.ok?'#166534':'#b42318')+'">'+p.vote+'</span><a href="#'+p.id+'" onclick="openItem(\\''+p.id+'\\');return false;">See it on the agenda</a><a href="/'+p.id+'/">Application page &rarr;</a></div>');
  pts.push([p.lat,p.lng]);
}});
function fitAll(){{map.fitBounds(pts,{{paddingTopLeft:SM?[70,34]:[90,50],paddingBottomRight:SM?[70,44]:[120,60]}});}}
fitAll();[400,1200].forEach(function(t){{setTimeout(fitAll,t);}});
</script>
<script>(function(){{var h=location.hash.slice(1),d=h&&document.getElementById(h);if(d&&d.tagName==="DETAILS")d.open=true;var a=document.getElementById("ics");if(a)a.href="data:text/calendar;charset=utf-8,"+encodeURIComponent("{ICS}".replace(/\\\\n/g,"\\r\\n"));}})();</script>
</body></html>
'''
open(os.path.join(ROOT, 'event-2026-12-09-full-board.html'), 'w').write(html)
print('items', n)
