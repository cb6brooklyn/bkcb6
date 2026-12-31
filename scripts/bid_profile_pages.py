#!/usr/bin/env python3
"""A profile page for every business improvement district that has none: /bid-<slug>/ for the 73 BIDs beyond Atlantic Avenue,
North Flatbush and Park Slope 5th Avenue, in the same form as those three pages.

Facts come from data/bid-profiles.json: the 76 BIDs in data/bids.json joined to the City's Directory of Business Improvement Districts
(NYC Open Data qpm9-j523), its BID Trends Report for FY25 (hzd8-k2vv), the precinct, Assembly and Senate lines on file, and the logo and
organization profile (/cbo/...) already on the site for the BID's management association. Each page's frame (head, top bar, styles) is
taken from /bid-atlantic-avenue/. Also writes each BID's boundary to data/districts/bid-<slug>.geojson, which the map reads, and lists
every BID as having a profile in bids.html. Run from the repo root: python3 scripts/bid_profile_pages.py"""
import html, json, os, re
E = lambda s: html.escape(str(s if s is not None else ''), quote=True)
P = json.load(open('data/bid-profiles.json')); BIDS = P['bids']; HAVE = {'atlantic-avenue', 'north-flatbush', 'park-slope-5th-avenue'}
T = open('bid-atlantic-avenue/index.html', encoding='utf-8').read()
HEAD = T[:T.index('<body>')]; TOP = T[T.index('<body>'):T.index('<div class="pwrap">')]
TAILSTYLE = re.search(r'<script src="/assets/profile-map\.js[^"]*"></script>\s*(<style>.*?</style>)', T, re.S).group(1)
MAPJS = re.search(r'<script src="(/assets/profile-map\.js[^"]*)"></script>', T).group(1)
GEO = {f['properties']['slug']: f for f in json.load(open('data/bids.geojson'))['features']}
BORO = {'1': 'Manhattan', '2': 'Bronx', '3': 'Brooklyn', '4': 'Queens', '5': 'Staten Island'}
def join(a): a = [str(x) for x in a]; return a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]
def ordn(n): return {14: 'Midtown South', 18: 'Midtown North', 22: 'Central Park'}.get(n) or '%d%s' % (n, 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))
def full(b):
    return b['name'] if re.search(r'\b(BID|Partnership|Alliance|Association|Corporation)\b', b['name']) else b['name'] + ' BID'
def num(v):
    try: f = float(str(v).replace(',', '').replace('$', ''))
    except Exception: return None
    return f
def n0(v): f = num(v); return None if f is None or f <= 0 else '{:,}'.format(int(round(f)))
def money(v): f = num(v); return None if f is None or f <= 0 else '${:,}'.format(int(round(f)))
def phone(p):
    d = re.sub(r'\D', '', p or ''); return ('%s-%s-%s' % (d[:3], d[3:6], d[6:]), d) if len(d) == 10 else (None, None)
def site(b):
    u = (b.get('web') or '').strip()
    if not u: return None, None
    href = u if u.startswith('http') else 'https://' + u
    return href, re.sub(r'^https?://', '', href).rstrip('/')
def head(b):
    name = full(b); desc = '%s. What a BID does, the boundary on a map, and the districts and services it sits inside.' % name; url = 'https://bkcb6.app/bid-' + b['slug']
    h = HEAD
    h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s &mdash; bkcb6.app</title>' % E(name), h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">', lambda m: '<meta name="description" content="%s">' % E(desc), h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', lambda m: '<link rel="canonical" href="%s">' % url, h, count=1)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', lambda m: '<meta property="og:title" content="%s">' % E(name), h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', lambda m: '<meta property="og:description" content="%s">' % E(desc), h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', lambda m: '<meta property="og:url" content="%s">' % url, h, count=1)
    img = '<meta property="og:image" content="https://bkcb6.app%s"><meta name="twitter:card" content="summary">' % b['logo'] if b.get('logo') else '<meta name="twitter:card" content="summary">'
    h = re.sub(r'<meta property="og:image" content="[^"]*"><meta property="og:image:width" content="\d+"><meta property="og:image:height" content="\d+">\s*<meta name="twitter:card" content="[^"]*"><meta name="twitter:image" content="[^"]*">', lambda m: img, h, count=1)
    assert 'atlantic' not in h.lower(), b['slug']
    return h
