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
    rows.append({'a': addr, 'd': date, 'b': before, 'n': after, 'k': block, 'l': int(bbl[6:]),
                 'h': NAME.get(h, h), 'hd': HD.get(l[6], ''), 'f': job, 'w': j[7], 'p': l[9] or '',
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
out = {'CB': T['CB'], 'HD': [[n, polys] for _, n, polys in B['dist']], 'R': rows,
       'C': {'from': MONTHS[0], 'to': MONTHS[-1], 'order': order, 'areas': areas}}
os.makedirs(os.path.join(ROOT, 'unitslost'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, 'unitslost/data.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print('rows', len(rows), 'missing', miss, 'units', sum(r['b'] - r['n'] for r in rows), 'buildings', len({(r['k'], r['l']) for r in rows}))
print('hoods', collections.Counter(r['h'] for r in rows).most_common())
print('hd', collections.Counter(r['hd'] for r in rows).most_common())
print('addr mismatch', [(p[4], byjob[p[8]][0][0]) for p in T['P'] if p[8] in byjob and p[4] != byjob[p[8]][0][0]][:10])
print('no work text', sum(1 for r in rows if not r['w']), 'lpc pages', sum(1 for r in rows if r['p']))
print('costs', out['C']['from'], out['C']['to'], order, {k: [a['rent']['br1'][0], a['rent']['br1'][-1], a['inv'][0], a['inv'][-1], a['ask'][0], a['ask'][-1], a['sinv'][0], a['sinv'][-1]] for k, a in areas.items()})
