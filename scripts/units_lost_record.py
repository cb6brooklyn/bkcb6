"""Housing units lost in CB6: one record per completed alteration that left a building with fewer homes,
with asking rents, asking prices and listings for CB6 and each neighborhood in the first and latest month on file.
Reads homeslost/data.json, homeslost/blocks/data.json, data/city-neighborhoods.geojson, data/cb6-nbhd-history.json,
data/cb6-rent-trends.json and data/sales-explorer.json; writes unitslost/data.json."""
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
# costs and rents: StreetEasy asking rent, asking price and listings, first and latest month
H = json.load(open(os.path.join(ROOT, 'data/cb6-nbhd-history.json')))
RT = json.load(open(os.path.join(ROOT, 'data/cb6-rent-trends.json')))
SX = json.load(open(os.path.join(ROOT, 'data/sales-explorer.json')))
assert H['months'] == SX['months'] == RT['rent']['months'] == RT['inventory']['months']
def unpack(p):
    o = [None] * len(H['months'])
    for i, v in enumerate(p[1]): o[p[0] + i] = v
    return o
def ends(a):
    assert a[0] is not None and a[-1] is not None
    return [a[0], a[-1]]
areas = {'CB6': {'rent': ends(RT['rent']['cb6']), 'rinv': ends(RT['inventory']['cb6']),
                 'ask': ends(SX['cd']['BKCB6']['all']['ask']), 'sinv': ends(SX['cd']['BKCB6']['all']['inv'])}}
for nb, v in H['nbhds'].items():
    sx = SX['nb'][nb.replace('Columbia Street', 'Columbia St')]['all']
    areas[NAME.get(nb, nb)] = {'rent': ends(unpack(v['rent'])), 'rinv': ends(unpack(v['inv'])), 'ask': ends(sx['ask']), 'sinv': ends(sx['inv'])}
out = {'CB': T['CB'], 'HD': [[n, polys] for _, n, polys in B['dist']], 'R': rows,
       'C': {'from': H['months'][0], 'to': H['months'][-1], 'areas': areas}}
os.makedirs(os.path.join(ROOT, 'unitslost'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, 'unitslost/data.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print('rows', len(rows), 'missing', miss, 'units', sum(r['b'] - r['n'] for r in rows), 'buildings', len({(r['k'], r['l']) for r in rows}))
print('hoods', collections.Counter(r['h'] for r in rows).most_common())
print('hd', collections.Counter(r['hd'] for r in rows).most_common())
print('addr mismatch', [(p[4], byjob[p[8]][0][0]) for p in T['P'] if p[8] in byjob and p[4] != byjob[p[8]][0][0]][:10])
print('no work text', sum(1 for r in rows if not r['w']), 'lpc pages', sum(1 for r in rows if r['p']))
print('costs', out['C']['from'], out['C']['to'], json.dumps(areas))