def page(b):
    name = full(b); d = b.get('dir') or {}; t = b.get('trends') or {}
    mark = '<span class="pmark"><img src="%s" alt="%s"></span>' % (b['logo'], E(name)) if b.get('logo') else ''
    o = '<div class="pwrap">\n  <div class="phead">\n    %s\n    <span>\n      <div class="pcrumb"><a href="/" style="color:inherit">bkcb6.app</a> &middot; <a href="/govhub.html" style="color:inherit">Government</a> &middot; <a href="/bids.html" style="color:inherit">Business Improvement Districts</a></div>\n      <h1>%s</h1>\n      <div class="pseat">Business Improvement District &middot; %s</div>\n    </span>\n  </div>\n' % (mark, E(b['name']), E(b['borough']))
    # map and contact
    kv = ''
    if b.get('office'): kv += '<li><span class="k">Office</span><span class="v">%s</span></li>' % '<br>'.join(E(x) for x in b['office'])
    ph, tel = phone(d.get('org_phone'))
    if ph: kv += '<li><span class="k">Phone</span><span class="v"><a href="tel:%s">%s</a></span></li>' % (tel, ph)
    if d.get('org_email'): kv += '<li><span class="k">Email</span><span class="v"><a href="mailto:%s">%s</a></span></li>' % (E(d['org_email'].strip()), E(d['org_email'].strip()))
    href, shown = site(b)
    if href: kv += '<li><span class="k">Website</span><span class="v"><a href="%s" target="_blank" rel="noopener">%s &#8599;</a></span></li>' % (E(href), E(shown))
    o += ('  <div class="sec topsec"><div class="split"><div class="splitmap"><div class="mapttl">%s <span>Business Improvement District</span></div><div class="msearch"><input type="search" placeholder="Search an address to drop a pin" autocomplete="off"><button type="button">Find</button><button type="button" class="mreset" data-map-reset>Reset</button></div>'
          '<div class="pmap" id="map" data-profile-map data-bid-slug="%s"></div><div class="mstat" data-map-status></div><button type="button" class="mtoggle" aria-expanded="false" data-map-toggle-btn><span style="flex:1;text-align:left">Add to the map</span><span class="marr">&#9660;</span></button><div class="mtools" data-map-toggles hidden></div><div class="mhint">Tap the map anywhere to drop a pin and open that lot.</div></div>'
          '<div class="splitinfo"><h2>Contact</h2><div class="bio"><p>%s</p>%s</div></div></div></div>') % (E(name), b['slug'], E(b['desc']), '<ul class="kv">%s</ul>' % kv if kv else '')
    # in brief
    cbs = ['%s %d' % (BORO[c[0]], int(c[1:])) for c in sorted(b['cds'])]
    br = '<p>The <b>%s</b> is a business improvement district: a defined stretch of commercial street where property owners pay a mandatory assessment, on top of their property taxes, that funds extra sanitation, streetscape work, marketing and small business services inside the district.</p>' % E(name)
    bd = (d.get('org_boundary') or '').strip().rstrip('.')
    if bd:
        w = bd.split(' ', 1)[0]
        if w in ('Area', 'Areas'): bd = 'the a' + bd[1:]
        elif w in ('The', 'An', 'A', 'Along', 'Both', 'Portions', 'Parts', 'Roughly', 'Generally', 'All', 'Bounded', 'From', 'Between', 'On', 'Including', 'Properties', 'Generally,', 'Commercial'): bd = bd[0].lower() + bd[1:]
        br += '<p>It covers <b>%s</b>.</p>' % E(bd)
    if b.get('year'): br += '<p>Created by local law in <b>%s</b>.</p>' % b['year']
    if cbs: br += '<p>It runs through <b>community board%s %s</b>.</p>' % ('' if len(cbs) == 1 else 's', E(join(cbs)))
    if b['precincts']: br += '<p>It is policed by the <b>%s Precinct%s</b>.</p>' % (E(join([ordn(n) for n in b['precincts']])), '' if len(b['precincts']) == 1 else 's')
    parts = []
    if b['councils']: parts.append('council district%s %s' % ('' if len(b['councils']) == 1 else 's', join(b['councils'])))
    if b['assembly']: parts.append('Assembly district%s %s' % ('' if len(b['assembly']) == 1 else 's', join(b['assembly'])))
    if b['senate']: parts.append('Senate district%s %s' % ('' if len(b['senate']) == 1 else 's', join(b['senate'])))
    if parts: br += '<p>It sits inside %s.</p>' % E(join(parts))
    br += '<p>A BID is created, expanded or changed only by the City Council, after the community board weighs in. <a href="/govhub.html#sec-bids">How a BID gets created</a>.</p>'
    o += '<div class="sec"><h2>In brief</h2><div class="bio">%s</div></div>' % br
    # by the numbers
    st = []
    def add(v, label):
        if v: st.append((v, label))
    add(n0(t.get('individual_businesses')), 'businesses in the district')
    tot, vac = n0(t.get('total_storefronts')), n0(t.get('vacant_storefronts'))
    if tot: add(tot, 'storefronts' + (', %s vacant' % vac if vac else ''))
    add(n0(d.get('org_blocks')), 'blocks')
    ft = n0(t.get('service_area_linear_feet')); add(ft + ' ft' if ft else None, 'of street served')
    add(money(t.get('assessment_revenue')), 'assessment revenue'); add(money(t.get('total_revenue')), 'total revenue'); add(money(t.get('total_expenses')), 'total expenses')
    dy = n0(t.get('days_per_week_sanitation')); add(dy + (' day' if dy == '1' else ' days') if dy else None, 'a week of sanitation')
    add(n0(t.get('trash_bags_collected')), 'trash bags collected'); add(n0(t.get('incidents_of_graffiti_removed')), 'graffiti removals')
    add(n0(t.get('public_events_coordinated')), 'public events'); add(n0(t.get('tree_pits_and_tree_guards')), 'tree pits and guards')
    staff = [x for x in ((n0(t.get('full_time_staff')), 'full time'), (n0(t.get('sanitation_workers_employed')), 'sanitation'), (n0(t.get('public_safety_officers')), 'public safety')) if x[0]]
    if staff: add(' · '.join('%s %s' % x for x in staff), 'staff')
    if st:
        o += ('<div class="sec"><h2>By the numbers</h2><details class="fold"><summary>What this district reports each year<span class="fsub">%d figures</span><span class="marr2">&#9660;</span></summary><div class="foldinner"><div class="bio"><div class="stats">%s</div>'
              '<div class="srcnote">From the city&rsquo;s <a href="https://data.cityofnewyork.us/City-Government/Business-Improvement-District-BID-Trends-Report-FY2/hzd8-k2vv" target="_blank" rel="noopener">BID Trends Report for FY25</a>%s. Every BID files these figures with Small Business Services each year.</div></div></div></details></div>'
              % (len(st), ''.join('<div class="stat"><div class="sv">%s</div><div class="sl">%s</div></div>' % (E(a), E(l)) for a, l in st),
                 ' and the <a href="https://www.nyc.gov/site/sbs/neighborhoods/bid-directory.page?show=all" target="_blank" rel="noopener">SBS BID Directory</a>' if d else ''))
    # services
    btn = ('<a class="cbtn" href="%s" target="_blank" rel="noopener">%s website &#8599;</a>' % (E(href), E(b['name'])) if href else '') + '<a class="cbtn" href="/bids.html#%s">See it on the BID map</a>' % b['slug']
    o += ('<div class="sec"><h2>Services</h2><div class="bio"><p>A BID contracts for work the city does not do at that intensity: daily sidewalk sweeping and trash removal, graffiti removal, holiday lighting and planting, banners and wayfinding, public safety supplements, marketing and events, and help for small businesses with permits, storefront grants and vacancies.</p>'
          '<p>What any one district actually buys is set by its district plan and its annual budget, both of which are public. For this district, ask the BID directly.</p><div class="contact">%s</div></div></div>') % btn
    go = '<a class="btn hot" href="/bids.html">Every BID in the city</a><a class="btn" href="/govhub.html#sec-bids">How a BID works</a>'
    if b.get('cbo'): go += '<a class="btn" href="/cbo/%s/">Its management association</a>' % b['cbo']
    go += ''.join('<a class="btn" href="/cb-%s-%d.html">%s Community Board %d</a>' % ({'1': 'mn', '2': 'bx', '3': 'bk', '4': 'qn', '5': 'si'}[c[0]], int(c[1:]), BORO[c[0]], int(c[1:])) for c in sorted(b['cds']))
    go += '<a class="btn" href="/citywide-search.html">Search an address</a><a class="btn" href="/directory">Government directory</a>'
    o += '<div class="sec"><h2>Go on</h2><div class="btns">%s</div></div>\n\n' % go
    o += ('  <div class="pfoot">Boundary from the Department of Small Business Services via NYC Open Data. Overlapping districts computed against Department of City Planning boundaries.<br>\n'
          '  <a href="/govhub.html">The Government Hub</a> &middot; <a href="/directory">The Address Directory</a> &middot; <a href="/citywide-search.html">Search any address</a></div>\n</div>\n')
    return head(b) + TOP + o + '<script src="%s"></script>\n%s\n</body></html>\n' % (MAPJS, TAILSTYLE)
