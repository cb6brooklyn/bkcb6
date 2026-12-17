#!/usr/bin/env python3
"""An elected official's district, the way a board's own app shows its board: app/data/civic/off-<slug>/profile.json.

The district in numbers (Census Bureau ACS where the district is a Census geography, 2020 Census population and race
otherwise), 311 by kind for every year with its rank among districts of the same kind, and homes built and lost.

  python3 scripts/build_official_app_profile.py sengounardes amcarroll cmhanif cmaviles cmrestler replander
"""
import glob, json, os, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATC = {'parking': '#c1121f', 'housing': '#2f5fa8', 'noise': '#e8a33d', 'streets': '#1f8a80', 'sanitation': '#5c9a3a', 'social': '#5f6b7a',
        'snow': '#7fd4e8', 'food': '#8e4ec6', 'graffiti': '#d9558f', 'trees': '#2f6b3f', 'other': '#a8a49c'}
CATL = {'noise': 'Noise', 'parking': 'Parking and vehicles', 'housing': 'Housing and buildings', 'streets': 'Streets and infrastructure',
        'sanitation': 'Sanitation', 'social': 'Social and police', 'snow': 'Snow and weather', 'food': 'Food and business',
        'graffiti': 'Graffiti', 'trees': 'Trees and parks', 'other': 'Other'}
PAL = ['#2f5fa8', '#e8a33d', '#1f8a80', '#8e4ec6', '#c1121f', '#5c9a3a', '#7fd4e8', '#d9558f', '#5f6b7a', '#2f6b3f', '#a8a49c']
KIND = {'senate': ('senate', 'sd', 'State Senate District'), 'assembly': ('assembly', 'ad', 'Assembly District'),
        'council': ('council', None, 'Council District'), 'congress': ('congress', 'cd', 'Congressional District')}
BORO = {'Brooklyn': 'b3', 'Manhattan': 'b1', 'Bronx': 'b2', 'Queens': 'b4', 'Staten Island': 'b5'}


def J(p):
    p = os.path.join(ROOT, p)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def total(d311, y):
    if d311.get('years', {}).get(y) is not None:
        return d311['years'][y]
    c = d311.get('cats', {}).get(y) or {}
    return sum(v for k, v in c.items() if not k.startswith('_')) or None


