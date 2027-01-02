#!/usr/bin/env python3
"""Pickup days for CB6's blocks, by house number, from the Department of Sanitation's own address lookup.

DSNY's open data map of sections (rv63-53db) does not match what its address lookup tells residents: on Jan 1, 2027 it gave wrong or
incomplete trash and recycling days on 117 CB6 blocks and the wrong bulk day on 323 more. So each side of each block is asked
about directly: first, middle and last address, and every address where those disagree or one has no answer.
  addresses  NYC Address Points, Open Data uf93-f8nk
  days       https://dsnypublic.nyc.gov/dsny/api/geocoder/DSNYCollection?address=
Writes, in app/data/civic/blocks/<cd>.json.gz and assets/blocks/bk/<cd>.json for 306 and the edges of 302, 307 and 308, per block:
  dsny  one entry per real schedule, the one with the most addresses first; l is the house numbers it covers
  pick  [[0 even / 1 odd, low number, high number, index into dsny], ...]
  byday the first schedule, by weekday
Usage: python3 scripts/dsny_block_days.py [cache.json]   (about 15 minutes without a cache). Then run build_homecard.py and
board_map_topics.py 306."""
import collections, concurrent.futures as cf, gzip, io, json, math, os, re, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP, WEB = ROOT + '/app/data/civic/blocks/%s.json.gz', ROOT + '/assets/blocks/bk/%s.json'
# CB6's blocks, and the blocks that touch CB6 but are filed under the board next door: many have CB6 addresses on them
NEAR = ['302', '307', '308']
app = {c: json.loads(gzip.open(APP % c).read()) for c in ['306'] + NEAR}; web = {c: json.load(open(WEB % c, encoding='utf-8')) for c in app}
B = dict(app['306']['blocks']); HOME = {s: '306' for s in B}
_cells = {(round(p[0] * 2000), round(p[1] * 2500)) for b in B.values() for l in b['lines'] for p in l}
_touch = lambda b: any((round(p[0] * 2000) + i, round(p[1] * 2500) + j) in _cells for l in b['lines'] for p in l for i in range(-3, 4) for j in range(-3, 4))
for c in NEAR:
    for s, b in app[c]['blocks'].items():
        if s not in B and _touch(b): B[s] = b; HOME[s] = c
CACHE = sys.argv[1] if len(sys.argv) > 1 else None
C = json.load(open(CACHE)) if CACHE and os.path.exists(CACHE) else {}
AB = {'STREET':'ST','AVENUE':'AVE','PLACE':'PL','DRIVE':'DR','PLAZA':'PLZ','COURT':'CT','ROAD':'RD','TERRACE':'TER','LANE':'LN','WEST':'W','SAINT':'ST','PARKWAY':'PKWY','BOULEVARD':'BLVD','EXTENSION':'EXT','NORTH':'N','SOUTH':'S','EAST':'E','SQUARE':'SQ'}
def norm(s):
    s = re.sub(r'\b(\d+)(ST|ND|RD|TH)\b', r'\1', re.sub(r"[.']", '', s.upper())); return ' '.join(AB.get(w, w) for w in s.split())
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
days = lambda t: tuple(d for d in DAYS if d in (t or ''))
short = lambda t: ', '.join(d[:3] for d in t)
words = lambda t: '' if not t else t[0] if len(t) == 1 else ', '.join(t[:-1]) + ' and ' + t[-1]
akey = lambda h, st, z: '%s %s, Brooklyn, NY %s' % (h, st, z or '')
def ask(a):
    for i in range(4):
        try:
            j = json.load(urllib.request.urlopen('https://dsnypublic.nyc.gov/dsny/api/geocoder/DSNYCollection?' + urllib.parse.urlencode({'address': a}), timeout=30)); g = j.get('Goat') or {}
            return a, {'r': j.get('RegularCollectionSchedule'), 'c': j.get('RecyclingCollectionSchedule'), 'o': j.get('OrganicsCollectionSchedule'), 'b': j.get('BulkPickupCollectionSchedule'), 'sec': g.get('sanitationSection') or '', 'x': g.get('CrossStreet')}
        except Exception as e: err = str(e); time.sleep(1 + 2 * i)
    return a, {'r': None, 'err': err}
def get(L):
    L = [a for a in dict.fromkeys(L) if a not in C or 'err' in C[a]]
    with cf.ThreadPoolExecutor(8) as ex:
        for a, v in ex.map(ask, L): C[a] = v
    if CACHE: json.dump(C, open(CACHE, 'w'))
    bad = [a for a in L if 'err' in C[a]]
    if bad: sys.exit('no reply for %d addresses, nothing written: %s' % (len(bad), bad[:3]))
def sched(a):
    v = C.get(a)
    # an answer with no days is an answer too: DSNY lists no curbside pickup there (Red Hook Houses)
    return (days(v['r']), days(v['c']), days(v['o']), days(v['b'])) if v and v.get('r') is not None else None

