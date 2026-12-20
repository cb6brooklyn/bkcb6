#!/usr/bin/env python3
"""What City Planning's community district profiles (communityprofiles.planning.nyc.gov) carry for each of the 59 boards,
for the board profiles and the board apps:

  data/dcp-cd-profiles.json   per board: the top 3 pressing issues from the board's latest needs statement, and the
                              profile figures the board profiles do not already show (area, unemployment, bachelor's
                              degree, foreign born, limited English, commute, served by parks, the floodplains, the
                              facilities), each with City Planning's own data year
  data/board-landuse-apps.json  per board: the land use applications City Planning lists as Filed or In Public Review,
                              with their lots (from the Zoning Application Portal), for a map

Sources: planninglabs.carto.com table community_district_profiles_v202402 (the table the profiles page reads) and
zap-api-production.herokuapp.com (the API the profiles page reads). Every board is written or the run fails.

  python3 scripts/board_dcp_profiles.py              rebuild now
  python3 scripts/board_dcp_profiles.py --if-stale   only if not built today (the App pack job runs it)
"""
import json, os, sys, time, urllib.parse, urllib.request, datetime
from shapely.geometry import shape, Point, MultiPolygon

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZAP = 'https://zap-api-production.herokuapp.com'
LETTER = {'1': 'M', '2': 'X', '3': 'K', '4': 'Q', '5': 'R'}
STATUSES = ['Filed', 'In Public Review']


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'bkcb6.app board profiles'})
            return json.loads(urllib.request.urlopen(req, timeout=120).read())
        except Exception as e:
            if i == tries - 1: raise
            print('retry', i + 1, url[:90], e); time.sleep(10 * (i + 1))


def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None


def profiles():
    q = 'SELECT * FROM community_district_profiles_v202402'
    rows = get('https://planninglabs.carto.com/api/v2/sql?format=json&q=' + urllib.parse.quote(q))['rows']
    out = {}
    for r in rows:
        cd = str(r['borocd'])
        issues = [r.get(k) for k in ('son_issue_1', 'son_issue_2', 'son_issue_3') if (r.get(k) or '').strip()]
        f = lambda k: num(r.get(k))
        out[cd] = {
            'issues': issues, 'issues_year': r.get('v_cdneeds'),
            'area': {'acres': f('acres'), 'sqmi': f('area_sqmi')},
            # [label, district, borough, city, unit] for figures the board profiles do not already carry
            'figures': [
                ['Unemployment', f('unemployment'), f('unemployment_boro'), f('unemployment_nyc'), 'pct'],
                ["Adults with a bachelor's degree or more", f('pct_bach_deg'), f('pct_bach_deg_boro'), f('pct_bach_deg_nyc'), 'pct'],
                ['Limited English proficiency', f('lep_rate'), f('lep_rate_boro'), f('lep_rate_nyc'), 'pct'],
                ['Average commute, minutes', f('mean_commute'), f('mean_commute_boro'), f('mean_commute_nyc'), 'min'],
                ['Foreign born', f('pct_foreign_born'), None, None, 'pct'],
            ],
            'figures_year': r.get('v_acs'),
            'parks_served_pct': f('pct_served_parks'), 'parks_year': r.get('v_parks'),
            'flood': {
                '100': {'pop': f('fp_100_pop'), 'resunits': f('fp_100_resunits'), 'bldg': f('fp_100_bldg'), 'area': f('fp_100_area')},
                '500': {'pop': f('fp_500_pop'), 'resunits': f('fp_500_resunits'), 'bldg': f('fp_500_bldg'), 'area': f('fp_500_area')},
            },
            'facilities': {'parks': f('count_parks'), 'libraries': f('count_libraries'), 'public_schools': f('count_public_schools'),
                           'hospitals_clinics': f('count_hosp_clinic')},
            'facilities_year': (r.get('v_facdb') or '')[:10],
            'url': 'https://communityprofiles.planning.nyc.gov/' + {'1': 'manhattan', '2': 'bronx', '3': 'brooklyn', '4': 'queens', '5': 'staten-island'}[cd[0]] + '/' + str(int(cd[1:])),
        }
    if len(out) != 59:
        sys.exit('expected 59 boards from City Planning, got %d' % len(out))
    return out


def rnd(c):
    if isinstance(c, (int, float)): return round(c, 6)
    return [rnd(x) for x in c]


BOROS = {'1': 'Manhattan', '2': 'Bronx', '3': 'Brooklyn', '4': 'Queens', '5': 'Staten Island'}
LOGO_PREFIX = {'1': 'MN_', '2': 'BX_', '3': '', '4': 'QN_', '5': 'SI_'}
STEPS = [('filed', 'Land Use Application Filed'), ('cert', 'Application Reviewed at City Planning Commission Review Session'),
         ('cb', 'Community Board Review'), ('bp', 'Borough President Review'), ('cpc', 'City Planning Commission Review'),
         ('cpcvote', 'City Planning Commission Vote'), ('council', 'City Council Review')]


def steps(inc):
    ms = [x['attributes'] for x in inc if x['type'] == 'milestones']
    out = {}
    for key, nm in STEPS:
        hits = [m for m in ms if (m.get('display-name') or m.get('milestonename') or '') == nm]
        if not hits: continue
        if key == 'filed':
            done = sorted(h.get('dcp-actualenddate') or '' for h in hits if h.get('dcp-actualenddate'))
            out[key] = {'status': 'Completed' if done else hits[0].get('statuscode'), 'end': (done[0] if done else '')[:10], 'planned': ''}
            continue
        h = hits[-1]
        out[key] = {'status': h.get('statuscode') or '', 'end': (h.get('dcp-actualenddate') or '')[:10], 'planned': (h.get('dcp-plannedcompletiondate') or '')[:10]}
    return out


