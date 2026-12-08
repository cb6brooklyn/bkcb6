"""One page per address in CB6 with Landmarks Preservation Commission permit records.

Reads app/data/civic/lpc-permits.json (refreshed daily by the App pack workflow) and writes
lpc/<address-slug>/index.html for every lot with at least one LPC record, plus the index at
lpc/index.html. Every record for the lot is listed, newest first.
"""
import json, os, re, html, collections, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'lpc')
e = html.escape
M = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
def fd(d):
    if not d: return ''
    y, m, dd = d.split('-'); return f'{M[int(m) - 1]} {int(dd)}, {y}'

# CB6 application pages, by lot
APPS = {}
try:
    import importlib.util
    spec = importlib.util.spec_from_file_location('alp', os.path.join(ROOT, 'scripts/application_lpc_permits.py'))
    src = open(os.path.join(ROOT, 'scripts/application_lpc_permits.py')).read()
    pages = eval(re.search(r'PAGES = (\{.*?\n\})', src, re.S).group(1))
    for slug, lots in pages.items():
        for b, l in lots: APPS.setdefault((b.lstrip('0'), l.lstrip('0')), []).append(slug)
except Exception as ex:
    print('no application map', ex)

HDPAGES = {d: '/historicdistricts/' + d + '/' for d in os.listdir(os.path.join(ROOT, 'historicdistricts')) if os.path.isdir(os.path.join(ROOT, 'historicdistricts', d))}
def hdlink(hd):
    s = slugify(hd) if hd else ''
    return HDPAGES.get(s)

# a denial carries a red X
XR = '<span style="color:#b42318;font-weight:700">&#10005;</span> '
TYPES = {
 'Certificate of Appropriateness': 'Work decided by the Landmarks Preservation Commissioners at a public hearing. CB6 reviews these first.',
 'Permit for Minor Work': 'Restoration or minor exterior work approved by LPC staff.',
 'Certificate of No Effect': 'Work approved by LPC staff because it does not affect the protected features of the building.',
 'Expedited Certificate of No Effect': 'A fast-tracked Certificate of No Effect, usually for interior work.',
 'Notice of Compliance': 'LPC confirmed that finished work matches what it approved.',
 'Miscellaneous - Amendment': 'A change to a permit LPC already issued.',
 'Status Update Letter': 'A letter from LPC on where an application stands. It is not a permit.',
 'Withdrawn at Staff Level': 'The application was withdrawn or closed before a permit was issued.',
 'Commission Denial': 'The Landmarks Preservation Commissioners denied the application.',
}

data = json.load(open(os.path.join(ROOT, 'app/data/civic/lpc-permits.json')))
# Only addresses in Community District 6. A record counts if its tax block is a CB6 block
# (data/cb6_blocks.json, from PLUTO). LPC sometimes files a wrong or missing block: those are
# kept only if the address matches a CB6 address, or geocodes (NYC GeoSearch) to a CB6 block.
import urllib.request, urllib.parse
CB6B = set(json.load(open(os.path.join(ROOT, 'data/cb6_blocks.json')))['blocks'])
GC_PATH = os.path.join(ROOT, 'data/lpc_geocode_cache.json')
try: GC = json.load(open(GC_PATH))
except Exception: GC = {}
def geocode(a):
    if a in GC: return GC[a]
    try:
        u = 'https://geosearch.planninglabs.nyc/v2/search?' + urllib.parse.urlencode({'text': a + ', Brooklyn', 'size': 1})
        f = json.loads(urllib.request.urlopen(u, timeout=30).read())['features']
        bbl = (f[0]['properties'].get('addendum', {}).get('pad', {}).get('bbl') or '') if f else ''
        GC[a] = [bbl[1:6].lstrip('0'), bbl[6:].lstrip('0')] if bbl.startswith('3') else ['', '']
    except Exception as ex:
        print('geocode failed', a, ex); return ['', '']
    return GC[a]
def ring(x, y, rg):
    ins = False; j = len(rg) - 1
    for i in range(len(rg)):
        xi, yi = rg[i][:2]; xj, yj = rg[j][:2]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: ins = not ins
        j = i
    return ins
_g = json.load(open(os.path.join(ROOT, 'cb6_boundary.geojson')))
POLY = []
for f in (_g['features'] if 'features' in _g else [_g]):
    c = f['geometry']['coordinates']; POLY += [c] if f['geometry']['type'] == 'Polygon' else c
