#!/usr/bin/env python3
"""Builds mncb7/data.json, the data behind bkcb6.app/mncb7/ (the Manhattan Community Board 7 front door).

Run from the repo root: python3 scripts/build_mncb7.py

Everything comes from files already in the repo, except the board's own roster, committees and meeting
calendar, which are entered below from the board's site, mcb7.org (read Dec 14, 2026).
"""
import json, os, re
from shapely.geometry import shape, Point, mapping

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CD = '107'
SLUG = 'cb-mn-7'


def J(p):
    with open(os.path.join(ROOT, p)) as fh:
        return json.load(fh)


def rnd(geom, n=5):
    def r(c):
        if isinstance(c[0], (int, float)):
            return [round(c[0], n), round(c[1], n)]
        return [r(x) for x in c]
    g = mapping(geom)
    return {'type': g['type'], 'coordinates': r(json.loads(json.dumps(g['coordinates'])))}


# ---------- the district ----------
cds = J('data/community-districts.geojson')
poly = shape([f for f in cds['features'] if f['properties']['boro_cd'] == CD][0]['geometry'])
if not poly.is_valid:
    poly = poly.buffer(0)
boundary = rnd(poly.simplify(0.00003), 5)
b = poly.bounds
bounds = [[round(b[1], 5), round(b[0], 5)], [round(b[3], 5), round(b[2], 5)]]

board_rec = [x for x in J('app/data/civic/boards.json') if x['borocd'] == CD][0]

# ---------- the board (mcb7.org, read Dec 14, 2026) ----------
board = {
    'name': 'Manhattan Community Board 7',
    'short': 'MNCB7',
    'hoods': ['Upper West Side', 'Manhattan Valley', 'Lincoln Square'],
    'about': board_rec['about'],
    'bounds_text': 'West 59th Street to West 110th Street, from Central Park to the Hudson River',
    'chair': 'Alex Morgan Bell',
    'officers': [
        ['Chair', 'Alex Morgan Bell'],
        ['Vice-Chair', 'Richard Asche'],
        ['Treasurer', 'Kevin Reevey'],
        ['Co-Secretary', 'Jennifer Maulsby'],
        ['Co-Secretary', 'Ilana Drake'],
        ['Technology & Communications Officer', 'Joshua Grossman'],
    ],
    'staff': [
        ['District Manager', 'Jessie Nieves'],
        ['Community Coordinator', 'Erin Caylor'],
    ],
    'office': {
        'addr': '250 West 87th Street, New York, NY 10024',
        'cross': 'Between Broadway and West End Avenue',
        'phone': '(212) 362-4008',
        'tel': '+12123624008',
        'email': 'MN07@cb.nyc.gov',
        'web': 'https://www.mcb7.org',
        'weblabel': 'mcb7.org',
        'll': J('app/data/civic/board-offices.json')['boards'][CD],
    },
    'members': [
        'Barbara Adler', 'Isaac Adlerstein', 'Jay Adolf', 'Carey Alexander', 'Miriam Alexandroff', 'Lottie Almonte',
        'Susan Amron', 'Kristen Berger', 'Hayden Brockett', 'Adam Brodheim', 'Elizabeth Caputo', 'Austin Celestin',
        'Brandon Chosed', 'Joshua Cohen', 'Kenneth Coughlin', 'Louisa Craddock', 'Beverly Donohue', 'Minna Elias',
        'Winston Von Engel', 'Saralee Evans', 'Sheldon J. Fine', 'Jami Floyd', 'Daniel Gerstein', 'Audrey Isaacs',
        'Tibita Kaneene', 'K Karpen', 'Natasha Kazmi', 'Daria Kim', 'Doug Kleiman', 'Ira Mitchneck', 'Klari Neuwelt',
        'Odit Oliner', 'Michele Parker', 'Seema Reddy', 'Andrew Rigie', 'Eric Schmidt', 'John Schochet',
        'Roberta Semer', 'Polly Spain', 'Felix Stetsenko', 'Sofia Vala', 'Nandita Venkatesan', 'Howard Yaruss',
    ],
    'public_members': [
        'Amanda Orley', 'Deirdre Garrett Scott', 'Josh Westerman', 'Laura Sachs', 'Linda Alexander',
        'Michael Cantor', 'Steve Anderson',
    ],
}

