"""Historic district pages (historicdistricts/<district>/index.html).

1. Layout (once): the district sign and sign map first, then the interactive map, then
   "Applications reviewed by CB6 and the LPC" (searchable, with the process explained),
   then the property list, the explainers, and the housing numbers at the bottom.
2. Data (every run): fills the applications list from
   - CB6 application pages on a lot in the district (scripts/application_lpc_permits.py), and
   - every Certificate of Appropriateness and Commission Denial the LPC has on record for
     the district (app/data/civic/lpc-permits.json, refreshed daily).
"""
import json, os, re, html, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = html.escape

def block(t, start):
    tag = re.match(r'<([a-zA-Z0-9]+)', t[start:]).group(1)
    depth = 0
    for mm in re.compile(r'<(/?)%s\b[^>]*?(/?)>' % tag).finditer(t, start):
        if mm.group(1): depth -= 1
        elif not mm.group(2): depth += 1
        if depth == 0: return mm.end()
    raise ValueError('unbalanced ' + tag)

def cut(t, marker):
    i = t.find(marker)
    if i < 0: raise ValueError(marker)
    j = block(t, i)
    return t[:i] + t[j:], t[i:j]

CSS = ('<style id="apps-css">#apps{max-width:900px;margin:18px auto 6px;padding:0 16px}'
       '#apps h2{font:700 1.15rem/1.25 "DM Sans",sans-serif;color:#0d1b4b;margin:0 0 8px}'
       '#apps .pro{background:#fff;border:1px solid #e2dfd6;border-left:4px solid #953f28;border-radius:10px;padding:12px 14px;margin:0 0 12px}'
       '#apps .pro ol{margin:6px 0 4px 20px;padding:0}#apps .pro li{font-size:.88rem;line-height:1.5;color:#222;margin:4px 0}'
       '#apps .pro p{font-size:.86rem;line-height:1.5;color:#222;margin:6px 0 0}#apps .pro a{color:#0d1b4b;font-weight:700}'
       '#apps input{width:100%;padding:10px 12px;font:400 .95rem "DM Sans",sans-serif;border:1.5px solid #953f28;border-radius:8px;margin:4px 0 8px;box-sizing:border-box}'
       '#apps .ap{display:flex;gap:10px;padding:9px 0;border-top:1px solid #ece8de;font-size:.84rem;line-height:1.4;color:#222}'
       '#apps .ap .dt{flex-shrink:0;width:96px;font:500 .72rem/1.4 "DM Mono",monospace;color:#0d1b4b}'
       '#apps .ap b{color:#0d1b4b}#apps .ap .dk{font:400 .7rem "DM Mono",monospace;color:#666}#apps .ap .wk{color:#555;font-size:.78rem}'
       '#apps .ap .ls{margin-top:3px;display:flex;flex-wrap:wrap;gap:10px}#apps .ap .ls a{font-size:.78rem;font-weight:700;color:#0d1b4b;text-decoration:none;border-bottom:1.5px solid #953f28}'
       '#apps .ap.cb6{background:#fbf3ea;margin:0 -8px;padding:9px 8px;border-radius:8px}'
       '#apps .tag{display:inline-block;font:600 .6rem/1.4 "DM Mono",monospace;letter-spacing:.04em;text-transform:uppercase;border-radius:9px;padding:1px 7px;margin-left:6px;vertical-align:1px;background:#953f28;color:#fff}'
       '#apps .tag.d{background:#b42318}#apps h3{font:700 .8rem/1.2 "DM Sans",sans-serif;text-transform:uppercase;letter-spacing:.06em;color:#0d1b4b;margin:14px 0 4px}'
       '#apps button{border:0;border-bottom:1.5px solid #953f28;background:none;font:700 .84rem "DM Sans",sans-serif;color:#0d1b4b;cursor:pointer;padding:0;margin-top:8px}'
       '#homes{max-width:900px;margin:18px auto 0;padding:0 16px}#homes h2{font:700 1.15rem/1.25 "DM Sans",sans-serif;color:#0d1b4b;margin:0 0 8px}'
       '@media(max-width:520px){#apps .ap{flex-direction:column;gap:1px}#apps .ap .dt{width:auto}}</style>')

