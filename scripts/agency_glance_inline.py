#!/usr/bin/env python3
"""Every agency profile says what the agency does in the page itself, right under its name.

The words are the guide lines in profiles/glance.json ("What this agency does", "You may need to know this if").
They used to be drawn by /assets/glance.js, which the site bar loads only on a page opened on its own: inside the
apps, inside a frame (the Quilt's card) or on an ?embed= page the profile opened with only its leader and the map
of its headquarters block. This writes the same card into each page, so it is there wherever the page is shown;
glance.js sees it and adds nothing. The map of the headquarters block starts folded shut, under what the agency
does (profile-map.js draws the map when the fold is opened).

Run after scripts/agency_profiles.py or scripts/profile_glance.py. Safe to run again: the card sits between markers.
"""
import glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
G = json.load(open(P('profiles/glance.json'), encoding='utf-8'))
# where the guide has no lines for a page, the agency directory's own words for that agency (data/guide/agency-directory.json)
DIR = {e['h'].rstrip('/'): e for e in json.load(open(P('data/guide/agency-directory.json'), encoding='utf-8'))['entries'] if e.get('h')}
def from_directory(*paths):
    for h in paths:
        e = DIR.get(h.rstrip('/'))
        if e and e.get('r'): return [['What this agency does', e['r']]] + ([['You may need to know this if', e['w']]] if e.get('w') else [])
    return None
# the look of the card, the same as assets/glance.js
CSS = ('#glance{margin:14px 0 16px;border:2px solid #0d1b4b;border-left:8px solid #f47920;border-radius:12px;background:#fff;padding:12px 14px;font-family:"DM Sans",-apple-system,system-ui,sans-serif;box-shadow:0 3px 12px rgba(13,27,75,.12);text-align:left}'
       '#glance .gr+.gr{margin-top:10px;padding-top:10px;border-top:1px solid #e5e2db}'
       '#glance .gl{font-family:"DM Mono",ui-monospace,monospace;font-size:.68rem;letter-spacing:.09em;text-transform:uppercase;color:#c2410c;font-weight:500;margin-bottom:3px}'
       '#glance .gv{font-size:1.02rem;line-height:1.45;font-weight:700;color:#0d1b4b}')
esc = lambda s: str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def card(rows):
    return ('<!--glance--><style>%s</style>\n  <div id="glance">%s</div><!--/glance-->'
            % (CSS, ''.join('<div class="gr"><div class="gl">%s</div><div class="gv">%s</div></div>' % (esc(a), esc(b)) for a, b in rows)))

pages = carded = folded = nowords = changed = 0
todo = []
for f in sorted(glob.glob(P('agencies/*/index.html')) + glob.glob(P('agencies/nys/*/index.html'))):
    rel = os.path.relpath(os.path.dirname(f), ROOT)
    s = open(f, encoding='utf-8').read()
    if rel == 'agencies/nys': continue                      # the State list
    if 'http-equiv="refresh"' in s or 'location.replace(' in s[:3000] or '<h1>' not in s:
        # an agency whose profile lives at its own address (/nyc-dot/, /nyc-dep/ ...): that page gets the same
        m = re.search(r'url=(/[\w\-]+/?)["\'> ]', s) or re.search(r"location\.replace\(['\"](/[\w\-]+/?)['\"]", s)
        if m and os.path.isfile(P(m.group(1).strip('/'), 'index.html')): todo.append((P(m.group(1).strip('/'), 'index.html'), '/' + rel))
        continue
    todo.append((f, '/' + rel))
for f, listed in todo:
    rel = os.path.relpath(os.path.dirname(f), ROOT)
    s = open(f, encoding='utf-8').read()
    if '<div class="phead">' not in s: continue
    pages += 1
    t = re.sub(r'\s*<!--glance-->.*?<!--/glance-->', '', s, flags=re.S)
    rows = G.get('/' + rel + '/') or G.get('/' + rel) or from_directory('/' + rel, listed)
    if rows:
        t, n = re.subn(r'(<div class="phead">.*?</span>\s*</div>)', lambda m: m.group(1) + '\n\n  ' + card(rows), t, count=1, flags=re.S)
        assert n == 1, rel
        carded += 1
    else:
        nowords += 1
    t, n = re.subn(r'<details class="mapwrap" open>', '<details class="mapwrap">', t)
    if '<details class="mapwrap">' in t: folded += 1
    if t != s:
        open(f, 'w', encoding='utf-8').write(t); changed += 1
print('agency profiles:', pages, '| say what they do in the page:', carded, '| no guide lines on file:', nowords,
      '| headquarters map folded shut:', folded, '| files changed this run:', changed)
