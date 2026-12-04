"""Homes lost to consolidation, one lot-by-lot map per historic district (extensions merged into their district).
Reads cb6lots/lots.json and writes homeslost/<slug>/index.html and lots.json."""
import json, os, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, 'cb6lots/lots.json')))
T = open(os.path.join(ROOT, 'cb6lots/index.html')).read()
i = T.find('var HDR=') + len('var HDR=')
HDR = json.JSONDecoder().raw_decode(T[i:])[0]

DIST = [('cobble-hill', 'Cobble Hill', [0, 3]), ('park-slope', 'Park Slope', [1, 4, 5]), ('carroll-gardens', 'Carroll Gardens', [2])]

jobs = collections.defaultdict(list)
for j in D['jobs']:
    if j[2] == 'Alteration' and j[6] < 0 and j[3] != 9:
        jobs[j[0]].append(j)

import re
def _ord(m):
    n = int(m.group(1)); s = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return f' {n}{s} '
def title(a):
    a = a.title().replace(' 1/2', ' ½')
    a = re.sub(r'\b(\d+)(St|Nd|Rd|Th)\b', lambda m: m.group(1) + m.group(2).lower(), a)
    return re.sub(r' (\d+) (?=(Street|Avenue|Place)\b)', _ord, a)

out = {}
for slug, name, idx in DIST:
    lots = []
    for l in D['lots']:
        if l[12] not in idx: continue
        done = sorted([[j[4], j[5], j[10][:10]] for j in jobs[l[1]] if j[3] == 5], key=lambda x: x[2])
        prog = [[j[4], j[5]] for j in jobs[l[1]] if j[3] < 5]
        lots.append([title(l[0]), l[1], l[11], done, prog[0] if prog else None, int(l[1][1:6])])
    polys = [HDR[k][2] for k in idx]
    lost = sum(b - a for l in lots for b, a, _ in l[3])
    nb = sum(1 for l in lots if l[3])
    before = sum(l[3][0][0] for l in lots if l[3]); after = sum(l[3][-1][1] for l in lots if l[3])
    np = sum(1 for l in lots if l[4] and not l[3])
    d = os.path.join(ROOT, 'homeslost', slug); os.makedirs(d, exist_ok=True)
    json.dump({'name': name, 'polys': polys, 'lots': lots}, open(os.path.join(d, 'lots.json'), 'w'), separators=(',', ':'))
    out[slug] = (name, lost, nb, before, after, np, len(lots))

TPL = open(os.path.join(ROOT, 'scripts', 'homes_lost_district.tpl.html')).read()
for slug, (name, lost, nb, before, after, np, nl) in out.items():
    h = (TPL.replace('{{NAME}}', name).replace('{{LOST}}', f'{lost:,}').replace('{{NB}}', f'{nb:,}')
         .replace('{{BEFORE}}', f'{before:,}').replace('{{AFTER}}', f'{after:,}').replace('{{NL}}', f'{nl:,}'))
    others = ' · '.join(f'<a href="/homeslost/{s}/">{v[0]}</a>' for s, v in out.items() if s != slug)
    h = h.replace('{{OTHERS}}', others)
    open(os.path.join(ROOT, 'homeslost', slug, 'index.html'), 'w').write(h)
    print(slug, name, 'lots', nl, 'lost', lost, 'buildings', nb, before, '->', after, 'in progress', np)