def recs(inc):
    out, seen = [], set()
    for x in inc:
        if x['type'] != 'dispositions': continue
        a = x['attributes']
        if (a.get('statuscode') or '') != 'Submitted': continue
        who = a.get('dcp-recommendationsubmittedby-value') or a.get('dcp-representing') or ''
        rec = a.get('dcp-communityboardrecommendation') or a.get('dcp-boroughpresidentrecommendation') or a.get('dcp-boroughboardrecommendation') or ''
        k = (who, rec, (a.get('dcp-dateofvote') or '')[:10])
        if k in seen or not rec: continue
        seen.add(k)
        out.append({'by': who, 'representing': a.get('dcp-representing') or '', 'rec': rec, 'date': (a.get('dcp-dateofvote') or '')[:10],
                    'for': a.get('dcp-votinginfavorrecommendation'), 'against': a.get('dcp-votingagainstrecommendation'),
                    'abstain': a.get('dcp-votingabstainingonrecommendation')})
    return out


COUNCIL = None


def council_of(shapes):
    global COUNCIL
    if COUNCIL is None:
        cg = json.load(open(os.path.join(ROOT, 'data/council-districts.geojson')))
        COUNCIL = [(f['properties']['cc'], shape(f['geometry'])) for f in cg['features']]
    if not shapes: return None
    try:
        g = MultiPolygon([p for mp in shapes for p in [shape({'type': 'MultiPolygon', 'coordinates': mp})] for p in p.geoms])
        c = g.representative_point()
    except Exception:
        return None
    for cc, poly in COUNCIL:
        if poly.contains(c): return cc
    return None


def landuse():
    roster = json.load(open(os.path.join(ROOT, 'data/officials-roster.json')))
    out = {}
    for b, L in LETTER.items():
        for n in range(1, {'1': 12, '2': 12, '3': 18, '4': 14, '5': 3}[b] + 1):
            cd = f'{b}{n:02d}'
            qs = f'community-districts[]={L}{n:02d}' + ''.join('&dcp_publicstatus[]=' + urllib.parse.quote(s) for s in STATUSES)
            items, page = [], 1
            while True:
                d = get(f'{ZAP}/projects?{qs}&page={page}')
                items += d.get('data', [])
                if page * d['meta'].get('pageTotal', 30) >= d['meta'].get('total', 0): break
                page += 1
            apps = []
            for x in items:
                a = x['attributes']
                full = get(f"{ZAP}/projects/{urllib.parse.quote(a['dcp-name'])}")
                det = full['data']['attributes']
                fc = det.get('bbl-featurecollection') or {}
                geoms = [rnd(f['geometry']['coordinates']) for f in fc.get('features', []) if f.get('geometry') and f['geometry']['type'] == 'MultiPolygon']
                inc = full.get('included', [])
                cc = council_of(geoms)
                cm = roster['council'].get(str(cc)) if cc else None
                bp = roster['bp'].get(BOROS[b]) or {}
                apps.append({'id': a['dcp-name'], 'name': a.get('dcp-projectname') or '', 'status': a.get('dcp-publicstatus'),
                             'applicant': (a.get('applicants') or '').split(';')[0].strip(), 'kind': a.get('dcp-ulurp-nonulurp') or '',
                             'brief': a.get('dcp-projectbrief') or '', 'last': (a.get('dcp-lastmilestonedate') or '')[:10],
                             'bbls': det.get('bbls') or [], 'shapes': geoms,
                             'url': 'https://zap.planning.nyc.gov/projects/' + a['dcp-name'],
                             'steps': steps(inc), 'recs': recs(inc),
                             'board': {'name': f'{BOROS[b]} Community Board {n}', 'logo': f'/elected/{LOGO_PREFIX[b]}CB{n}_540.png'},
                             'bp': {'name': bp.get('name', ''), 'logo': bp.get('icon', ''), 'borough': BOROS[b]},
                             'council': {'district': cc, 'name': (cm or {}).get('name', ''), 'logo': (cm or {}).get('icon', '')} if cc else None})
                time.sleep(0.3)
            apps.sort(key=lambda z: (z['status'] != 'In Public Review', z['last']), reverse=False)
            apps = sorted(apps, key=lambda z: z['last'], reverse=True)
            apps = [z for z in apps if z['status'] == 'In Public Review'] + [z for z in apps if z['status'] == 'Filed']
            out[cd] = apps
            print(cd, len(apps))
    return out


def main():
    today = datetime.date.today().isoformat()
    if '--if-stale' in sys.argv:
        try:
            if json.load(open(os.path.join(ROOT, 'data/board-landuse-apps.json'))).get('built') == today:
                print('already built today'); return
        except Exception:
            pass
    p = profiles()
    json.dump({'built': today, 'source': 'NYC Department of City Planning, Community District Profiles', 'boards': p},
              open(os.path.join(ROOT, 'data/dcp-cd-profiles.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    lu = landuse()
    json.dump({'built': today, 'source': 'NYC Department of City Planning, Zoning Application Portal', 'statuses': STATUSES, 'boards': lu},
              open(os.path.join(ROOT, 'data/board-landuse-apps.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print('profiles', len(p), 'boards; land use applications', sum(len(v) for v in lu.values()))


if __name__ == '__main__':
    main()
