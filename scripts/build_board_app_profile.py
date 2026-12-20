#!/usr/bin/env python3
"""One board's profile page (cb-<boro>-<n>.html) as one file for a board's own app.

Writes app/data/civic/<app>/profile.json from the same files the profile page reads, so the app's Home shows
what the page shows and works offline: the board's name, office and neighborhoods; the board in numbers with the
borough and city beside it and the circle graphs; 311 by kind for every year; crashes; homes built and lost;
the meetings from the board's own calendar; the officers, committees and members.

  python3 scripts/build_board_app_profile.py 107 mn7
"""
import json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo


def ny_today():
    """Today in New York, so a meeting is not dropped the evening it is held."""
    return datetime.now(ZoneInfo('America/New_York')).date()

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BORO = {'1': ('Manhattan', 'MN', 'manhattan-cbs', 'MANHATTAN', 'mn'), '2': ('Bronx', 'BX', 'bronx-cbs', 'BRONX', 'bx'),
        '3': ('Brooklyn', 'BK', 'brooklyn-cbs', 'BROOKLYN', 'bk'), '4': ('Queens', 'QN', 'queens-cbs', 'QUEENS', 'qn'),
        '5': ('Staten Island', 'SI', 'staten-island-cbs', 'STATEN ISLAND', 'si')}
CATC = {'parking': '#c1121f', 'housing': '#2f5fa8', 'noise': '#e8a33d', 'streets': '#1f8a80', 'sanitation': '#5c9a3a', 'social': '#5f6b7a',
        'snow': '#7fd4e8', 'food': '#8e4ec6', 'graffiti': '#d9558f', 'trees': '#2f6b3f', 'other': '#a8a49c'}
CATL = {'noise': 'Noise', 'parking': 'Parking and vehicles', 'housing': 'Housing and buildings', 'streets': 'Streets and infrastructure',
        'sanitation': 'Sanitation', 'social': 'Social and police', 'snow': 'Snow and weather', 'food': 'Food and business',
        'graffiti': 'Graffiti', 'trees': 'Trees and parks', 'other': 'Other'}
PAL = ['#2f5fa8', '#e8a33d', '#1f8a80', '#8e4ec6', '#c1121f', '#5c9a3a', '#7fd4e8', '#d9558f', '#5f6b7a', '#2f6b3f', '#a8a49c']


def load(p):
    p = os.path.join(ROOT, p)
    return json.load(open(p)) if os.path.exists(p) else None


