#!/usr/bin/env python3
"""Which boroughs each City Council, Assembly, State Senate and congressional district reaches.

Reads app/data/civic/officials.json (each official's list of community districts)
and writes quilt/gov.json, which the government view of the Quilt (/quilt/?scope=gov)
uses to place a legislator under every borough the district touches.
Borough digits: 1 Manhattan, 2 Bronx, 3 Brooklyn, 4 Queens, 5 Staten Island.
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
o = json.load(open(os.path.join(ROOT, 'app/data/civic/officials.json'), encoding='utf-8'))
o = o if isinstance(o, list) else o['officials']
out = {'about': 'Boroughs each district reaches, from the community districts listed for the seat in app/data/civic/officials.json. 1 Manhattan, 2 Bronx, 3 Brooklyn, 4 Queens, 5 Staten Island.',
       'council': {}, 'assembly': {}, 'senate': {}, 'congress': {}}
for x in o:
    if x.get('type') in ('council', 'assembly', 'senate', 'congress'):
        r = ''.join(sorted({str(c['cd'])[0] for c in (x.get('cbs') or [])}))
        if r:
            out[x['type']][str(x['district'])] = r
json.dump(out, open(os.path.join(ROOT, 'quilt/gov.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('quilt/gov.json:', {k: len(v) for k, v in out.items() if k != 'about'})
