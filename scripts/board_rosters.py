#!/usr/bin/env python3
"""Board members and committees for the board profiles: data/board-rosters.json, keyed by borough-and-district number
(306 = Brooklyn 6). Only what is on file is written; a board with no roster on file has no entry, and nothing is
filled in for it.

  Brooklyn 6    app/data/roster.txt (the board's members roster) and app/data/committees.json
  Manhattan 7   mncb7/data.json and scripts/board_fronts_hand.json (officers, members, public members and committees as
                listed on mcb7.org)
  the rest      scripts/board_rosters_found.json, one entry per board as each is read from its official source,
                with the source and the day it was read

Run from the repo root: python3 scripts/board_rosters.py
"""
import json, os, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
out = {}

# Brooklyn 6
txt = open('app/data/roster.txt', encoding='utf-8').read()
head = txt.strip().split('\n')[0]
asof = re.search(r'as of (.+)$', head)
members = []
for line in txt.split('\n'):
    m = re.match(r'\s*\d+\.\s*([^,]+),\s*(.+?)\s*$', line)
    if not m:
        continue
    last, first = m.group(1).strip(), re.sub(r'\s*-\s*[A-Za-z ]+$', '', m.group(2)).strip()   # "Eric- Chairperson" is Eric
    members.append(first + ' ' + last)
cj = json.load(open('app/data/committees.json', encoding='utf-8'))
comms = []
for c in cj['committees']:
    chairs = ', '.join(m['name'] + ' (' + m['role'] + ')' for m in c.get('members', []) if 'chair' in (m.get('role') or '').lower())
    meets = re.sub(r';?\s*the next meeting is.*$', '', c.get('meets') or '', flags=re.I).strip()
    if re.fullmatch(r'\d{1,2}(:\d\d)?\s*[AP]M', meets or ''):
        meets = ''          # a time with no day says nothing about when
    comms.append([c['name'], chairs, meets, c.get('page_url') or ''])
out['306'] = {'asof': asof.group(1) if asof else '', 'source': 'Brooklyn Community Board 6 members roster', 'url': cj.get('committees_url') or '',
              'members': members, 'committees': comms}

# Manhattan 7: the unlisted page's file has the officers and members together, as the board lists them
hand = json.load(open('scripts/board_fronts_hand.json', encoding='utf-8'))
h7 = hand.get('mncb7') or {}
d7 = json.load(open('mncb7/data.json', encoding='utf-8'))
if d7['board'].get('members'):
    cm = h7.get('committees') or d7.get('committees') or {}
    out['107'] = {'asof': 'December 14, 2026', 'source': 'mcb7.org', 'url': 'http://www.nyc.gov/mcb7',
                  'members': d7['board']['members'], 'public_members': d7['board'].get('public_members') or [],
                  'committees': [[c[0], c[1], c[2], ''] for c in (cm.get('standing') or [])] + [[c[0], c[1], c[2], ''] for c in (cm.get('task') or [])]}

# every other board, as its roster is read from an official source
fp = 'scripts/board_rosters_found.json'
if os.path.exists(fp):
    for cd, r in json.load(open(fp, encoding='utf-8')).items():
        if cd not in out and (r.get('members') or r.get('officers')):
            out[cd] = r

doc = {'built': datetime.date.today().isoformat(), 'boards': out}
json.dump(doc, open('data/board-rosters.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('boards with a roster:', len(out), {k: len(v['members']) for k, v in sorted(out.items())})