committees = {
    'standing': [
        ['Budget & Strategy', 'Carey Alexander, Miriam Alexandroff', 'As needed'],
        ['Business & Consumer', 'Doug Kleiman, Eric Schmidt, Michele Parker', '2nd Wednesday of the month, 6:30 PM'],
        ['Health & Human Services', 'Isaac Adlerstein', '4th Tuesday of the month, 7:00 PM'],
        ['Housing & Land Use', 'John Schochet, Seema Reddy', '3rd Wednesday of the month, 6:30 PM'],
        ['Parks & Environment', 'Barbara Adler, Daria Kim, Susan Amron', '3rd Monday of the month, 6:30 PM'],
        ['Preservation', 'Adam Brodheim', '2nd Thursday of the month, 6:30 PM'],
        ['Transportation', 'Austin Celestin, Howard Yaruss, Kenneth Coughlin', '2nd Tuesday of the month, 6:30 PM'],
        ['Youth, Education & Libraries', 'Daniel Gerstein, Kristen Berger, Minna Elias', '3rd Thursday of the month, 6:30 PM'],
        ['Steering', '', '3rd Tuesday of the month, 6:30 PM'],
    ],
    'task': [
        ['Senior Task Force', '', 'As needed'],
        ['Public Safety Task Force', 'Hayden Brockett, Jami Floyd', '1st Monday after the Full Board meeting, 6:30 PM'],
        ['Public Housing Task Force', 'Polly Spain, Seema Reddy', 'Dates on the board calendar'],
        ['Construction Advisory Task Force', '', 'As needed'],
    ],
}

OFFICE = '250 West 87th Street'
# the board's own calendar, mcb7.org/#/meetings, as posted Dec 14, 2026: [date, time, meeting, place, full board?]
upcoming = [
    ['2026-12-17', '6:30 PM', 'Youth, Education & Libraries Committee', OFFICE, 0],
    ['2026-12-21', '6:30 PM', 'Parks & Environment Committee', OFFICE, 0],
    ['2026-12-22', '6:30 PM', 'Health & Human Services Committee', OFFICE, 0],
    ['2027-01-05', '6:30 PM', 'Full Board Meeting', 'St. Paul & St. Andrew United Methodist Church, 263 West 86th Street', 1],
    ['2027-01-11', '6:30 PM', 'Public Safety Task Force', OFFICE, 0],
    ['2027-01-12', '6:30 PM', 'Transportation Committee', OFFICE, 0],
    ['2027-01-13', '6:30 PM', 'Business & Consumer Issues Committee', OFFICE, 0],
    ['2027-01-14', '10:00 AM', 'Senior Task Force', 'Remote', 0],
    ['2027-01-14', '6:30 PM', 'Preservation Committee', OFFICE, 0],
    ['2027-01-19', '6:30 PM', 'Steering Committee', OFFICE, 0],
    ['2027-01-20', '6:30 PM', 'Housing & Land Use Committee', OFFICE, 0],
    ['2027-01-21', '6:30 PM', 'Youth, Education & Libraries Committee', OFFICE, 0],
    ['2027-01-25', '6:30 PM', 'Parks & Environment Committee', OFFICE, 0],
    ['2027-01-26', '6:30 PM', 'Health & Human Services Committee', OFFICE, 0],
    ['2027-02-02', '6:30 PM', 'Full Board Meeting', '', 1],
    ['2027-02-04', '6:30 PM', 'Youth, Education & Libraries Committee', OFFICE, 0],
    ['2027-02-08', '6:30 PM', 'Public Safety Task Force', OFFICE, 0],
    ['2027-02-09', '6:30 PM', 'Transportation Committee', OFFICE, 0],
    ['2027-02-10', '6:30 PM', 'Business & Consumer Issues Committee', OFFICE, 0],
    ['2027-02-11', '10:00 AM', 'Senior Task Force', 'Remote', 0],
    ['2027-02-11', '6:30 PM', 'Preservation Committee', OFFICE, 0],
    ['2027-02-15', '6:30 PM', 'Parks & Environment Committee', OFFICE, 0],
    ['2027-02-16', '6:30 PM', 'Steering Committee', OFFICE, 0],
    ['2027-02-17', '6:30 PM', 'Housing & Land Use Committee', OFFICE, 0],
    ['2027-02-23', '6:30 PM', 'Health & Human Services Committee', OFFICE, 0],
]
# Full Board dates past that list, from the city calendar the apps read (first Tuesday of the month)
cal = J('app/data/civic/cal/calendar-city.json')['events']
last = max(u[0] for u in upcoming)
fullboard = sorted(e['d'] for e in cal if e.get('cd') == CD and e.get('ty') == 'cbmeeting' and e['d'] > last)
later = [[d, '6:30 PM', 'Full Board Meeting', '', 1] for d in fullboard]

