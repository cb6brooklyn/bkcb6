#!/usr/bin/env python3
"""The pack files for each board's own app (MNCB7 is the model): its screens (ui/<app>), its colors
(variants/<app>/civic/mapstyle.json) and its profile Home (civic/<app>/profile.json).

Screens are MNCB7's (app/data/civic/ui/mn7) with the board's name and neighborhoods in place of Manhattan CB7's;
colors are the board's own from its front door (/<slug>/data.json theme). Run after the MNCB7 files change.

  python3 scripts/build_board_apps.py            every board listed in BOARDS
  python3 scripts/build_board_apps.py 301 302    only those
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BORO = {'1': ('Manhattan', 'MN', 'mn'), '2': ('Bronx', 'BX', 'bx'), '3': ('Brooklyn', 'BK', 'bk'), '4': ('Queens', 'QN', 'qn'), '5': ('Staten Island', 'SI', 'si')}
# The board apps (every Brooklyn board but CB6, which is BKCB6, and Manhattan CB7), plus CB6's focus Home: the
# borough apps (BKCB, BK Borough President) can focus on any one of the 18 Brooklyn boards and draw its ui/bk<n> Home.
BOARDS = ['107'] + [f'3{n:02d}' for n in range(1, 19)] + ['501', '502', '503'] + [f'1{n:02d}' for n in range(1, 13) if n != 7] + [f'4{n:02d}' for n in range(1, 15)] + [f'2{n:02d}' for n in range(1, 13)]


# A historic district in each board, for the Landmarks explainer's example. Boards with none get the plain sentence.
HD_EXAMPLE = {'301': 'Places like the Greenpoint Historic District reflect', '302': 'Places like the Fort Greene Historic District reflect',
              '303': 'Places like the Stuyvesant Heights Historic District reflect', '304': 'Places like the Linden Street Historic District reflect',
              '306': 'Places like the Park Slope and Cobble Hill Historic Districts reflect', '307': 'Places like the Sunset Park North Historic District reflect',
              '308': 'Places like the Crown Heights North Historic District reflect', '309': 'Places like the Prospect Lefferts Gardens Historic District reflect',
              '310': "Places like the Bay Ridge Parkway - Doctors' Row Historic District reflect", '314': 'Places like the Ditmas Park Historic District reflect',
              '317': 'Places like the East 25th Street Historic District reflect'}
# CB6's Home hubs (ui/bk cb6home), given to every Brooklyn board's Home after its projects: land use, 311, sanitation, parks,
# schools, transportation, public safety, culture, government, stadiums, zoning stories. Each board's tools.json already
# points these lists at its own district.
HUBS = ['hub-useofland', 'hub-311', 'hub-sanitation', 'hub-parks', 'hub-education', 'hub-transport', 'hub-publicsafety',
        'hub-culture', 'hub-government', 'hub-stadium', 'hub-zoningstories']


DCP = json.load(open(os.path.join(ROOT, 'data/dcp-cd-profiles.json'))) if os.path.exists(os.path.join(ROOT, 'data/dcp-cd-profiles.json')) else {}


def app_of(cd):
    return BORO[cd[0]][2] + str(int(cd[1:]))


def hexmix(h, w, t):
    h = h.lstrip('#'); a = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(round(x * (1 - t) + w * t) for x in a)


def main(cds):
    mn = os.path.join(ROOT, 'app/data/civic/ui/mn7')
    for cd in cds:
        app = app_of(cd)
        boro, bc, bs = BORO[cd[0]]
        num = int(cd[1:])
        front = json.load(open(os.path.join(ROOT, f'{bs}cb{num}/data.json')))
        label, name = front['label'], front['board']['name']
        hoods = front['board'].get('hoods_text', '')
        th = front['theme']
        if cd != '107':
            web = (front['board'].get('office') or {}).get('weblabel', '')
            # The other boroughs that have a board with this number: the numbers start over in every borough.
            twins = [('the Bronx' if b == 'Bronx' else b) for b, n in (('Brooklyn', 18), ('Manhattan', 12), ('Queens', 14), ('Bronx', 12), ('Staten Island', 3)) if b != boro and num <= n]
            twin = (', '.join(twins[:-1]) + ' and ' + twins[-1]) if len(twins) > 1 else (twins[0] if twins else '')
            # What is written for Manhattan CB7 in ui/mn7, and what stands in its place for this board. Longest first.
            rep = [('Manhattan Community Board 7: the Upper West Side, Manhattan Valley and Lincoln Square, from West 59th Street to West 110th Street, between Central Park and the Hudson River.', f'{name}: {hoods}.'),
                   ('Manhattan Community Board 7: the Upper West Side, Manhattan Valley and Lincoln Square.', f'{name}: {hoods}.'),
                   ('Manhattan Community Board 7, the Upper West Side, Manhattan Valley and Lincoln Square, from 59th to 110th Street', f'{name}: {hoods}'),
                   ('Manhattan Community Board 7, the Upper West Side and Manhattan Valley, from 59th to 110th Street', f'{name}: {hoods}'),
                   ('Manhattan Community Board 7: the Upper West Side and Manhattan Valley, from 59th to 110th Street', f'{name}: {hoods}'),
                   (', so there is a CB7 in Brooklyn, Queens and the Bronx too.', f', so there is a CB{num} in {twin} too.' if twin else '.'),
                   (', so there is a CB7 in Brooklyn, Queens and the Bronx.', f', so there is a CB{num} in {twin}.' if twin else '.'),
                   ('Manhattan Community Board 7 (mcb7.org)', f'{name} ({web})' if web else name),
                   ('the Manhattan Borough President (manhattanbp.nyc.gov)', f'the {boro} Borough President'),
                   ('Places like the Upper West Side/Central Park West Historic District reflect', HD_EXAMPLE.get(cd, 'Historic districts reflect')),
                   ('Water flowing underground. The Hudson knows.', 'Water flowing underground. The Gowanus knows.' if cd == '306' else 'Water flowing underground.'),
                   ('cd=mn-7', f'cd={bs}-{num}'), ('parks/mn-7.html', f'parks/{bs}-{num}.html'), ('eduhub-mn.html', f'eduhub-{bs}.html'),
                   ('Who represents CB7', f'Who represents CB{num}'), ('Culture in CB7', f'Culture in CB{num}'),
                   ('civic/ui/mn7/', f'civic/ui/{app}/'), ('ivoted-mn', f'ivoted-bk{num}' if cd[0] == '3' and os.path.exists(os.path.join(ROOT, f'app/data/civic/icons/ivoted-bk{num}.png')) else f'ivoted-{bs}'), ('MN CB7', f'{bc} CB{num}'),
                   ('Manhattan Community Board 7', name), ('Manhattan CB7', f'{boro} CB{num}'), ('MNCB7', label),
                   ('with Manhattan and the city beside it', f"with {'the Bronx' if boro == 'Bronx' else boro} and the city beside it"),
                   ('or the Manhattan seal', f'or the {boro} seal'),
                   ('opened on board 107', f'opened on board {cd}')]
            # The parks hub's borough page and its large park, by borough. Staten Island has neither page.
            parks = {'1': ('Manhattan', 'manhattan', 'Central Park', 'central-park'), '2': ('The Bronx', 'bronx', 'Pelham Bay Park', 'pelham-bay-park'),
                     '3': ('Brooklyn', 'brooklyn', 'Prospect Park', 'prospect-park'), '4': ('Queens', 'queens', 'Flushing Meadows Corona Park', 'flushing-meadows-corona-park')}.get(cd[0])
            out = os.path.join(ROOT, f'app/data/civic/ui/{app}')
            os.makedirs(out, exist_ok=True)
            for f in sorted(os.listdir(mn)):
                s = open(os.path.join(mn, f), encoding='utf-8').read()
                d = json.loads(s)

                def walk(o):
                    if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
                    if isinstance(o, list): return [walk(v) for v in o]
                    if isinstance(o, str) and any(a in o for a, _ in rep):
                        for a, b in rep: o = o.replace(a, b)
                    return o
                d = walk(d)
                if f == 'tools.json':
                    hub = []
                    for it in d['lists'].get('hub-parks', []):
                        if 'parks/manhattan.html' in it.get('dest', ''):
                            if not parks: continue
                            it = dict(it, title=parks[0], dest=it['dest'].replace('parks/manhattan.html', f'parks/{parks[1]}.html'))
                        elif 'parks/central-park.html' in it.get('dest', ''):
                            if not parks: continue
                            it = dict(it, title=f'The large parks: {parks[2]}', dest=it['dest'].replace('parks/central-park.html', f'parks/{parks[3]}.html'))
                        hub.append(it)
                    d['lists']['hub-parks'] = hub
                if f == 'home.json':
                    # City Planning's community district profile: the top 3 pressing issues, the land use applications on a
                    # map (cdlanduse), and the figures the board's profile does not already show. After the board's meetings.
                    dp = (DCP.get('boards') or {}).get(cd)
                    if dp:
                        add = []
                        if dp.get('issues'):
                            add.append({'kind': 'node', 'id': 'dcp-needs', 'node': {'type': 'v', 'spacing': 6, 'pad': [14, 16], 'maxWidth': 'full', 'bg': 'white', 'corner': 18, 'border': '#e4e1d8', 'borderWidth': 1, 'top': 14,
                                'children': [{'type': 'text', 'text': 'STATEMENT OF COMMUNITY DISTRICT NEEDS', 'size': 11, 'mono': True, 'color': 'navy', 'tracking': 1.2},
                                             {'type': 'text', 'text': f'These are the top 3 pressing issues perceived and identified by {name} in the latest needs statement:', 'size': 14, 'color': 'ink'}]
                                + [{'type': 'text', 'text': '\u2022 ' + x, 'size': 15, 'weight': 'bold', 'color': 'ink'} for x in dp['issues']]
                                + [{'type': 'text', 'text': "From City Planning\u2019s community district profile", 'size': 11, 'color': 'muted', 'dest': dp['url']}]}})
                        add.append({'kind': 'web', 'id': 'dcp-landuse', 'content': f'cdlanduse/index.html?cd={cd}', 'height': 720})
                        lines = []
                        ar = dp.get('area') or {}
                        if ar.get('sqmi'): lines.append(f"Area: {round(ar['sqmi'], 1)} square miles ({round(ar['acres'] or 0):,} acres)")
                        for lab, v, bo, ci, u in dp.get('figures') or []:
                            if v is None: continue
                            fmt = (lambda x: f'{round(x)}') if u == 'min' else (lambda x: f'{round(x, 1)}%')
                            lines.append(f'{lab}: {fmt(v)}' + (f' (borough {fmt(bo)}, city {fmt(ci)})' if bo is not None and ci is not None else ''))
                        if dp.get('parks_served_pct') is not None: lines.append(f"Residents within walking distance of a park: {round(dp['parks_served_pct'], 1)}%")
                        f1 = (dp.get('flood') or {}).get('100') or {}; f5 = (dp.get('flood') or {}).get('500') or {}
                        if f1.get('pop') is not None: lines.append(f"In the 100-year floodplain: {round(f1['pop']):,} residents, {round(f1.get('resunits') or 0):,} homes. In the 500-year floodplain: {round(f5.get('pop') or 0):,} residents, {round(f5.get('resunits') or 0):,} homes")
                        fc = dp.get('facilities') or {}
                        fl = [f'{round(v):,} {k}' for k, v in (('parks', fc.get('parks')), ('libraries', fc.get('libraries')), ('public schools', fc.get('public_schools')), ('hospitals and clinics', fc.get('hospitals_clinics'))) if v is not None]
                        if fl: lines.append('Facilities: ' + ', '.join(fl))
                        if lines:
                            yr = str(dp.get('figures_year') or '').lstrip('Y').replace('-', ' to ')
                            add.append({'kind': 'node', 'id': 'dcp-figures', 'node': {'type': 'v', 'spacing': 6, 'pad': [14, 16], 'maxWidth': 'full', 'bg': 'white', 'corner': 18, 'border': '#e4e1d8', 'borderWidth': 1, 'top': 14,
                                'children': [{'type': 'text', 'text': "FROM CITY PLANNING\u2019S DISTRICT PROFILE", 'size': 11, 'mono': True, 'color': 'navy', 'tracking': 1.2}]
                                + [{'type': 'text', 'text': t, 'size': 14, 'color': 'ink'} for t in lines]
                                + [{'type': 'text', 'text': f'Figures from the American Community Survey {yr} as City Planning lists them', 'size': 11, 'color': 'muted', 'dest': dp['url']}]}})
                        for k in ('home', 'home@2', 'home@3'):
                            if k not in d: continue
                            d[k] = [x for x in d[k] if x.get('id') not in ('dcp-needs', 'dcp-landuse', 'dcp-figures')]
                            at = next((j + 1 for j, x in enumerate(d[k]) if x.get('id') in ('p-board', 'p-meetings')), len(d[k]))
                            for a in reversed(add): d[k].insert(at, dict(a))
                if f == 'home.json' and cd[0] == '3':
                    # Every Brooklyn board app carries the Borough President's community board application pill, under the next meeting.
                    bh = json.load(open(os.path.join(ROOT, 'app/data/civic/ui/beyond/home.json')))
                    pill = next(x for x in bh['home@3'] if x.get('id') == 'cb-apply')
                    for k in ('home', 'home@2', 'home@3'):
                        if k in d and not any(x.get('id') == 'cb-apply' for x in d[k]):
                            i = next((j + 1 for j, x in enumerate(d[k]) if x.get('id') == 'next-meeting'), 2)
                            d[k].insert(i, pill)
                    bkh = json.load(open(os.path.join(ROOT, 'app/data/civic/ui/bk/home.json')))
                    prof = next((x for x in bkh['home'] if isinstance(x, dict) and x.get('id') == 'bk-profile'), None)
                    if prof:   # the Brooklyn profile, right under the application pill
                        for k in ('home', 'home@2', 'home@3'):
                            if k in d and not any(x.get('id') == 'bk-profile' for x in d[k]):
                                i = next((j + 1 for j, x in enumerate(d[k]) if x.get('id') == 'cb-apply'), 2)
                                d[k].insert(i, dict(prof))
                    cb6home = {x.get('id'): x for x in json.load(open(os.path.join(ROOT, 'app/data/civic/ui/bk/home.json')))['cb6home']}
                    for k in ('home', 'home@2', 'home@3'):
                        if k not in d: continue
                        have = {x.get('id') for x in d[k]}
                        at = next((j + 1 for j, x in enumerate(d[k]) if x.get('id') == 'projects'), len(d[k]))
                        for h in HUBS:
                            if h in cb6home and h not in have:
                                d[k].insert(at, dict(cb6home[h])); at += 1
                s = json.dumps(d, indent=1, ensure_ascii=False)
                # MNCB7's colors written into its screens become this board's
                s = s.replace('#0c306c', th['deep']).replace('#2f7fd0', th['accent'])
                open(os.path.join(out, f), 'w', encoding='utf-8').write(s)
            # colors
            m = json.load(open(os.path.join(ROOT, 'app/data/variants/mn7/civic/mapstyle.json')))
            swap = {'#0c306c': th['deep'], '#0c549c': th['blue'], '#2f7fd0': th['accent'], '#f3f7fc': th['tint']}
            for k, v in list(m['colors'].items()):
                if isinstance(v, str) and v.lower()[:7] in swap: m['colors'][k] = swap[v.lower()[:7]] + v[7:]
            m['colors'].update({'theme.cb6Navy': th['blue'], 'theme.cb6NavyDeep': th['deep'], 'theme.cb6Orange': th['accent'], 'theme.cb6Paper': th['tint']})
            m['about'] = m['about'].replace('app/data/variants/mn7/civic/mapstyle.json', f'app/data/variants/{app}/civic/mapstyle.json').replace("Manhattan CB7's blue", f"{label}'s colors")
            vd = os.path.join(ROOT, f'app/data/variants/{app}/civic')
            os.makedirs(vd, exist_ok=True)
            json.dump(m, open(os.path.join(vd, 'mapstyle.json'), 'w'), indent=1, ensure_ascii=False)
        subprocess.run([sys.executable, os.path.join(ROOT, 'scripts/build_board_app_profile.py'), cd, app], check=True)
        print(cd, app, label)


if __name__ == '__main__':
    main(sys.argv[1:] or BOARDS)
