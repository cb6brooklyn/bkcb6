#!/usr/bin/env python3
"""Puts each community board's chair, district manager, website, office address, phone and email, as verified in
scripts/board_fronts_listing.json (the city's community board listing and each board's own site) and
scripts/board_fronts_hand.json, onto every place the site and the apps show them:

  app/data/civic/boards.json                    chair, dm, website
  app/data/civic/gov.json                       people.cbStaff
  app/data/civic/orgs/orgs-profiles.json        each board's Directory profile (Chair, District manager, website)
  app/data/civic/orgchart/orgchart.html, govhub.html, mydistricts.html   the org chart's board cards and its list
  cbmap.html                                    the board map's list
  cb-<boro>-<n>.html, bk/cb-bk-<n>.html         the board profile pages
  bkcball18/board/<cd>.html                     the BKCB web app's board pages
  assets/blocks/<boro>/<cd>.json                the "This block's community board" card on every block card

A row in "people" in board_fronts_hand.json can carry a first and a last day ([role, name, note, from, until]); the
chair in effect on the day the script runs is the one written, so a change of chair lands on its date when the
script is run that day (scripts/dated_changes.py runs it).

Rerunnable. Usage: python3 scripts/update_board_leadership.py [--asof YYYY-MM-DD] [--check]"""
import datetime, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
ARGS = sys.argv[1:]
CHECK = '--check' in ARGS
ASOF = ARGS[ARGS.index('--asof') + 1] if '--asof' in ARGS else (
    datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=5)).strftime('%Y-%m-%d')
L = json.load(open('scripts/board_fronts_listing.json', encoding='utf-8'))
HAND = json.load(open('scripts/board_fronts_hand.json', encoding='utf-8'))
BO = {'mn': '1', 'bx': '2', 'bk': '3', 'qn': '4', 'si': '5'}
CODE = {v: k for k, v in BO.items()}
changed = {}


def read(p):
    with open(p, encoding='utf-8') as fh:
        return fh.read()


def write(p, new, old):
    if new != old:
        changed[p] = changed.get(p, 0) + 1
        if not CHECK:
            with open(p, 'w', encoding='utf-8') as fh:
                fh.write(new)


def target(cd):
    k = '%s%d' % (CODE[cd[0]], int(cd[1:]))
    v = L[k]
    h = HAND.get('%scb%d' % (CODE[cd[0]], int(cd[1:])), {})
    t = {'chair': v['chair'], 'dm': v['dm'], 'dm_label': v['dm_label'], 'web': v['web'], 'weblabel': v['weblabel'],
         'addr': ', '.join(v['addr']), 'phone': v['phone'], 'email': v['email']}
    for row in h.get('people', []):
        frm = row[3] if len(row) > 3 else ''
        until = row[4] if len(row) > 4 else ''
        if (frm and ASOF < frm) or (until and ASOF > until):
            continue
        if row[0] == 'Chair':
            t['chair'] = row[1]
        if row[0] == 'District Manager':
            t['dm'] = row[1]
    o = h.get('office', {})
    t['addr'] = o.get('addr', t['addr'])
    t['email'] = o.get('email', t['email'])
    t['web'] = o.get('web', t['web'])
    t['weblabel'] = o.get('weblabel', t['weblabel'])
    return t


T = {cd: target(cd) for cd in sorted(BO[k[:2]] + '%02d' % int(k[2:]) for k in L)}
esc = lambda s: html.escape(s, quote=False)

# ---- boards.json
p = 'app/data/civic/boards.json'
raw = read(p)
B = json.loads(raw)
for b in B:
    t = T[b['borocd']]
    b['chair'], b['dm'], b['website'] = t['chair'], t['dm'], t['web']
write(p, json.dumps(B, ensure_ascii=False, separators=(', ', ': ')), raw)

# ---- gov.json
p = 'app/data/civic/gov.json'
raw = read(p)
G = json.loads(raw)
for cd, t in T.items():
    G['people']['cbStaff']['%s-%d' % (cd[0], int(cd[1:]))] = [t['chair'], t['dm']]
write(p, json.dumps(G, ensure_ascii=False, separators=(',', ':')), raw)