def apps_section(name):
    return (f'<section id="apps"><h2>Applications reviewed by CB6 and the LPC</h2>'
            '<div class="pro"><b>How an application goes through CB6 and the Landmarks Preservation Commission</b><ol>'
            '<li>The owner applies to the Landmarks Preservation Commission (LPC). Most work, such as repairs, interior work and work that cannot be seen from the street, is approved by LPC staff with a permit and does not come to CB6.</li>'
            '<li>Work the LPC commissioners must decide at a public hearing needs a <b>Certificate of Appropriateness</b>. Those applications come to CB6 first. The applicant presents to the Landmarks, Land Use &amp; Housing Committee and the public can comment. The committee votes on a recommendation.</li>'
            '<li>The CB6 Full Board votes, and CB6 sends its recommendation to the LPC.</li>'
            '<li>The LPC holds a public hearing and approves, approves with changes, or denies the application.</li></ol>'
            '<p>Questions about an application, or want to comment: <a href="mailto:Mike@bkcb6.org">Mike@bkcb6.org</a>. More on <a href="#cb6part">CB6\'s part</a> below.</p></div>'
            f'<input id="aq" type="search" autocomplete="off" placeholder="Search applications in the {e(name)} by address or work">'
            '<div id="alist"></div></section>\n')

JS = r'''<script>(function(){var D=window.APPS||{c:[],l:[]},box=document.getElementById("alist"),q=document.getElementById("aq"),N=25;if(!box)return;
var M=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];function f(d){if(!d)return"";var p=d.split("-");return M[+p[1]-1]+" "+(+p[2])+", "+p[0];}
function x(t){return String(t||"").replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
var CB={},used={};D.c.forEach(function(r){CB[r.s]=r;});
var A=D.l.map(function(r){var c=r.s&&CB[r.s];if(c)used[r.s]=1;return{a:r.a,dt:r.i||r.r,t:r.t,d:r.d,w:r.w,p:r.p,s:r.s,o:c?c.o+(c.od?", "+c.od:""):""};});
D.c.forEach(function(c){if(!used[c.s])A.push({a:c.a,dt:c.v,t:"",d:"",w:c.w,p:c.p,s:c.s,o:c.o});});
A.sort(function(a,b){return (b.dt||"").localeCompare(a.dt||"");});
function draw(){var s=(q.value||"").trim().toLowerCase();
var R=A.filter(function(r){return !s||(r.a+" "+r.w+" "+r.d+" "+r.o).toLowerCase().indexOf(s)>=0;});
var ac=document.getElementById("acount");if(ac)ac.textContent="("+A.length+")";var h=s?"<h3>"+R.length+" found</h3>":"";
h+=R.slice(0,N).map(function(r){return '<div class="ap'+(r.s?' cb6':'')+'"><div class="dt">'+f(r.dt)+'</div><div><b>'+x(r.a)+'</b>'+(r.t==="Commission Denial"?'<span class="tag d">&#10005; Denied by LPC</span>':'')+(r.o?' · '+(/^(Disapproved|Denied)/.test(String(r.o).replace(/^[\u2715\u2713]\s*/,""))?'<span style="color:#b42318;font-weight:700">&#10005;</span> ':'')+x(String(r.o).replace(/^[\u2715\u2713]\s*/,"")):'')+(r.d?' <span class="dk">'+x(r.d)+'</span>':'')+(r.w?'<div class="wk">'+x(r.w)+'</div>':'')+'<div class="ls">'+(r.s?'<a href="/'+r.s+'/">Application page</a>':'')+(r.p?'<a href="/lpc/'+r.p+'/">LPC permits at this address</a>':'')+'</div></div></div>';}).join("")||'<p>Nothing matches.</p>';
if(R.length>N)h+='<button type="button" id="amore">Show all '+R.length+'</button>';
box.innerHTML=h;var b=document.getElementById("amore");if(b)b.onclick=function(){N=R.length;draw();};}
q.oninput=function(){N=25;draw();};draw();})();</script>'''

