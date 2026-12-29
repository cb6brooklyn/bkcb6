#!/usr/bin/env python3
"""parks-policy/nyc/park-detail.json: what is in every NYC Parks property, for the park profile pages (/park/<slug>.html).

One record per Parks ID, each from the Parks Department's own records on NYC Open Data:
  am    playgrounds (j55h-3upk), spray showers (ckaz-6gaa), restroom buildings (9byw-znpj), drinking fountains (qnv7-p7a2)
  mon   monuments (6rrm-vxj9): [name, year dedicated]
  acts  courts, fields, pools, tracks, dog runs and skate parks by activity, from data/nyc-recreation.json (the data behind /parks.html)
  pins  where each of those is: [lat, lon, activity code, how many at that spot]
  insp  Parks Inspection Program (yg3y-7juh), the last 12 months published: [date, overall, cleanliness, [features rated unacceptable]]
  cap   Capital Project Tracker ids (4hcv-tc5r)
  hrs   hours posted on its signs (hv9n-xgy4): {hours: [sign kinds]}
  sg    its signs by kind and dog, the dog rule they give, from data/park-signs/<id>.json (the signs the profile map draws)
  gh    GreenThumb open hours (p78i-pat6) for a garden that sits inside the property: [garden name, [[day, hours], ...]]

Usage: python3 scripts/parks_policy/build_nyc_park_detail.py [raw dir]   (downloads what the raw dir does not hold yet)
"""
import collections as C, json, os, re, ssl, sys, time, urllib.parse, urllib.request, warnings
warnings.filterwarnings('ignore')
from shapely.geometry import shape, Point
from shapely import make_valid
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'scripts/parks_policy/raw')
os.makedirs(RAW, exist_ok=True)
CA = '/root/.ccr/ca-bundle.crt'
ctx = ssl.create_default_context(cafile=CA) if os.path.exists(CA) else ssl.create_default_context()

def q(ds, **p):
    u = 'https://data.cityofnewyork.us/resource/%s.json?' % ds + urllib.parse.urlencode({('$' + k): v for k, v in p.items()})
    for a in range(5):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'bkcb6.app'}), timeout=300, context=ctx).read())
        except Exception as e: print('retry', ds, e, file=sys.stderr); time.sleep(8 * (a + 1))
    raise SystemExit('fail ' + ds)

def allrows(ds, **p):
    out = []; off = 0
    while True:
        r = q(ds, limit=50000, offset=off, order=':id', **p); out += r
        if len(r) < 50000: return out
        off += 50000

def L(n, get=None):
    f = os.path.join(RAW, n + '.json')
    if not os.path.exists(f):
        json.dump(get(), open(f, 'w')); print('downloaded', n)
    return json.load(open(f))

def window():
    f = os.path.join(RAW, 'win.json')
    if os.path.exists(f): return json.load(open(f))['pip']
    last = q('yg3y-7juh', select='max(date) as d')[0]['d'][:10]
    y, m, d = last.split('-'); w = ['%04d-%s-%s' % (int(y) - 1, m, d), last]
    json.dump({'pip': w}, open(f, 'w')); return w

WIN = window()
PROPS = L('props', lambda: allrows('enfh-gkve'))
PIP = L('pip', lambda: allrows('yg3y-7juh', where="date>'%s'" % WIN[0]))
PIP = [r for r in PIP if r.get('inspectiontype') == 'PIP' and r.get('overall_condition') in ('A', 'U')]
FEAT = L('featU', lambda: allrows('5mma-5n3h', where="rating in ('U','U/S') and inspection_id::number >= %d" % min(int(r['inspection_id']) for r in PIP)))
REST = L('restrooms', lambda: allrows('9byw-znpj'))
CAP = L('cap', lambda: allrows('4hcv-tc5r'))
FOUNT = L('fountains', lambda: allrows('qnv7-p7a2'))
SPRAY = L('spray', lambda: allrows('ckaz-6gaa'))
GARD = L('gardens', lambda: allrows('p78i-pat6'))
DCA = L('dca', lambda: allrows('j55h-3upk'))
MON = L('monuments', lambda: allrows('6rrm-vxj9'))
SIGNS = L('signs', lambda: allrows('hv9n-xgy4'))
REC = json.load(open(os.path.join(ROOT, 'data/nyc-recreation.json')))

IDS = {p['gispropnum'] for p in PROPS}
def base(i):
    """A facility filed under a zone of a park (B126-ZN03, Q162-01) goes with the park."""
    i = (i or '').strip()
    if i in IDS: return i
    b = i.split('-')[0]
    return b if b in IDS else None

P = {i: {} for i in IDS}
def rec(i): return P[i]

# ---- amenities
am = C.defaultdict(C.Counter)
for r in DCA:
    b = base(r.get('gispropnum'))
    if b: am[b]['play'] += 1
