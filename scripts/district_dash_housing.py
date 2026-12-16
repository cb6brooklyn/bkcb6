#!/usr/bin/env python3
"""Housing and historic districts for the district dashboards (assets/district-dash.js): data/dashboards/_housing.json.

One entry per district, keyed like the dashboards (council-39, assembly-52, senate-17, congress-10) and, for community
districts, cb-306. Nothing is estimated or apportioned.

  homes, lots, land use   PLUTO (data/district-landuse.json): each tax lot placed in a district by its own coordinates.
  built, lost, by year    NYC DCP Housing Database, project level (NYC Open Data br6q-ssj3), completed jobs by the year
                          completed, the way tools/build_housing_loss.py counts them:
                            built = new buildings + alterations that add homes
                            lost  = alterations that remove homes + demolitions
  under construction      the same file: jobs permitted or partly completed that add homes, not yet completed.
                          Each job is counted in the district its own coordinates fall in.
  historic districts      NYC Landmarks Preservation Commission historic district boundaries
                          (data/historic-districts.geojson) laid over each district's boundary; a historic district is
                          listed when at least 5% of it is inside, with the share inside.
Usage: python3 scripts/district_dash_housing.py [--cached]"""
import json, os, sys, time, urllib.parse, urllib.request
import numpy as np
from shapely.geometry import shape
from shapely import STRtree, points, make_valid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CACHE = '/tmp/hdb_jobs.json'
API = 'https://data.cityofnewyork.us/resource/br6q-ssj3.json?'
BORO = {'1': 'mn', '2': 'bx', '3': 'bk', '4': 'qn', '5': 'si'}


def get(params):
    for i in range(6):
        try:
            return json.load(urllib.request.urlopen(API + urllib.parse.urlencode(params), timeout=600))
        except Exception as e:
            print('  retry', i + 1, str(e)[:80], flush=True); time.sleep(15 * (i + 1))
    raise RuntimeError('housing database query failed')


# ---- every job in the housing database that changes the number of homes
if '--cached' in sys.argv and os.path.exists(CACHE) and 'boro' in json.load(open(CACHE))[0]:
    jobs = json.load(open(CACHE))
else:
    jobs, off = [], 0
    while True:
        page = get({'$select': 'job_number,job_type,job_status,compltyear,classanet,boro,the_geom', '$where': 'classanet != 0',
                    '$order': 'job_number', '$limit': 50000, '$offset': off})
        jobs += page; off += len(page)
        print('  jobs', len(jobs), flush=True)
        if len(page) < 50000: break
    json.dump(jobs, open(CACHE, 'w'))
version = (get({'$select': 'version', '$group': 'version'}) or [{}])[0].get('version', '')
placed = [j for j in jobs if (j.get('the_geom') or {}).get('coordinates')]
noxy = len(jobs) - len(placed)
xs = np.array([j['the_geom']['coordinates'][0] for j in placed]); ys = np.array([j['the_geom']['coordinates'][1] for j in placed])
tree = STRtree(points(xs, ys))
net = np.array([float(j['classanet']) for j in placed])
typ = np.array([j['job_type'] for j in placed]); stat = np.array([j['job_status'][:1] for j in placed])
yr = np.array([int(j['compltyear']) if j.get('compltyear') else 0 for j in placed])
NOW = time.gmtime().tm_year
YEARS = list(range(2010, NOW + 1))


def geom(g):
    g = shape(g)
    return g if g.is_valid else make_valid(g)


def load(path, prop, key):
    out = {}
    for f in json.load(open(path))['features']:
        out[key(f['properties'][prop])] = geom(f['geometry'])
    return out