PINJS = ('<!--apps-pins--><style>.apin{display:flex;flex-direction:column;align-items:center;cursor:pointer}'
         '.apin img{width:40px;height:40px;border-radius:9px;border:3px solid #953f28;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.4)}'
         '.apin .lb{margin-top:3px;background:#953f28;color:#fff;font:700 12px/1.25 "DM Sans",sans-serif;padding:3px 8px;border-radius:6px;white-space:nowrap;text-align:center;box-shadow:0 1px 5px rgba(0,0,0,.35)}'
         '.apin .lb small{display:block;font:600 10px/1.2 "DM Mono",monospace;letter-spacing:.03em;text-transform:uppercase;opacity:.95}'
         '.apin:after{content:"";border-left:7px solid transparent;border-right:7px solid transparent;border-top:8px solid #953f28;margin-top:-1px}'
         '#curleg{margin:8px 16px 0;padding:9px 12px;border:1px solid #e2dfd6;border-left:4px solid #953f28;border-radius:8px;background:#fff;font:400 .86rem/1.45 "DM Sans",sans-serif;color:#222}'
         '#curleg .r{display:flex;gap:10px;align-items:center}#curleg .r+.r{margin-top:8px}#curleg img{width:34px;height:34px;border-radius:7px;border:2px solid #953f28;flex-shrink:0}'
         '#curleg b{color:#0d1b4b}#curleg a{color:#0d1b4b;font-weight:700}</style>'
         '<script>(function(){function go(){if(typeof map==="undefined"||!window.L){return setTimeout(go,300)}'
         'var N=(window.APPS||{}).n||[];if(!N.length)return;var t=function(s){return String(s||"").replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"}[c]})};'
         'var xw=function(s){return(/^(Disapproved|Denied)/.test(s||"")?"<span style=\\"color:#b42318;font-weight:700\\">&#10005;</span> ":"")+t(s)};'
         'N.forEach(function(a){L.marker([a.lat,a.lng],{zIndexOffset:1000,icon:L.divIcon({className:"",html:\'<div class="apin"><img src="/site-icons/agencies/lpc-seal.png" alt="Landmarks Preservation Commission"><div class="lb">\'+t(a.a)+\'<small>Current application</small></div></div>\',iconSize:[200,96],iconAnchor:[100,96],popupAnchor:[0,-92]})})'
         '.addTo(map).bindPopup(\'<div style="font-family:DM Sans,sans-serif;font-size:.86rem;line-height:1.4"><b>\'+t(a.a)+\'</b><br>Current application before CB6<br>\'+xw(a.w)+\'<br><a href="/\'+a.s+\'/" style="color:#0d1b4b;font-weight:700">Application page, meeting and Zoom links →</a></div>\')});'
         'var k=document.getElementById("key");if(k&&!document.getElementById("curleg")){var d=document.createElement("div");d.id="curleg";'
         'd.innerHTML=N.map(function(a){return \'<div class="r"><img src="/site-icons/agencies/lpc-seal.png" alt=""><div><b>Current application: \'+t(a.a)+\'</b><br>\'+xw(a.w)+\'. <a href="/\'+a.s+\'/">Details →</a></div></div>\'}).join("");'
         'k.parentNode.insertBefore(d,k.nextSibling)}}go()})();</script><!--/apps-pins-->')

LABELJS = ('<!--hd-label--><style>.hdsign{display:block;width:190px;max-width:46vw;height:auto;border-radius:5px;box-shadow:0 2px 8px rgba(0,0,0,.35);pointer-events:none}</style>'
           '<script>(function(){function go(){if(typeof map==="undefined"||!window.L)return setTimeout(go,300);'
           'var C=L.Control.extend({options:{position:"topright"},onAdd:function(){var i=L.DomUtil.create("img","hdsign");i.src="sign-label.svg";i.alt=((document.querySelector("header h1")||{}).textContent||"")+" sign";return i}});'
           'new C().addTo(map)}go()})();</script><!--/hd-label-->')

# ---------- data ----------
lpc = json.load(open(os.path.join(ROOT, 'app/data/civic/lpc-permits.json')))
slugs = {}
try: slugs = json.load(open(os.path.join(ROOT, 'lpc/slugs.json')))
except Exception: pass
def bbl(r): return '3' + str(r.get('bl') or '').lstrip('0').zfill(5) + str(r.get('lt') or '').lstrip('0').zfill(4)
src = open(os.path.join(ROOT, 'scripts/application_lpc_permits.py')).read()
PAGES = eval(re.search(r'PAGES = (\{.*?\n\})', src, re.S).group(1))
lothd = collections.defaultdict(collections.Counter)
for r in lpc:
    if r.get('hd'): lothd[(str(r['bl']).lstrip('0'), str(r['lt']).lstrip('0'))][r['hd']] += 1
