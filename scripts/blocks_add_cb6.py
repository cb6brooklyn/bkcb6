#!/usr/bin/env python3
"""Block cards CB6 was missing. Each is one segment of the city's street centerline (Open Data inkn-q76z, by physicalid).
Fields come from: alternate side signs (DOT, nfid-uabd), lots fronting the block (PLUTO, 64uk-42ks: council, precinct, school district,
zoning, historic district), the 2026 election district map and its contests (senate, assembly, congress), and the other CB6 cards
(closest mail box, library, subway stations, police sector, and each official's details).
Writes the 306 block files, the finder's indexes and /block/<slug>/. Then run: blocks_ed2026.py, blocks_nearpark.py, blocks_results.py,
dsny_block_days.py, build_homecard.py, board_map_topics.py 306."""
import collections, gzip, json, math, os, re, sys, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
NEW = [  # street, from, to, physicalids, DOT names (on, from, to)
 ('9th Street', '5th Avenue', '6th Avenue', ['58879']), ('9th Street', '2nd Avenue', '3rd Avenue', ['58875']),
 ('Butler Street', '4th Avenue', 'Gregory Place', ['71097']), ('15th Street', '5th Avenue', '6th Avenue', ['57949']),
 ('3rd Avenue', 'Carroll Street', 'President Street', ['37772']), ('Court Street', '4th Place', '3rd Place', ['42669']),
 ('Court Street', '3rd Place', '2nd Place', ['42670']), ('Court Street', 'Huntington Street', 'Nelson Street', ['42666']),
 ('Court Street', 'West 9th Street', 'Huntington Street', ['42665']), ('Court Street', 'Dean Street', 'Pacific Street', ['42690', '42689']),
 ('Berkeley Place', '8th Avenue', 'Plaza Street West', ['61778']), ('Bond Street', '2nd Street', '1st Street', ['56325']),
 ('Bond Street', 'Warren Street', 'Wyckoff Street', ['56315']), ('Bond Street', 'Sackett Street', 'Degraw Street', ['190658']),
 ('Plaza Street West', 'Lincoln Place', 'Berkeley Place', ['60208']), ('Plaza Street West', 'Berkeley Place', 'Grand Army Plaza & Grand Army Plaza Oval', ['190817']),
 ('Centre Mall', 'Columbia Street', 'Hicks Street', ['101921']), ('Centre Mall', 'Hicks Street', 'Henry Street', ['101920']),
 ('Centre Mall', 'Henry Street', 'Clinton Street', ['101919']), ('Mill Street', 'Henry Street', 'Clinton Street', ['52978']),
 ('Bush Street', 'Dwight Street', 'Columbia Street', ['88754']), ('Bush Street', 'Columbia Street', 'Hicks Street', ['88753']),
 ('Bush Street', 'Hicks Street', 'Henry Street', ['88752']), ('Bush Street', 'Henry Street', 'Clinton Street', ['88751']),
 ('Henry Street', 'Centre Mall', 'Mill Street', ['86261']), ('Henry Street', 'Bush Street', 'Centre Mall', ['86262']),
 ('Hicks Street', 'Centre Mall', 'Mill Street', ['53253']), ('Hicks Street', 'Bush Street', 'Centre Mall', ['53254']),
 ('Dwight Street', 'Otsego Street', 'Bush Street', ['53258']),
 ('Mill Street', 'Columbia Street', 'Hicks Street', ['52977']), ('Columbia Street', 'Sigourney Street', 'Bay Street', ['52971']),
 ('Flatbush Avenue', 'Pacific Street', '5th Avenue', ['60526'])]
def soda(ds, **k):
    return json.load(urllib.request.urlopen('https://data.cityofnewyork.us/resource/%s.json?' % ds + urllib.parse.urlencode({'$' + a: b for a, b in k.items()}), timeout=180))
AP, WB = 'app/data/civic/blocks/306.json.gz', 'assets/blocks/bk/306.json'
A = json.loads(gzip.open(AP).read()); W = json.load(open(WB, encoding='utf-8')); OLD = {s: b for s, b in A['blocks'].items() if not b.get('added')}
MX, MY = 84400.0, 111320.0
M = lambda p, q: math.hypot((p[0] - q[0]) * MX, (p[1] - q[1]) * MY)
def pl(p, line):
    best = 1e9
    for a, b in zip(line, line[1:]):
        ax, ay, bx, by = (a[0] - p[0]) * MX, (a[1] - p[1]) * MY, (b[0] - p[0]) * MX, (b[1] - p[1]) * MY
        dx, dy = bx - ax, by - ay; l = dx * dx + dy * dy; t = max(0, min(1, -(ax * dx + ay * dy) / l)) if l else 0
        best = min(best, math.hypot(ax + t * dx, ay + t * dy))
    return best