D = {}
D.update(load('data/city-council-districts-wgs84.geojson', 'CounDist', lambda v: 'council-%d' % int(v)))
D.update(load('data/assembly-districts.geojson', 'ad', lambda v: 'assembly-%d' % int(v)))
D.update(load('data/state-senate-districts.geojson', 'st_sen_dist', lambda v: 'senate-%d' % int(v)))
D.update(load('data/congressional-districts.geojson', 'cong_dist', lambda v: 'congress-%d' % int(v)))
for f in json.load(open('data/community-districts.geojson'))['features']:
    cd = str(f['properties']['boro_cd'])
    if 1 <= int(cd[1:]) <= 18: D['cb-' + cd] = geom(f['geometry'])

LU = json.load(open('data/district-landuse.json'))
LABEL = LU['landuse_labels']
def lu_key(k):
    kind, n = k.split('-', 1)
    if kind == 'council': return 'cd' + n
    if kind == 'assembly': return 'ad' + n
    if kind == 'senate': return 'sd' + n
    if kind == 'congress': return 'ny' + n
    return 'cb%d' % int(n[1:]) if n[0] == '3' else 'cb-%s-%d' % (BORO[n[0]], int(n[1:]))     # Brooklyn's boards are cb1 to cb18 in that file

SITE = json.load(open('data/housing-loss.json'))
HD = [(f['properties'], geom(f['geometry'])) for f in json.load(open('data/historic-districts.geojson'))['features']]
hd_tree = STRtree([g for _, g in HD])

out = {}
for key, poly in sorted(D.items()):
    idx = tree.query(poly, predicate='intersects')
    n, t, s, y = net[idx], typ[idx], stat[idx], yr[idx]
    done = s == '5'
    built, lost = {}, {}
    for Y in YEARS:
        m = done & (y == Y)
        built[str(Y)] = int(n[m & (((t == 'New Building')) | ((t == 'Alteration') & (n > 0)))].sum())
        lost[str(Y)] = int(-n[m & (((t == 'Demolition')) | ((t == 'Alteration') & (n < 0)))].sum())
    under = ((s == '3') | (s == '4')) & (n > 0) & (t != 'Demolition')
    e = {'built': built, 'lost': lost, 'under': int(n[under].sum()), 'under_jobs': int(under.sum())}
    kind, num = key.split('-', 1)                 # Council and community districts: the City's own district on each job,
    site = SITE['cc'].get(str(int(num))) if kind == 'council' else SITE['cd'].get('%s-%02d' % (BORO[num[0]].upper(), int(num[1:]))) if kind == 'cb' else None
    if site:                                      # the same totals as bkcb6.app/bk/allhousing/ (tools/build_housing_loss.py)
        e['built'] = {str(Y): int(site.get('nb', {}).get(str(Y), 0)) + int(site.get('gain', {}).get(str(Y), 0)) for Y in YEARS}
        e['lost'] = {str(Y): abs(int(site.get('loss', {}).get(str(Y), 0))) + abs(int(site.get('demo', {}).get(str(Y), 0))) for Y in YEARS}
    lu = LU['d'].get(lu_key(key))
    if lu:
        e.update({'homes': lu['units'], 'lots': lu['lots'],
                  'lu': sorted([[LABEL.get(c, c), v.get('units', 0), v.get('area', 0), v.get('lots', 0)] for c, v in lu['lu'].items()], key=lambda r: -r[2])})
    hd = []
    for i in hd_tree.query(poly, predicate='intersects'):
        pr, g = HD[i]
        share = g.intersection(poly).area / g.area if g.area else 0
        if share < 0.05: continue
        hd.append({'n': pr['area_name'].replace('Historic Distric Extension', 'Historic District Extension'), 'lp': pr['lp_number'],
                   'y': (pr.get('desdate') or '')[:4], 'in': round(share * 100)})
    e['hd'] = sorted(hd, key=lambda h: h['n'])
    out[key] = e