for r in SPRAY:
    b = base(r.get('propnum')) or base(r.get('propid'))
    if b: am[b]['spray'] += 1
for r in FOUNT:
    if (r.get('featuresta') or 'Active') != 'Active': continue
    b = base(r.get('gispropnum'))
    if b: am[b]['fountains'] += 1
for r in REST:
    b = base(r.get('prop_id'))
    if b: am[b]['restrooms'] += 1
for i, c in am.items(): P[i]['am'] = dict(c)

# ---- monuments
mon = C.defaultdict(list)
for r in MON:
    if r.get('extant') == 'N' or r.get('featurestatus') not in (None, 'Active'): continue
    b = base(r.get('parknumber'))
    if not b or not (r.get('name') or '').strip(): continue
    y = (r.get('dedicated') or '')[:4]
    mon[b].append([r['name'].strip(), y if y.isdigit() and '1600' < y <= '2100' else ''])
for i, m in mon.items(): P[i]['mon'] = sorted(m)

# ---- courts, fields, pools, dog runs, skate parks
acts = C.defaultdict(C.Counter); pins = C.defaultdict(dict)
# a court or field filed with no Parks ID goes with the park whose outline on the site holds it (Brooklyn Bridge Park's
# outline there takes in the park's own lots, which NYC Parks' does not)
SITE = {}
for f in sorted(os.listdir(os.path.join(ROOT, 'data/park-shapes'))):
    try: SITE[f[:-8]] = make_valid(shape(json.load(open(os.path.join(ROOT, 'data/park-shapes', f)))['features'][0]['geometry']))
    except Exception: pass
skeys = [k for k in SITE if k in IDS and not SITE[k].is_empty]
stree = STRtree([SITE[k] for k in skeys])
def site_of(lat, lon):
    pt = Point(lon, lat)
    hit = [skeys[i] for i in stree.query(pt) if SITE[skeys[i]].contains(pt)]
    return min(hit, key=lambda k: SITE[k].area) if hit else None
byshape = 0
for r in REC:
    b = base(r.get('g'))
    if not b and not r.get('g'):
        b = site_of(r['y'], r['x']); byshape += bool(b)
    if not b: continue
    for a in r['a']: acts[b][a] += 1
    k = (r['a'][0], round(r['y'], 4), round(r['x'], 4))
    if k in pins[b]: pins[b][k][3] += 1
    else: pins[b][k] = [round(r['y'], 5), round(r['x'], 5), r['a'][0], 1]
for i, c in acts.items():
    P[i]['acts'] = dict(c.most_common()); P[i]['pins'] = list(pins[i].values())

# ---- inspections
bad = C.defaultdict(list)
for f in FEAT: bad[f['inspection_id']].append(f['feature_1'])
insp = C.defaultdict(list)
for r in PIP:
    b = base(r.get('prop_id'))
    if b: insp[b].append([r['date'][:10], r['overall_condition'], r.get('cleanliness') or '', sorted(set(bad.get(r['inspection_id'], [])))])
for i, rows in insp.items(): P[i]['insp'] = sorted(rows, reverse=True)

# ---- capital projects
CAPS = {}
capby = C.defaultdict(list)
for r in CAP:
    ids = [b for b in (base(x) for x in (r.get('parkid') or '').split(',')) if b]
    if not ids or not r.get('trackerid'): continue
    CAPS[r['trackerid']] = dict(t=(r.get('title') or '').strip(), s=(r.get('summary') or '').strip(), ph=r.get('currentphase') or '', fund=r.get('totalfunding') or '')
    for b in dict.fromkeys(ids): capby[b].append(r['trackerid'])
for i, ids in capby.items(): P[i]['cap'] = sorted(set(ids), key=int)

# ---- signs: posted hours, the dog rule, signs by kind
def cat(w, t):
    w = w.lower()
    if 'dog' in w: return 'dogs'
    if 'playground' in w: return 'play'
    if 'comfort station' in w: return 'restrooms'
    if w.startswith('gt garden'): return 'gardens'
    if 'pool' in w: return 'pools'
    if 'skate' in w: return 'skate'
    if re.search(r'athletic|tennis|track|field|court', w): return 'fields'
    if 'routed' in w or t == 'Routed Sign': return 'name'
    return 'other'
sg = C.defaultdict(C.Counter); hrs = C.defaultdict(lambda: C.defaultdict(set)); whats = C.defaultdict(set)
for r in SIGNS:
    b = base(r.get('gispropnum'))
    if not b: continue
    w = re.sub(r'\s*\(\d+\)$', '', r.get('amenitytype') or '').strip() or (r.get('signtype') or 'Sign')
    if r.get('hours'): hrs[b][r['hours'].strip()].add(w)
for i in hrs:
    P[i]['hrs'] = {h: sorted(ws) for h, ws in sorted(hrs[i].items())}