def in_cb6(lon, lat): return any(ring(lon, lat, p[0]) for p in POLY)

cb6addr = {r['a'].lower() for r in data if r.get('a') and str(r.get('bl') or '').lstrip('0') in CB6B}
lots = collections.defaultdict(list)
nolot = []
dropped = []
for r in data:
    b, l = str(r.get('bl') or '').lstrip('0'), str(r.get('lt') or '').lstrip('0')
    if b in CB6B and l: lots[(b, l)].append(r); continue
    a = r.get('a') or ''
    if a and a.lower() in cb6addr: nolot.append(r); continue
    if a:
        gb, gl = geocode(a)
        if gb in CB6B and gl: lots[(gb, gl)].append(r)
        else: dropped.append(r)
        continue
    if r.get('lat') and r.get('lon') and in_cb6(r['lon'], r['lat']): nolot.append(r)
    else: dropped.append(r)
json.dump(GC, open(GC_PATH, 'w'), indent=0, sort_keys=True)
print('outside CB6, left out:', len(dropped))
# records LPC filed without a block and lot: attach by address, otherwise group by address
byaddr = {}
for k, rs in lots.items():
    for r in rs:
        if r.get('a'): byaddr.setdefault(r['a'].lower(), k)
for r in nolot:
    a = (r.get('a') or '').lower()
    k = byaddr.get(a) or ('', a or 'address not listed')
    lots[k].append(r)

def key(r): return (r.get('i') or r.get('rc') or '', r.get('rc') or '')
def slugify(a): return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', a.lower())).strip('-')

entries = []
for (b, l), rs in lots.items():
    rs.sort(key=key, reverse=True)
    addr = next((r['a'] for r in rs if r.get('a')), f'Block {b} Lot {l}' if b else 'Address not listed by LPC')
    hd = collections.Counter(r['hd'] for r in rs if r.get('hd')).most_common(1)
    hd = hd[0][0] if hd else ''
    ll = next(((r['lat'], r['lon']) for r in rs if r.get('lat') and r.get('lon')), None)
    others = sorted({r['a'] for r in rs if r.get('a') and r['a'] != addr})
    entries.append(dict(b=b, l=l, addr=addr, hd=hd, ll=ll, rs=rs, others=others))

used = collections.Counter(slugify(x['addr']) for x in entries)
for x in entries:
    s = slugify(x['addr'])
    x['slug'] = s if used[s] == 1 or not x['b'] else f"{s}-block-{x['b']}-lot-{x['l']}"

HEAD = '''<!DOCTYPE html>
<html lang="en">
<head><meta name="apple-itunes-app" content="app-id=6813967208">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | CB6</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta name="twitter:card" content="summary">
<meta property="og:url" content="https://bkcb6.app/lpc/{slug}">
<meta property="og:type" content="website">
<link rel="canonical" href="https://bkcb6.app/lpc/{slug}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/lpc/lpc.css">
{maphead}</head>
<body><script src="/assets/site-bar.js?v=1" defer></script>
<div class="top-bar"><h1>BK<span>CB6</span> Landmarks</h1><a class="back" href="/lpc/">← All LPC addresses</a></div>
<div class="wrap"><div class="event">
'''
MAPHEAD = '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>\n<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>\n<script src="https://cdn.apple-mapkit.com/mk/5.x.x/mapkit.js"></script><script src="/assets/mapkit-leaflet.js"></script>\n'
SEAL = '/site-icons/agencies/lpc-seal.png'