# every address, on its block and side
xs = [p for b in B.values() for l in b['lines'] for p in l]
q = {'$where': 'within_box(the_geom,%f,%f,%f,%f)' % (max(p[1] for p in xs) + .001, min(p[0] for p in xs) - .001, min(p[1] for p in xs) - .001, max(p[0] for p in xs) + .001), '$limit': '100000', '$select': 'the_geom,house_number,full_street_name,zipcode'}
pts = json.load(urllib.request.urlopen('https://data.cityofnewyork.us/resource/uf93-f8nk.json?' + urllib.parse.urlencode(q), timeout=180))
L = collections.defaultdict(list)
for s, b in B.items():
    for ln in b['lines']:
        for p, r in zip(ln, ln[1:]): L[norm(b['st'])].append((s, p, r))
def dist(pt, a, c):
    f = lambda p: ((p[0] + 74) * 84400, (p[1] - 40.67) * 111320); P, A, E = f(pt), f(a), f(c); dx, dy = E[0] - A[0], E[1] - A[1]; l = dx * dx + dy * dy
    t = max(0, min(1, ((P[0] - A[0]) * dx + (P[1] - A[1]) * dy) / l)) if l else 0; return math.hypot(P[0] - A[0] - t * dx, P[1] - A[1] - t * dy)
def rng(b):
    m = re.findall(r'\d+', b.get('hn') or ''); return (int(m[0]), int(m[1])) if len(m) == 2 else None
def ends(a, t):
    """Whether one of the two cross streets DSNY gives for the address is this end of the block."""
    x = [', '.join(norm(z) for z in y.split(',')) for y in (C[a].get('x') or '').split(' / ')]
    return any(re.search(r'(^|, )%s(,|$)' % re.escape(norm(w)), y.strip()) or ('DEAD END' in y and 'end of the street' in t) for w in t.split(' & ') for y in x)
here = lambda s, a: 'x' in C[a] and ends(a, B[s]['from']) and ends(a, B[s]['to'])
# the city's street centerline says which segment holds each house number, odd and even apart: used where DSNY's cross streets name no block here
SEGS = collections.defaultdict(list)
for q in json.load(urllib.request.urlopen('https://data.cityofnewyork.us/resource/inkn-q76z.json?' + urllib.parse.urlencode({'$where': 'within_box(the_geom,40.696,-74.022,40.655,-73.962)', '$select': 'the_geom,full_street_name,l_low_hn,l_high_hn,r_low_hn,r_high_hn', '$limit': 50000}), timeout=180)):
    for h in 'lr':
        m = [re.match(r'\d+', q.get(h + k) or '') for k in ('_low_hn', '_high_hn')]
        if all(m) and int(m[0][0]): SEGS[norm(q['full_street_name'])].append((int(m[0][0]), int(m[1][0]), q['the_geom']['coordinates'][0]))
def segblock(n, st):
    c = [g for lo, hi, g in SEGS.get(st, []) if lo <= n <= hi and (lo % 2 == n % 2 or hi % 2 == n % 2)]
    if len(c) != 1: return None
    g = c[0]; mid = [(g[0][0] + g[-1][0]) / 2, (g[0][1] + g[-1][1]) / 2]
    d, s = min(((round(dist(mid, p, r)), s) for s, p, r in L[st]), default=(99, None)); return s if d < (35 if dist(g[0], g[-1], g[-1]) < 60 else 8) else None   # a corner gap goes to the block it touches
FIX = set()
side = collections.defaultdict(dict)
for a in pts:
    st = norm(a['full_street_name']); m = re.match(r'\d+', a.get('house_number') or '')
    if st not in L or not m: continue
    n = int(m.group()); c = sorted((dist(a['the_geom']['coordinates'], p, r), s) for s, p, r in L[st])
    s = next((z for d, z in c[:4] if d < 70 and rng(B[z]) and rng(B[z])[0] <= n <= rng(B[z])[1]), c[0][1])
    # a corner building just past this block's numbers is on the next block, which may be in another district and not listed here
    # unless DSNY's cross streets have already put it on a block here
    k = akey(a['house_number'], a['full_street_name'], a.get('zipcode')); z = k in C and next((z for _, z in c[:6] if here(z, k)), None)
    if not z and c[0][0] > 70: continue
    w = None if z else segblock(n, st)
    if z or w: s = z or w
    if w: FIX.add((s, k))
    if z or w: pass
    elif rng(B[s]) and not rng(B[s])[0] <= n <= rng(B[s])[1]: continue
    # a street with two roadways has a card for each: both carry the whole block's numbers
    for t in {s} | ({t for _, t in c[:12] if here(t, k)} if z else set()): side[(t, n % 2)].setdefault(n, k)
