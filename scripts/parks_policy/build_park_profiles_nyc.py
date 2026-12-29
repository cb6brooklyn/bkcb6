#!/usr/bin/env python3
"""Full profiles for every NYC Parks property page outside CB6: /park/<slug>.html, the addresses the site already uses.

The 27 CB6 parks keep their own builder (build_park_profiles.py). Every other park page had two sections, What it is and
Details (the Parks Properties record). This adds, to each of those pages and in the CB6 pages' layout:
  - the park's NYC Parks sign with its posted hours, at the top
  - posted hours and GreenThumb garden hours, in Details
  - Where it is: the profile map, opening on the park's own outline (data/park-shapes/<id>.geojson), with its community
    district, zoning and land use, its signs (data/park-signs/<id>.json) and every court, field, pool, track, dog run and
    skate park in it
  - What's here: what you can do there, playgrounds, spray showers, restrooms, drinking fountains, monuments
  - Inspections, Capital projects, Park rules, Signs
A section is printed only when the Parks Department's records have something for that park.

What it is and Details are left exactly as they are. Everything added sits between <!--pk--> and <!--/pk-->, so a rerun
replaces it. Data: parks-policy/nyc/park-detail.json (build_nyc_park_detail.py).
Usage: python3 scripts/parks_policy/build_park_profiles_nyc.py
"""
import collections, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_park_profiles as B

ROOT = B.ROOT
E = B.E
D = json.load(open(os.path.join(ROOT, 'parks-policy/nyc/park-detail.json'), encoding='utf-8'))
PK, CAP, WIN, NEW = D['parks'], D['cap'], D['win'], D.get('new', {})
DIST = json.load(open(os.path.join(ROOT, 'data/park-districts.json')))
CSSV, JSV = '1', '1'

ACT = {'BKB': ('Basketball', 'basketball', '#ef6c00'), 'HDB': ('Handball', 'handball', '#5d4037'), 'TNS': ('Tennis', 'tennis', '#9e9d24'),
       'PKB': ('Pickleball', 'pickle', '#558b2f'), 'VLB': ('Volleyball', 'volleyball', '#f9a825'), 'BOC': ('Bocce', 'bocce', '#6d4c41'),
       'HKY': ('Hockey', 'grass', '#37474f'), 'BSB': ('Baseball', 'baseball', '#c62828'), 'SFB': ('Softball', 'baseball', '#ad1457'),
       'SCR': ('Soccer', 'soccer', '#2e7d32'), 'FTB': ('Football', 'football', '#4e342e'), 'CRK': ('Cricket', 'cricket', '#33691e'),
       'RGB': ('Rugby', 'rugby', '#283593'), 'LAX': ('Lacrosse', 'grass', '#00695c'), 'KCK': ('Kickball', 'grass', '#d84315'),
       'NET': ('Netball', 'grass', '#7b1fa2'), 'FRS': ('Frisbee', 'grass', '#0277bd'), 'TRK': ('Running track', 'track', '#1565c0'),
       'MPP': ('Multi-purpose play', 'grass', '#546e7a'), 'SWM': ('Lap swimming', 'pool', '#1565c0'), 'WAD': ('Wading pool', 'pool', '#00838f'),
       'SKT': ('Skateboarding', 'skate', '#6a1b9a'), 'DOG': ('Dog run', 'dog', '#795548')}
ACTPAGE = {'BKB': 'basketball', 'HDB': 'handball', 'TNS': 'tennis', 'PKB': 'pickleball', 'VLB': 'volleyball', 'BOC': 'bocce', 'HKY': 'hockey',
           'BSB': 'baseball', 'SFB': 'softball', 'SCR': 'soccer', 'FTB': 'football', 'CRK': 'cricket', 'RGB': 'rugby', 'LAX': 'lacrosse',
           'KCK': 'kickball', 'NET': 'netball', 'FRS': 'frisbee', 'TRK': 'running-track', 'MPP': 'multi-purpose', 'SWM': 'lap-swimming',
           'WAD': 'wading-pool', 'SKT': 'skateboarding', 'DOG': 'dog-run'}
AMEN = [('play', 'playground', 'playgrounds'), ('spray', 'spray shower', 'spray showers'), ('restrooms', 'restroom building', 'restroom buildings'),
        ('fountains', 'drinking fountain', 'drinking fountains')]