# ---------- who represents the district ----------
W = J('data/officials-wide.json')
LOGO = {'Council District 6': ['CD6', 'cmbrewer'], 'Council District 7': ['CD7', 'cmabreu'],
        'Assembly District 69': ['AD69', 'amlasher'], 'Assembly District 67': ['AD67', 'amrosenthal'],
        'Assembly District 75': ['AD75', 'amsimone'], 'Senate District 47': ['SD47', 'senbottcher'],
        'Senate District 30': ['SD30', 'sencleare'], 'NY-12': ['nadler', 'repnadler'], 'NY-13': ['espaillat', 'repespaillat']}
total_eds = board_rec['e2025']['mayor']['total_eds']


def grp(prefix):
    out = []
    for r in board_rec['reps']:
        if not r['district'].startswith(prefix):
            continue
        lg, slug = LOGO[r['district']]
        name = re.sub(r'^(Council Member|Assembly Member|State Senator|Representative)\s+', '', r['rep'])
        out.append({'n': name, 'r': r['district'], 'logo': '/elected/%s.png' % lg, 'h': '/%s/' % slug, 'eds': r['eds']})
    return out


def wide(o, logo):
    return {'n': o[1], 'r': o[2], 'logo': '/elected/%s.png' % logo, 'h': '/%s/' % o[0]}


reps = [
    ['City Council', grp('Council District')],
    ['Borough President', [wide(W['bp']['Manhattan'], 'hoylman')]],
    ['State Assembly', grp('Assembly District')],
    ['State Senate', grp('Senate District')],
    ['Congress', grp('NY-')],
    ['District Attorney', [wide(W['da']['Manhattan'], 'bragg')]],
    ['New York City', [wide(W['city'][0], 'levine'), wide(W['city'][1], 'williams'), wide(W['city'][2], 'mamdani')]],
    ['New York State', [wide(W['state'][0], 'tish-james'), wide(W['state'][1], 'dinapoli'), wide(W['state'][2], 'hochul')]],
    ['U.S. Senate', [wide(W['us'][0], 'schumer'), wide(W['us'][1], 'gillibrand')]],
]
for g in reps:
    for it in g[1]:
        assert os.path.exists(os.path.join(ROOT, it['logo'].lstrip('/'))), it['logo']
        assert os.path.exists(os.path.join(ROOT, it['h'].strip('/'), 'index.html')), it['h']

districts = [
    {'n': '20th Precinct', 'r': 'NYPD', 'logo': '/elected/precinct/20.png', 'h': '/precinct/20/'},
    {'n': '24th Precinct', 'r': 'NYPD', 'logo': '/elected/precinct/24.png', 'h': '/precinct/24/'},
    {'n': 'School District 3', 'r': 'NYC Public Schools', 'logo': '/elected/school/3.png', 'h': '/eduhub-csd-3.html'},
    {'n': 'CEC 3', 'r': 'Community Education Council', 'logo': '/assets/agency-logos/cec.png', 'h': '/cec-district-3/'},
    {'n': 'Battalion 9', 'r': 'FDNY', 'logo': '/elected/fdny/9.png', 'h': ''},
    {'n': 'Battalion 11', 'r': 'FDNY', 'logo': '/elected/fdny/11.png', 'h': ''},
    {'n': 'Manhattan 7', 'r': 'Sanitation district', 'logo': '/elected/dsny/MN07.png', 'h': ''},
]
for it in districts:
    assert os.path.exists(os.path.join(ROOT, it['logo'].lstrip('/'))), it['logo']
    if it['h']:
        p = os.path.join(ROOT, it['h'].strip('/'))
        assert os.path.exists(p) or os.path.exists(os.path.join(p, 'index.html')), it['h']