def page(x):
    rs = x['rs']; n = len(rs); addr = x['addr']; hd = x['hd']
    years = sorted({(r.get('i') or r.get('rc') or '')[:4] for r in rs if (r.get('i') or r.get('rc'))})
    span = (years[0] if years[0] == years[-1] else f'{years[0]} to {years[-1]}') if years else ''
    latest = rs[0]
    where = (f"Block {x['b']} Lot {x['l']}" if x['b'] else 'Block and lot not listed by LPC') + (f' · {e(hd)}' if hd else '')
    desc = f'{addr}: every Landmarks Preservation Commission permit record, {n} in all.'
    h = HEAD.format(title=e(f'{addr} LPC permits'), desc=e(desc), slug=x['slug']+'/', maphead=MAPHEAD if x['ll'] else '')
    h += f'<div class="hd"><img src="{SEAL}" alt="Landmarks Preservation Commission"><div><div class="ty">LPC · Permit history</div><h2>{e(addr)}</h2><div class="bl">{where}</div></div></div>\n'
    hl = hdlink(hd)
    if hl:
        h += f'<div class="cb6"><a class="hdl" href="{hl}">{e(hd)}: map and every property →</a></div>\n'
    apps = APPS.get((x['b'], x['l']), [])
    if apps:
        h += '<div class="cb6">' + ''.join(f'<a href="/{s}/"><img src="/cb6-landmarks-land-use-housing-committee-logo.png" alt="CB6 Landmarks, Land Use &amp; Housing Committee">CB6 reviewed an application here →</a>' for s in apps) + '</div>\n'
    h += (f'<p class="sum">{n} permit record{"s" if n != 1 else ""} from the Landmarks Preservation Commission' + (f', {span}' if span else '') +
          f'. Latest: <b>{XR if latest.get("rt") == "Commission Denial" else ""}{e(latest.get("rt") or "")}</b>, {"issued " + fd(latest["i"]) if latest.get("i") else "filed " + fd(latest.get("rc"))}.</p>\n')
    facts = [('Historic district or landmark', e(hd) or 'Not listed'), ('Lot', f"Block {x['b']} Lot {x['l']}" if x['b'] else 'Not listed by LPC'), ('Permit records', str(n))]
    if x['others']: facts.append(('Also filed as', e(', '.join(x['others']))))
    h += '<div class="sec"><h3>At a glance</h3><div class="facts">' + ''.join(f'<div><b>{k}</b>{v}</div>' for k, v in facts) + '</div></div>\n'
    if x['ll']:
        h += '<div id="map"></div>\n'
    h += '<div class="sec"><h3>LPC permits, newest first</h3>\n'
    rows = []
    for r in rs:
        w = ', '.join(t for t in (r.get('w') or '').split(', ') if t and t != 'Filing any work')
        dt = fd(r['i']) if r.get('i') else ('Filed ' + fd(r.get('rc')) if r.get('rc') else '')
        rows.append(f'<div class="pr"><div class="dt">{dt}</div><div><span class="t">{XR if r.get("rt") == "Commission Denial" else ""}{e(r.get("rt") or "")}</span> <span class="dk">{e(r.get("d") or "")}</span>'
                    + (f'<div class="wk">{e(w)}</div>' if w else '') + '</div></div>')
    h += ''.join(rows[:10])
    if n > 10:
        h += f'<details class="more"><summary>Show all {n} permits</summary>' + ''.join(rows[10:]) + '</details>'
    h += '</div>\n'
    seen = [t for t in TYPES if any(r.get('rt') == t for r in rs)]
    if seen:
        h += '<details class="sec ex"><summary><h3>What these permits mean</h3></summary>' + ''.join(f'<p><b>{t}:</b> {TYPES[t]}</p>' for t in seen) + '</details>\n'
    h += '</div></div>\n<div class="foot">Source: NYC Landmarks Preservation Commission permit applications (NYC Open Data), updated daily. <a href="https://bkcb6.app">bkcb6.app</a></div>\n'
    if x['ll']:
        la, lo = x['ll']
        h += ('<script>var map=L.map("map",{scrollWheelZoom:false}).setView([%s,%s],17);'
              'L.tileLayer("https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png?key=cb1_2hyw_1_9cda1572a3817275ed412c0e",{attribution:"",subdomains:"abcd",maxZoom:19}).addTo(map);'
              'fetch("/historic_districts_by_cb_files/bk_cb6_historic_districts.geojson").then(function(r){return r.json();}).then(function(g){L.geoJSON(g,{interactive:false,style:function(f){var on=f.properties.area_name===%s;return{color:on?"#b4123a":"#b5862b",weight:1.5,fillColor:on?"#b4123a":"#b5862b",fillOpacity:on?.22:.12};}}).addTo(map);}).catch(function(){});'
              'L.marker([%s,%s],{icon:L.divIcon({className:"",html:\'<div class="lgpin"><img src="%s" alt=""><div class="lb">%s</div></div>\',iconSize:[220,90],iconAnchor:[110,90]})}).addTo(map);'
              '[300,1200].forEach(function(t){setTimeout(function(){map.invalidateSize();map.setView([%s,%s],17);},t);});</script>\n'
              % (la, lo, json.dumps(hd), la, lo, SEAL, e(addr).replace("'", "&#39;"), la, lo))
    h += '</body>\n</html>\n'
    return h

