#!/usr/bin/env python3
"""Officials' profiles in the apps: their next events as cards (flyer, date, title, a button), not a calendar list.

An official's events are the rows of the apps' city calendar under their office's calendar key (the cal or type of
their Directory profile, as DistrictKit matches them). The next two, one per series (a monthly hearing shows once),
become "going" cards on that profile, each gone after its day. Cards this script made before are replaced; cards put
there by hand are kept. A profile with nothing coming up gets no card, and the official-profile screens no longer
carry the calendar section, so no profile opens on an empty calendar.

Run before the app pack is built. Rerunnable."""
import datetime, glob, json, os, re, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
TAG = 'ev-'   # ids of the cards this script owns
NEXT = 2

today = datetime.date.today().isoformat()
cal = json.load(open(P('app/data/civic/cal/calendar-city.json'), encoding='utf-8'))
events = sorted((e for e in cal['events'] if e.get('d', '') >= today), key=lambda e: (e['d'], e.get('t') or ''))

def series(label):
    return re.sub(r'[^a-z]+', ' ', label.lower()).strip()

def when(e):
    d = datetime.date.fromisoformat(e['d'])
    s = d.strftime('%A, %B ') + str(d.day)
    return s + (' · ' + e['t'] if e.get('t') else '')

pf = P('app/data/civic/orgs/orgs-profiles.json')
raw = open(pf, encoding='utf-8').read()
D = json.loads(raw)
made = 0
for p in D['profiles']:
    if not p.get('official'):
        continue
    keys = {k for k in (p.get('cal'), p.get('type')) if k}
    keep = [g for g in p.get('going') or [] if not str(g.get('id', '')).startswith(TAG)]
    new, seen = [], set()
    for e in events:
        if not (keys & {e.get('k'), e.get('ty')}) and e.get('k') not in keys:
            continue
        s = series(e['l'])
        if s in seen:
            continue
        seen.add(s)
        img = ''
        if e.get('f'):
            src = P('app/data/civic/cal/flyers', e['f'])
            if os.path.exists(src):
                img = e['f']
                dst = P('app/data/civic/orgs/going', img)
                if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(src):
                    shutil.copyfile(src, dst)
        text = e.get('desc') or ''
        if not text and e.get('loc'):
            text = e['loc']
        card = {'id': TAG + e['d'] + '-' + s.replace(' ', '-')[:40], 'img': img, 'kicker': when(e), 'title': e['l'],
                'text': text, 'until': e['d']}
        if e.get('h'):
            card['btns'] = [['Details', e['h'], 'hot']]
        new.append(card)
        if len(new) == NEXT:
            break
    if new or len(keep) != len(p.get('going') or []):
        p['going'] = new + keep
        made += len(new)
m = re.match(r'\{\n( +)', raw)
out = json.dumps(D, ensure_ascii=False, indent=len(m.group(1))) if m else json.dumps(D, ensure_ascii=False, separators=(',', ':') if '": ' not in raw[:200] else None)
open(pf, 'w', encoding='utf-8').write(out + ('\n' if raw.endswith('\n') else ''))

# The official profile: event cards first (they show only when there are some); no calendar section.
screens = 0
for f in sorted(glob.glob(P('app/data/civic/ui/*/screens.json'))):
    raw = open(f, encoding='utf-8').read()
    S = json.loads(raw)
    parts = (S.get('screens') or {}).get('official-profile')
    if not isinstance(parts, list):
        continue
    ids = [x.get('id') for x in parts]
    want = [x for x in parts if x.get('id') == 'directory-cards'] + [x for x in parts if x.get('id') not in ('profile-calendar-card', 'directory-cards')]
    if [x.get('id') for x in want] == ids:
        continue
    S['screens']['official-profile'] = want
    m = re.match(r'\{\n( +)', raw)
    out = json.dumps(S, ensure_ascii=False, indent=len(m.group(1))) if m else (json.dumps(S, ensure_ascii=False) if re.match(r'\{"[^"]*": ', raw) else json.dumps(S, ensure_ascii=False, separators=(',', ':')))
    open(f, 'w', encoding='utf-8').write(out + ('\n' if raw.endswith('\n') else ''))
    screens += 1
print('event cards:', made, '| official-profile screens changed:', screens)