for f in sorted(os.listdir(os.path.join(ROOT, 'data/park-signs'))):
    i = f[:-5]
    if i not in IDS: continue
    for x in json.load(open(os.path.join(ROOT, 'data/park-signs', f)))['signs']:
        sg[i][x[2]] += 1; whats[i].add(x[3])
for i in sg:
    P[i]['sg'] = dict(sg[i].most_common())
    ws = whats[i]
    P[i]['dog'] = ('off' if any('Off-Leash OK' in w or 'Off-Leash Ok' in w for w in ws) else
                   'run' if any(w.startswith('Dog Run') or w.startswith('Park with Dog Run') for w in ws) else
                   'no' if any('No Off' in w for w in ws) else '')
    if not P[i]['dog']: del P[i]['dog']

# ---- GreenThumb hours for a garden inside the property
DAYK = [('openhrsm', 'Mon'), ('openhrstu', 'Tue'), ('openhrsw', 'Wed'), ('openhrsth', 'Thu'), ('openhrsf', 'Fri'), ('openhrssa', 'Sat'), ('openhrssu', 'Sun')]
shp = {}
for p in PROPS:
    try: shp[p['gispropnum']] = make_valid(shape(p['multipolygon']))
    except Exception: pass
keys = [k for k in shp if not shp[k].is_empty]
tree = STRtree([shp[k] for k in keys])
ng = 0
for g in GARD:
    if (g.get('status') or 'Active') != 'Active': continue
    hh = [[d, re.sub(r'\s+', ' ', g[k]).strip()] for k, d in DAYK if (g.get(k) or '').strip()]
    if not hh: continue
    try: pt = Point(float(g['lon']), float(g['lat'])) if g.get('lat') else make_valid(shape(g['multipolygon'])).representative_point()
    except Exception: continue
    hit = [keys[i] for i in tree.query(pt) if shp[keys[i]].contains(pt)]
    if not hit: continue
    i = min(hit, key=lambda k: shp[k].area)          # the smallest property the garden sits in
    if 'gh' in P[i]: continue
    P[i]['gh'] = [(g.get('gardenname') or '').strip(), hh]; ng += 1

# ---- where the map opens: a point inside each property
for i in keys:
    c = shp[i].representative_point(); P[i]['ll'] = [round(c.y, 6), round(c.x, 6)]

# ---- properties the Parks Department has added since the site's outlines were made: their record and outline, so each gets a page
from shapely.geometry import mapping
def rnd(g):
    def r(c): return [round(c[0], 6), round(c[1], 6)] if isinstance(c[0], (int, float)) else [r(x) for x in c]
    d = mapping(g); return {'type': d['type'], 'coordinates': r(d['coordinates'])}
NEW = {}
for p in PROPS:
    i = p['gispropnum']
    if i not in shp or os.path.exists(os.path.join(ROOT, 'data/park-shapes/%s.geojson' % i)): continue
    NEW[i] = dict(name=(p.get('signname') or p.get('name311') or 'Park').strip(), type=p.get('typecategory') or '', acres=p.get('acres') or '', loc=p.get('location') or '',
                  addr=p.get('address') or '', boro=p.get('borough') or '', cb=re.findall(r'\d{3}', str(p.get('communityboard') or '')), cc=p.get('councildistrict') or '',
                  ad=p.get('nys_assembly') or '', sd=p.get('nys_senate') or '', cong=p.get('us_congress') or '', pct=p.get('precinct') or '', zip=p.get('zipcode') or '',
                  jur=p.get('jurisdiction') or '', wf=bool(p.get('waterfront')), acq=(p.get('acquisitiondate') or '')[:4], g=rnd(shp[i]))

out = dict(win=WIN, src='NYC Parks via NYC Open Data, downloaded ' + time.strftime('%Y-%m-%d'), parks={i: P[i] for i in sorted(P)}, cap=CAPS, new=NEW)
f = os.path.join(ROOT, 'parks-policy/nyc/park-detail.json')
json.dump(out, open(f, 'w'), separators=(',', ':'), ensure_ascii=False)
n = lambda k: sum(1 for v in P.values() if v.get(k))
print('parks', len(P), '| with amenities', n('am'), '| monuments', n('mon'), '| courts and fields', n('acts'), '| inspected', n('insp'), '| capital projects', n('cap'),
      '| signs', n('sg'), '| posted hours', n('hrs'), '| garden hours', ng, '| file', os.path.getsize(f))
print('courts and fields placed by outline', byshape, '| properties with no outline on the site yet', sorted(NEW))
print('window', WIN, '| inspections', sum(len(v.get('insp', [])) for v in P.values()), 'of', len(PIP), '| rec rows placed', sum(sum(v.get('acts', {}).values()) for v in P.values()))
