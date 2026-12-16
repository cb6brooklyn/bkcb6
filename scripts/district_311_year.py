#!/usr/bin/env python3
"""311 for every State Assembly and State Senate district for the current year, counted the way the earlier years in
data/<assembly|senate>-311-rank.json and -cats.json were: every request whose mapped location falls inside the
district (within_polygon on data/<chamber>-311-polygons.json), grouped by complaint type and put into the kinds used
across bkcb6.app (build-cats.py). Only the current year is asked for and replaced; a district whose query fails keeps
the figure it had, and the file says which districts those were. Then run scripts/district_dashboards.py.
Usage: python3 scripts/district_311_year.py [assembly] [senate]"""
import importlib.util, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
TOKEN = os.environ.get('SODA_APP_TOKEN', 'HvFoIfzodzpRML7a1104Ca2tM')
YEAR = str(time.gmtime().tm_year)
spec = importlib.util.spec_from_file_location('bc', os.path.join(ROOT, 'build-cats.py'))
_bc = importlib.util.module_from_spec(spec); _argv = sys.argv; sys.argv = ['x']; spec.loader.exec_module(_bc); sys.argv = _argv

def ask(wkt, tries=5):
    q = {'$select': 'complaint_type as ct,count(1) as n', '$where': f"created_date>='{YEAR}-01-01T00:00:00' AND within_polygon(location,'{wkt}')",
         '$group': 'ct', '$limit': '50000', '$$app_token': TOKEN}
    data = urllib.parse.urlencode(q).encode()
    for i in range(tries):
        try:
            # the polygon is long, so the query goes in the body
            req = urllib.request.Request('https://data.cityofnewyork.us/resource/erm2-nwe9.json?' + urllib.parse.urlencode(q))
            return json.load(urllib.request.urlopen(req, timeout=600))
        except Exception as e:
            print('   retry', i + 1, str(e)[:90], flush=True); time.sleep(20 * (i + 1))
    return None

def one(args):
    ch, n, wkt = args
    rows = ask(wkt)
    if rows is None:
        return ch, n, None
    out = {}
    for x in rows:
        c = _bc.categorize(x.get('ct')); out[c] = out.get(c, 0) + int(x['n'])
    if rows:
        top = max(rows, key=lambda x: int(x['n'])); out['_t'] = top['ct']; out['_tn'] = int(top['n'])
    print(ch, n, sum(v for k, v in out.items() if k[0] != '_'), flush=True)
    return ch, n, out

for ch in [a for a in sys.argv[1:] if a in ('assembly', 'senate')] or ['assembly', 'senate']:
    polys = json.load(open(f'data/{ch}-311-polygons.json'))
    rank = json.load(open(f'data/{ch}-311-rank.json')); cats = json.load(open(f'data/{ch}-311-cats.json'))
    with ThreadPoolExecutor(max_workers=3) as pool:
        res = list(pool.map(one, [(ch, n, v['wkt']) for n, v in polys.items()]))
    failed = [n for _, n, o in res if o is None]
    for _, n, o in res:
        if o is None:
            continue
        cats['years'].setdefault(YEAR, {})[n] = o
        rank['years'].setdefault(YEAR, {})[n] = sum(v for k, v in o.items() if k[0] != '_')
    today = time.strftime('%Y-%m-%d')
    for d in (rank, cats):
        d['built'] = today
        if failed: d['not_refreshed'] = {YEAR: sorted(failed, key=int)}
        else: d.pop('not_refreshed', None)
    json.dump(rank, open(f'data/{ch}-311-rank.json', 'w'), separators=(',', ':'))
    json.dump(cats, open(f'data/{ch}-311-cats.json', 'w'), separators=(',', ':'))
    print(ch, 'done:', len(res) - len(failed), 'districts refreshed,', len(failed), 'failed', failed, flush=True)