n = 0
for b in BIDS:
    if b['slug'] in HAVE: continue
    os.makedirs('bid-' + b['slug'], exist_ok=True); open('bid-%s/index.html' % b['slug'], 'w', encoding='utf-8').write(page(b))
    f = GEO[b['slug']]; json.dump({'type': 'FeatureCollection', 'features': [{'type': 'Feature', 'properties': {'slug': b['slug'], 'name': b['name']}, 'geometry': f['geometry']}]}, open('data/districts/bid-%s.geojson' % b['slug'], 'w'), separators=(',', ':'))
    n += 1
# the list of all 76: every one now has a profile
s = open('bids.html', encoding='utf-8').read(); m = re.search(r'var BID_PAGES=\{[^}]*\};', s)
s = s.replace(m.group(0), 'var BID_PAGES={%s};' % ','.join("'%s':1" % b['slug'] for b in sorted(BIDS, key=lambda b: b['slug']))); lg = 'var BID_LOGOS={%s};' % ','.join("'%s':'%s'" % (b['slug'], b['logo']) for b in sorted(BIDS, key=lambda b: b['slug']) if b.get('logo'))
m2 = re.search(r'var BID_LOGOS=\{[^}]*\};', s)
s = s.replace(m2.group(0), lg) if m2 else s
open('bids.html', 'w', encoding='utf-8').write(s)
print('BID profile pages written', n, '| with a logo', sum(1 for b in BIDS if b['slug'] not in HAVE and b.get('logo')), '| BIDs listed with a profile in bids.html', len(BIDS))
