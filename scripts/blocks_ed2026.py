#!/usr/bin/env python3
"""Which November 2026 election districts each block sits in: data/blocks-ed2026.json, {cd: {block slug: ["51033", ...]}}.
The block records' own "eds" were drawn on earlier lines; districts were renumbered and redrawn for 2026, so results must not be joined to them.
Lines: electionexplainer/map/eds.geojson (the 2026 districts). Each side of the street is sampled 14 m out from the centerline
along the block, so a street that divides two districts gets both. Most-covered district first. Needs shapely; run by hand when lines change."""
import glob, gzip, json, math, os, collections
from shapely.geometry import shape, Point
from shapely.strtree import STRtree
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = json.load(open(ROOT + '/electionexplainer/map/eds.geojson'))['features']
G = [shape(f['geometry']).buffer(0) for f in E]; ID = [f['properties']['id'] for f in E]; T = STRtree(G)
MY, MX = 111320.0, 84400.0
def at(x, y):
    p = Point(x, y)
    for i in T.query(p):
        if G[i].covers(p): return ID[i]
def near(x, y):
    i = T.nearest(Point(x, y)); g = G[i]
    return ID[i] if g.distance(Point(x, y)) * 90000 < 120 else None
def eds(lines):
    c = collections.Counter(); n = 0
    for ln in lines:
        for a, b in zip(ln, ln[1:]):
            dx, dy = (b[0] - a[0]) * MX, (b[1] - a[1]) * MY; L = math.hypot(dx, dy)
            if not L: continue
            k = max(1, int(L // 15)); ux, uy = -dy / L * 14, dx / L * 14
            for j in range(k):
                t = (j + .5) / k; x, y = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
                for s in (1, -1):
                    n += 1; e = at(x + s * ux / MX, y + s * uy / MY)
                    if e: c[e] += 1
    if not c and lines and lines[0]:
        m = lines[0][len(lines[0]) // 2]; e = near(m[0], m[1]); return [e] if e else []
    return [e for e, v in c.most_common() if v >= max(1, .12 * n)] or [c.most_common(1)[0][0]]
out = {}
for f in sorted(glob.glob(ROOT + '/app/data/civic/blocks/[1-5][0-9][0-9].json.gz')):
    b = json.loads(gzip.open(f).read())['blocks']; cd = os.path.basename(f)[:3]
    out[cd] = {s: eds(x.get('lines') or []) for s, x in b.items()}
json.dump(out, open(ROOT + '/data/blocks-ed2026.json', 'w'), separators=(',', ':'))
print('blocks', sum(map(len, out.values())), 'without a district', sum(1 for c in out.values() for v in c.values() if not v))