def main(cd, app):
    bname, bcode, calfile, bupper, bslug = BORO[cd[0]]
    num = int(cd[1:])
    code = f'{bcode}CB{num}'
    front = load(f'{code.lower()}/data.json') or {}
    board = front.get('board', {})
    out = {'built': ny_today().isoformat(), 'cd': cd, 'code': code, 'name': board.get('name', f'{bname} Community Board {num}'),
           'hoods': board.get('hoods_text', ''), 'bounds': board.get('bounds_text', ''), 'office': board.get('office', {}),
           'logo': (front.get('logo') or '').split('/')[-1], 'profile': f'https://bkcb6.app/cb-{bslug}-{num}.html'}

    # In numbers: the board beside its borough and the city
    S = front.get('stats') or {}
    if S.get('cd'):
        c, b, ci = S['cd'], S.get('boro', {}), S.get('city', {})
        out['numbers'] = {
            'trio': [[round(c['pop']), 'Residents'], [round(c['units']), 'Homes'], [f"{c['renter_pct']:.1f}%", 'of households rent']],
            'rows': [[lab, k, kind, c.get(k), b.get(k), ci.get(k)] for lab, k, kind in (
                ('Median household income', 'median_income', 'usd'), ('Median rent paid', 'median_rent', 'usd'),
                ('Renters paying 30% or more of income in rent', 'rent_burden_pct', 'pct'), ('Below the poverty line', 'poverty_pct', 'pct'))
                if c.get(k) is not None],
            'boro': bname, 'acs': S.get('acs', '')}
    pies = []
    chp = (load('data/dashboards/_cd.json') or {}).get('cd', {}).get(cd)
    if chp:
        def pick(keys):
            return [[lab, round(chp[k], 1)] for lab, k in keys if chp.get(k) is not None]
        race = sorted(pick([('White', 'Race_White'), ('Latino', 'Race_Latino'), ('Black', 'Race_Black'), ('Asian', 'Race_Asian'), ('Other', 'Race_Other')]), key=lambda r: -r[1])
        age = pick([('Under 18', 'Age0to17'), ('18 to 24', 'Age18to24'), ('25 to 44', 'Age25to44'), ('45 to 64', 'Age45to64'), ('65 and over', 'Age65plus')])
        if race: pies.append({'title': 'Race and ethnicity', 'parts': [[l, v, PAL[i], f'{v:.1f}%'] for i, (l, v) in enumerate(race)]})
        if age: pies.append({'title': 'Age', 'parts': [[l, v, PAL[i], f'{v:.1f}%'] for i, (l, v) in enumerate(age)]})
    if S.get('cd', {}).get('renter_pct') is not None:
        r = S['cd']['renter_pct']
        pies.append({'title': 'Rent or own', 'center': f'{round(r)}%', 'sub': 'rent', 'parts': [['Rent', r, PAL[0], f'{r:.1f}%'], ['Own', round(100 - r, 1), PAL[1], f'{100 - r:.1f}%']]})
    mv = (front.get('e2025') or {}).get('mayor')
    if mv and mv.get('total_votes'):
        cand = [[k[:-6].capitalize(), mv[k]] for k in mv if k.endswith('_votes') and k != 'total_votes']
        named = sum(v for _, v in cand)
        if mv['total_votes'] > named: cand.append(['Others', mv['total_votes'] - named])
        VC = [PAL[0], PAL[1], PAL[4], PAL[8], PAL[10]]
        # The site's file holds the three leading candidates only, so the total is theirs: say so.
        pies.append({'title': 'Vote for mayor, 2025' + ('' if mv['total_votes'] > named else ': the top three'), 'center': f"{mv['total_votes']:,}", 'sub': 'votes',
                     'parts': [[n, v, VC[i] if i < len(VC) else PAL[10], f"{v / mv['total_votes'] * 100:.1f}%"] for i, (n, v) in enumerate(cand)]})
    if pies: out.setdefault('numbers', {})['pies'] = pies

    # 311 by kind, every year
    R, C = load('33159by5-rank.json'), load('33159by5-cats.json')
    key = f'{num:02d} {bupper}'
    if R and C:
        yrs = {}
        for y in sorted(R['years']):
            if R['years'][y].get(key) is None or not C['years'].get(y, {}).get(key): continue
            tot = R['years'][y][key]; cats = C['years'][y][key]
            allv = sorted(R['years'][y].values(), reverse=True)
            rows = sorted([[CATL.get(k, k), v, CATC.get(k, '#a8a49c')] for k, v in cats.items() if not k.startswith('_')], key=lambda r: -r[1])
            yrs[y] = {'total': tot, 'place': allv.index(tot) + 1, 'of': len(allv), 'top': cats.get('_t', ''), 'topn': cats.get('_tn'), 'cats': rows}
        out['s311'] = {'built': R.get('built', ''), 'years': yrs}

    # Crashes
    cr = load(f'data/boardmap/crash-{cd}.json')
    if cr:
        cr.pop('squares', None)
        out['crashes'] = cr

    # Homes built and lost
    hx = ((load('data/dashboards/_housing.json') or {}).get('d') or {}).get(f'cb-{cd}')
    if hx:
        hp = (load('data/dashboards/_housing.json') or {}).get('partial_year', '')
        lu = sorted([[r[0], r[1]] for r in (hx.get('lu') or []) if r[1] > 0], key=lambda r: -r[1])
        out['homes'] = {'built': hx.get('built', {}), 'lost': hx.get('lost', {}), 'under': hx.get('under'), 'part': hp, 'lu': lu}

    # Meetings from the board's own calendar
    cal = (load(f'data/civic-calendar/{calfile}.json') or {}).get('boards', {}).get(str(num))
    today = ny_today().isoformat()
    if cal:
        out['meetings'] = {'rule': cal.get('standing_rule', ''), 'events': [[e['date'], e.get('time', ''), e.get('label', ''), e.get('location', '')]
                                                                         for e in cal.get('events', []) if e.get('date', '') >= today]}
    # Officers, committees, members
    ros = (load('data/board-rosters.json') or {}).get('boards', {}).get(cd) or {}
    # Officers the board posts (beyond the chair and district manager already in people), in the order it lists them.
    people = list(board.get('people', []))
    have = {p[1] for p in people if len(p) > 1}
    people += [o for o in ros.get('officers', []) if o[1] not in have]
    out['board'] = {'people': people, 'members': ros.get('members') or board.get('members', []),
                    'committees': (front.get('committees') or {}).get('standing', []), 'asof': ros.get('asof', '')}

    dst = os.path.join(ROOT, f'app/data/civic/{app}/profile.json')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(out, open(dst, 'w'), separators=(',', ':'), ensure_ascii=False)
    print(dst, os.path.getsize(dst), 'bytes;', ', '.join(k for k in ('numbers', 's311', 'crashes', 'homes', 'meetings', 'board') if k in out))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '107', sys.argv[2] if len(sys.argv) > 2 else 'mn7')