BANNER_PICS = B.BANNER_PICS
# the Parks rules' default hours are printed for open park land only; a school's playground, a garden, a parkway, a museum
# or a cemetery keeps its own hours, so those print hours only when a sign posts them
DEFAULT_HOURS = {'Neighborhood Park', 'Community Park', 'Flagship Park', 'Playground', 'Recreational Field/Courts', 'Nature Area', 'Triangle/Plaza'}
NOT_A_PARK = {'Buildings/Institutions', 'Managed Sites', 'Operations', 'Lot', 'Undeveloped', 'Cemetery', 'Retired N/A'}
# Parks properties that already have a profile of their own on the site
OTHER = {'B010': ('/c/brooklyn-botanic-garden.html', 'Brooklyn Botanic Garden'), 'B048': ('/c/brooklyn-museum.html', 'Brooklyn Museum'),
         'B073': ('/c/prospect-park.html', 'Prospect Park'), 'B256': ('/c/brooklyn-academy-of-music.html', 'Brooklyn Academy of Music'),
         'B431': ('/brooklyn-bridge-park/', 'Brooklyn Bridge Park'), 'M010': ('/c/central-park.html', 'Central Park'),
         'M276': ('/c/the-public-theater.html', 'The Public Theater'), 'M318': ('/c/merchants-house-museum.html', "Merchant's House Museum"),
         'R116': ('/c/snug-harbor-cultural-center.html', 'Snug Harbor Cultural Center'), 'X209': ('/c/wave-hill.html', 'Wave Hill'),
         'X215': ('/c/valentine-varian-house.html', 'Valentine-Varian House')}
S, X = '<!--pk-->', '<!--/pk-->'

