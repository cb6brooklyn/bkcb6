"""Homes lost to consolidation in CB6, block by block, with the historic districts (extensions merged) on one map.
Reads cb6lots/lots.json and cb6lots/index.html (block and district shapes); writes homeslost/blocks/data.json."""
import json, os, re, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, 'cb6lots/lots.json')))
T = open(os.path.join(ROOT, 'cb6lots/index.html')).read()
def grab(n):
    i = T.find('var ' + n + '=') + len('var ' + n + '=')
    return json.JSONDecoder().raw_decode(T[i:])[0]
BLK, HDR, CB = grab('BLK'), grab('HDR'), grab('CB')

DIST = [('cobble-hill', 'Cobble Hill', [0, 3]), ('park-slope', 'Park Slope', [1, 4, 5]), ('carroll-gardens', 'Carroll Gardens', [2])]
G = {k: s for s, _, ks in DIST for k in ks}

def _ord(m):
    n = int(m.group(1)); s = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return f' {n}{s} '
def title(a):
    a = a.title().replace(' 1/2', ' ½')
    a = re.sub(r'\b(\d+)(St|Nd|Rd|Th)\b', lambda m: m.group(1) + m.group(2).lower(), a)
    return re.sub(r' (\d+) (?=(Street|Avenue|Place)\b)', _ord, a)

def sent(s):
    s = re.sub(r'\s+', ' ', s or '').strip()
    if s and s.upper() == s:
        s = s.lower()
        s = re.sub(r'(^|[.!?]\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), s)
    return s
jobs = collections.defaultdict(list)
for j in D['jobs']:
    if j[2] == 'Alteration' and j[6] < 0 and j[3] != 9:
        jobs[j[0]].append(j)
lotby = {l[1]: l for l in D['lots']}

lots = []
for bbl, js in jobs.items():
    l = lotby.get(bbl)
    done = sorted([[j[4], j[5], j[10][:10]] for j in js if j[3] == 5], key=lambda x: x[2])
    prog = [[j[4], j[5]] for j in js if j[3] < 5]
    if not done and not prog: continue
    j0 = js[0]
    poly = l[11] if l else None
    pt = [l[9], l[10]] if l else [j0[12], j0[13]]
    d = G.get(l[12]) if l else None
    raw = l[0] if l else j0[1]
    lpc = ''
    for base in (title(raw).replace('½', '1/2'), raw):
        slug = re.sub(r'[^a-z0-9]+', '-', base.lower()).strip('-')
        for c in (slug, f'{slug}-block-{int(bbl[1:6])}-lot-{int(bbl[6:])}'):
            if not lpc and os.path.isdir(os.path.join(ROOT, 'lpc', c)): lpc = c
    jl = [[j[11], j[3], j[4], j[5], j[8][:10], j[9][:10], j[10][:10], sent(j[7])] for j in sorted(js, key=lambda j: j[8])]
    lots.append([title(raw), bbl, poly, done, prog[0] if prog else None, int(bbl[1:6]), d, pt, jl, lpc])

# block district: the district most of its lots are in
bd = collections.defaultdict(collections.Counter)
for l in D['lots']:
    bd[int(l[1][1:6])][G.get(l[12])] += 1
blocks = [[b[0], b[1], bd[b[0]].most_common(1)[0][0] if bd[b[0]] else None] for b in BLK]

data = {'CB': CB, 'dist': [[s, n, [HDR[k][2] for k in ks]] for s, n, ks in DIST], 'blocks': blocks, 'lots': lots}
os.makedirs(os.path.join(ROOT, 'homeslost/blocks'), exist_ok=True)
json.dump(data, open(os.path.join(ROOT, 'homeslost/blocks/data.json'), 'w'), separators=(',', ':'))

tot = collections.Counter(); nb = collections.Counter()
for l in lots:
    lost = sum(b - a for b, a, _ in l[3])
    if lost > 0:
        tot['all'] += lost; nb['all'] += 1
        if l[6]: tot[l[6]] += lost; nb[l[6]] += 1
print('blocks', len(blocks), 'lots', len(lots), dict(tot), dict(nb))
