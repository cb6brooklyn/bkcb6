#!/usr/bin/env python3
"""Builds the front door page of every community board: /<slug>/index.html and /<slug>/data.json
(/mncb1/ ... /sicb3/; slug = borough code + "cb" + board number).

Run from the repo root:   python3 scripts/build_board_fronts.py            (all 59)
                          python3 scripts/build_board_fronts.py bkcb6 mncb7 (only those)

Everything comes from files already in the repo, except:
  scripts/board_fronts_listing.json  chair, district manager, office, phone, email, website, regular meeting day and
                                     neighborhoods, from the city's community board listing
                                     (nyc.gov/site/communityboards/about/<borough>-boards.page) and each board's own
                                     site, read Dec 14, 2026
  scripts/board_fronts_hand.json     what was entered by hand for a board (Manhattan CB7's roster, committees and
                                     calendar from mcb7.org; Brooklyn CB6's own details)

The pages share /assets/boardfront/front.css and front.js. They are unlisted: noindex, linked from nowhere, and
tools/build_site_index.py keeps them out of site search.
"""
import csv, html, json, os, re, statistics, sys
from shapely.geometry import shape, Point, Polygon, mapping, box
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = '2026-12-14'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def J(p):
    with open(os.path.join(ROOT, p)) as fh:
        return json.load(fh)


def exists(p):
    p = os.path.join(ROOT, p.split('?')[0].split('#')[0].strip('/'))
    return os.path.isfile(p) or os.path.isfile(os.path.join(p, 'index.html'))


def rnd(geom, n=5):
    def r(c):
        if isinstance(c[0], (int, float)):
            return [round(c[0], n), round(c[1], n)]
        return [r(x) for x in c]
    g = mapping(geom)
    return {'type': g['type'], 'coordinates': r(json.loads(json.dumps(g['coordinates'])))}


def valid(g):
    return g if g.is_valid else g.buffer(0)


def polys_only(g):
    if g.geom_type in ('Polygon', 'MultiPolygon'):
        return g
    parts = [x for x in getattr(g, 'geoms', []) if x.geom_type in ('Polygon', 'MultiPolygon')]
    return unary_union(parts) if parts else None


def ordinal(n):
    return '%d%s' % (n, 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))


