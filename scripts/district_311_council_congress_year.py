#!/usr/bin/env python3
"""The current year's 311 for every City Council and congressional district, put into data/dashboards/_311.json the way
scripts/district_dashboards.py counts it (Council: the council district the City records on each request; Congress: each
request's mapped location inside the district). Only the current year is replaced. A district whose query fails keeps
the figure it had and is named in the output. Then run: python3 scripts/district_dashboards.py --skip-311-fetch"""
import importlib.util, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
TOKEN = 'HvFoIfzodzpRML7a1104Ca2tM'; Y = str(time.gmtime().tm_year)
spec = importlib.util.spec_from_file_location('bc', os.path.join(ROOT, 'build-cats.py'))
_bc = importlib.util.module_from_spec(spec); _a = sys.argv; sys.argv = ['x']; spec.loader.exec_module(_bc); sys.argv = _a
def soc(q, tries=5):
    url = 'https://data.cityofnewyork.us/resource/erm2-nwe9.json?' + urllib.parse.urlencode(dict(q, **{'$$app_token': TOKEN, '$limit': '50000'}))
    for i in range(tries):
        try: return json.load(urllib.request.urlopen(url, timeout=600))
        except Exception as e: print('  retry', i + 1, str(e)[:70], flush=True); time.sleep(15 * (i + 1))
    return None
def bucket(rows):
    out = {}
    for x in rows:
        c = _bc.categorize(x.get('ct')); out[c] = out.get(c, 0) + int(x['n'])
    if rows:
        top = max(rows, key=lambda x: int(x['n'])); out['_t'] = top['ct']; out['_tn'] = int(top['n'])
    return out
c = json.load(open('data/dashboards/_311.json')); failed = []
rows = soc({'$select': 'council_district as d,complaint_type as ct,count(1) as n', '$where': f"created_date>='{Y}-01-01T00:00:00'", '$group': 'd,ct'})
if rows is None: failed.append('council')
else:
    by = {}
    for x in rows:
        if x.get('d') and str(x['d']).strip().isdigit(): by.setdefault(str(int(x['d'])), []).append(x)
    for n, rs in by.items():
        k = f'council-{n}'; c.setdefault(k, {}).setdefault('cats', {})[Y] = bucket(rs); c[k].setdefault('years', {})[Y] = sum(int(x['n']) for x in rs)
    print('council districts', len(by), flush=True)
def one(a):
    n, wkt = a
    return n, soc({'$select': 'complaint_type as ct,count(1) as n', '$where': f"created_date>='{Y}-01-01T00:00:00' AND within_polygon(location,'{wkt}')", '$group': 'ct'})
with ThreadPoolExecutor(max_workers=3) as pool:
    for n, rs in pool.map(one, [(n, v['wkt']) for n, v in json.load(open('data/congress-311-polygons.json')).items()]):
        if rs is None: failed.append('congress-' + n); continue
        k = f'congress-{n}'; c.setdefault(k, {}).setdefault('cats', {})[Y] = bucket(rs); c[k].setdefault('years', {})[Y] = sum(int(x['n']) for x in rs)
        print('congress', n, c[k]['years'][Y], flush=True)
if not failed: c['_built'] = time.strftime('%Y-%m-%d')
json.dump(c, open('data/dashboards/_311.json', 'w'))
print('failed:', failed)
