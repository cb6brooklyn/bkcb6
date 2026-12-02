"""Adds the "LPC permits at this address" section to landmarks application pages.
Safe to re-run: pages that already have it are skipped. Data comes from
app/data/civic/application-lpc-permits.json (scripts/application_lpc_permits.py)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AFTER = {
 '362clinton': '2025-12-10', '10prospect': '2026-02-11', '152atlantic': '2026-03-11', '17montgomery': '2026-04-08',
 '9cheever': '2026-04-23', '184lincoln': '2026-06-10', '113congress': '2026-06-25', '309president': '2026-06-25',
 '226kane': '2026-09-09', '138kane': '', '240berkeley': '', '14sterling': '2025-01-08', '287th': '2025-01-08',
 '168pacific': '2025-03-12', '1868th': '2025-02-12', '92prospect': '2025-02-12', '220court': '2025-03-12',
 '155warren': '2025-03-12', '27strong': '2025-03-12', '229kane': '2025-03-12', '30sterling': '2025-06-11',
 '5341st': '2025-06-11', '132kane': '2025-09-10', '3223rdcmp': '2025-09-10', '26verandah': '2025-11-12',
}
CSS = ('<style id="lpcp-css">#lpcp .pr{display:flex;gap:10px;padding:8px 0;border-top:1px solid #ece8de;font-size:.82rem;line-height:1.4;color:#222}'
       '#lpcp .pr:first-child{border-top:0}#lpcp .dt{flex-shrink:0;width:92px;font:500 .72rem/1.4 "DM Mono",monospace;color:#0d1b4b}'
       '#lpcp .ty{font-weight:700;color:#0d1b4b}#lpcp .dk{font:400 .7rem/1.4 "DM Mono",monospace;color:#666}'
       '#lpcp .af{display:inline-block;font:600 .6rem/1.4 "DM Mono",monospace;letter-spacing:.04em;text-transform:uppercase;background:#953f28;color:#fff;border-radius:9px;padding:1px 7px;margin-left:6px;vertical-align:1px}'
       '#lpcp .wk{color:#555;font-size:.78rem}#lpcp button{margin-top:8px;border:0;border-bottom:1.5px solid #953f28;background:none;font:700 .8rem "DM Sans",sans-serif;color:#0d1b4b;cursor:pointer;padding:0}'
       '@media(max-width:520px){#lpcp .pr{flex-direction:column;gap:1px}#lpcp .dt{width:auto}}</style>')
JS = r'''<script>(function(){var s=document.getElementById("lpcp");if(!s)return;var slug=s.getAttribute("data-slug"),after=s.getAttribute("data-after")||"",box=s.querySelector(".lpcl");
var M=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];function f(d){if(!d)return"";var p=d.split("-");return M[+p[1]-1]+" "+(+p[2])+", "+p[0];}
function e(t){return String(t||"").replace(/[&<>]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;"}[c];});}
fetch("/app/data/civic/application-lpc-permits.json").then(function(r){return r.json();}).then(function(d){var L=d[slug]||[];
if(!L.length){box.textContent="LPC has no permit records for this lot.";return;}
var h=L.map(function(r,i){var w=(r.w||"").split(", ").filter(function(x){return x&&x!=="Filing any work";}).join(", ");
return '<div class="pr"'+(i>=10?' hidden':'')+'><div class="dt">'+(r.i?f(r.i):"Filed "+f(r.rc))+'</div><div><span class="ty">'+e(r.rt)+'</span>'+(after&&r.i>after?'<span class="af">After CB6 vote</span>':'')+' <span class="dk">'+e(r.d)+'</span>'+(w?'<div class="wk">'+e(w)+'</div>':'')+'</div></div>';}).join("");
box.innerHTML=h+(L.length>10?'<button type="button">Show all '+L.length+' permits</button>':'');
var b=box.querySelector("button");if(b)b.onclick=function(){[].forEach.call(box.querySelectorAll(".pr[hidden]"),function(x){x.hidden=false;});b.remove();};
}).catch(function(){box.textContent="LPC permit records could not be loaded.";});})();</script>'''
def section(slug):
    return (f'<div class="sec" id="lpcp" data-slug="{slug}" data-after="{AFTER[slug]}"><h3>LPC permits at this address</h3>'
            '<p class="fine" style="margin-bottom:6px">Every permit record the Landmarks Preservation Commission has for this lot, newest first, including work that did not need CB6 review. Updated daily from LPC data.</p>'
            '<div class="lpcl">Loading LPC permits…</div></div>\n    ')
for slug in AFTER:
    p = os.path.join(ROOT, slug, 'index.html'); t = open(p).read()
    if 'id="lpcp"' in t: continue
    k = '<details class="sec" id="timeline"'
    assert t.count(k) == 1, slug
    t = t.replace(k, section(slug) + k).replace('</head>', CSS + '</head>', 1).replace('</body>', JS + '\n</body>', 1)
    open(p, 'w').write(t); print('added', slug)