# ---- each borough and the city as a whole: the same figures, as the City totals them
BN5 = {'1': ('MN', 'manhattan', 'Manhattan'), '2': ('BX', 'bronx', 'the Bronx'), '3': ('BK', 'brooklyn', 'Brooklyn'), '4': ('QN', 'queens', 'Queens'), '5': ('SI', 'statenisland', 'Staten Island')}
def from_site(site):
    return ({str(Y): int(site.get('nb', {}).get(str(Y), 0)) + int(site.get('gain', {}).get(str(Y), 0)) for Y in YEARS},
            {str(Y): abs(int(site.get('loss', {}).get(str(Y), 0))) + abs(int(site.get('demo', {}).get(str(Y), 0))) for Y in YEARS})
def under_of(rows):
    u = [float(j['classanet']) for j in rows if j['job_status'][:1] in ('3', '4') and float(j['classanet']) > 0 and j['job_type'] != 'Demolition']
    return int(sum(u)), len(u)
def hd_rows(code):
    return sorted([{'n': pr['area_name'].replace('Historic Distric Extension', 'Historic District Extension'), 'lp': pr['lp_number'], 'y': (pr.get('desdate') or '')[:4], 'in': 100}
                   for pr, g in HD if code is None or pr.get('borough') == code], key=lambda h: h['n'])
city_lu, city_homes, city_lots = {}, 0, 0
for b, (code, lukey, name) in BN5.items():
    lu = LU['d'][lukey]
    built, lost = from_site(SITE['boro'][code])
    u, uj = under_of([j for j in jobs if str(j.get('boro')) == b])
    out['boro-' + b] = {'name': name, 'built': built, 'lost': lost, 'under': u, 'under_jobs': uj, 'homes': lu['units'], 'lots': lu['lots'],
                        'lu': sorted([[LABEL.get(c, c), v.get('units', 0), v.get('area', 0), v.get('lots', 0)] for c, v in lu['lu'].items()], key=lambda r: -r[2]),
                        'hd': hd_rows(code)}
    city_homes += lu['units']; city_lots += lu['lots']
    for c, v in lu['lu'].items():
        a = city_lu.setdefault(c, [LABEL.get(c, c), 0, 0, 0]); a[1] += v.get('units', 0); a[2] += v.get('area', 0); a[3] += v.get('lots', 0)
built, lost = from_site(SITE['nyc'])
u, uj = under_of(jobs)
out['nyc'] = {'name': 'New York City', 'built': built, 'lost': lost, 'under': u, 'under_jobs': uj, 'homes': city_homes, 'lots': city_lots,
              'lu': sorted(city_lu.values(), key=lambda r: -r[2]), 'hd': hd_rows(None)}

doc = {'built': time.strftime('%Y-%m-%d', time.gmtime()), 'years': [str(Y) for Y in YEARS], 'partial_year': str(NOW),
       'hdb_version': version, 'jobs': len(jobs), 'jobs_without_coordinates': noxy,
       'src_homes': LU['source'],
       'src_jobs': 'NYC Department of City Planning Housing Database, project level (NYC Open Data br6q-ssj3)%s; completed jobs by year completed. Council and community districts use the district the City records on each job; Assembly, State Senate and Congress count each job in the district its coordinates fall in' % (', version ' + version if version else ''),
       'src_hd': 'NYC Landmarks Preservation Commission, historic district boundaries (NYC Open Data)',
       'd': out}