slugify = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower().replace('.', '')).strip('-')
ids = [i for n in NEW for i in n[3]]
SEG = {r['physicalid']: r for r in soda('inkn-q76z', where='physicalid in(%s)' % ','.join("'%s'" % i for i in ids), limit=100)}
LOTS = [(float(r['longitude']), float(r['latitude']), r) for r in soda('64uk-42ks', where="cd='306'", select='address,council,policeprct,schooldist,zonedist1,histdist,latitude,longitude', limit=50000) if r.get('longitude')]
DN = ['MONDAY', 'TUESDAY', 'WEDNESDAY', 'THURSDAY', 'FRIDAY', 'SATURDAY', 'SUNDAY']
dot = lambda s: re.sub(r'\b(\d+)(ST|ND|RD|TH)\b', r'\1', s.upper())
from pyproj import Transformer
FT = Transformer.from_crs(2263, 4326, always_xy=True).transform
SIGNS = collections.defaultdict(list)
for r in soda('nfid-uabd', where="borough='Brooklyn' AND sign_description like '%%SANITATION BROOM%%' AND on_street in(%s)" % ','.join("'%s'" % dot(n) for n in sorted({n[0] for n in NEW})), limit=50000):
    if r.get('record_type') == 'Current' and r.get('sign_x_coord'): SIGNS[r['on_street']].append((FT(float(r['sign_x_coord']), float(r['sign_y_coord'])), r))
words = lambda t: t[0] if len(t) == 1 else ', '.join(t[:-1]) + ' and ' + t[-1]
def hour(t):
    t = t.replace(' ', ''); return {'NOON': '12 PM', 'MIDNIGHT': '12 AM'}.get(t) or re.sub(r'(\d)(AM|PM)$', r'\1 \2', t)
def asp(st, line):   # the signs standing on this block
    got = collections.defaultdict(collections.Counter)
    for xy, r in SIGNS.get(dot(st), []):
        if pl(xy, line) > 16 or min(M(xy, line[0]), M(xy, line[-1])) < 5: continue
        d = re.sub(r'\(.*?\)|MOON.*?STARS', ' ', r['sign_description'].upper())
        h = re.search(r'(\d[\d:]*\s*(?:AM|PM)?|NOON|MIDNIGHT)\s*(?:-|TO)\s*(\d[\d:]*\s*(?:AM|PM)|NOON|MIDNIGHT)', d)
        if not h: continue
        h1, h2 = h[1], h[2]
        if re.fullmatch(r'[\d:]+\s*', h1): h1 = h1.strip() + h2[-2:]
        ex = re.search(r'EXCEPT (.*)', d); dd = [x for x in DN if x in d]
        if ex: dd = [x for x in DN if x not in ex[1]]
        if 'THRU' in d or not dd: continue
        got[r.get('side_of_street')][('%s, %s to %s' % (words([x.title() for x in dd]), hour(h1), hour(h2)), ', '.join(x[:3].title() for x in dd))] += 1
    N = {'N': 'North side', 'S': 'South side', 'E': 'East side', 'W': 'West side'}
    return [{'side': N[s], 'sched': k[0], 'days': k[1], 'susp': []} for s in 'NSEW' if s in got for k in [max(got[s], key=lambda k: (got[s][k] + 2 * (k[1].count(',') > 3), k))]]
if 'check' in sys.argv:   # the same reading of the signs, on blocks that already have cards
    c = collections.Counter()
    for s, b in OLD.items():
        if b['st'] in {n[0] for n in NEW}:
            mine = {(x['side'], x['sched']) for x in asp(b['st'], b['lines'][0] if b['lines'] else [[0, 0], [0, 0]])}; was = {(x['side'], x['sched']) for x in b['asp']}
            if mine or was: c[mine == was] += 1
            if mine != was: print(s, 'mine', sorted(mine), 'card', sorted(was))
    print(c)