CSS = '''*{box-sizing:border-box;margin:0;padding:0}
html,body{font-family:'DM Sans',sans-serif;background:#f8f7f4;color:#0d1b4b}
.top-bar{background:#0d1b4b;border-bottom:3px solid #f47920;padding:10px 16px;display:flex;gap:10px;align-items:center}
.top-bar h1{font-size:.92rem;font-weight:700;color:#fff}.top-bar h1 span{color:#f47920}
.top-bar a.back{color:#9aa3c0;font-size:.8rem;text-decoration:none;font-family:'DM Mono',monospace;margin-left:auto}
.wrap{max-width:900px;margin:0 auto;padding:18px 16px 28px}
.event{background:#fff;border:1.5px solid #953f28;border-radius:10px;overflow:hidden}
.hd{display:flex;gap:12px;align-items:center;padding:16px 18px 6px}
.hd img{width:56px;height:56px;border-radius:10px;border:1px solid #ddd}
.ty{font:600 .66rem/1.3 'DM Mono',monospace;letter-spacing:.05em;text-transform:uppercase;color:#953f28}
.hd h2{font-size:1.35rem;line-height:1.15}.bl{font-family:'DM Mono',monospace;font-size:.72rem;color:#666}
.cb6{padding:8px 18px 0;display:flex;flex-wrap:wrap;gap:8px}
.cb6 a{display:inline-flex;align-items:center;gap:8px;font-size:.84rem;font-weight:700;color:#fff;background:#953f28;text-decoration:none;border-radius:6px;padding:6px 11px}
.cb6 a.hdl{background:#0d1b4b}
.cb6 img{width:26px;height:26px;border-radius:4px;background:#fff}
.sum{padding:10px 18px 4px;font-size:.9rem;line-height:1.5;color:#222}
.sec{border-top:1px solid #e5e2db;padding:14px 18px;margin-top:10px}
.sec h3{font:700 .8rem/1.2 'DM Sans',sans-serif;text-transform:uppercase;letter-spacing:.06em;margin-bottom:8px}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:1px;background:#e5e2db;border:1px solid #e5e2db;border-radius:6px;overflow:hidden}
.facts div{background:#faf9f6;padding:6px 9px;font-size:.8rem;line-height:1.35;color:#222}
.facts b{display:block;font:600 .6rem/1.3 'DM Mono',monospace;letter-spacing:.05em;text-transform:uppercase;color:#0d1b4b;margin-bottom:1px}
#map{height:380px;width:100%;background:#eee}
.pr{display:flex;gap:10px;padding:8px 0;border-top:1px solid #ece8de;font-size:.82rem;line-height:1.4;color:#222}
.sec .pr:first-of-type{border-top:0}
.pr .dt{flex-shrink:0;width:104px;font:500 .72rem/1.4 'DM Mono',monospace;color:#0d1b4b}
.pr .t{font-weight:700;color:#0d1b4b}.pr .dk{font:400 .7rem/1.4 'DM Mono',monospace;color:#666}
.pr .wk{color:#555;font-size:.78rem}
details.more>summary{cursor:pointer;margin-top:8px;font-weight:700;font-size:.82rem;color:#0d1b4b;list-style:none;border-bottom:1.5px solid #953f28;display:inline-block}
details.more>summary::-webkit-details-marker{display:none}
details.more[open]>summary{display:none}
details.ex>summary{cursor:pointer;list-style:none}details.ex>summary::-webkit-details-marker{display:none}
details.ex p{font-size:.82rem;line-height:1.5;color:#222;margin-bottom:6px}
.lgpin{display:flex;flex-direction:column;align-items:center}
.lgpin img{width:46px;height:46px;border-radius:9px;border:3px solid #b4123a;background:#fff}
.lgpin .lb{margin-top:3px;background:#b4123a;color:#fff;font:700 12px/1.25 'DM Sans',sans-serif;padding:3px 8px;border-radius:6px;white-space:nowrap}
.foot{padding:10px 16px;font-size:.66rem;font-family:'DM Mono',monospace;color:#888;text-align:center}.foot a{color:#0d1b4b}
.search{width:100%;padding:10px 12px;font:400 .95rem 'DM Sans',sans-serif;border:1.5px solid #953f28;border-radius:8px;margin:4px 0 10px}
.li a{display:flex;justify-content:space-between;gap:10px;padding:8px 0;border-top:1px solid #ece8de;text-decoration:none;color:#0d1b4b;font-size:.86rem}
.li a span{font:400 .72rem 'DM Mono',monospace;color:#666;text-align:right;flex-shrink:0}
.li a b{font-weight:700}.li a small{display:block;font:400 .74rem 'DM Sans',sans-serif;color:#666}
@media(max-width:520px){.pr{flex-direction:column;gap:1px}.pr .dt{width:auto}#map{height:300px}}
'''

