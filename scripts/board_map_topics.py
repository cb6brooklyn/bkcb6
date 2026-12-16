#!/usr/bin/env python3
"""What each topic pill on a board's map draws, cut to the board (needs shapely).

The board map follows the app's Home map: Land use, Zoning, Sanitation, Voting sites, Getting around, Parks and
schools, Safety, then the district pills. Zoning, parks, subway, schools, historic districts and bike lanes are already
in each board's /<slug>/data.json; land use is the pre-drawn lot tiles. This script writes the rest, one file per
board, data/boardmap/cb-<borocd>.json, read only when a person taps a topic that needs it:

  office      the board office (the logo pin)
  polls       Election Day poll sites and early voting sites inside the district
  bus         local and Select Bus routes, cut to the district (express routes, which pass through on highways, are left off)
  libraries   public libraries, one pin per building
  precincts   police precincts, cut to the district
  firehouses  FDNY firehouses
  districts   the Council, Assembly, State Senate and congressional districts the board's own data lists
              (data.json reps, counted by election district), cut to the district, with who holds each seat

Collection days change from block to block, even inside one sanitation section, so Sanitation is drawn by block
and has a file of its own, data/boardmap/trash-<borocd>.json, read only when Sanitation is tapped:

  pat    the trash-day patterns found in the board, e.g. ["Tue","Thu","Sat"]
  lines  [pattern, street, recycling days, compost days, [[lng,lat],...]], one per run of blocks on one street that
         share every collection day (assets/blocks/<boro>/<cd>.json, the same record the block cards read)
  blocks, nodays   how many blocks the board has on file, and how many of them have no collection days on file

Run from the repo root:  python3 scripts/board_map_topics.py            (all 59)
                         python3 scripts/board_map_topics.py 107 306    (only those)
"""
import collections, json, pathlib, re, sys
from shapely.geometry import shape, mapping, Point, MultiLineString, LineString
from shapely.ops import linemerge, unary_union
from shapely.validation import make_valid

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'data/boardmap'
BORO = {1: 'mn', 2: 'bx', 3: 'bk', 4: 'qn', 5: 'si'}
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def load(p):
    return json.loads((ROOT / p).read_text(encoding='utf-8'))


def geom(g):
    s = shape(g)
    return s if s.is_valid else make_valid(s)


def polys(g):
    """Only the area parts of a geometry (an intersection can leave stray lines and points)."""
    if g.is_empty:
        return g
    if g.geom_type in ('Polygon', 'MultiPolygon'):
        return g
    parts = [p for p in getattr(g, 'geoms', []) if p.geom_type in ('Polygon', 'MultiPolygon')]
    out = None
    for p in parts:
        out = p if out is None else out.union(p)
    return out if out is not None else g.buffer(0)


def rnd(o):
    if isinstance(o, (list, tuple)):
        return [rnd(x) for x in o]
    if isinstance(o, float):
        return round(o, 5)
    return o


def cut(g, B, tol=0.00007):
    """g inside the board, lightly simplified; None when nothing of it is there."""
    i = polys(g.intersection(B))
    if i is None or i.is_empty:
        return None
    i = i.simplify(tol, preserve_topology=True)
    return None if i.is_empty else i


def label_point(g):
    big = max(getattr(g, 'geoms', [g]), key=lambda p: p.area)
    p = big.representative_point()
    return [round(p.y, 5), round(p.x, 5)]


def ordinal(n):
    n = int(n)
    return '%d%s' % (n, 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))