def mix(hexa, hexb, t):
    a = [int(hexa[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hexb[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02x%02x%02x' % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------- boroughs ----------
# colors are the site's borough palette (assets/profile-tiles.js PAL): blue = fills and links, accent = the header
# rule and tile tops, deep = headings and the district line on the map
BORO = {
    '1': dict(code='mn', name='Manhattan', cmp='Manhattan', poss='Manhattan’s', n=12, key='MANHATTAN', seal='manhattan',
              bp='hoylman', da='bragg', theme=dict(blue='#0c549c', deep='#0c306c', accent='#0c549c', tint='#f3f7fc')),
    '2': dict(code='bx', name='Bronx', cmp='The Bronx', poss='the Bronx’s', n=12, key='BRONX', seal='bronx',
              bp='gibson', da='clark', theme=dict(blue='#3054a8', deep='#223c78', accent='#f06c0c')),
    '3': dict(code='bk', name='Brooklyn', cmp='Brooklyn', poss='Brooklyn’s', n=18, key='BROOKLYN', seal='brooklyn',
              bp='reynoso', da='gonzalez', theme=dict(blue='#003060', deep='#003060', accent='#f2c94c')),
    '4': dict(code='qn', name='Queens', cmp='Queens', poss='Queens’', n=14, key='QUEENS', seal='queens',
              bp='richards', da='katz', theme=dict(blue='#8a7440', deep='#5c4d2a', accent='#b85040')),
    '5': dict(code='si', name='Staten Island', cmp='Staten Island', poss='Staten Island’s', n=3, key='STATEN ISLAND',
              seal='statenisland', bp='fossella', da='mcmahon', theme=dict(blue='#486c60', deep='#2f4a41', accent='#a6c4b8')),
}
for _b in BORO.values():
    _b['theme'].setdefault('tint', mix(_b['theme']['blue'], '#ffffff', 0.94))

# ---------- shared sources, read once ----------
CDS = {f['properties']['boro_cd']: valid(shape(f['geometry'])) for f in J('data/community-districts.geojson')['features']}
BOARDS = {b['borocd']: b for b in J('app/data/civic/boards.json')}
LISTING = J('scripts/board_fronts_listing.json')
HAND = J('scripts/board_fronts_hand.json')
CAL = J('app/data/civic/cal/calendar-city.json')['events']
W = J('data/officials-wide.json')
STATS = J('app/data/civic/stats.json')
RENTS = {f['properties']['cb_code']: f['properties'] for f in J('data/citywide-rents.geojson')['features']}
PARKS = J('app/data/civic/parks-nyc.json')['parks']
SUBWAY = J('data/nyc-subway-stations.geojson')['features']
SCHOOLS = J('data/speed-limits/schools.json')['schools']
HIST = J('data/historic-districts.geojson')['features']
NYZD = J('app/data/civic/nyzd.json')
ROUTES = J('app/data/civic/transit.json')['routes']
SMALL = {'and', 'of', 'the', 'for', 'at', 'in', 'on', 'to'}
SEATS = {c['old']['slug']: c for c in J('data/seat-changes.json')['changes'] if c['type'] in ('assembly', 'senate', 'congress')}
CHAMBER_LOGO = {'assembly': '/assets/agency-logos/nys/new-york-assembly.png', 'senate': '/assets/agency-logos/nys/new-york-state-senate.png',
                'congress': '/assets/map-chips/congress.png'}

SE = {}
for _k, _f in (('studio', 'Studio'), ('1br', 'OneBd'), ('2br', 'TwoBd'), ('3br', 'ThreePlusBd'), ('all', 'All')):
    with open(os.path.join(ROOT, 'data/streeteasy/medianAskingRent_%s.csv' % _f)) as fh:
        _rows = list(csv.reader(fh))
    SE[_k] = (_rows[0], {r[0]: r for r in _rows[1:]})
SE_LAST = SE['1br'][0][-1]


def month_name(ym):
    return MONTHS[int(ym[5:]) - 1] + ' ' + ym[:4]


# every school and child care name on file, to complete names schools.json cuts at 50 characters
EDU_NAMES = []
for _cd in BOARDS:
    _b = BORO[_cd[0]]
    for it in J('data/eduhub/%s-%d.json' % (_b['code'], int(_cd[1:])))['items']:
        if it['c'] == 'school':
            EDU_NAMES.append((it['n'], it.get('lat'), it.get('lon')))

# congress logos, from the who-represents pages
CONG = {}
GROUPS = {}
for _cd in BOARDS:
    _b = BORO[_cd[0]]
    _h = open(os.path.join(ROOT, 'who-represents-%s-cb%d.html' % (_b['code'], int(_cd[1:])))).read()
    _g = json.loads(re.search(r'var GROUPS\s*=\s*(\[.*?\]\]\]\]);', _h, re.S).group(1))
    GROUPS[_cd] = dict(_g)
    for it in dict(_g).get('U.S. Congress', []):
        CONG[it[2].split(' ')[0]] = '/' + it[0]

DSNY = {'MN': 'Manhattan', 'BX': 'Bronx', 'BKN': 'Brooklyn North', 'BKS': 'Brooklyn South', 'QE': 'Queens East',
        'QW': 'Queens West', 'SI': 'Staten Island'}
NOTST = re.compile(r'(Bike Path|Greenway|Transverse|Henry Hudson| Py | En |Dead End|Shoreline|Pedestrian|Unnamed|Ramp|Exit|'
                   r'Bridge|Tunnel| & |Entrance|Great Hl|the end of|Expressway|Expwy|Parkway En|Parkway Ex|Boardwalk|'
                   r'Alley|Driveway|Footbridge|Overpass|Underpass|Service Road| Sr | Et | Xt |Path$|Trail$|Walk$| Line$)', re.I)


def natkey(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)', s)]


def lastname_key(n):
    w = n.split(' ')
    return ('Von ' + w[-1] if len(w) > 1 and w[-2].lower() == 'von' else w[-1]) + ' ' + n


def build(cd):
    B = BORO[cd[0]]
    num = int(cd[1:])
    slug = '%scb%d' % (B['code'], num)
    label = slug.upper()
    prof = 'cb-%s-%d' % (B['code'], num)
    rec = BOARDS[cd]
    L = LISTING['%s%d' % (B['code'], num)]
    H = HAND.get(slug, {})
    warn = []

    poly = CDS[cd]
    boundary = rnd(poly.simplify(0.00003), 5)
    b = poly.bounds
    bounds = [[round(b[1], 5), round(b[0], 5)], [round(b[3], 5), round(b[2], 5)]]

    # ---------- the board ----------
    hoods = H.get('hoods') or L['hoods']
    office = {'phone': L['phone'], 'tel': '+1' + re.sub(r'\D', '', L['phone']) if L['phone'] else '',
              'email': L['email'], 'web': L['web'], 'weblabel': L['weblabel']}
    if L['addr']:
        office['addr'] = ', '.join(L['addr'])
        st = [l for l in L['addr'] if re.match(r'^\d', l)]
        if st:
            office['maps'] = re.split(r',| - ', st[0])[0].strip() + ', ' + L['addr'][-1]
    office.update(H.get('office', {}))
    people = H.get('people')
    if not people:
        people = [['Chair', L['chair']], [L['dm_label'], L['dm']] + ([L['dm_note']] if L.get('dm_note') else [])]
    note = H.get('people_note')
    if note is None:
        note = 'Chair and district manager as listed by the board’s own site or the city’s community board directory, read December 14, 2026.'
    board = {'name': rec['name'], 'short': label, 'hoods': hoods, 'hoods_text': H.get('hoods_text') or ', '.join(hoods),
             'people': people, 'people_note': note, 'office': office}
    if H.get('bounds_text'):
        board['bounds_text'] = H['bounds_text']
    if H.get('members'):
        officers = [p[1] for p in people[:H.get('officer_count', 0)]]
        board['members'] = sorted(H['members'] + officers, key=lastname_key)
        board['public_members'] = H.get('public_members', [])

    # ---------- meetings ----------
    HM = H.get('meetings', {})
    upcoming, later = [], []
    for u in HM.get('upcoming', []):
        upcoming.append([u[0], u[1], u[2], HM.get('office', '') if u[3] == '@' else u[3], u[4]])
    if HM.get('later_from_city_calendar'):
        last = max(u[0] for u in upcoming)
        for d in sorted(e['d'] for e in CAL if e.get('cd') == cd and e.get('ty') == 'cbmeeting' and e['d'] > last):
            later.append([d, HM['later_time'], 'Full Board Meeting', '', 1])
    meetings = {'upcoming': upcoming, 'later': later, 'rule': L['rule'], 'cal': HM.get('cal') or L['web'],
                'links': HM.get('links') or [['Board website', L['web']]]}
    if HM.get('live'):
        meetings['live'] = HM['live']
        # {'url', 'ty'}: the site's city calendar. {'url', 'board'}: the board's own feed in its borough's calendar file,
        # read by the page when it opens; the dates entered above stay as what shows if the feed is empty that day.
        for e in sorted((e for e in CAL if HM['live'].get('ty') and e.get('ty') == HM['live']['ty'] and e['d'] >= TODAY), key=lambda e: e['d']):
            meetings['upcoming'].append([e['d'], e.get('t', ''), e['l'], e.get('loc', ''), 1 if e.get('k') == 'board' else 0])

    # ---------- who represents the district ----------
    page = open(os.path.join(ROOT, prof + '.html')).read()
    total_eds = rec['e2025']['mayor']['total_eds']
    by = {'Council District': [], 'Assembly District': [], 'Senate District': [], 'NY-': []}
    for part in re.search(r'data-dists="([^"]*)"', page).group(1).split('|'):
        dist, href, name, eds = [html.unescape(x) for x in part.split(';')]
        name = re.sub(r'^(Council Member|Assembly Member|State Senator|Representative)\s+', '', name)
        m = re.match(r'(Council|Assembly|Senate) District (\d+)', dist)
        logo = '/elected/%s%s.png' % ({'Council': 'CD', 'Assembly': 'AD', 'Senate': 'SD'}[m.group(1)], m.group(2)) if m else CONG.get(dist, '')
        assert logo and exists(logo), (slug, dist, logo)
        assert exists(href), (slug, href)
        for k in by:
            if dist.startswith(k):
                item = {'n': name, 'r': dist, 'logo': logo, 'h': href, 'eds': int(eds)}
                ch = SEATS.get(href.strip('/'))
                if ch:      # the seat changes hands: the page shows the next member from that day on
                    own = '/elected/%s.png' % re.sub(r'[^a-z]', '', ch['new']['name'].split()[-1].lower())
                    item['next'] = {'n': ch['new']['name'], 'from': ch['date'], 'logo': own if exists(own) else CHAMBER_LOGO[ch['type']],
                                    'h': '/%s/' % ch['new']['slug'] if exists('/%s/' % ch['new']['slug']) else ''}
                by[k].append(item)

    def wide(o, logo):
        it = {'n': o[1], 'r': o[2], 'logo': '/elected/%s.png' % logo, 'h': '/%s/' % o[0]}
        assert exists(it['logo']) and exists(it['h']), (slug, it)
        return it

    reps = [
        ['City Council', by['Council District']],
        ['Borough President', [wide(W['bp'][B['name']], B['bp'])]],
        ['State Assembly', by['Assembly District']],
        ['State Senate', by['Senate District']],
        ['Congress', by['NY-']],
        ['District Attorney', [wide(W['da'][B['name']], B['da'])]],
        ['New York City', [wide(W['city'][0], 'levine'), wide(W['city'][1], 'williams'), wide(W['city'][2], 'mamdani')]],
        ['New York State', [wide(W['state'][0], 'tish-james'), wide(W['state'][1], 'dinapoli'), wide(W['state'][2], 'hochul')]],
        ['U.S. Senate', [wide(W['us'][0], 'schumer'), wide(W['us'][1], 'gillibrand')]],
    ]
    reps = [g for g in reps if g[1]]

    G = GROUPS[cd]
    districts = []

    def dadd(n, r, logo, h=''):
        assert exists(logo), (slug, logo)
        if h and not exists(h):
            warn.append('no page ' + h)
            h = ''
        districts.append({'n': n, 'r': r, 'logo': logo, 'h': h})

    for n in sorted(int(re.match(r'(\d+)', it[1]).group(1)) for it in G.get('Police Precinct', [])):
        dadd(ordinal(n) + ' Precinct', 'NYPD', '/elected/precinct/%d.png' % n, '/precinct/%d/' % n)
    csds = sorted(int(re.search(r'(\d+)$', it[1]).group(1)) for it in G.get('School District', []))
    for n in csds:
        dadd('School District %d' % n, 'NYC Public Schools', '/elected/school/%d.png' % n, '/eduhub-csd-%d.html' % n)
    for n in csds:
        dadd('CEC %d' % n, 'Community Education Council', '/assets/agency-logos/cec.png', '/cec-district-%d/' % n)
    for n in sorted(int(re.search(r'(\d+)$', it[1]).group(1)) for it in G.get('Fire Battalion', [])):
        dadd('Battalion %d' % n, 'FDNY', '/elected/fdny/%d.png' % n)
    for it in G.get('Sanitation District', []):
        code = it[1].split(' ')[-1]
        m = re.match(r'([A-Z]+)(\d+)$', code)
        dadd('%s %d' % (DSNY[m.group(1)], int(m.group(2))), 'Sanitation district', '/elected/dsny/%s.png' % code)

    # ---------- the district in numbers ----------
    A = STATS['areas']
    KEYS = ['pop', 'median_age', 'median_income', 'median_rent', 'median_home_value', 'units', 'renter_pct',
            'rent_burden_pct', 'unemployment_pct', 'poverty_pct']
    stats = {'cd': {k: A[cd][k] for k in KEYS}, 'boro': {k: A['b' + cd[0]][k] for k in KEYS},
             'city': {k: A['nyc'][k] for k in KEYS}, 'acs': 'American Community Survey 2019-2023'}
    if A[cd].get('shared'):
        m = re.search(r'Community Districts? (\d+) & (\d+)', A[cd]['name'])
        stats['shared'] = '%s Community Districts %s and %s' % (B['name'], m.group(1), m.group(2))
    RP = RENTS[label]
    if 'borough median' not in RP['neighborhoods']:
        nbs = [n.strip() for n in RP['neighborhoods'].split(',')]
        rent = {}
        for k in ('studio', '1br', '2br', '3br'):
            hdr, t = SE[k]
            tgt = RP['rent_' + k]
            got = None
            for back in range(1, 25):
                vals = [float(t[n][-back]) for n in nbs if n in t and t[n][-back]]
                if vals and round(statistics.median(vals)) == tgt:
                    got = hdr[-back]
                    break
            if not got:
                warn.append('rent %s: no StreetEasy month matches %s' % (k, tgt))
                continue
            rent[k] = {'rent': tgt, 'city': RP['city_rank_' + k], 'boro': RP['boro_rank_' + k]}
            if got != SE_LAST:
                rent[k]['month'] = month_name(got)
        if rent:
            stats['rent'] = rent
            stats['rent_month'] = month_name(SE_LAST)
            stats['rent_hoods'] = nbs
    e2025 = {'mayor': rec['e2025']['mayor']}

    # ---------- map layers ----------
    parks = []
    for p in PARKS:
        c = p.get('c') or ''
        if cd in [c[i:i + 3] for i in range(0, len(c), 3)]:
            parks.append({'n': p['n'], 't': p['t'], 'ac': p.get('ac'), 'r': p['r']})
    parks.sort(key=lambda p: -float(p['ac'] or 0))
    park_labels = H.get('park_labels')
    if park_labels is None:
        park_labels = []
        view = box(b[0] - 0.004, b[1] - 0.004, b[2] + 0.004, b[3] + 0.004)
        for p in parks[:2]:
            if float(p['ac'] or 0) < 25:
                continue
            try:
                g = valid(unary_union([valid(Polygon(r)) for r in p['r'] if len(r) >= 4])).intersection(view)
            except Exception:
                continue
            g = polys_only(g)
            if g is None or g.is_empty:
                continue
            if g.geom_type == 'MultiPolygon':
                g = max(g.geoms, key=lambda x: x.area)
            pt = g.representative_point()
            span = max(b[2] - b[0], b[3] - b[1])
            if any(abs(q[1][0] - pt.y) < 0.06 * span and abs(q[1][1] - pt.x) < 0.45 * span for q in park_labels):
                continue      # it would print over the first label
            park_labels.append([p['n'], [round(pt.y, 5), round(pt.x, 5)]])

    near = poly.buffer(0.0012)   # stations on the district line count
    subway = []
    for f in SUBWAY:
        pt = Point(f['geometry']['coordinates'])
        if near.contains(pt):
            subway.append({'n': f['properties']['stop_name'], 'r': sorted(f['properties']['daytime_routes'].split()),
                           'll': [round(pt.y, 5), round(pt.x, 5)]})
    subway.sort(key=lambda s: (s['ll'][0], s['ll'][1]))
    used = sorted(set(r for s in subway for r in s['r']), key=lambda r: list(ROUTES).index(r) if r in ROUTES else 99)
    routes = {r: {'c': ROUTES.get(r, {}).get('color', '#555555').lower(), 't': ROUTES.get(r, {}).get('text', '#ffffff')} for r in used}

    schools = []
    for s in SCHOOLS:
        if not poly.contains(Point(s['lon'], s['lat'])):
            continue
        name = s['name']
        if len(name) == 50:
            m = [x for x in EDU_NAMES if x[0].upper().startswith(name.upper()) and len(x[0]) > 50]
            full = sorted(set(x[0] for x in m))
            if len(full) > 1 and all(x[1] for x in m):
                m.sort(key=lambda x: (x[1] - s['lat']) ** 2 + (x[2] - s['lon']) ** 2)
                full = [m[0][0]]
            if not full and name.startswith('Fiorello H. LaGuardia High School of Music & Art a'):
                full = ['FIORELLO H. LAGUARDIA HIGH SCHOOL OF MUSIC & ART AND PERFORMING ARTS']
            if full:
                rest = full[0][50:].lower().split(' ')
                name += ' '.join([rest[0]] + [w if w in SMALL else w.capitalize() for w in rest[1:]])
        logo = s.get('logo') or '/assets/blocks/school-nycps.png'
        schools.append({'n': name, 'k': s.get('kind') or '', 'll': [round(s['lat'], 5), round(s['lon'], 5)], 'logo': logo})
    schools.sort(key=lambda s: s['n'])

    historic = []
    for f in HIST:
        g = valid(shape(f['geometry']))
        if not g.intersects(poly):
            continue
        inside = polys_only(g.intersection(poly))
        if inside is None or inside.area / g.area < 0.05:
            continue
        pr = f['properties']
        name = pr['area_name'].replace('Historic Distric Extension', 'Historic District Extension')
        historic.append({'n': name, 'lp': pr['lp_number'], 'y': (pr.get('desdate') or '')[:4], 'g': rnd(inside.simplify(0.00002), 5)})
    historic.sort(key=lambda h: h['n'])

    zoning = []
    for z in NYZD:
        bb = z['b']
        if bb[2] < b[0] or bb[0] > b[2] or bb[3] < b[1] or bb[1] > b[3]:
            continue
        if '_g' not in z:
            z['_g'] = valid(shape({'type': 'MultiPolygon', 'coordinates': z['p']}))
        inside = z['_g'].intersection(poly)
        if inside.is_empty or inside.area < 2e-9:
            continue
        inside = polys_only(inside.simplify(0.00002))
        if inside is None or inside.is_empty:
            continue
        zoning.append({'z': z['z'], 'g': rnd(inside, 5)})
    zoning.sort(key=lambda z: z['z'])

    bike = [[x['p'][0], x['p'][1], x['l']] for x in J('app/data/civic/transport/%s.json' % prof)['bike']]

    # street and cross street finder, from the block cards
    blocks = J('assets/blocks/%s/%s.json' % (B['code'], cd))['blocks']
    names = set(bl['st'] for bl in blocks.values() if bl.get('st') and not NOTST.search(bl['st']))
    cross = {}
    for bl in blocks.values():
        a = bl.get('st')
        if a not in names:
            continue
        for end in (bl.get('from'), bl.get('to')):
            for c in (end or '').split(' & '):      # an end written as two streets counts for each of them
                c = c.strip()
                if c in names and c != a:
                    cross.setdefault(a, set()).add(c)
    for a in list(cross):                           # a corner works from either street
        for c in list(cross[a]):
            cross.setdefault(c, set()).add(a)
    for drop in H.get('drop_streets', []):
        cross.pop(drop, None)
        for v in cross.values():
            v.discard(drop)
    cross = {k: v for k, v in cross.items() if v}
    streets = {'streets': sorted(cross, key=natkey), 'cross': {k: sorted(v, key=natkey) for k, v in cross.items()}}

    # ---------- every tool for the district ----------
    edu = J('data/eduhub/%s-%d.json' % (B['code'], num))['count']
    transit_word = 'subway' if any(r != 'SIR' for r in used) else 'transit'
    T = [
        ['Your address', '/assets/agency-logos/dcp.png', [
            ['Look up an address', 'Community board, districts, zoning and what is nearby', '/citywide-search.html'],
            ['Block cards', 'Parking, trash, poll site and %s for each of the district’s %s blocks' % (transit_word, format(len(blocks), ',')), '/block/?cd=' + cd],
            ['Your districts', 'Council, Assembly, Senate and Congress for your address', '/yourdistricts/']]],
        ['Land use and housing', '/assets/agency-logos/hpd.png', [
            ['Land use and zoning', 'Every tax lot, what it is used for and how it is zoned', '/%s/zoning/' % prof],
            ['Rents and housing built', 'Rent by neighborhood, homes completed each year', '/cd/%s/' % slug],
            ['Affordable housing', 'Open lotteries and who qualifies', '/lessexpensive/?cd=' + label],
            ['District map', 'Every layer on one map', '/district-map-%s.html' % cd]]],
        ['Services and safety', '/assets/agency-logos/311.png', [
            ['311', 'What the district calls 311 about, by type and year', '/33159by5#level=cd&cd=%02d%%20%s&from={FROM}&to={TO}' % (num, B['key'].replace(' ', '%20'))],
            ['Public safety', 'Crime, arrests and moving violations by year, and the precincts that patrol the district', '/publicsafety/%s/' % slug],
            ['Health', 'The community health profile', '/health/?cd=' + cd]]],
        ['Parks and schools', '/assets/agency-logos/dpr.png', [
            ['Parks and activities', 'Find a place to play, swim, skate or walk a dog', '/parks/%s-%d.html' % (B['code'], num)],
            ['Schools and child care', '%s schools, pre-K and child care sites' % format(edu, ','), '/eduhub-%s-%d.html' % (B['code'], num)]]],
        ['Getting around', '/assets/agency-logos/nyc-dot.png', [
            ['Truck routes', 'Where trucks are allowed, and what changed', '/truckroutes/?cd=' + cd],
            ['Speed limits', 'The posted limit on every block, and school zones', '/speedlimits/?cd=' + cd]]],
        ['Elections and voting', '/assets/agency-logos/boe.png', [
            ['Election results', 'Every contest since June 2025, by election district', '/%s/elections/' % prof],
            ['Registration by party', 'Who is registered, and how it has changed', '/enrollment-preview/#' + cd],
            ['Election history', 'How the district has voted over the years', '/electionhistory/?cb=' + cd],
            ['Any address, any date', 'Who represented an address, back through time', '/throughtime/?cb=' + cd]]],
        ['The district', '/site-icons/seal-%s.png' % B['seal'], [
            ['Census atlas', 'Population, income, housing and more, mapped', '/atlas/?cb=' + cd],
            ['Board profile', 'Maps, charts and results for %s, section by section' % label, '/%s.html' % prof]]],
    ]
    tiles = []
    for g in T:
        assert exists(g[1]), g[1]
        keep = []
        for t in g[2]:
            path = re.split(r'[?#]', t[2])[0]
            if path == '/33159by5':
                path = '/33159by5.html'
            if exists(path):
                keep.append(t)
            else:
                warn.append('tile dropped, no page: ' + t[2])
        if keep:
            tiles.append([g[0], g[1], keep])

    logo = '/elected/CB%d_540.png' % num if B['code'] == 'bk' else '/elected/%s_CB%d_540.png' % (B['code'].upper(), num)
    banner = '/banners/banner-%s-%d.png' % (B['code'], num)
    assert exists(logo) and exists(banner), (slug, logo, banner)
    theme = dict(B['theme'])
    theme.update(H.get('theme', {}))

    example = H.get('example', '')
    if not example and office.get('maps'):
        first = office['maps'].split(',')[0]
        if re.match(r"^\d[\d\-]* [A-Za-z0-9 .']+$", first) and poly.buffer(0.0005).contains(Point(*reversed(J('app/data/civic/board-offices.json')['boards'][cd]))):
            example = first

    out = {
        'generated': TODAY, 'cd': cd, 'slug': slug, 'label': label, 'profile': prof,
        'boro': {'name': B['name'], 'cmp': B['cmp'], 'poss': B['poss'], 'n': B['n']},
        'theme': theme, 'logo': logo, 'banner': banner,
        'board': board, 'meetings': meetings,
        'reps': reps, 'districts': districts, 'total_eds': total_eds,
        'stats': stats, 'e2025': e2025,
        'bounds': bounds, 'boundary': boundary,
        'zoning': zoning, 'parks': parks, 'park_labels': park_labels, 'subway': subway, 'routes': routes,
        'schools': schools, 'historic': historic, 'bike': bike, 'streets': streets,
        'tiles': tiles, 'example': example,
        'counts': {'blocks': len(blocks), 'schools_childcare': edu},
    }
    if H.get('committees'):
        out['committees'] = H['committees']
    return out, warn


SHELL = '''<!DOCTYPE html>
<html lang="en" data-nobar>
<head><meta name="apple-itunes-app" content="app-id=6813967208">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<title>{label}: {name}</title>
<meta name="description" content="{name} in one place: the district map, meetings, the board, who represents the district, the district in numbers and every tool for the district.">
<meta name="theme-color" content="{blue}">
<link rel="icon" href="{logo}">
<link rel="apple-touch-icon" href="{logo}">
<meta name="apple-mobile-web-app-title" content="{label}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<link rel="stylesheet" href="/assets/boardfront/front.css?v={v}">
<style>:root{{--blue:{blue};--deep:{deep};--accent:{accent};--tint:{tint}}}</style>
<script src="https://cdn.apple-mapkit.com/mk/5.x.x/mapkit.js"></script><script src="/assets/mapkit-leaflet.js"></script>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "b6e9b47ba0cf416388d72db8edaf4198"}}'></script><!-- End Cloudflare Web Analytics -->
</head>
<body><script src="/assets/site-bar.js?v=1" defer></script>
<header class="hd">
  <h1 class="sr">{name}</h1>
  <img src="{banner}" width="540" height="270" alt="{name}">
  <p>{tagline}</p>
</header>

<main data-nologo>
<section class="view on" id="v-home">
  <div class="card">
    <div class="top">
      <div class="seg"><button id="m-addr" class="on" type="button">Address</button><button id="m-corner" type="button">Street and cross street</button></div>
      <div id="addr-wrap">
        <div class="box">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#12233f" stroke-width="2.6" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>
          <input id="q" type="search" placeholder="{placeholder}" autocomplete="off" aria-label="Address">
        </div>
        <div class="drop"><ul id="ac"></ul></div>
      </div>
      <div id="corner-wrap" class="corner">
        <select id="st" aria-label="Street"><option value="">Street</option></select>
        <select id="cx" aria-label="Cross street"><option value="">Cross street</option></select>
        <button id="go" type="button">Go</button>
      </div>
      <div class="eyebrow" style="margin-top:12px">Key</div>
      <div class="key" id="key"></div>
    </div>
    <div id="res" class="result"></div>
    <div id="map"></div>
    <div class="foot"><div class="pills" id="pills"></div></div>
  </div>

  <div class="card" id="home-next"></div>
  <div id="dash"></div>
  <div class="card pad dash" id="c311" hidden></div>
  <div class="card pad dash" id="crash" hidden></div>
  <div id="built"></div>
  <div id="groups"></div>
</section>

<section class="view" id="v-meetings">
  <h2 class="vt">Meetings</h2>
  <div class="card" id="mt-next"></div>
  <div class="card" id="mt-list"></div>
  <details class="fold" id="mt-comm" hidden></details>
  <details class="fold" id="mt-task" hidden></details>
</section>

<section class="view" id="v-board">
  <h2 class="vt">The board</h2>
  <div class="card" id="bd-card"></div>
  <div class="card" id="bd-people"></div>
  <details class="fold" id="bd-members" hidden></details>
  <details class="fold" id="bd-public" hidden></details>
</section>

<section class="view" id="v-reps">
  <h2 class="vt">Who represents {label}</h2>
  <div id="rp"></div>
</section>

<section class="view" id="v-district">
  <h2 class="vt">The district in numbers</h2>
  <div id="nums"></div>
</section>
</main>

<nav class="tabs" aria-label="Sections"><div>
  <button type="button" data-v="home" class="on"><svg viewBox="0 0 24 24"><path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></svg>Home</button>
  <button type="button" data-v="meetings"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="2.5"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>Meetings</button>
  <button type="button" data-v="board"><svg viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.2"/><path d="M2.5 20c.6-3.6 3.2-5.6 6.5-5.6s5.9 2 6.5 5.6"/><circle cx="17.5" cy="9" r="2.5"/><path d="M17 14.5c2.6.1 4.2 1.8 4.7 4.5"/></svg>Board</button>
  <button type="button" data-v="reps"><svg viewBox="0 0 24 24"><path d="M3 21h18M5 21V10M9.5 21V10M14.5 21V10M19 21V10M2.5 10h19L12 3z"/></svg>Represents</button>
  <button type="button" data-v="district"><svg viewBox="0 0 24 24"><path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/></svg>District</button>
</div></nav>

<script src="/assets/boardfront/front.js?v={v}" data-board="/{slug}/data.json?v={v}"></script>
</body>
</html>
'''
VERSION = '7'


OG = ('<meta property="og:type" content="website">\n<meta property="og:title" content="{title}">\n'
      '<meta property="og:url" content="https://bkcb6.app/{slug}/">\n<meta property="og:image" content="https://bkcb6.app/{slug}/og.jpg">\n'
      '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
      '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="https://bkcb6.app/{slug}/og.jpg">\n')


def write(cd):
    out, warn = build(cd)
    slug = out['slug']
    os.makedirs(os.path.join(ROOT, slug), exist_ok=True)
    dst = os.path.join(ROOT, slug, 'data.json')
    with open(dst, 'w') as fh:
        json.dump(out, fh, separators=(',', ':'), ensure_ascii=False)
    hoods = out['board']['hoods']
    if len(hoods) <= 8:
        tagline = ' &middot; '.join(html.escape(h) for h in hoods)
    else:
        tagline = '%s &middot; Community District %d' % (html.escape(out['boro']['cmp']), int(cd[1:]))
    th = out['theme']
    page = SHELL.format(label=out['label'], name=html.escape(out['board']['name']), logo=out['logo'], banner=out['banner'],
                        blue=th['blue'], deep=th['deep'], accent=th['accent'], tint=th['tint'], tagline=tagline,
                        placeholder='Address, e.g. ' + html.escape(out['example']) if out['example'] else 'Address',
                        slug=slug, v=VERSION)
    # A board whose folder has an og.jpg (Mike's share image) gets the share tags for it.
    if os.path.isfile(os.path.join(ROOT, slug, 'og.jpg')):
        page = page.replace('<meta name="theme-color"', OG.format(slug=slug, title=out['label'] + ': ' + html.escape(out['board']['name'])) + '<meta name="theme-color"', 1)
    with open(os.path.join(ROOT, slug, 'index.html'), 'w') as fh:
        fh.write(page)
    print('%-7s %4d KB  zoning %3d  parks %3d  subway %2d  schools %3d  historic %2d  bike %4d  streets %3d  reps %2d  districts %2d%s' % (
        slug, os.path.getsize(dst) // 1024, len(out['zoning']), len(out['parks']), len(out['subway']), len(out['schools']),
        len(out['historic']), len(out['bike']), len(out['streets']['streets']), sum(len(g[1]) for g in out['reps']),
        len(out['districts']), ('   ! ' + '; '.join(warn)) if warn else ''))


if __name__ == '__main__':
    want = set(sys.argv[1:])
    for cd in sorted(BOARDS):
        B = BORO[cd[0]]
        if not want or '%scb%d' % (B['code'], int(cd[1:])) in want:
            write(cd)