os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'lpc.css'), 'w').write(CSS)
keep = set()
for x in entries:
    d = os.path.join(OUT, x['slug']); os.makedirs(d, exist_ok=True)
    t = page(x); p = os.path.join(d, 'index.html')
    if not os.path.exists(p) or open(p).read() != t: open(p, 'w').write(t)
    keep.add(x['slug'])
for s in os.listdir(OUT):
    if os.path.isdir(os.path.join(OUT, s)) and s not in keep:
        import shutil; shutil.rmtree(os.path.join(OUT, s))

json.dump({('3' + x['b'].zfill(5) + x['l'].zfill(4)): x['slug'] for x in entries if x['b']}, open(os.path.join(OUT, 'slugs.json'), 'w'), separators=(',', ':'))

# index
idx = sorted(entries, key=lambda x: key(x['rs'][0]), reverse=True)
items = [[x['slug'], x['addr'], x['hd'], len(x['rs']), (x['rs'][0].get('i') or x['rs'][0].get('rc') or '')] for x in idx]
total = sum(len(x['rs']) for x in entries)
ih = HEAD.format(title='LPC permits in CB6', desc=f'Every address in Brooklyn Community Board 6 with Landmarks Preservation Commission permit records: {len(entries)} addresses, {total} records.', slug='', maphead='').replace('<a class="back" href="/lpc/">← All LPC addresses</a>', '<a class="back" href="/historicdistricts/">← Historic districts</a>')
ih += (f'<div class="hd"><img src="{SEAL}" alt="Landmarks Preservation Commission"><div><div class="ty">LPC · Permits in CB6</div><h2>Every landmark address with LPC permits</h2>'
       f'<div class="bl">{len(entries)} addresses · {total} permit records</div></div></div>'
       '<div class="cb6">' + ''.join(f'<a class="hdl" href="/historicdistricts/{d}/">' + e(' '.join(w.capitalize() if w not in ('ii',) else 'II' for w in d.split('-'))) + '</a>' for d in sorted(HDPAGES)) + '</div>'
       '<div class="sec"><input class="search" id="q" type="search" placeholder="Search an address or historic district"><div class="li" id="li"></div></div>'
       '</div></div>\n<div class="foot">Source: NYC Landmarks Preservation Commission permit applications (NYC Open Data), updated daily. Sorted by most recent permit. <a href="https://bkcb6.app">bkcb6.app</a></div>\n'
       '<script>var D=' + json.dumps(items, separators=(',', ':'), ensure_ascii=False) + ';'
       'var M=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];function f(d){if(!d)return"";var p=d.split("-");return M[+p[1]-1]+" "+(+p[2])+", "+p[0];}'
       'function e(t){return String(t||"").replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"}[c];});}'
       'var li=document.getElementById("li"),q=document.getElementById("q"),N=200;'
       'function draw(){var s=q.value.trim().toLowerCase(),R=D.filter(function(r){return !s||(r[1]+" "+r[2]).toLowerCase().indexOf(s)>=0;});'
       'li.innerHTML=R.slice(0,N).map(function(r){return \'<a href="/lpc/\'+r[0]+\'/"><div><b>\'+e(r[1])+\'</b><small>\'+e(r[2])+\'</small></div><span>\'+r[3]+(r[3]>1?" permits":" permit")+"<br>latest "+f(r[4])+"</span></a>";}).join("")'
       '+(R.length>N?\'<button type="button" id="mo" class="search" style="cursor:pointer;font-weight:700">Show \'+(R.length-N)+\' more of \'+R.length+\'</button>\':"");'
       'var b=document.getElementById("mo");if(b)b.onclick=function(){N=R.length;draw();};}'
       'q.oninput=function(){N=200;draw();};draw();</script>\n</body>\n</html>\n')
open(os.path.join(OUT, 'index.html'), 'w').write(ih)
print('lpc address pages', len(entries), 'records', total, 'of', len(data), '; outside CB6', len(dropped))