def main():
    want = set(sys.argv[1:])
    offices = load('app/data/civic/board-offices.json')['boards']
    sections = [(f['properties'], geom(f['geometry'])) for f in load('data/dsny-sections-lite.geojson')['features']]
    precincts = [(str(f['properties']['precinct']), geom(f['geometry'])) for f in load('data/police-precincts-lite.geojson')['features']]
    fire = load('data/fdny_firehouses.geojson')['features']
    libs = load('data/nyc_libraries.geojson')['features']
    layers = {
        'council': [(str(f['properties']['cc']), geom(f['geometry'])) for f in load('data/council-districts.geojson')['features']],
        'assembly': [(str(f['properties']['assembly_district']), geom(f['geometry'])) for f in load('data/state-assembly-districts.geojson')['features']],
        'senate': [(str(f['properties']['sd']), geom(f['geometry'])) for f in load('data/senate-districts.geojson')['features']],
        'congress': [(str(f['properties']['cong_dist']), geom(f['geometry'])) for f in load('data/congress-districts-simple.geojson')['features']],
    }
    # every poll site once, with where it is
    sites, early = {}, {}
    for ed, v in load('app/data/civic/ed-pollsites-nyc.json').items():
        for key, store in (('s', sites), ('e', early)):
            x = v.get(key)
            if not x or len(x) < 7:
                continue
            try:
                lat, lng = float(x[5]), float(x[6])
            except (TypeError, ValueError):
                continue
            store[(x[0], round(lat, 5), round(lng, 5))] = [round(lat, 5), round(lng, 5), x[0], x[2] or x[1]]

    OUT.mkdir(parents=True, exist_ok=True)
    report = collections.Counter()
    for b, top in ((1, 12), (2, 12), (3, 18), (4, 14), (5, 3)):
        for n in range(1, top + 1):
            cd = b * 100 + n
            if want and str(cd) not in want:
                continue
            slug = '%scb%d' % (BORO[b], n)
            front = load('%s/data.json' % slug)
            B = geom(front['boundary'])
            # the districts that represent the board, from its own data: {('council', '39'): ['Shahana Hanif', '/cmhanif/'], ...}
            seats = {}
            for group in front.get('reps', []):
                for it in group[1]:
                    m = re.match(r'(Council|Assembly|Senate) District (\d+)$|NY-(\d+)$', it.get('r', ''))
                    if m:
                        seats[('congress', m.group(3)) if m.group(3) else (m.group(1).lower(), m.group(2))] = [it.get('n', ''), it.get('h', '')]
            area = B.area
            doc = {'cd': str(cd), 'office': offices.get(str(cd))}

            # sanitation, by block: every block's street line, joined along the street where the days are the same
            blocks = load('assets/blocks/%s/%d.json' % (BORO[b], cd)).get('blocks', {})
            runs = collections.defaultdict(list)
            nodays = 0
            for v in blocks.values():
                byday = v.get('byday') or []
                sig = tuple(tuple(d[:3] for d, kinds in byday if kind in kinds) for kind in ('Trash', 'Recycling', 'Compost'))
                if not sig[0]:
                    nodays += 1
                    continue
                for ln in v.get('lines') or []:
                    if len(ln) > 1:
                        runs[(v.get('st') or '', sig)].append(ln)
            pats = [list(t) for t, _ in collections.Counter(k[1][0] for k in runs for _ in runs[k]).most_common()]
            tl = []
            for (st, sig), lns in sorted(runs.items()):
                m = linemerge(MultiLineString(lns))
                for part in (m.geoms if hasattr(m, 'geoms') else [m]):
                    tl.append([pats.index(list(sig[0])), st, ' '.join(sig[1]), ' '.join(sig[2]), rnd([list(c) for c in part.coords])])
            trash = {'cd': str(cd), 'pat': pats, 'blocks': len(blocks), 'nodays': nodays, 'lines': tl}
            tp = OUT / ('trash-%d.json' % cd)
            tp.write_text(json.dumps(trash, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
            report['trash bytes'] += tp.stat().st_size
            report['trash blocks'] += len(blocks)
            report['trash blocks with no days on file'] += nodays
            report['trash lines drawn'] += len(tl)
            report['trash most lines in one board'] = max(report['trash most lines in one board'], len(tl))

            inside = lambda lat, lng: B.contains(Point(lng, lat))
            doc['polls'] = sorted([v for v in sites.values() if inside(v[0], v[1])], key=lambda v: v[2])
            doc['early'] = sorted([v for v in early.values() if inside(v[0], v[1])], key=lambda v: v[2])

            # bus routes, cut to the district and a little past its edge
            T = load('app/data/civic/transport/cb-%s-%d.json' % (BORO[b], n))
            near = B.buffer(0.0012)
            bus = {}
            for r in T.get('bus', []):
                if re.match(r'(BM|BxM|QM|SIM|X)\d', r['p'][0]):
                    report['express routes left off'] += 1
                    continue
                ml = MultiLineString([ln for ln in r['l'] if len(ln) > 1]).intersection(near)
                if ml.is_empty:
                    continue
                e = bus.setdefault(r['p'][0], [r['p'][0], r['p'][2] if len(r['p']) > 2 else '', []])
                e[2].append(ml)
            # a route comes as hundreds of short pieces, often once for each direction: join them into as few lines as the route has
            for e in bus.values():
                m = unary_union(e[2])
                if m.geom_type != 'LineString':
                    m = linemerge(m)
                m = m.simplify(0.00006)
                e[2] = rnd([list(g.coords) for g in getattr(m, 'geoms', [m]) if g.geom_type == 'LineString' and len(g.coords) > 1])
                report['bus lines drawn'] += len(e[2])
            doc['bus'] = [bus[k] for k in sorted(bus) if bus[k][2]]

            here = [[round(f['geometry']['coordinates'][1], 5), round(f['geometry']['coordinates'][0], 5), f['properties']['name'], f['properties'].get('system') or '', f['properties'].get('address') or '']
                    for f in libs if f.get('geometry') and inside(f['geometry']['coordinates'][1], f['geometry']['coordinates'][0])]
            # divisions that share a building are one pin, under the building's own name
            byspot = collections.OrderedDict()
            for v in sorted(here, key=lambda v: (0 if re.search(r'Library', v[2]) else 1, len(v[4]), v[2])):
                byspot.setdefault((v[0], v[1]), v)
            rows = list(byspot.values())
            if cd == 306:
                # BKCB6's own library list (the apps' file) comes first; the citywide file adds any branch it does not name
                own = [[round(x['lat'], 5), round(x['lon'], 5), x['name'], 'BPL', x['address']] for x in load('app/data/civic/libraries.json')]
                stem = lambda nm: re.sub(r'\s+(Pop-Up\s+)?Library$', '', nm).strip().lower()
                rows = own + [v for v in rows if stem(v[2]) not in {stem(o[2]) for o in own}]
            doc['libraries'] = sorted(rows, key=lambda v: v[2])
            doc['firehouses'] = sorted([[round(f['geometry']['coordinates'][1], 5), round(f['geometry']['coordinates'][0], 5), f['properties']['name'], f['properties'].get('address') or '']
                                        for f in fire if inside(f['geometry']['coordinates'][1], f['geometry']['coordinates'][0])], key=lambda v: v[2])

            pcts = []
            for num, g in precincts:
                if not g.intersects(B):
                    continue
                c = cut(g, B)
                if c is None or c.area < 0.005 * area:
                    continue
                pcts.append({'n': num, 'l': ordinal(num) + ' Precinct', 'g': rnd(mapping(c)), 'c': label_point(c)})
            doc['precincts'] = sorted(pcts, key=lambda x: int(x['n']))

            dist = {}
            for key, feats in layers.items():
                rows = []
                for num, g in feats:
                    if (key, num) not in seats or not g.intersects(B):
                        continue
                    c = cut(g, B)
                    if c is None:
                        continue
                    rows.append({'n': num, 'who': seats[(key, num)][0], 'h': seats[(key, num)][1], 'g': rnd(mapping(c)), 'c': label_point(c)})
                dist[key] = sorted(rows, key=lambda x: int(x['n']))
                report['listed districts drawn'] += len(rows)
                report['listed districts with no shape'] += sum(1 for k in seats if k[0] == key) - len(rows)
            doc['districts'] = dist

            p = OUT / ('cb-%d.json' % cd)
            p.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
            report['files'] += 1
            report['bytes'] += p.stat().st_size
            for k in ('polls', 'early', 'bus', 'libraries', 'firehouses', 'precincts'):
                report[k] += len(doc[k])
                if not doc[k]:
                    report['boards with no ' + k] += 1
            for k in dist:
                if not dist[k]:
                    report['boards with no ' + k] += 1
            if not doc['office']:
                report['boards with no office'] += 1
    for k in sorted(report):
        print(k, report[k])


if __name__ == '__main__':
    sys.exit(main())