app_by_lot = {}
cb6 = collections.defaultdict(list)
current = collections.defaultdict(list)
for slug, lots in PAGES.items():
    p = os.path.join(ROOT, slug, 'index.html')
    if not os.path.exists(p): continue
    t = open(p).read()
    addr = re.sub(r'<[^>]+>', '', re.search(r'<h2>(.*?)</h2>', t).group(1))
    m = re.search(r'<div class="okb[^"]*"><h3[^>]*>(.*?)<small>(.*?)</small>', t)
    outcome = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).replace('✓', '').replace('✕', '').strip() if m else ''
    work = html.unescape(m.group(2)) if m else ''
    dates = re.findall(r'data-from="(\d{12,})"', t)
    import datetime
    ds = sorted(datetime.datetime.fromtimestamp(int(d) / 1000, __import__('zoneinfo').ZoneInfo('America/New_York')).strftime('%Y-%m-%d') for d in dates)
    today = datetime.date.today().isoformat()
    if re.search(r'<div class="okb rv"><h3[^>]*>(?:&#1000[35]; )?(?:Under review|Approved by CB6 committee|Disapproved by CB6 committee)', t):
        # next CB6 meeting, from the timeline's meeting dates (e.g. data-short="Thu, Dec 3")
        mons = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
        y = datetime.date.today().year; meet = []
        for mo, dd in re.findall(r'data-short="\w{3}, (\w{3}) (\d{1,2})"', t):
            if mo in mons:
                d0 = datetime.date(y, mons.index(mo) + 1, int(dd))
                if d0 < datetime.date.today() - datetime.timedelta(days=180): d0 = d0.replace(year=y + 1)
                meet.append(d0.isoformat())
        v = next((d for d in sorted(meet) if d >= today), (sorted(meet)[-1] if meet else (ds[-1] if ds else '')))
    else:
        v = ds[-1] if ds else ''
    cur = None
    if re.search(r'<div class="okb rv"><h3[^>]*>(?:&#1000[35]; )?(?:Under review|Approved by CB6 committee|Disapproved by CB6 committee)', t):
        ll = re.search(r'var LAT=([-\d.]+),LNG=([-\d.]+)', t)
        if ll: cur = dict(s=slug, a=addr, w=(work if outcome.startswith('Under review') else outcome + ' ' + work), lat=float(ll.group(1)), lng=float(ll.group(2)))
    for b, l in lots:
        app_by_lot['3' + b.zfill(5) + l.zfill(4)] = slug
        c0 = lothd.get((b, l))
        if cur and c0: current[c0.most_common(1)[0][0]].append(cur)
        c = lothd.get((b, l))
        if c:
            cb6[c.most_common(1)[0][0]].append(dict(s=slug, a=addr, o=outcome, w=work, v=v, p=slugs.get('3' + b.zfill(5) + l.zfill(4), '')))

# every landmarks application page under /applications/ (CB6's vote and date), written by the back catalog build
import datetime as _dt
cand = collections.defaultdict(list)
for name_, rows_ in cb6.items():
    for c in rows_:
        k_ = next((k for k, v in app_by_lot.items() if v == c['s']), '')
        if k_ and c.get('v'): cand[k_].append((c['v'], c['s']))
DIST = set()
for f_ in glob.glob(os.path.join(ROOT, 'historicdistricts/*/index.html')):
    hm_ = re.search(r'<header><div class="hs"><div class="k">[^<]*</div><h1>(.*?)</h1>', open(f_).read())
    if hm_: DIST.add(html.unescape(hm_.group(1)))
try: BC = json.load(open(os.path.join(ROOT, 'applications/landmarks.json')))
except Exception: BC = []
for c in BC:
    k_ = c.get('bbl') or ''
    c0 = lothd.get((k_[1:6].lstrip('0'), k_[6:].lstrip('0'))) if k_ else None
    hd_ = c0.most_common(1)[0][0] if c0 else c.get('hd') or ''
    if hd_ not in DIST: hd_ = c.get('hd') or ''
    if hd_ not in DIST: continue
    if k_: cand[k_].append((c['v'], c['s']))
    cb6[hd_].append(dict(s=c['s'], a=c['a'], o=c['o'], od=c.get('od', ''), w=c.get('w', ''), v=c['v'], p=slugs.get(k_, '')))