RES = json.load(open('assets/blocks/extra-306.json'))['res']['eds']
sys.argv = sys.argv[:1]
src = open('scripts/blocks_ed2026.py').read().split('out = {}')[0]; ns = {'__file__': os.path.abspath('scripts/blocks_ed2026.py')}; exec(src, ns)
ENT = collections.defaultdict(dict)
for b in OLD.values():
    for e in b['ents']: ENT[e['k'].split('’s ')[1]][e['name'] + '|' + '|'.join(e['lines'])] = e
def ent(kind, pat):
    c = [e for k, e in ENT[kind].items() if re.search(pat, k)]; assert len(c) == 1, (kind, pat, [(e['name'], e['lines']) for e in ENT[kind].values()]); return c[0]
MAIL = {b['mail']['addr']: b['mail'] for b in OLD.values() if b.get('mail')}; SUB = {(t['name'], t['lat']): t for b in OLD.values() for t in sorted(b.get('subway') or [], key=lambda t: len(t['routes']))}
# same name, different stations: the older cards ran their lines together
APART = {('7 Av', 40.67705): ['B', 'Q'], ('7 Av', 40.666271): ['F', 'G'], ('Bergen St', 40.680829): ['2', '3'], ('Bergen St', 40.686145): ['F', 'G']}
FULL = {('4 Av-9 St', 40.670272): ['F', 'G', 'R'], ('4 Av-9 St', 40.670847): ['F', 'G', 'R'], ('Borough Hall', 40.692404): ['2', '3', '4', '5'], ('Atlantic Av-Barclays Ctr', 40.683666): ['2', '3', '4', '5', 'B', 'D', 'N', 'Q', 'R'], ('Atlantic Av-Barclays Ctr', 40.68446): ['2', '3', '4', '5', 'B', 'D', 'N', 'Q', 'R']}
SUB = {k: dict(t, routes=APART.get(k) or FULL.get(k) or t['routes']) for k, t in SUB.items()}
for D in (A, W):
    for b in D['blocks'].values():
        for t in b.get('subway') or []: t['routes'] = APART.get((t['name'], t['lat']), t['routes'])