# ---- the Directory profiles
p = 'app/data/civic/orgs/orgs-profiles.json'
raw = read(p)
D = json.loads(raw)
for pr in D['profiles']:
    m = re.match(r'^cb-(bk|bx|mn|qn|si)-(\d+)$', pr['slug'])
    if not m:
        continue
    cd = BO[m.group(1)] + '%02d' % int(m.group(2))
    t = T[cd]
    kv = [x for x in pr['kv'] if x[0] not in ('Chair', 'District manager')]
    at = next((i for i, x in enumerate(kv) if x[0] == 'Community district'), len(kv) - 1) + 1
    kv[at:at] = [['Chair', t['chair']], ['District manager', t['dm']]]
    pr['kv'] = kv
    who = 'Its chair is %s and its district manager is %s.' % (t['chair'], t['dm'])
    if t['dm'] == 'Vacant':
        who = 'Its chair is %s. The district manager post is vacant.' % t['chair']
    pr['intro'] = [who if re.match(r'(?i)^its chair is ', x) else x for x in pr['intro']]
    pr['web'] = re.sub(r'^https?://(www\.)?', '', t['web']).rstrip('/')
    pr['weburl'] = t['web']
    pr['links'] = [[a, t['web']] if a == 'Its website' else [a, b2] for a, b2 in pr['links']]
write(p, json.dumps(D, ensure_ascii=False, indent=1) + '\n', raw)

# ---- the org chart (site and apps) and My Districts: the list, and the board cards
for p in ('app/data/civic/orgchart/orgchart.html', 'govhub.html', 'mydistricts.html'):
    raw = s = read(p)

    def entry(m):
        cd = m.group(2) + '%02d' % int(m.group(3))
        t = T.get(cd)
        return m.group(0) if not t else '%s[%s,%s%s]' % (m.group(1), json.dumps(t['chair'], ensure_ascii=False), m.group(4), json.dumps(t['dm'], ensure_ascii=False))
    s = re.sub(r'("(\d)-(\d+)":\s*)\["[^"]*",(\s*)"[^"]*"\]', entry, s)

    def card(m):
        t = T[BO[m.group(2).lower()] + '%02d' % int(m.group(3))]
        return m.group(1) + esc(t['chair']) + m.group(5) + esc(t['dm']) + m.group(7)
    s = re.sub(r'(>(MN|BX|BK|QN|SI) CB (\d+)</div>\s*<div[^>]*>(?:<a [^>]*>)?)([^<]*)((?:</a>)?</div>\s*<div[^>]*>Chair · DM: )([^<]*)(</div>)', card, s)
    write(p, s, raw)

# ---- the board map's list
p = 'cbmap.html'
raw = s = read(p)
js = lambda x: x.replace('\\', '\\\\').replace("'", "\\'")
s = re.sub(r"('(\d{3})':\{name:'[^']*',boro:'[^']*',short:'\w+',num:\d+,chair:')(?:[^'\\]|\\.)*(',dm:')(?:[^'\\]|\\.)*('\})",
           lambda m: m.group(1) + js(T[m.group(2)]['chair']) + m.group(3) + js(T[m.group(2)]['dm']) + m.group(4), s)
write(p, s, raw)