# ---------------------------------------------------------------- shared files (one copy, not one per page)
def shared():
    os.makedirs(os.path.join(ROOT, 'park/ic'), exist_ok=True)
    w = lambda name, svg: open(os.path.join(ROOT, 'park/ic', name), 'w').write(svg)
    w('leaf.svg', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="47.1" fill="none" stroke="#fff" stroke-width="5.8"/><path fill="#fff" d="%s"/></svg>' % B.LEAF)
    for t in B.PRULES['tiles']:
        w('r-%s.svg' % t['id'], '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40">%s</svg>' % t['pic'])
    for code, (label, glyph, color) in ACT.items():
        w('a-%s.svg' % code, B.roundel(glyph, color))
    css = ('.psn{display:inline-flex;flex-direction:column;align-items:flex-start;background:#1D3425;border-radius:4px;margin:10px 0 4px;color:#fff;min-width:150px;max-width:260px}\n'
           ".hl{margin:0;padding-left:18px}.hl li{margin:4px 0;line-height:1.5}\n"
           ".ins{font-size:.9rem;margin:6px 0;line-height:1.45}.ins.u b{color:#c62828}\n"
           + B.RULES_CSS + B.BANNER_CSS +
           ".pbn-logo img{width:58px;height:58px;display:block}.pbn-pics img{width:34px;height:34px;display:block}\n"
           "@media(max-width:420px){.pbn-logo img{width:48px;height:48px}.pbn-pics img{width:30px;height:30px}}\n"
           ".rpic img{width:42px;height:42px;display:block}.rc .rpic img{width:30px;height:30px}\n"
           ".pkmore{margin:8px 0 0}.pkmore summary{cursor:pointer;font-weight:700;color:#0d1b4b;font-size:.9rem;padding:4px 0}\n"
           ".pkacts{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 12px}\n"
           ".bio a.pkact,.pkact{display:inline-flex;align-items:center;gap:7px;border:1.5px solid #e6e1d8;border-radius:999px;padding:4px 12px 4px 5px;background:#fff;color:#0d1b4b;font-weight:700;font-size:.86rem;text-decoration:none;line-height:1.1}\n"
           ".pkact img{width:26px;height:26px;display:block}.pkact span{font-weight:500;color:#5b6675}\n")
    open(os.path.join(ROOT, 'assets/park-profile.css'), 'w').write(css)
    js = ('/* the courts, fields, pools, tracks, dog runs and skate parks in a park, on its profile map (park/<slug>.html) */\n'
          '(function(){var el=document.getElementById("pk-acts");if(!el)return;var d;try{d=JSON.parse(el.textContent)}catch(e){return}\n'
          'function go(m){if(!m||!window.L||m._pkacts)return;m._pkacts=1;if(!m.getPane("acts")){m.createPane("acts");m.getPane("acts").style.zIndex=430}\n'
          'd.p.forEach(function(p){var mk=L.marker([p[0],p[1]],{pane:"acts",icon:L.icon({iconUrl:"/park/ic/a-"+p[2]+".svg",iconSize:[22,22],iconAnchor:[11,11],className:"pk-act"}),title:d.n[p[2]],zIndexOffset:-1100});\n'
          'mk.bindTooltip(d.n[p[2]]+(p[3]>1?" ("+p[3]+")":""),{direction:"top",offset:[0,-9]});mk.addTo(m)})}\n'
          'var t=document.getElementById(d.map);if(t&&t._pmap)go(t._pmap.map);\n'
          'document.addEventListener("profile-map-ready",function(e){if(e.target&&e.target.id===d.map)go(e.target._pmap.map)});})();\n')
    open(os.path.join(ROOT, 'assets/park-profile.js'), 'w').write(js)

# ---------------------------------------------------------------- pieces
def park_hours(p):
    hs = sorted(h for h, ws in (p.get('hrs') or {}).items() if any(w.startswith('Park ') or w.startswith('Triangle/Park') for w in ws))
    return hs[0] if hs else ''

def banner(name, p):
    T = {x['id']: x for x in B.PRULES['tiles']}
    pics = ''.join(f'<img src="/park/ic/r-{k}.svg" alt="{E(T[k]["l"])}" title="{E(T[k]["l"])}" width="34" height="34">' for k in BANNER_PICS)
    h = park_hours(p)
    hrs = (f'<div class="pbn-hrs"><b>OPERATING HOURS</b><span>{E(h.replace(" to ", "–"))}</span></div>' if h else '<div class="pbn-hrs"><b>NYC PARKS</b></div>')
    return (f'<div class="pbn"><div class="pbn-top"><div class="pbn-logo"><img src="/park/ic/leaf.svg" alt="NYC Parks" width="58" height="58"></div>'
            f'<div class="pbn-name">{E(name)}</div></div><div class="pbn-bot">{hrs}<div class="pbn-pics">{pics}</div></div></div>')

def li(k, v): return f'<li><span class="k">{E(k)}</span><span class="v">{v}</span></li>'

def hours_rows(p):
    out = ''
    if p.get('gh'):
        out += li('Garden hours', '<br>'.join(f"{B.DAYS[d]}: {E(h)}" for d, h in p['gh'][1]) + f'<br><span class="raw">{E(p["gh"][0])}, as listed by GreenThumb.</span>')
    if p.get('hrs'):
        out += li('Posted hours', '<br>'.join(f"{E(h)} <span class=\"raw\">(on the {E(', '.join(w.lower() for w in ws))})</span>" for h, ws in sorted(p['hrs'].items())))
    return out

def mapsec(pid, p, name, where, acres):
    ll = p.get('ll')
    if not ll or not os.path.exists(os.path.join(ROOT, 'data/park-shapes/%s.geojson' % pid)): return ''
    cds = [c for c in ((DIST.get(pid) or {}).get('cd') or (NEW.get(pid) or {}).get('cb') or []) if c.isdigit() and len(c) == 3 and 1 <= int(c[1:]) <= 18]
    z = 16 if acres > 5 else 18 if acres < .3 else 17
    dist = f' data-chamber="cb" data-district="{cds[0]}"' if cds else ''
    m = ('<details class="mapwrap" open><summary>Map of the park<span class="msub">zoning, boundary, overlaps, land use</span><span class="marr2">&#9660;</span></summary>'
         f'<div class="mapinner"><div class="mapttl">{E(where or name)} <span>the park, its block and the zoning around it</span></div>'
         '<div class="msearch"><input type="search" placeholder="Search an address to drop a pin" autocomplete="off"><button type="button">Find</button><button type="button" class="mreset" data-map-reset>Reset</button></div>'
         f'<div class="pmap" id="map-{pid}" data-profile-map data-park="{pid}"{dist} data-start-zoning="1" data-point-lat="{ll[0]}" data-point-lng="{ll[1]}" data-point-zoom="{z}" '
         f'data-point-label="{E(name)}" data-point-icon="/park/park-pin.svg" data-point-icon-w="200" data-point-icon-h="200"></div>'
         '<div class="mstat" data-map-status></div><button type="button" class="mtoggle" aria-expanded="false" data-map-toggle-btn><span style="flex:1;text-align:left">Add to the map</span><span class="marr">&#9660;</span></button>'
         '<div class="mtools" data-map-toggles hidden></div><div class="mhint">Tap the map anywhere to drop a pin and open that lot.</div></div></details>')
    return f'  <div class="sec"><h2>Where it is</h2>\n    {m}\n  </div>\n'

def whats_here(p, pid=''):
    body = ''
    if pid in OTHER:
        body += f'<div class="chips" style="margin:0 0 12px"><a class="chip hot" href="{OTHER[pid][0]}">{E(OTHER[pid][1])}: profile and calendar</a></div>'
    acts = p.get('acts') or {}
    if acts:
        chips = ''.join(f'<a class="pkact" href="/parks/{ACTPAGE[c]}.html"><img src="/park/ic/a-{c}.svg" alt="" width="26" height="26">{E(ACT[c][0])}' + (f' <span>{n}</span>' if n > 1 else '') + '</a>'
                        for c, n in acts.items() if c in ACT)
        body += f'<p><b>What you can do here</b></p><div class="pkacts">{chips}</div>'
    am = p.get('am') or {}
    bits = [B.num(am[k], a, b) for k, a, b in AMEN if am.get(k)]
    if bits: body += f'<p><b>{"Also here" if acts else "Here"}:</b> {E(", ".join(bits))}.</p>'
    mon = p.get('mon') or []
    if mon:
        names = [n + (f' ({y})' if y else '') for n, y in mon]
        if len(names) <= 8: body += f'<p><b>{B.num(len(names), "Monument", "Monuments")[2:] if len(names) == 1 else "Monuments"}:</b> {E("; ".join(names))}.</p>'
        else: body += f'<details class="pkmore"><summary>{len(names)} monuments</summary>{B.ul(names)}</details>'
    return body

def inspections(p):
    rows = p.get('insp') or []
    if not rows: return ''
    n = len(rows); ok = sum(r[1] == 'A' for r in rows); rated = [r for r in rows if r[2] in ('A', 'U')]; cl = sum(r[2] == 'A' for r in rated)
    body = (f'<p>Parks inspectors rated it <b>{n}</b> time{"s" if n > 1 else ""} from {B.dl(WIN[0])} to {B.dl(WIN[1])}: acceptable overall '
            f'{ok} of {n} times' + (f', clean {cl} of {len(rated)} times' if rated else '') + '.</p>')
    def line(r):
        return (f'<div class="ins{" u" if r[1] == "U" else ""}"><b>{B.dl(r[0])}:</b> {"acceptable" if r[1] == "A" else "unacceptable"} overall'
                + (f', {"clean" if r[2] == "A" else "not clean"}' if r[2] in ('A', 'U') else '')
                + (". Rated unacceptable: " + E(", ".join(r[3]).lower()) if r[3] and r[1] == 'U' else '') + '.</div>')
    if n <= 6: body += ''.join(line(r) for r in rows)
    else:
        bad = [r for r in rows if r[1] == 'U']
        body += ''.join(line(r) for r in bad[:6])
        body += f'<details class="pkmore"><summary>All {n} inspections</summary>' + ''.join(line(r) for r in rows) + '</details>'
    return body + '<p class="subnote">From the Parks Inspection Program.</p>'

def capital(p):
    cs = [CAP[i] for i in p.get('cap', []) if i in CAP]
    if not cs: return ''
    def line(c):
        return (f'<div class="ins"><b>{E(B.PH.get(c["ph"], c["ph"]))}:</b> {E(c["t"])}{" &middot; " + E(c["fund"]) if c.get("fund") else ""}'
                f'{"<br><span class=raw>" + E(c["s"]) + "</span>" if c.get("s") else ""}</div>')
    live = sorted([c for c in cs if c['ph'] != 'completed'], key=lambda c: c['t']); done = sorted([c for c in cs if c['ph'] == 'completed'], key=lambda c: c['t'])
    if len(live) <= 6: body = ''.join(line(c) for c in live)
    else: body = ''.join(line(c) for c in live[:5]) + f'<details class="pkmore"><summary>All {len(live)} projects underway or proposed</summary>' + ''.join(line(c) for c in live) + '</details>'
    if done:
        body += (''.join(line(c) for c in done) if len(done) <= 3 and not live else
                 f'<details class="pkmore"><summary>{B.num(len(done), "finished project", "finished projects")}</summary>' + ''.join(line(c) for c in done) + '</details>')
    return body + '<p class="subnote">From NYC Parks\' Capital Project Tracker. Citywide projects that include this park are listed too.</p>'

def rules_sec(p, ptype):
    h = park_hours(p)
    here = ''
    if h: here += f'<p>Open {E(h)}, as posted on the entrance sign.</p>'
    elif ptype in DEFAULT_HOURS: here += '<p>Open 6 a.m. to 1 a.m. unless other hours are posted at the park (the Parks rules default).</p>'
    dog = {'off': 'Dogs may be off leash here before 9 a.m. and after 9 p.m. (Parks lists it as an off-leash area).',
           'run': 'This park has a dog run; outside it, dogs must be leashed.',
           'no': 'No off-leash hours here: dogs must be leashed at all times.'}.get(p.get('dog') or '', '')
    if dog: here += f'<p>{dog}</p>'
    box = f'<div class="rhere"><b>At this park</b>{here}</div>' if here else ''
    if ptype in NOT_A_PARK and not here: return ''
    tiles = ''.join(f'<a class="rc" href="/park/rules.html#r-{x["id"]}"><span class="rpic"><img src="/park/ic/r-{x["id"]}.svg" alt="" width="30" height="30"></span><span>{E(x["l"])}</span></a>' for x in B.PRULES['tiles'])
    body = (box + f'<div class="rcg">{tiles}</div>'
            '<div class="chips" style="margin-top:12px"><a class="chip hot" href="/park/rules.html">Every rule, explained</a></div>')
    return B.sec('Park rules', body, 'rules')

def signs_sec(p):
    sg = p.get('sg') or {}
    n = sum(sg.values())
    if not n: return ''
    return (f'<p>{n} Parks Department sign{"s" if n > 1 else ""} posted here: ' + E('; '.join(f'{B.SGL.get(k, "other signs")} ({v})' for k, v in sg.items())) + '. Zoom in on the map to see each one.</p>')

def acts_json(pid, p):
    pins = [x for x in (p.get('pins') or []) if x[2] in ACT]
    if not pins: return ''
    names = {c: ACT[c][0] for c in sorted({x[2] for x in pins})}
    return '<script type="application/json" id="pk-acts">' + json.dumps({'map': 'map-' + pid, 'n': names, 'p': pins}, separators=(',', ':')) + '</script>'

# ---------------------------------------------------------------- the pages
RENUMBERED = {'BT16': 'B608'}   # St. Mark's Playground, St. Mark's Ave. bet. Kingston Ave. and Albany St.: same playground, new Parks ID

def gone(pid):
    """A property no longer in the Parks Department's list today: its page keeps its map, from the outline on file."""
    f = os.path.join(ROOT, 'data/park-shapes/%s.geojson' % pid)
    if not os.path.exists(f): return {}
    from shapely.geometry import shape
    from shapely import make_valid
    c = make_valid(shape(json.load(open(f))['features'][0]['geometry'])).representative_point()
    return {'ll': [round(c.y, 6), round(c.x, 6)]}

SKIP = set(B.SLUG.values()) | {B.SMALL_SLUG, 'rules'} | set(B.FORWARD)
HEAD_AT = '<link rel="stylesheet" href="/assets/place-profile.css?v=2">'

def build(f):
    slug = os.path.basename(f)[:-5]
    if slug in SKIP: return None
    s = open(f, encoding='utf-8').read()
    s = re.sub(re.escape(S) + r'.*?' + re.escape(X), '', s, flags=re.S)
    m = re.search(r'Parks ID</span><span class="v">([^<]*)</span>', s)
    if not m or 'http-equiv="refresh"' in s: return None
    pid = m.group(1).strip()
    p = PK.get(pid) or PK.get(RENUMBERED.get(pid, ''))
    if p is None: p = gone(pid)
    name = re.search(r'<h1>(.*?)</h1>', s, re.S).group(1)
    name = re.sub(r'<[^>]+>', '', name).replace('&amp;', '&').replace('&#39;', "'").replace('&quot;', '"').replace('&lt;', '<').replace('&gt;', '>').strip()
    wm = re.search(r'<span class="k">Where</span><span class="v">([^<]*)</span>', s)
    where = (wm.group(1) if wm else '').replace('&amp;', '&').replace('&#39;', "'").replace('&quot;', '"')
    am = re.search(r'<span class="k">Size</span><span class="v">([\d.,]+) acres', s)
    acres = float(am.group(1).replace(',', '')) if am else 0.0
    tm = re.search(r'<span class="k">Type</span><span class="v">([^<]*)<', s)
    ptype = (tm.group(1) if tm else '').replace('&amp;', '&').strip()
    assert s.count(HEAD_AT) == 1 and s.count('</body>') == 1 and s.count('<div class="pfoot">') == 1, slug
    # 1. head
    s = s.replace(HEAD_AT, HEAD_AT + S + f'<link rel="stylesheet" href="/assets/park-profile.css?v={CSSV}">'
                  '<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>'
                  '<script src="https://cdn.apple-mapkit.com/mk/5.x.x/mapkit.js"></script><script src="/assets/mapkit-leaflet.js"></script>' + X, 1)
    # 2. the park's sign, above its name
    k = s.index('<h1>')
    s = s[:k] + S + banner(name, p) + X + s[k:]
    # 3. hours, in Details
    hr = hours_rows(p)
    if hr:
        d0 = s.index('<h2>Details</h2>'); u = s.index('</ul>', d0)
        s = s[:u] + S + hr + X + s[u:]
    # 4. the new sections, after Details
    secs = mapsec(pid, p, name, where, acres)
    w = whats_here(p, pid)
    if w: secs += B.sec("What's here", w)
    i = inspections(p)
    if i: secs += B.sec('Inspections', i)
    c = capital(p)
    if c: secs += B.sec('Capital projects', c)
    secs += rules_sec(p, ptype)
    g = signs_sec(p)
    if g: secs += B.sec('Signs', g)
    k = s.index('  <div class="pfoot">')
    s = s[:k] + '  ' + S + secs.lstrip(' ') + '  ' + X + s[k + 2:]
    # 5. the map
    s = s.replace('</body>', S + acts_json(pid, p) + f'<script src="/assets/park-profile.js?v={JSV}"></script><script src="/assets/profile-map.js?v=20261229pk"></script>' + X + '</body>', 1)
    assert '{' not in re.sub(r'<style>.*?</style>|<script.*?</script>', '', s, flags=re.S), slug
    open(f, 'w', encoding='utf-8').write(s)
    return ('ok', slug, pid, dict(map='Where it is' in secs, here=bool(w), insp=bool(i), cap=bool(c), signs=bool(g), hours=bool(hr)))

BORO = {'B': 'Brooklyn', 'M': 'Manhattan', 'Q': 'Queens', 'X': 'Bronx', 'R': 'Staten Island'}
BCODE = {'1': 'Manhattan', '2': 'Bronx', '3': 'Brooklyn', '4': 'Queens', '5': 'Staten Island'}
def ordinal(n):
    n = int(n); return '%d%s' % (n, 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))