# ---------- the district in numbers ----------
st = J('app/data/civic/stats.json')
A = st['areas']
KEYS = ['pop', 'median_age', 'median_income', 'median_rent', 'median_home_value', 'units', 'renter_pct',
        'rent_burden_pct', 'unemployment_pct', 'poverty_pct']
stats = {
    'cd': {k: A[CD][k] for k in KEYS},
    'boro': {k: A['b1'][k] for k in KEYS},
    'city': {k: A['nyc'][k] for k in KEYS},
    'acs': 'American Community Survey 2019-2023',
}
RP = [f['properties'] for f in J('data/citywide-rents.geojson')['features'] if f['properties'].get('cb_code') == 'MNCB7'][0]
stats['rent'] = {k: {'rent': RP['rent_' + k], 'city': RP['city_rank_' + k], 'boro': RP['boro_rank_' + k]}
                 for k in ('studio', '1br', '2br', '3br', 'all')}
# which StreetEasy month those rents are: the last month whose Upper West Side one bedroom figure matches
import csv
with open(os.path.join(ROOT, 'data/streeteasy/medianAskingRent_OneBd.csv')) as fh:
    rows = list(csv.reader(fh))
uws = [r for r in rows[1:] if r[0] == 'Upper West Side'][0]
mon = [h for h, v in zip(rows[0], uws) if re.match(r'^\d{4}-\d{2}$', h) and v and float(v) == RP['rent_1br']][-1]
assert mon == rows[0][-1], (mon, rows[0][-1])
stats['rent_month'] = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
                       'November', 'December'][int(mon[5:]) - 1] + ' ' + mon[:4]
e2025 = board_rec['e2025']

# ---------- map layers ----------
P = J('app/data/civic/parks-nyc.json')
parks = []
for p in P['parks']:
    c = p.get('c') or ''
    if CD not in [c[i:i + 3] for i in range(0, len(c), 3)]:
        continue
    parks.append({'n': p['n'], 't': p['t'], 'ac': p.get('ac'), 'r': p['r']})
parks.sort(key=lambda p: -float(p['ac'] or 0))

S = J('data/nyc-subway-stations.geojson')
near = poly.buffer(0.0012)   # stations on Central Park West, 59th and 110th sit on the district line
subway = []
for f in S['features']:
    pt = Point(f['geometry']['coordinates'])
    if near.contains(pt):
        subway.append({'n': f['properties']['stop_name'], 'r': sorted(f['properties']['daytime_routes'].split()),
                       'll': [round(pt.y, 5), round(pt.x, 5)]})
subway.sort(key=lambda s: (s['ll'][0], s['ll'][1]))

sc = J('data/speed-limits/schools.json')['schools']
schools = []
for s in sc:
    if poly.contains(Point(s['lon'], s['lat'])):
        schools.append({'n': s['name'], 'k': s.get('kind') or '', 'll': [round(s['lat'], 5), round(s['lon'], 5)],
                        'logo': s.get('logo') or '/assets/blocks/school-nycps.png', 'h': s.get('url') or ''})
FULL = [x['n'] for x in J('data/eduhub/mn-7.json')['items'] if x['c'] == 'school']
SMALL = {'and', 'of', 'the', 'for', 'at', 'in'}
for s_ in schools:
    if len(s_['n']) == 50:
        m = [x for x in FULL if x.upper().startswith(s_['n'].upper())]
        if not m and s_['n'].startswith('Fiorello H. LaGuardia High School of Music & Art a'):
            m = ['FIORELLO H. LAGUARDIA HIGH SCHOOL OF MUSIC & ART AND PERFORMING ARTS']
        assert m, s_['n']
        rest = m[0][50:].lower().split(' ')
        s_['n'] += ' '.join([rest[0]] + [w if w in SMALL else w.capitalize() for w in rest[1:]])
schools.sort(key=lambda s: s['n'])

H = J('data/historic-districts.geojson')
historic = []
for f in H['features']:
    g = shape(f['geometry'])
    if not g.is_valid:
        g = g.buffer(0)
    inside = g.intersection(poly)
    if inside.area / g.area < 0.05:
        continue
    pr = f['properties']
    name = pr['area_name'].replace('Historic Distric Extension', 'Historic District Extension')
    historic.append({'n': name, 'lp': pr['lp_number'], 'y': (pr.get('desdate') or '')[:4],
                     'g': rnd(inside.simplify(0.00002), 5)})
