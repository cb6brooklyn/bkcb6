#!/usr/bin/env python3
"""Crashes in each community district, for the Crashes card and the Crashes map topic on the board pages.

Every crash in NYPD's Motor Vehicle Collisions on NYC Open Data (h9gi-nx95) for this year so far and all of last year,
the same crash reports CrashCount counts and the same rows the apps' crash map is drawn from. Each crash is counted in
the community district its coordinates fall in (data/community-districts.geojson); a crash with no usable location is
counted in no district, and the number of those is written into every file so the page can say so.

Writes data/boardmap/crash-<cd>.json for the 59 boards:
  years    for each of the two years: crashes, people injured and killed, split by pedestrians, cyclists, people in
           vehicles and others, people injured month by month, the district's place among the 59 by people injured,
           the causes police recorded most often, and how many crashes citywide had no location
  deaths   every crash in the district in which someone was killed: where, when, who
  squares  this year's crashes in the district with someone hurt, counted in squares of about 400 meters
Then hands the same rows to scripts/crashcount_map.py, so the apps' crash map and these files never disagree.

Runs daily in .github/workflows/crash-count.yml. Usage: board_crashes.py [folder with saved rows-<year>.json]
"""
import datetime, json, os, subprocess, sys, tempfile, urllib.parse, urllib.request
from collections import defaultdict
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data/boardmap')
TOKEN = os.environ.get('SOCRATA_TOKEN', 'HvFoIfzodzpRML7a1104Ca2tM')
TODAY = datetime.date.today()
YEAR = TODAY.year
FIELDS = ('collision_id,crash_date,crash_time,on_street_name,cross_street_name,off_street_name,number_of_persons_injured,'
          'number_of_persons_killed,number_of_pedestrians_injured,number_of_pedestrians_killed,number_of_cyclist_injured,'
          'number_of_cyclist_killed,number_of_motorist_injured,number_of_motorist_killed,contributing_factor_vehicle_1,'
          'latitude,longitude')


def fetch(year):
    rows, off = [], 0
    while True:
        q = urllib.parse.urlencode({'$select': FIELDS,
                                    '$where': "crash_date >= '%d-01-01T00:00:00' AND crash_date < '%d-01-01T00:00:00'" % (year, year + 1),
                                    '$order': 'collision_id', '$limit': 50000, '$offset': off, '$$app_token': TOKEN})
        for attempt in range(4):
            try:
                b = json.load(urllib.request.urlopen('https://data.cityofnewyork.us/resource/h9gi-nx95.json?' + q, timeout=300))
                break
            except Exception as e:
                if attempt == 3: raise
                print('  retry', attempt + 1, e, file=sys.stderr)
        rows += b; off += len(b)
        if len(b) < 50000: return rows


def n(r, k): return int(float(r.get(k) or 0))


def street(r):
    on, cross, offs = [(r.get(k) or '').strip().title() for k in ('on_street_name', 'cross_street_name', 'off_street_name')]
    if on and cross: return '%s and %s' % (on, cross)
    return on or offs or cross or 'Street not recorded'


def cause(r):
    c = ' '.join((r.get('contributing_factor_vehicle_1') or '').split())
    if not c or c.lower() in ('unspecified', 'does not apply', '1', '80'): return ''      # no cause recorded
    return c[0].upper() + c[1:]


def who(k):
    parts = [('pedestrian', k['pk']), ('cyclist', k['ck']), ('person in a vehicle', k['mk'])]
    out = []
    for word, v in parts:
        if v: out.append('%d %s' % (v, word if v == 1 else ('people in vehicles' if word.startswith('person') else word + 's')))
    return ', '.join(out)


saved = sys.argv[1] if len(sys.argv) > 1 else None
rows = {}
for y in (YEAR, YEAR - 1):
    p = saved and os.path.join(saved, 'rows-%d.json' % y)
    rows[y] = json.load(open(p)) if p and os.path.exists(p) else fetch(y)
    print(y, len(rows[y]), 'crashes', file=sys.stderr)
    if p and not os.path.exists(p): json.dump(rows[y], open(p, 'w'))
if len(rows[YEAR]) < 1000 or len(rows[YEAR - 1]) < 50000:
    sys.exit('too few rows (%d this year, %d last year); files left as they were' % (len(rows[YEAR]), len(rows[YEAR - 1])))

cds = [f for f in json.load(open(os.path.join(ROOT, 'data/community-districts.geojson')))['features']]
geoms = [shape(f['geometry']) for f in cds]
tree = STRtree(geoms)
ids = [f['properties']['boro_cd'] for f in cds]
boards = sorted(c for c in ids if int(c[1:]) <= 18)