def new_pages():
    """A short page, in the existing pages' form, for each property the Parks Department has added since the pages were
    made, with its outline in data/park-shapes/. build() then fills it in like the rest."""
    have = {}
    for f in glob.glob(os.path.join(ROOT, 'park/*.html')):
        s = open(f, encoding='utf-8').read()
        for i in re.findall(r'Parks ID</span><span class="v">([^<]*)</span>', s):
            for j in re.split(r'[,\s]+', i): have[j.strip()] = f
    made = []
    for pid, r in sorted(NEW.items()):
        if pid in have or pid in RENUMBERED.values() or pid in B.SMALL or any(pid in v for v in B.GROUPS.values()) or pid in B.SLUG: continue
        tpl = next((f for f in sorted(have.values()) if re.search(r'<span class="k">Type</span><span class="v">%s<' % re.escape(E(r['type'])), open(f, encoding='utf-8').read())), None)
        if not tpl: continue
        t = re.sub(re.escape(S) + r'.*?' + re.escape(X), '', open(tpl, encoding='utf-8').read(), flags=re.S)
        blurb = re.search(r'<h2>What it is</h2><div class="bio">(.*?)</div></div>', t, re.S).group(1)
        foot = t[t.index('  <div class="pfoot">'):]
        top = t[:t.index('<div class="pwrap">')]
        name = r['name']; boro = BORO.get(r['boro'], '')
        slug = 'park-' + pid.lower() if name == 'Park' else re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
        if os.path.exists(os.path.join(ROOT, 'park', slug + '.html')): slug += '-' + pid.lower()
        ty = r['type']; art = 'an' if ty[:1].lower() in 'aeiou' else 'a'
        desc = f"{name}, {art} {ty.lower()} in {boro}."
        top = re.sub(r'<title>.*?</title>', f'<title>{E(name)} &mdash; bkcb6.app</title>', top, count=1, flags=re.S)
        top = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{E(desc)}">', top, count=1)
        top = re.sub(r'<meta property="og:title" content="[^"]*"><meta property="og:description" content="[^"]*">', f'<meta property="og:title" content="{E(name)}"><meta property="og:description" content="{E(desc)}">', top, count=1)
        top = re.sub(r'https://bkcb6\.app/park/[a-z0-9-]+', 'https://bkcb6.app/park/' + slug, top)
        assert top.count('https://bkcb6.app/park/' + slug) == 2 and E(name) in top, pid
        cbs = [c for c in r['cb'] if 1 <= int(c[1:]) <= 18]
        rows = [('Where', E(r['loc'])), ('Size', f"{r['acres']} acres" if r['acres'] else ''), ('Type', E(ty)),
                ('District', E(' and '.join(f"{BCODE[c[0]]} Community Board {int(c[1:])}" for c in cbs))), ('Council', E(r['cc'])), ('Assembly', E(r['ad'])), ('Senate', E(r['sd'])),
                ('Congress', E(r['cong'])), ('Precinct', ordinal(r['pct']) if str(r['pct']).isdigit() else ''), ('ZIP', E(r['zip'])), ('Waterfront', 'Yes' if r['wf'] else ''),
                ('Jurisdiction', E(r['jur']) if r['jur'] and r['jur'] != 'DPR' else ''), ('Parks ID', E(pid)), ('Acquired', E(r['acq']) if r['acq'] > '1600' else '')]
        addr = (r['addr'] or r['loc']).strip()
        chips = ((f'<a class="chip hot" href="/citywide-search.html?address={E(addr)}, {E(boro)}">Look up this address</a>' if addr else '') +
                 f'<a class="chip" href="https://www.nycgovparks.org/park-features/{pid}" target="_blank" rel="noopener">NYC Parks page &#8599;</a><a class="chip" href="/parks.html">Parks and athletic facilities</a>')
        body = ('<div class="pwrap">\n  <div class="phead">\n    <div class="pcrumb"><a href="/" style="color:inherit">bkcb6.app</a> &middot; <a href="/parks.html" style="color:inherit">Parks</a></div>\n'
                f'    <h1>{E(name)}</h1>\n    <div class="pseat">&#127795; {E(ty)} &middot; {E(boro)}</div>\n  </div>\n'
                f'  <div class="sec"><h2>What it is</h2><div class="bio">{blurb}</div></div>\n'
                '  <div class="sec"><h2>Details</h2><div class="bio"><ul class="kv">' + ''.join(f'<li><span class="k">{k}</span><span class="v">{v}</span></li>' for k, v in rows if v) + f'</ul><div class="chips">{chips}</div></div></div>\n')
        open(os.path.join(ROOT, 'park', slug + '.html'), 'w', encoding='utf-8').write(top + body + foot)
        json.dump({'type': 'FeatureCollection', 'about': 'NYC Parks Properties (NYC Open Data), as published',
                   'features': [{'type': 'Feature', 'properties': {'n': name, 'g': pid, 'ac': str(r['acres'])}, 'geometry': r['g']}]},
                  open(os.path.join(ROOT, 'data/park-shapes/%s.geojson' % pid), 'w'), separators=(',', ':'), ensure_ascii=False)
        made.append((pid, slug))
    return made

if __name__ == '__main__':
    shared()
    print('new pages:', new_pages())
    res = [r for r in (build(f) for f in sorted(glob.glob(os.path.join(ROOT, 'park/*.html')))) if r]
    ok = [r for r in res if r[0] == 'ok']; nod = [r for r in res if r[0] == 'nodata']
    c = collections.Counter(k for r in ok for k, v in r[3].items() if v)
    print(len(ok), 'pages:', dict(c))
    json.dump({r[2]: '/park/%s.html' % r[1] for r in ok}, open(os.path.join(ROOT, 'parks-policy/nyc/profiles.json'), 'w'), indent=0)