# ---- the board profile pages
for cd, t in T.items():
    code, n = CODE[cd[0]], int(cd[1:])
    for p in ('cb-%s-%d.html' % (code, n), 'bk/cb-%s-%d.html' % (code, n)):
        if not os.path.exists(p):
            continue
        raw = s = read(p)
        s = re.sub(r'(<span class="label">Chairperson</span>\s*<span class="value">)[^<]*(</span>)', lambda m: m.group(1) + esc(t['chair']) + m.group(2), s)
        s = re.sub(r'(<span class="label">District Manager</span>\s*<span class="value">)[^<]*(</span>)', lambda m: m.group(1) + esc(t['dm']) + m.group(2), s)
        s = re.sub(r'(<span class="label">Website</span>\s*<span class="value"><a href=")[^"]*("[^>]*>)[^<]*( ↗</a>)',
                   lambda m: m.group(1) + t['web'] + m.group(2) + esc(t['weblabel'].replace('nyc.gov/site/', 'nyc.gov/')) + m.group(3), s)
        s = re.sub(r'(<a class="elected-tile" href=")[^"]*("[^>]*>\s*<img alt="[^"]*Community Board %d")' % n, lambda m: m.group(1) + t['web'] + m.group(2), s)
        if '<span class="label">Chairperson</span>' not in s:      # a profile that never carried them gets the same three rows
            item = lambda label, value: ' <div class="cb-meta-item"><span class="label">%s</span><span class="value">%s</span></div>' % (label, value)
            link = '<a href="%s" style="color:var(--orange);text-decoration:none" target="_blank">%s ↗</a>' % (t['web'], esc(t['weblabel'].replace('nyc.gov/site/', 'nyc.gov/')))
            s = re.sub(r'(<div class="cb-meta-item">\s*<span class="label">BoroCD</span>\s*<span class="value">%s</span>\s*</div>)' % cd,
                       lambda m: m.group(1) + item('Website', link) + item('Chairperson', esc(t['chair'])) + item('District Manager', esc(t['dm'])), s, count=1)
        write(p, s, raw)
    p = 'bkcball18/board/%s.html' % cd
    if os.path.exists(p):
        raw = s = read(p)
        s = re.sub(r'(<em>Chairperson</em><br><b>)[^<]*(</b>)', lambda m: m.group(1) + esc(t['chair']) + m.group(2), s)
        s = re.sub(r'(<em>District Manager</em><br><b>)[^<]*(</b>)', lambda m: m.group(1) + esc(t['dm']) + m.group(2), s)
        s = re.sub(r'(<a href=")[^"]*(">Board website ↗</a>)', lambda m: m.group(1) + t['web'] + m.group(2), s)
        write(p, s, raw)

    # ---- the board's card on every block card of the district
    p = 'assets/blocks/%s/%s.json' % (code, cd)
    raw = s = read(p)
    lines = ['%s %s' % (t['dm_label'], t['dm'])]
    if t['addr']:
        lines.append(t['addr'])
    lines.append(' · '.join(x for x in (t['phone'], t['email']) if x))

    def blockcard(m):
        old = json.loads(m.group(2))
        new = list(lines)
        if not t['addr'] and len(old) == 3:
            new.insert(1, old[1])        # no verified address: the one on file stays
        return m.group(1) + json.dumps(new, ensure_ascii=True, separators=(',', ':'))
    s = re.sub(r'("name":"[^"]*Community Board %d","lines":)(\[[^\]]*\])' % n, blockcard, s)
    write(p, s, raw)

# ---- a board whose office moved: the address wherever the site lists the office, and its spot on the maps
for slug, h in HAND.items():
    mv = h.get('office_move')
    if not mv:
        continue
    cd = BO[slug[:2]] + '%02d' % int(slug[4:])
    for p in ('app/data/civic/boards.json', 'electeds/index.html', 'bk/electeds/index.html', 'directory/government/index.html',
              'data/site-directory.json', 'data/site-index.json', 'data/atlas/board-offices.json', 'cb-office-%s-%d/index.html' % (slug[:2], int(slug[4:]))):
        if not os.path.exists(p):
            continue
        raw = s = read(p)
        s = s.replace(mv['from'], mv['to']).replace(mv['from'].upper(), mv['to'].upper())
        if p.endswith('atlas/board-offices.json'):
            s = re.sub(r'("%s":\{[^{}]*?"lat":)[-\d.]+(,"lng":)[-\d.]+(,"matched":")[^"]*(")' % cd,
                       lambda m: '%s%s%s%s%s%s%s' % (m.group(1), mv['latlng'][0], m.group(2), mv['latlng'][1], m.group(3), mv['matched'], m.group(4)), s)
        write(p, s, raw)
    p = 'app/data/civic/board-offices.json'
    raw = read(p)
    O = json.loads(raw)
    O['boards'][cd] = mv['latlng']
    out = json.dumps(O, ensure_ascii=False, separators=(',', ':'))
    write(p, out if json.dumps(json.loads(raw), ensure_ascii=False, separators=(',', ':')) == raw else json.dumps(O, ensure_ascii=False), raw)
    p = 'app/data/civic/orgs/orgs-profiles.json'
    raw = read(p)
    D = json.loads(raw)
    for pr in D['profiles']:
        if pr['slug'] == 'cb-%s-%d' % (slug[:2], int(slug[4:])):
            pr['lat'], pr['lng'] = mv['latlng']
    write(p, json.dumps(D, ensure_ascii=False, indent=1) + '\n', raw)

print('as of', ASOF, '|', 'would change' if CHECK else 'changed', len(changed), 'files')
for k in sorted(changed):
    print('  ', k)
