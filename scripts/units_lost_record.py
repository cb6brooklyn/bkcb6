"""Housing units lost in CB6: one record per completed alteration that left a building with fewer homes,
with asking rents, asking prices and listings for CB6 and each neighborhood in the first and latest month on file.
Reads homeslost/data.json, homeslost/blocks/data.json, data/city-neighborhoods.geojson and StreetEasy's files in
data/streeteasy (asking rent and rental listings by size, asking price, homes for sale); writes unitslost/data.json."""
import json, os, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(ROOT, 'homeslost/data.json')))
B = json.load(open(os.path.join(ROOT, 'homeslost/blocks/data.json')))
NB = [f for f in json.load(open(os.path.join(ROOT, 'data/city-neighborhoods.geojson')))['features'] if f['properties']['boro'] == 'Brooklyn']
HD = {'cobble-hill': 'Cobble Hill', 'park-slope': 'Park Slope', 'carroll-gardens': 'Carroll Gardens'}
NAME = {'South Slope': 'Park Slope', 'Columbia Street Waterfront District': 'Columbia Street Waterfront'}
FIX = {'Garfiled Place': 'Garfield Place'}

def inring(x, y, ring):
    c = False; n = len(ring); j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]; xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
        j = i
    return c
def inpoly(x, y, poly):
    return inring(x, y, poly[0]) and not any(inring(x, y, h) for h in poly[1:])
def hood(lat, lng):
    for f in NB:
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        if any(inpoly(lng, lat, p) for p in polys): return f['properties']['nb']
    return ''

# zoning: each lot's district from the lot map's file, the district shapes and the plain descriptions from the zoning map's files
LOTS = json.load(open(os.path.join(ROOT, 'cb6lots/lots.json')))['lots']
LOT = {l[1]: l for l in LOTS}
ZG = json.load(open(os.path.join(ROOT, 'data/cb6-zoning-districts.geojson')))['features']
ZINFO = {}
def plain(d):  # the zoning map's description without the floor area ratio, which means nothing to most readers
    import re as _re
    parts = [_re.sub(r'^Max FAR [\d.\-]+(, )?', '', x.strip()) for x in d.rstrip('.').split('. ')]
    parts = [x[0].upper() + x[1:] for x in parts if x]
    return '. '.join(parts) + '.'
for f in json.load(open(os.path.join(ROOT, 'data/cb6-zoning.geojson')))['features']:
    q = f['properties']; ZINFO.setdefault(q['zone'], [q['zoning_family'], plain(q['description'])])
def polys_of(f):
    g = f['geometry']
    return g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
def zone_at(lat, lng):
    for f in ZG:
        if any(inpoly(lng, lat, pg) for pg in polys_of(f)): return f['properties']['zone']
    return ''

byjob = {}
for l in B['lots']:
    for j in l[8]:
        byjob[j[0]] = (l, j)

rows = []; miss = []
for p in T['P']:
    lat, lng, yr, date, addr, before, after, block, job = p
    hit = byjob.get(job)
    if not hit: miss.append(job); continue
    l, j = hit
    assert j[2] == before and j[3] == after, (job, j[2], j[3], before, after)
    bbl = l[1]; addr = l[0]; h = hood(l[7][0], l[7][1])
    for a, b in FIX.items(): addr = addr.replace(a, b)
    zn = LOT[bbl][3] if bbl in LOT and LOT[bbl][3] else zone_at(l[7][0], l[7][1])
    assert zn, addr
    rows.append({'a': addr, 'd': date, 'b': before, 'n': after, 'k': block, 'l': int(bbl[6:]),
                 'h': NAME.get(h, h), 'hd': HD.get(l[6], ''), 'z': zn, 'f': job, 'w': j[7], 'p': l[9] or '',
                 'y': round(l[7][0], 6), 'x': round(l[7][1], 6)})
rows.sort(key=lambda r: (r['d'], r['a']), reverse=True)
# listings, rents and prices: StreetEasy's own files (data/streeteasy), every month from the first to the latest.
# CB6 is figured the way the availability page does it: rent and price are the median of its neighborhoods, listings the sum.
import csv
SE = ['Park Slope', 'Carroll Gardens', 'Cobble Hill', 'Red Hook', 'Gowanus', 'Columbia St Waterfront District']
def se(name):
    rows = list(csv.reader(open(os.path.join(ROOT, 'data/streeteasy', name + '.csv'))))
    by = {r[0]: [(int(round(float(x))) if x not in ('', 'NA') else None) for x in r[3:]] for r in rows[1:] if r[1] == 'Brooklyn' and r[2] == 'neighborhood'}
    return rows[0][3:], {k: by[k] for k in SE}