def main(slugs):
    offs = {o['slug']: o for o in J('app/data/civic/officials.json')}
    stats = (J('app/data/civic/stats.json') or {}).get('areas', {})
    housing = J('data/dashboards/_housing.json') or {}
    for slug in slugs:
        o = offs[slug]
        dash_kind, acs_prefix, label = KIND[o['type']]
        n = o['district']
        key = f'{dash_kind}-{n}'
        dash = J(f'data/dashboards/{key}.json') or {}
        code = f'{label} {n}'
        out = {'built': date.today().isoformat(), 'code': code, 'name': o['name']}

        # In numbers
        pop = (dash.get('population') or {})
        acs = stats.get(f'{acs_prefix}{n}') if acs_prefix else None
        boro = o.get('boro', '').split(' and ')[0].split(',')[0].strip() or 'Brooklyn'
        b, ci = stats.get(BORO.get(boro, 'b3'), {}), stats.get('nyc', {})
        hx = (housing.get('d') or {}).get(key) or {}
        numbers = {'boro': boro}
        if acs:
            numbers['trio'] = [[round(acs['pop']), 'Residents'], [round(acs['units']), 'Homes'], [f"{acs['renter_pct']:.1f}%", 'of households rent']]
            numbers['rows'] = [[lab, k, kind, acs.get(k), b.get(k), ci.get(k)] for lab, k, kind in (
                ('Median household income', 'median_income', 'usd'), ('Median rent paid', 'median_rent', 'usd'),
                ('Renters paying 30% or more of income in rent', 'rent_burden_pct', 'pct'), ('Below the poverty line', 'poverty_pct', 'pct'))
                if acs.get(k) is not None]
            numbers['acs'] = (J('app/data/civic/stats.json') or {}).get('acs', {}).get('source', '')
        else:
            trio = []
            if pop.get('pop'): trio.append([round(pop['pop']), 'Residents'])
            if hx.get('homes'): trio.append([round(hx['homes']), 'Homes'])
            numbers['trio'] = trio
            numbers['rows'] = []
        pies = []
        race = pop.get('race') or {}
        tot = sum(race.values())
        if tot:
            parts = sorted(race.items(), key=lambda kv: -kv[1])
            pies.append({'title': 'Race and ethnicity' + (', adults' if pop.get('race_of', '').startswith('residents 18') else ''),
                         'parts': [[l, round(v / tot * 100, 1), PAL[i % len(PAL)], f'{v / tot * 100:.1f}%'] for i, (l, v) in enumerate(parts)]})
        if acs and acs.get('renter_pct') is not None:
            r = acs['renter_pct']
            pies.append({'title': 'Rent or own', 'center': f'{round(r)}%', 'sub': 'rent', 'parts': [['Rent', r, PAL[0], f'{r:.1f}%'], ['Own', round(100 - r, 1), PAL[1], f'{100 - r:.1f}%']]})
        if pies: numbers['pies'] = pies
        numbers['src'] = ('Race and ethnicity: ' + (pop.get('pop_label') or '2020 Census') + '.' +
                          (' Homes, rent, income and poverty: U.S. Census Bureau, American Community Survey.' if acs else ' Homes: NYC Department of City Planning, PLUTO.'))
        if numbers.get('trio'): out['numbers'] = numbers

        # 311 by kind, every year, ranked among districts of the same kind
        d311 = dash.get('311') or {}
        if d311.get('cats'):
            peers = [J(os.path.relpath(f, ROOT)) for f in glob.glob(os.path.join(ROOT, f'data/dashboards/{dash_kind}-*.json'))]
            yrs = {}
            for y in sorted(d311['cats']):
                cats = d311['cats'][y]; t = total(d311, y)
                if not t: continue
                allv = sorted([v for v in (total((p or {}).get('311') or {}, y) for p in peers) if v], reverse=True)
                rows = sorted([[CATL.get(k, k), v, CATC.get(k, '#a8a49c')] for k, v in cats.items() if not k.startswith('_')], key=lambda r: -r[1])
                yrs[y] = {'total': t, 'place': allv.index(t) + 1 if t in allv else None, 'of': len(allv), 'top': cats.get('_t', ''), 'topn': cats.get('_tn'), 'cats': rows}
            out['s311'] = {'built': dash.get('311_built', ''), 'years': yrs, 'peer': label.lower() + 's'}

        # Homes built and lost
        if hx:
            lu = sorted([[r[0], r[1]] for r in (hx.get('lu') or []) if r[1] > 0], key=lambda r: -r[1])
            out['homes'] = {'built': hx.get('built', {}), 'lost': hx.get('lost', {}), 'under': hx.get('under'), 'part': housing.get('partial_year', ''), 'lu': lu}

        dst = os.path.join(ROOT, f'app/data/civic/off-{slug}/profile.json')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        json.dump(out, open(dst, 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
        print(slug, code, os.path.getsize(dst), 'bytes;', ', '.join(k for k in ('numbers', 's311', 'homes') if k in out),
              '| trio', out.get('numbers', {}).get('trio'), '| 311 2025', (out.get('s311', {}).get('years', {}).get('2025') or {}).get('total'),
              'rank', (out.get('s311', {}).get('years', {}).get('2025') or {}).get('place'), '/', (out.get('s311', {}).get('years', {}).get('2025') or {}).get('of'))


if __name__ == '__main__':
    main(sys.argv[1:] or ['sengounardes', 'amcarroll', 'cmhanif', 'cmaviles', 'cmrestler', 'replander'])