DSEG = {}
new = {}
for st, fr, to, pid in NEW:
    R = [SEG[i] for i in pid]; line = []
    for r in R:
        c = [[round(x, 6), round(y, 6)] for x, y in r['the_geom']['coordinates'][0]]; line += c[1:] if line and c[0] == line[-1] else c
    nums = [int(r[k].split('-')[0]) for r in R for k in ('l_low_hn', 'l_high_hn', 'r_low_hn', 'r_high_hn') if re.match(r'\d+', r.get(k) or '')]; nums = [n for n in nums if n]
    L = sum(M(a, b) for a, b in zip(line, line[1:])); mid = [(line[0][0] + line[-1][0]) / 2, (line[0][1] + line[-1][1]) / 2]
    slug = '--'.join(map(slugify, (st, fr, to))); title = '%s between %s and %s' % (st, fr.replace(' & ', ' and '), to.split(' & ')[0])
    up = {'STREET': 'STREET', 'PLACE': 'PLACE'}; key = dot(st)
    lots = [(x, y, r) for x, y, r in LOTS if (r.get('address') or '').endswith(' ' + key) and re.match(r'\d+', r['address']) and nums and min(nums) <= int(re.match(r'\d+', r['address'])[0]) <= max(nums) and pl((x, y), line) < 150]
    if not lots: lots = [t for t in LOTS if pl(t[:2], line) < 45] or sorted(LOTS, key=lambda t: pl(t[:2], line))[:2]
    C = lambda f: [k for k, _ in collections.Counter(r[f] for _, _, r in lots if r.get(f)).most_common()]
    near = sorted(OLD.values(), key=lambda b: min((pl(((a[0] + z[0]) / 2, (a[1] + z[1]) / 2), line) for l in b['lines'] for a, z in [(l[0], l[-1])]), default=1e9))[:4]
    touch = [b for b in OLD.values() if any(M(p, q) < 12 for l in b['lines'] for p in (l[0], l[-1]) for q in (line[0], line[-1]))]
    sect = collections.Counter(s for b in touch for s in b['sector']); pct = C('policeprct')
    sect = [s for s, _ in sect.most_common() if s[:-1] in pct][:1] or [s for b in near for s in b['sector'] if s[:-1] in pct][:1]
    eds = ns['eds']([line]); con = collections.defaultdict(list)
    for e in eds:
        for c in RES.get(e) or []:
            for kind, pat in (('sd', r'State Senate (\d+)'), ('ad', r'Assembly (\d+)'), ('cg', r'Congress, NY-(\d+)')):
                m = re.match(pat, c[0])
                if m and m[1] not in con[kind]: con[kind].append(m[1])
        if str(int(e[:2])) not in con['ad']: con['ad'].append(str(int(e[:2])))
    assert con['sd'] and con['cg'], (slug, eds)
    ents = [ent('community board', '.'), ent('borough president', '.')] + [ent('council member', r'\|District %s(\||$)' % c) for c in C('council')] + [ent('assembly member', r'District %s\b' % c) for c in con['ad']] + [ent('state senator', r'District %s\b' % c) for c in con['sd']] + [ent('member of Congress', r'\b%s\b' % c) for c in con['cg']] + [ent('police precinct', r'^%s' % c) for c in pct] + [ent('school district', r'District %s\b' % c) for c in C('schooldist')]
    ords = {e['k']: i for i, e in enumerate(near[0]['ents'])}; ents.sort(key=lambda e: ords.get(e['k'], 99))
    hist = [h for h in C('histdist') if 'Historic District' in h]
    mail = min(MAIL.values(), key=lambda m: pl((m['lng'], m['lat']), line)); md = pl((mail['lng'], mail['lat']), line); mm = M((mail['lng'], mail['lat']), mid)
    sub = []
    for t in SUB.values(): d = M((t['lng'], t['lat']), mid); sub.append(dict(t, m=round(d), min=max(1, round(d / 84))))
    sub.sort(key=lambda t: (-len(t['routes']), t['m'])); keep = []
    for t in sub:
        if not any(k['name'] == t['name'] and M((k['lng'], k['lat']), (t['lng'], t['lat'])) < 300 for k in keep): keep.append(t)
    sub = keep; lb = near[0]['lib']
    def side(x, y):
        ew = {'West', 'East'} if st.split()[-1] == 'Avenue' or st.split()[0] in ('Court', 'Bond', 'Plaza', 'Henry', 'Hicks', 'Dwight') else {'North', 'South'}
        a, z = line[0], line[-1]; t = ((x - a[0]) * (z[0] - a[0]) * MX ** 2 + (y - a[1]) * (z[1] - a[1]) * MY ** 2) / (M(a, z) ** 2); return (('east' if x > a[0] + t * (z[0] - a[0]) else 'west') if 'West' in ew else ('north' if y > a[1] + t * (z[1] - a[1]) else 'south'))
    hs = []; fl = [q for q in LOTS if pl(q[:2], line) < 45]
    for h in hist:
        w = {side(x, y) for x, y, q in fl + lots if q.get('histdist') == h}
        hs.append('west side only' if st == 'Plaza Street West' else 'both sides' if len(w) != 1 else w.pop() + ' side only')
    b = {'title': title, 'st': st, 'from': fr, 'to': to, 'hn': 'House numbers %d to %d' % (min(nums), max(nums)) if nums else '', 'slug': slug, 'cd': 306, 'mid': [round(mid[1], 7), round(mid[0], 7)], 'lines': [line],
         'asp': asp(st, line), 'byday': [], 'dsny': [], 'eds': [], 'ballot26': [], 'ballot29': ['City Council District ' + ' and '.join('%s (%s)' % (c, ent('council member', r'\|District %s(\||$)' % c)['name']) for c in C('council'))] + near[0]['ballot29'][1:],
         'ents': ents, 'box': {**{k: mail[k] for k in ('addr', 'times', 'type')}, 'd': round(md), 'where': '%s, %d m away' % (mail['addr'], round(mm)), 'lat': mail['lat'], 'lng': mail['lng']}, 'zones': [z for z in C('zonedist1') if z != 'PARK'][:3], 'hist': hist, 'hist_side': hs,
         'precinct': [next(p for o in OLD.values() for p in o['precinct'] if re.match(c + r'\D', p)) for c in pct], 'sector': sect, 'school': C('schooldist'), 'cb6': {}, 'built': '2027-01-01', 'mail': dict(mail, m=round(mm)), 'lib': lb, 'subway': sorted(sub, key=lambda t: t['m'])[:len(near[0]['subway'])], 'added': 1}
    new[slug] = b
    print(slug, b['hn'], '| lots', len(lots), '| asp', [(x['side'][:5], x['sched']) for x in b['asp']], '| pct', b['precinct'], sect, 'sch', b['school'], 'cc', C('council'), dict(con), eds, b['zones'], hist, hs, '| box', b['box']['where'], '| lib', lb['name'], [y['lib']['name'] for y in near], '| sub', [(t['name'], t['min']) for t in b['subway'][:2]], 'adjacent', len(touch), {s for y in touch for s in y['sector']})