def med(v):
    v = sorted(x for x in v if x is not None)
    if not v: return None
    k = len(v)
    return v[(k - 1) // 2] if k % 2 else int((v[k // 2 - 1] + v[k // 2]) / 2 + 0.5)
BEDF = {'studio': 'Studio', 'br1': 'OneBd', 'br2': 'TwoBd', 'br3': 'ThreePlusBd'}
MONTHS, INV = se('rentalInventory_All')
RENT = {}
for b, f in BEDF.items():
    m, RENT[b] = se('medianAskingRent_' + f); assert m == MONTHS
    m, ib = se('rentalInventory_' + f); assert m == MONTHS
    for k in SE:  # a month with no median is a month with nothing of that size listed
        assert all(ib[k][i] == 0 for i, x in enumerate(RENT[b][k]) if x is None and i in (0, len(MONTHS) - 1)), (b, k)
m, ASK = se('medianAskingPrice_All'); assert m == MONTHS
m, SINV = se('totalInventory_All'); assert m == MONTHS
NMO = len(MONTHS)
areas = {'CB6': {'rent': {b: [med([RENT[b][k][i] for k in SE]) for i in range(NMO)] for b in BEDF},
                 'inv': [sum(INV[k][i] or 0 for k in SE) for i in range(NMO)],
                 'ask': [med([ASK[k][i] for k in SE]) for i in range(NMO)],
                 'sinv': [sum(SINV[k][i] or 0 for k in SE) for i in range(NMO)]}}
order = []
for k in SE:
    nm = NAME.get(k.replace('Columbia St ', 'Columbia Street '), k)
    areas[nm] = {'rent': {b: RENT[b][k] for b in BEDF}, 'inv': INV[k], 'ask': ASK[k], 'sinv': SINV[k]}; order.append(nm)
for k, a in areas.items():
    assert all(a['rent'][b][-1] is not None for b in BEDF) and None not in a['inv'] and a['ask'][0] is not None and a['ask'][-1] is not None and None not in a['sinv'], k
order.sort(key=lambda k: -sum(r['b'] - r['n'] for r in rows if r['h'] == k))
# historic districts: homes today in and out of the districts (the lot map's file), and the house sale figures
# as the historic districts page states them
import re
homes = sum(l[7] or 0 for l in LOTS); homes_hd = sum(l[7] or 0 for l in LOTS if l[12] is not None and l[12] >= 0)
hp = open(os.path.join(ROOT, 'historicdistricts/index.html')).read()
hp = re.sub(r'<script.*?</script>|<style.*?</style>', '', hp, flags=re.S)
study = re.findall(r'<a[^>]+href="([^"]+)"[^>]*>[^<]*Preserving History', hp)[0]
ht = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', hp))
m = re.search(r'1 to 3 family houses \$([\d.]+)M \(([\d,]+) sales\) \$([\d.]+)M \(([\d,]+) sales\)', ht)
more = re.search(r'That is (\d+)% more\. Inside Park Slope alone, district houses sold for (\d+)% more', ht)
assert m and more
lost_hd = sum(r['b'] - r['n'] for r in rows if r['hd']); lost_all = sum(r['b'] - r['n'] for r in rows)
assert 1.8 < (lost_hd / homes_hd) / ((lost_all - lost_hd) / (homes - homes_hd)) < 2.4  # "twice as fast"
# homes today by neighborhood, by zoning district and by historic district, for the dashboard
hn = collections.Counter(); hz = collections.Counter(); hh = collections.Counter()
HDIDX = {0: 'Cobble Hill', 3: 'Cobble Hill', 1: 'Park Slope', 4: 'Park Slope', 5: 'Park Slope', 2: 'Carroll Gardens'}
for l in LOTS:
    if not l[7]: continue
    nbh = hood(l[9], l[10]); hn[NAME.get(nbh, nbh)] += l[7]; hz[l[3] or zone_at(l[9], l[10])] += l[7]
    if l[12] is not None and l[12] >= 0: hh[HDIDX[l[12]]] += l[7]
assert sum(hh.values()) == homes_hd and sum(hn.values()) == homes == sum(hz.values())
H = {'nb': dict(hn), 'zn': dict(hz), 'hd': dict(hh), 'homes': homes, 'homes_hd': homes_hd, 'sale': {'hd': m.group(1), 'hd_n': m.group(2), 'out': m.group(3), 'out_n': m.group(4),
     'diff': '%.2f' % (float(m.group(1)) - float(m.group(3))), 'more': more.group(1), 'ps': more.group(2)}, 'study': study}
# zoning districts for the map, [lat, lng]
Z = [[f['properties']['zone'], [[[[round(q[1], 5), round(q[0], 5)] for q in ring] for ring in pg] for pg in polys_of(f)]] for f in ZG]
for z in {r['z'] for r in rows} | {z[0] for z in Z}:
    if z not in ZINFO:
        ZINFO[z] = ['Park', ''] if z == 'PARK' else ['Mixed Use', 'Mixed use: Light manufacturing with %s residential.' % z.split('/')[1]] if '/' in z else None
assert all(ZINFO[r['z']] for r in rows), [r['z'] for r in rows if not ZINFO[r['z']]]
# homes that are coming, as published on the site's own pages: the Gowanus rezoning's new buildings, the Mayor's list of
# city-owned sites (Block by Block) and CB6's 2030 target in HPD and City Planning's Fair Housing Growth Strategy
import html as _html
def _text(rel):
    t = open(os.path.join(ROOT, rel), encoding='utf-8').read()
    t = re.sub(r'<(script|style)[\s\S]*?</\1>', ' ', t); t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', _html.unescape(t))
_g = re.search(r'(\d+) buildings open, with ([\d,]+) apartments, ([\d,]+) of them affordable (\d+) permitted and not yet open, with ([\d,]+) apartments planned '
               r'(\d+) filed and not yet permitted, with ([\d,]+) apartments planned ([\d,]+) apartments in all (\d+) new building filings', _text('gowanusbuildings/index.html'))
assert _g, 'Gowanus figures not found'
_bb = _text('blockbyblock/index.html')
assert 'includes two sites in CB6, Gowanus Green and the Brooklyn Marine Terminal' in _bb and 'The LIFT list has 120 city owned sites for housing' in _bb
_fr = json.load(open(os.path.join(ROOT, 'fhgs/report.json')))
_f6 = [r for r in _fr['rows'] if r['b'] == 'bk' and r['n'] == 6][0]
_nd = re.search(r"ten-year need at ([\d,]+) homes: ([\d,]+) to address today\S?s shortage, ([\d,]+) for population growth and ([\d,]+) for a healthier housing market\. "
                r"The Housing Production Targets set a five-year goal of ([\d,]+) new homes by 2030, half the ten-year need, with ([\d,]+) affordable, ([\d,]+) deeply affordable and "
                r"([\d,]+) for households experiencing homelessness", _text('fhgs/index.html'))
assert _nd, 'Fair Housing Growth Strategy need figures not found'
N = {'gow': dict(zip(('open_b', 'open_u', 'aff', 'perm_b', 'perm_u', 'filed_b', 'filed_u', 'all_u', 'all_b'), _g.groups())),
     'lift': {'cb6': 2, 'all': 120}, 'fhgs': {'t': _f6['t'], 'a': _f6['a'], 'dp': _f6['dp'], 'hl': _f6['hl'], 'ed': _fr['ed']},
     'need': dict(zip(('ten', 'short', 'growth', 'market', 'five', 'aff', 'deep', 'hl'), _nd.groups()))}
# homes CB6 completed each year, net of homes lost (City Planning's Housing Database by community district, as on /allhousing/),
# and the citywide pace as stated on /blockbyblock/
_sup = json.load(open(os.path.join(ROOT, 'data/housing-context.json')))['supply']
assert 'Net Class A housing units completed each year' in _sup['note']
_cr = re.search(r'Over the ten years to 2024 the city finished about ([\d,]+) homes a year', _bb); assert _cr
N['built'] = {'comp': _sup['cd']['BKCB6']['comp'], 'ytd': int(_sup['ytd'])}
N['need']['city_rate'] = _cr.group(1)
out = {'CB': T['CB'], 'HD': [[n, polys] for _, n, polys in B['dist']], 'R': rows,
       'C': {'from': MONTHS[0], 'to': MONTHS[-1], 'order': order, 'areas': areas},
       'H': H, 'N': N, 'Z': Z, 'ZI': {k: v for k, v in ZINFO.items() if v and (k in {r['z'] for r in rows} or k in {z[0] for z in Z})}}
os.makedirs(os.path.join(ROOT, 'unitslost'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, 'unitslost/data.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print('rows', len(rows), 'missing', miss, 'units', sum(r['b'] - r['n'] for r in rows), 'buildings', len({(r['k'], r['l']) for r in rows}))
print('hoods', collections.Counter(r['h'] for r in rows).most_common())
print('hd', collections.Counter(r['hd'] for r in rows).most_common())
print('addr mismatch', [(p[4], byjob[p[8]][0][0]) for p in T['P'] if p[8] in byjob and p[4] != byjob[p[8]][0][0]][:10])
print('no work text', sum(1 for r in rows if not r['w']), 'lpc pages', sum(1 for r in rows if r['p']))
print('costs', out['C']['from'], out['C']['to'], order, {k: [a['rent']['br1'][0], a['rent']['br1'][-1], a['inv'][0], a['inv'][-1], a['ask'][0], a['ask'][-1], a['sinv'][0], a['sinv'][-1]] for k, a in areas.items()})
print('H', {k: v for k, v in H.items() if k not in ('zn',)}); print('zoning', collections.Counter(r['z'] for r in rows).most_common(), 'Z', len(Z), 'ZI missing', [z[0] for z in Z if z[0] not in out['ZI']])