json.dump(doc, open('data/dashboards/_housing.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('districts', len(out), '| jobs', len(jobs), '| without coordinates', noxy, '| file', os.path.getsize('data/dashboards/_housing.json') // 1024, 'KB')

# ---- the 59 community board profile pages carry the same cards, after "The district in numbers"
import glob, re
BN = {'mn': '1', 'bx': '2', 'bk': '3', 'qn': '4', 'si': '5'}
done = 0
for f in sorted(glob.glob('cb-??-*.html')):
    m = re.fullmatch(r'cb-(mn|bx|bk|qn|si)-(\d+)\.html', f)
    if not m: continue
    key = 'cb-%s%02d' % (BN[m.group(1)], int(m.group(2)))
    s = open(f, encoding='utf-8').read()
    if '<!--homes-->' in s or '<!--/atlas-->' not in s or key not in out: continue
    block = ('<!--homes--><div id="sec-homes" style="max-width:1400px;margin:16px auto;padding:0 16px"><h2 style="font-family:\'DM Sans\',sans-serif;'
             'font-weight:800;color:#0d1b4b;font-size:1.25rem;margin:0 0 8px">Homes and historic districts</h2><div data-district-housing="%s"></div>'
             '<script src="/assets/district-dash.js?v=20261216" defer></script></div><!--/homes-->' % key)
    open(f, 'w', encoding='utf-8').write(s.replace('<!--/atlas-->', '<!--/atlas-->' + block, 1)); done += 1
print('board pages given the cards:', done)

# ---- the borough-wide and citywide officials' profiles carry the cards for their borough or the city
WHO = {'bpmanhattan': '1', 'bpbronx': '2', 'bpbrooklyn': '3', 'bpqueens': '4', 'bpstatenisland': '5',
       'dabragg': '1', 'daclark': '2', 'dagonzalez': '3', 'dakatz': '4', 'damcmahon': '5', 'mayor': 'nyc', 'publicadvocate': 'nyc', 'comptroller': 'nyc'}
done = 0
for slug, b in WHO.items():
    f = slug + '/index.html'
    if not os.path.exists(f): continue
    s = open(f, encoding='utf-8').read()
    if '<!--homes-->' in s or '<!--seathistory-->' not in s: continue
    key = 'nyc' if b == 'nyc' else 'boro-' + b
    block = ('<!--homes--><div class="sec" id="sec-homes"><h2>Homes and historic districts in %s</h2><div data-district-housing="%s"></div></div>'
             '<script src="/assets/district-dash.js?v=20261216" defer></script><!--/homes-->\n' % (out[key]['name'][0].upper() + out[key]['name'][1:] if key != 'boro-2' else 'the Bronx', key))
    open(f, 'w', encoding='utf-8').write(s.replace('<!--seathistory-->', block + '<!--seathistory-->', 1)); done += 1
print('borough-wide and citywide profiles given the cards:', done)

# ---- the apps: each official's record carries the same figures as a section of plain lines (the apps draw no charts)
OFF = 'app/data/civic/officials.json'
offs = json.load(open(OFF, encoding='utf-8'))
fmt = lambda n: format(int(n), ',')
n_app = 0
for o in offs:
    key = WHO.get(o['slug'])
    key = ('nyc' if key == 'nyc' else 'boro-' + key) if key else ('%s-%d' % (o['type'], int(o['district'])) if o.get('type') in ('council', 'assembly', 'senate', 'congress') and o.get('district') else None)
    e = out.get(key) if key else None
    if not e: continue
    B, L = sum(e['built'].values()), sum(e['lost'].values())
    peak = max(e['built'], key=lambda y: e['built'][y])
    where = e.get('name') or o['seat'].split('·')[-1].strip()
    lines = ['%s homes today.' % fmt(e['homes']),
             'Since 2010: %s homes built and %s homes lost.' % (fmt(B), fmt(L)),
             'Most built in one year: %s in %s.' % (fmt(e['built'][peak]), peak),
             '%s homes under construction, in %s permitted jobs not yet completed.' % (fmt(e['under']), fmt(e['under_jobs'])),
             ('Historic districts (%d): ' % len(e['hd']) + '; '.join('%s (%s)' % (h['n'], h['y']) for h in e['hd']) + '.') if e['hd'] else 'No historic district here.',
             'Sources: PLUTO 26v2; NYC Department of City Planning Housing Database%s; Landmarks Preservation Commission.' % (' ' + version if version else '')]
    sec = {'t': 'Homes and historic districts in %s' % where, 'p': lines}
    o['extra'] = [x for x in (o.get('extra') or []) if not str(x.get('t', '')).startswith('Homes and historic districts')] + [sec]
    n_app += 1
json.dump(offs, open(OFF, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print("officials given the figures in the apps' file:", n_app, 'of', len(offs))