def app_for(k, d):
    """the application page whose CB6 vote led to this LPC decision: same lot, decision from 200 days before the vote to 720 days after"""
    best, bd = '', None
    for v, slug in cand.get(k, []):
        try: gap = (_dt.date.fromisoformat((d or '')[:10]) - _dt.date.fromisoformat(v[:10])).days
        except Exception: continue
        if -200 <= gap <= 720 and (bd is None or abs(gap) < bd): best, bd = slug, abs(gap)
    return best

def clean_w(w): return ', '.join(x for x in (w or '').split(', ') if x and x != 'Filing any work')

for f in sorted(glob.glob(os.path.join(ROOT, 'historicdistricts/*/index.html'))):
    t = open(f).read()
    hm = re.search(r'<header><div class="hs"><div class="k">[^<]*</div><h1>(.*?)</h1>', t)
    if not hm: continue  # a section page of Landmarks in CB6, not a district page
    name = html.unescape(hm.group(1))
    if 'id="apps"' not in t:
        # layout, once
        t = t.replace('The boundary, every property, its LPC records and its homes.',
                      'The district map, every property and its Landmarks permits, and the applications CB6 and the LPC have reviewed.')
        t = t.replace(': map, businesses and properties</title>', ': map, properties and applications</title>')
        t, sgn = cut(t, '<div class="sgn">')
        t, signs = cut(t, '<div class="signs">')
        t, summ = cut(t, '<div class="sum">')
        i = t.find('The wider argument'); s = t.rfind('<details', 0, i)
        wider = t[s:block(t, s)]; t = t[:s] + t[s + len(wider):]
        t = t.replace('<summary>Brooklyn Community Board 6\'s part', '<summary id="cb6part">Brooklyn Community Board 6\'s part', 1)
        mi = t.find('<div id="map">')
        t = t[:mi] + sgn + '\n' + signs + '\n' + t[mi:]
        ki = t.find('<div class="key" id="key">'); ke = block(t, ki)
        t = t[:ke] + '\n' + apps_section(name) + t[ke:]
        we = block(t, t.find('<div class="wrap">'))
        ee = block(t, t.find('<div class="exp">'))
        assert ee < we
        t = t[:we] + '\n<section id="homes"><h2>Homes and LPC records in the ' + e(name) + '</h2>' + summ + wider + '</section>\n' + t[we:]
        t = t.replace('</head>', CSS + '</head>', 1)
        t = t.replace('</body>', '<!--apps-data--><!--/apps-data-->\n' + JS + '\n</body>', 1)
    if '<div class="sgn">' in t:
        t, _ = cut(t, '<div class="sgn">')
    if '<details class="streets"' not in t and '<div class="signs">' in t:
        t, sg = cut(t, '<div class="signs">')
        sg = sg.replace('<div class="lab">Streets in this district. Tap a sign to see its properties.</div>', '<div class="lab">Tap a sign to see its properties.</div>', 1)
        he = block(t, t.find('<section id="homes">'))
        t = t[:he] + '\n<details class="streets"><summary>Streets in this district</summary>' + sg + '</details>\n' + t[he:]
        t = t.replace('</head>', '<style>details.streets{max-width:900px;margin:18px auto 0;padding:0 16px}details.streets>summary{cursor:pointer;font:700 1.15rem/1.25 "DM Sans",sans-serif;color:#0d1b4b;padding:6px 0}</style></head>', 1)
    if '<details class="streets"' not in t and '<div class="signs">' in t:
        t, sg = cut(t, '<div class="signs">')
        sg = sg.replace('<div class="lab">Streets in this district. Tap a sign to see its properties.</div>', '', 1)
        he = block(t, t.find('<section id="homes">'))
        t = (t[:he] + '\n<details class="streets" style="max-width:900px;margin:18px auto 0;padding:0 16px">'
             '<summary style="cursor:pointer;font:700 1.15rem/1.25 \'DM Sans\',sans-serif;color:#0d1b4b;padding:6px 0">Streets in this district</summary>'
             '<p style="font-size:.86rem;color:#444;margin:4px 0 8px">Tap a sign to see its properties.</p>' + sg + '</details>\n' + t[he:])

    # collapse the process box and the applications list by default
    if '<details class="apd"' not in t:
        t = t.replace('<div class="pro"><b>How an application goes through CB6 and the Landmarks Preservation Commission</b>',
                      '<details class="pro"><summary>How an application goes through CB6 and the Landmarks Preservation Commission</summary>', 1)
        i = t.find('<details class="pro">')
        if i >= 0:
            j = t.find('</div><input id="aq"', i)
            if j >= 0: t = t[:j] + '</details>' + t[j + len('</div>'):]
        t = re.sub(r'(<input id="aq"[^>]*>)<div id="alist"></div>',
                   r'<details class="apd"><summary>Certificates of Appropriateness reviewed by CB6 and decided by the LPC <span id="acount"></span></summary>\1<div id="alist"></div></details>', t, count=1)
        t = t.replace('</head>', '<style id="apd-css">#apps details>summary{cursor:pointer;list-style:none;position:relative;padding-right:28px}#apps details>summary::-webkit-details-marker{display:none}'
                      '#apps details>summary:after{content:"+";position:absolute;right:4px;top:50%;transform:translateY(-50%);font:700 1.3rem "DM Sans",sans-serif;color:#953f28}#apps details[open]>summary:after{content:"\\2212"}'
                      '#apps details.pro>summary{font-weight:700;color:#0d1b4b}#apps details.pro[open]>summary{margin-bottom:6px}'
                      '#apps .apd{background:#fff;border:1px solid #e2dfd6;border-left:4px solid #953f28;border-radius:10px;padding:12px 14px;margin:0 0 12px}'
                      '#apps .apd>summary{font:700 .95rem/1.3 "DM Sans",sans-serif;color:#0d1b4b}#apps .apd[open]>summary{margin-bottom:10px}#apps .apd #aq{margin-bottom:6px}</style></head>', 1)
    t = t.replace('var h="<h3>Certificates of Appropriateness reviewed by CB6 and decided by the LPC (' + '"+R.length+")</h3>";',
                  'var ac=document.getElementById("acount");if(ac)ac.textContent="("+A.length+")";var h=s?"<h3>"+R.length+" found</h3>":"";')
    t = t.replace('<details open><summary>', '<details><summary>')
    t = re.sub(r'<!--hd-label-->.*?<!--/hd-label-->\n?', '', t, flags=re.S)
    t = re.sub(r'<!--apps-pins-->.*?<!--/apps-pins-->\n?', '', t, flags=re.S)
    t = t.replace('</body>', LABELJS + '\n' + PINJS + '\n</body>', 1)
    t = t.replace('o:c?c.o:""};});', 'o:c?c.o+(c.od?", "+c.od:""):""};});')
    # data, every run
    L = []
    for r in lpc:
        if r.get('hd') != name or r.get('rt') not in ('Certificate of Appropriateness', 'Commission Denial'): continue
        k = bbl(r)
        L.append(dict(a=r.get('a') or '', t=r['rt'], d=r.get('d') or '', i=r.get('i') or '', r=r.get('rc') or '', w=clean_w(r.get('w')),
                      p=slugs.get(k, ''), s=app_for(k, r.get('i') or r.get('rc') or '')))
    L.sort(key=lambda r: (r['i'] or r['r']), reverse=True)
    C = sorted(cb6.get(name, []), key=lambda r: r['v'], reverse=True)
    data = '<!--apps-data--><script>window.APPS=' + json.dumps({'c': C, 'l': L, 'n': current.get(name, [])}, separators=(',', ':'), ensure_ascii=False).replace('</', '<\\/') + ';</script><!--/apps-data-->'
    t = re.sub(r'<!--apps-data-->.*?<!--/apps-data-->', lambda m: data, t, count=1, flags=re.S)
    import hd_banners
    t = hd_banners.apply(t)
    open(f, 'w').write(t)
    print(os.path.basename(os.path.dirname(f)), 'cb6 pages', len(C), 'lpc decisions', len(L))