def like(D, e):   # the site's file and the app's word an official's entry differently: take the one this file already uses
    return next((o for b in D['blocks'].values() if not b.get('added') for o in b['ents'] if o['k'] == e['k'] and o['lines'][:2] == e['lines'][:2]), e)
for D in (A, W):
    for s in [s for s, b in D['blocks'].items() if b.get('added')]: del D['blocks'][s]
    have = {(s[0], tuple(map(tuple, s[1]))) for s in D['segs']}
    for b in new.values():
        k = (b['st'], tuple(map(tuple, b['lines'][0])))
        if k not in have: D['segs'].append([b['st'], b['lines'][0]])
    for s, b in new.items():
        b = dict(b); c = (b['mid'][1], b['mid'][0]); b['ents'] = [like(D, e) for e in b['ents']]; b['near'] = [i for i, g in enumerate(D['segs']) if min((M(c, p) for p in g[1]), default=1e9) < 240]; D['blocks'][s] = b
    N = {(b['st'], tuple(map(tuple, b['lines'][0]))) for b in new.values()}; idx = [i for i, g in enumerate(D['segs']) if (g[0], tuple(map(tuple, g[1]))) in N]
    for b in D['blocks'].values():
        if b.get('mid'): b['near'] += [i for i in idx if i not in b['near'] and min(M((b['mid'][1], b['mid'][0]), p) for p in D['segs'][i][1]) < 240]
if os.environ.get('WRITE'):
    with gzip.open(AP, 'wt', encoding='utf-8') as f: json.dump(A, f, ensure_ascii=False, separators=(',', ':'))
    json.dump(W, open(WB, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    # two of these were filed under Prospect Park (355)
    for p in ['assets/blocks/bk/355.json']:
        d = json.load(open(p, encoding='utf-8')); n = len(d['blocks'])
        for s in new: d['blocks'].pop(s, None)
        if len(d['blocks']) != n:
            with open(p, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
    bi = json.load(open('assets/blocks/bk-index.json'))
    for s, b in new.items(): bi['blocks'][s] = {'st': b['st'], 'from': b['from'], 'to': b['to'], 'cd': 306}
    json.dump(bi, open('assets/blocks/bk-index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    bx = json.load(open('assets/blocks/block-index.json'))
    for s, b in new.items(): bx['blocks'][s] = {'st': b['st'], 'from': b['from'], 'to': b['to'], 'segs': [next(i for i, g in enumerate(W['segs']) if g[1] == b['lines'][0])]}
    json.dump(bx, open('assets/blocks/block-index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    for p in ('assets/blocks/bk-geo.json', 'app/data/civic/blocks/bk-geo.json'):
        g = json.load(open(p)); g = [r for r in g if r[0] not in new]
        for s, b in new.items(): a, z = b['lines'][0][0], b['lines'][0][-1]; g.append([s, 306, a[1], a[0], z[1], z[0], b['st'], b['from'], b['to']][:len(g[0])])
        json.dump(g, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    for p in ('beyond', 'cb6', 'bk'):
        p = 'app/data/variants/%s/civic/blocks/addr-index.json' % p; g = [r for r in json.load(open(p)) if r[0] not in new]
        for s, b in new.items(): h = re.findall(r'\d+', b['hn'][13:]); g.append([s, 306, b['st'], h[0], h[1]] if h else [s, 306, b['st'], '', ''])
        json.dump(g, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    T = open('block/9th-street--4th-avenue--5th-avenue/index.html', encoding='utf-8').read()
    for s, b in new.items():
        h = T.replace('9th-street--4th-avenue--5th-avenue', s).replace('9th Street between 4th Avenue and 5th Avenue', b['title']).replace('9th Street <span>between 4th Avenue and 5th Avenue</span>', '%s <span>between %s and %s</span>' % (b['st'], b['from'], b['to']))
        os.makedirs('block/' + s, exist_ok=True); open('block/%s/index.html' % s, 'w', encoding='utf-8').write(h)
    print('wrote', len(new))