stats = {y: defaultdict(lambda: defaultdict(int)) for y in rows}
months = {y: defaultdict(lambda: [0] * 12) for y in rows}
causes = {y: defaultdict(lambda: defaultdict(int)) for y in rows}
deaths = {y: defaultdict(list) for y in rows}
squares = defaultdict(lambda: defaultdict(lambda: [0, 0, 0]))
noloc, last = {}, {}
for y, rs in rows.items():
    noloc[y] = 0
    last[y] = max(r['crash_date'][:10] for r in rs)
    for r in rs:
        k = {'c': 1, 'i': n(r, 'number_of_persons_injured'), 'k': n(r, 'number_of_persons_killed'),
             'pi': n(r, 'number_of_pedestrians_injured'), 'pk': n(r, 'number_of_pedestrians_killed'),
             'ci': n(r, 'number_of_cyclist_injured'), 'ck': n(r, 'number_of_cyclist_killed'),
             'mi': n(r, 'number_of_motorist_injured'), 'mk': n(r, 'number_of_motorist_killed')}
        try: lat, lon = float(r.get('latitude') or 0), float(r.get('longitude') or 0)
        except ValueError: lat = lon = 0
        if not (40.4 < lat < 41.0 and -74.3 < lon < -73.6):
            noloc[y] += 1; continue
        p, cd = Point(lon, lat), None
        for i in tree.query(p):
            if geoms[i].contains(p): cd = ids[i]; break
        if cd is None or int(cd[1:]) > 18: continue      # water, or a park, airport or other joint interest area
        s = stats[y][cd]
        for a, v in k.items(): s[a] += v
        months[y][cd][int(r['crash_date'][5:7]) - 1] += k['i']
        c = cause(r)
        if c: causes[y][cd][c] += 1
        if k['k']:
            d = datetime.date.fromisoformat(r['crash_date'][:10])
            deaths[y][cd].append([round(lon, 6), round(lat, 6), d.strftime('%b %-d, %Y'), r.get('crash_time', ''), street(r), k['k'], k['i'], who(k), r['crash_date'][:10]])
        if y == YEAR and (k['i'] or k['k']):
            cell = (round(round(lon / 0.005) * 0.005, 4), round(round(lat / 0.0036) * 0.0036, 4))
            q = squares[cd][cell]; q[0] += 1; q[1] += k['i']; q[2] += k['k']

rank = {y: {cd: i + 1 for i, cd in enumerate(sorted(boards, key=lambda c: -stats[y][c]['i']))} for y in rows}
os.makedirs(OUT, exist_ok=True)
for cd in boards:
    o = {'cd': cd, 'built': TODAY.isoformat(), 'source': 'NYPD Motor Vehicle Collisions, NYC Open Data (h9gi-nx95)', 'years': {}, 'deaths': {}, 'squares': []}
    for y in sorted(rows, reverse=True):
        s = stats[y][cd]
        oi, ok = s['i'] - s['pi'] - s['ci'] - s['mi'], s['k'] - s['pk'] - s['ck'] - s['mk']
        top = sorted(causes[y][cd].items(), key=lambda x: -x[1])
        o['years'][str(y)] = {'part': y == YEAR, 'to': last[y], 'crashes': s['c'], 'injured': s['i'], 'killed': s['k'],
                              'ped': [s['pi'], s['pk']], 'cyc': [s['ci'], s['ck']], 'veh': [s['mi'], s['mk']], 'other': [max(0, oi), max(0, ok)],
                              'months': months[y][cd], 'rank': rank[y][cd], 'of': len(boards),
                              'causes': [[c, v] for c, v in top[:3]], 'with_cause': sum(v for _, v in top),
                              'nolocation': noloc[y], 'citywide': len(rows[y])}
        o['deaths'][str(y)] = [d[:8] for d in sorted(deaths[y][cd], key=lambda d: d[8], reverse=True)]
    o['squares'] = [[x, yy, v[0], v[1], v[2]] for (x, yy), v in sorted(squares[cd].items())]
    json.dump(o, open(os.path.join(OUT, 'crash-%s.json' % cd), 'w'), separators=(',', ':'), ensure_ascii=False)
print('wrote', len(boards), 'files | this year through', last[YEAR], '| no location:', noloc[YEAR], 'of', len(rows[YEAR]), file=sys.stderr)

# the apps' crash map, from the same rows
with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as fh:
    json.dump(rows[YEAR], fh)
r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts/crashcount_map.py'), fh.name])
os.unlink(fh.name)
sys.exit(r.returncode)
