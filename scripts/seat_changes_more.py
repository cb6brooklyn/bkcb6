#!/usr/bin/env python3
"""The places scripts/seat_changes.py cannot reach, for every seat marked applied in data/seat-changes.json (it runs this after it writes):
  - the apps' block card files, app/data/civic/blocks/*.json.gz: the member named on each block, without the old office address and phone
  - the logo lists that give only a surname ("Goldman", "NY-10 · U.S. House")
  - the apps' district map screens and the comprehensive plan's district list
Safe to run again. Usage: python3 scripts/seat_changes_more.py [--stage]"""
import glob, gzip, io, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
CH = [c for c in json.load(open('data/seat-changes.json', encoding='utf-8'))['changes'] if c.get('applied') and c.get('type') in ('congress', 'senate', 'assembly') and (c.get('old') or {}).get('name')]
KIND = {'congress': 'member of Congress', 'senate': 'state senator', 'assembly': 'assembly member'}; wrote = []
last = lambda n: re.sub(r'\s+(Jr\.?|Sr\.?|II|III)$', '', n).split(' ')[-1]
n = 0
for f in sorted(glob.glob('app/data/civic/blocks/[1-5][0-9][0-9].json.gz')):
    raw = gzip.open(f).read().decode('utf-8')
    if not any(c['old']['name'] in raw or last(c['old']['name']) in raw for c in CH): continue
    d = json.loads(raw); hit = 0; bl = d['blocks']
    for b in (bl.values() if isinstance(bl, dict) else bl):
        for e in b.get('ents') or []:
            for c in CH:
                l0 = (e.get('lines') or [''])[0]
                if KIND[c['type']] in e.get('k', '') and re.search(r'\b%d$' % c['district'], l0) and e['name'] != c['new']['name']:
                    e['name'] = c['new']['name']; e['lines'] = [l0]; e['url'] = '/%s/' % c['new']['slug']; hit += 1
    if hit:
        buf = io.BytesIO()
        with gzip.GzipFile(fileobj=buf, mode='wb', compresslevel=9, mtime=0) as g: g.write(json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode())
        open(f, 'wb').write(buf.getvalue()); wrote.append(f); n += hit
print('block cards named', n, 'in', len(wrote), 'files')
files = subprocess.run(['git', 'ls-files', '--', 'who-represents*.html', 'bk/who-represents*.html', 'glossary.html', 'library.html', 'bk/glossary.html', 'bk/library.html', 'cb6_v20.html',
                        'app/data/civic/ui/*/screens.json', 'app/data/civic/ui/screens.json', 'app/data/variants/*/civic/ui/screens.json', 'bkcompplan/layers.json', 'app/data/civic/compplan/layers.json'], capture_output=True, text=True).stdout.split()
for f in files:
    s = t = open(f, encoding='utf-8').read()
    for c in CH:
        o, w, N = last(c['old']['name']), last(c['new']['name']), c['district']
        lab = {'congress': r'NY-%d' % N, 'senate': r'(?:SD ?-?%d|Senate District %d)' % (N, N), 'assembly': r'(?:AD ?-?%d|Assembly District %d)' % (N, N)}[c['type']]
        t = re.sub(r'"%s"(, ?"%s\b)' % (re.escape(o), lab), lambda m: '"%s"%s' % (w, m[1]), t)
        t = re.sub(r'"alt":"%s( (?:\\u00b7|·) %s\b)' % (re.escape(o), lab), lambda m: '"alt":"%s%s' % (w, m[1]), t)
        t = re.sub(r'("l": ?"%s", ?"i": ?"[^"]*", ?"s": ?)"%s"' % (lab, re.escape(o)), lambda m: '%s"%s"' % (m[1], w), t)
        t = re.sub(r'("title": ?)"%s"' % re.escape(c['old']['name']), lambda m: '%s"%s"' % (m[1], c['new']['name']), t)
        if c['type'] == 'congress': t = re.sub(r'\b%d:\["%s","[^"]*"\]' % (N, re.escape(c['old']['name'])), lambda m: '%d:["%s","/%s/"]' % (N, c['new']['name'], c['new']['slug']), t)
    if t != s: open(f, 'w', encoding='utf-8').write(t); wrote.append(f); print(' ', f)
if '--stage' in sys.argv and wrote: subprocess.run(['git', 'add', '--'] + wrote, check=True)