historic.sort(key=lambda h: h['n'])

# zoning districts (the citywide file the apps carry), cut to the district line
zoning = []
for z in J('app/data/civic/nyzd.json'):
    bb = z['b']
    if bb[2] < b[0] or bb[0] > b[2] or bb[3] < b[1] or bb[1] > b[3]:
        continue
    g = shape({'type': 'MultiPolygon', 'coordinates': z['p']})
    if not g.is_valid:
        g = g.buffer(0)
    inside = g.intersection(poly)
    if inside.is_empty or inside.area < 2e-9:
        continue
    inside = inside.simplify(0.00002)
    if inside.geom_type not in ('Polygon', 'MultiPolygon'):
        parts = [x for x in getattr(inside, 'geoms', []) if x.geom_type in ('Polygon', 'MultiPolygon')]
        if not parts:
            continue
        from shapely.ops import unary_union
        inside = unary_union(parts)
    zoning.append({'z': z['z'], 'g': rnd(inside, 5)})
zoning.sort(key=lambda z: z['z'])

# bike lanes, from the board's streets and transit file the apps carry
bike = [[x['p'][0], x['p'][1], x['l']] for x in J('app/data/civic/transport/cb-mn-7.json')['bike']]

# street and cross street finder, from the block cards
blocks = J('assets/blocks/mn/107.json')['blocks']
cross = {}
NOTST = re.compile(r'(Bike Path|Greenway|Transverse|Henry Hudson| Py | En |Dead End|Shoreline|Pedestrian|Unnamed|Ramp|Exit|Bridge|Tunnel| & |Entrance|Great Hl|the end of)', re.I)
names = set(bl['st'] for bl in blocks.values() if bl['st'] and not NOTST.search(bl['st']))
for bl in blocks.values():
    a = bl['st']
    if a not in names:
        continue
    for end in (bl['from'], bl['to']):
        for c in (end or '').split(' & '):     # an end written as two streets counts for each of them
            c = c.strip()
            if c in names and c != a:
                cross.setdefault(a, set()).add(c)

# a corner works from either street
for a in list(cross):
    for c in list(cross[a]):
        cross.setdefault(c, set()).add(a)
for drop in ('9th Avenue', '10th Avenue', '11th Avenue', '12th Avenue', 'West 58th Street'):
    cross.pop(drop, None)
    for v in cross.values():
        v.discard(drop)
cross = {k: v for k, v in cross.items() if v}


def skey(s):
    m = re.match(r'West (\d+)', s)
    return (0, int(m.group(1)), s) if m else (1, 0, s)


streets = {'streets': sorted(cross, key=skey), 'cross': {k: sorted(v, key=skey) for k, v in cross.items()}}

out = {
    'generated': '2026-12-14',
    'cd': CD, 'slug': SLUG,
    'board': board, 'committees': committees,
    'meetings': {'upcoming': upcoming, 'later': later, 'cal': 'https://www.mcb7.org/#/meetings'},
    'reps': reps, 'districts': districts, 'total_eds': total_eds,
    'stats': stats, 'e2025': e2025,
    'bounds': bounds, 'boundary': boundary,
    'zoning': zoning, 'parks': parks, 'subway': subway, 'schools': schools, 'historic': historic, 'bike': bike,
    'streets': streets,
    'counts': {'blocks': len(blocks), 'schools_childcare': J('data/eduhub/mn-7.json')['count']},
}
os.makedirs(os.path.join(ROOT, 'mncb7'), exist_ok=True)
dst = os.path.join(ROOT, 'mncb7', 'data.json')
with open(dst, 'w') as fh:
    json.dump(out, fh, separators=(',', ':'), ensure_ascii=False)
print(os.path.getsize(dst) // 1024, 'KB;', len(parks), 'parks,', len(subway), 'subway stations,', len(schools), 'schools,',
      len(historic), 'historic districts,', len(zoning), 'zoning districts,', len(streets['streets']), 'streets,', len(later), 'later Full Board dates')