side = {k: sorted(v.items()) for k, v in side.items()}
samp = lambda v: [v[i][1] for i in sorted({0, len(v) // 2, len(v) - 1})]
for _ in range(12):
    get([a for v in side.values() for a in samp(v)])
    more = []
    for v in side.values():
        t = [sched(a) for a in samp(v)]
        if None in t or len(set(t)) > 1: more += [a for _, a in v]
    get(more)
    # drop addresses that DSNY's cross streets put on another block, wherever it puts others of the block here
    good = {s for (s, _), v in side.items() for _, a in v if a in C and here(s, a)}; cut = 0
    for k, v in list(side.items()):
        if k[0] not in good: continue
        keep = [(n, a) for n, a in v if a not in C or here(k[0], a) or (k[0], a) in FIX or not (C[a].get('x') or '').strip(' /')]
        cut += len(v) - len(keep)
        if keep: side[k] = keep
        else: del side[k]
    if not cut: break
# blocks with house numbers on record but no address point: asked by number, kept only when DSNY puts the number on this block
have = {s for s, _ in side}; extra = {}
for s, b in B.items():
    r = rng(b)
    if s not in have and r: extra[s] = sorted({r[0], r[0] + 1, sum(r) // 2, r[1] - 1, r[1]})
get([akey(n, B[s]['st'], '') for s, v in extra.items() for n in v])
for s, v in extra.items():
    for n in v:
        a = akey(n, B[s]['st'], '')
        # or one corner and, at the other end, something that is not a street (the F/G viaduct, the canal)
        odd = re.search(r'\bLINE\b|SHORELINE|PROMENADE', C[a].get('x') or '')
        if sched(a) and (here(s, a) or odd and (ends(a, B[s]['from']) or ends(a, B[s]['to']))): side.setdefault((s, n % 2), []).append((n, a))

stats = collections.Counter()
for s, b in B.items():
    runs = []; cnt = collections.Counter(); sec = {}
    for p in (0, 1):
        cur = None
        for n, a in side.get((s, p), []):
            k = sched(a)
            if k is None: continue
            # same answer between the sampled addresses of a side
            if cur and runs[-1][3] == k and runs[-1][0] == p: runs[-1][2] = n
            else: runs.append([p, n, n, k])
            cur = k; cnt[k] += 1; sec.setdefault(k, C[a]['sec'])
        v = side.get((s, p), [])
        mine = [r for r in runs if r[0] == p]
        if len(mine) == 1 and v and all(sched(a) is not None or a not in C for _, a in v): mine[0][1], mine[0][2] = v[0][0], v[-1][0]; cnt[mine[0][3]] += len(v)
    if len(cnt) == 1 and not next(iter(cnt))[0]: runs = []; cnt.clear()
    order = [k for k, _ in cnt.most_common()]; old = {d.get('section') for d in b.get('dsny') or []}
    def lab(k):
        if len(order) == 1: return ''
        me = [r for r in runs if r[3] == k]; ot = [r for r in runs if r[3] != k]; ps = {r[0] for r in me}
        lo, hi = min(r[1] for r in me), max(r[2] for r in me)
        if len(ps) == 1:
            p = ps.pop()
            return ('Even' if p == 0 else 'Odd') + ' numbers' if not any(r[0] == p for r in ot) else ', '.join('%s %d to %d' % ('even' if p == 0 else 'odd', r[1], r[2]) if r[1] != r[2] else 'number %d' % r[1] for r in me).capitalize()
        if not any(r[1] <= hi and r[2] >= lo for r in ot): return '%d to %d' % (lo, hi)
        return ', '.join('%s %d to %d' % ('even' if r[0] == 0 else 'odd', r[1], r[2]) if r[1] != r[2] else 'number %d' % r[1] for r in me).capitalize()
    def code(k):
        z = sec[k]; return ({'306': 'BKS06', '307': 'BKS07', '302': 'BKN02', '308': 'BKN08'}.get(z[:3], z[:3]) + z[3:]) if len(z) == 4 else z
    new = [{'refuse': words(k[0]), 'refuse_d': short(k[0]), 'recycling': words(k[1]), 'recycling_d': short(k[1]), 'organics': words(k[2]), 'organics_d': short(k[2]), 'bulk': words(k[3]) or 'none scheduled', 'section': code(k), 'l': lab(k)} for k in order]
    by = []
    if order:
        for d in DAYS:
            w = [t for t, i in (('Trash', 0), ('Recycling', 1), ('Compost', 2), ('Bulk items', 3)) if d in order[0][i]]
            if w: by.append([d, w])
    stats['schedules %d' % len(order)] += 1
    why = '' if order else ('none' if any(side.get((s, p)) for p in (0, 1)) else 'noaddr')
    for T in [F[c]['blocks'].get(s) for F in (app, web) for c in app]:
        if T is None: continue
        T['dsny'] = new; T['byday'] = by
        for k, v in (('pick', [[r[0], r[1], r[2], order.index(r[3])] for r in runs] if len(order) > 1 else None), ('nodsny', why)):
            if v: T[k] = v
            else: T.pop(k, None)
for c in app:
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode='wb', compresslevel=9, mtime=0) as g: g.write(json.dumps(app[c], ensure_ascii=False, separators=(',', ':')).encode())
    open(APP % c, 'wb').write(buf.getvalue()); json.dump(web[c], open(WEB % c, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(B), 'blocks', dict(collections.Counter(HOME.values())), len(pts), 'address points;', len(C), 'answers;', dict(stats))
