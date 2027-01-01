#!/usr/bin/env python3
"""The Home block card's two site pages (app/blockcard.html?part=facts and ?part=vote) read one small file per community district,
data/homecard/<cd>.json.gz, written here: each block's trash days, alternate side rules, precinct, nearest subway,
nearest park, districts and election districts (from app/data/civic/blocks/<cd>.json.gz), the sitting members for those
districts with their logos (app/data/civic/officials.json, so a seat change shows after the next run), and how each of the
district's election districts voted on November 3, 2026 (data/results/2026-general.json).
Also lists the page, the data files and the logos the card shows in app/pack-sources.json, so the apps carry them offline
(member logos for the districts in PACK_LOGOS; the rest load from the site).
Run by the daily App pack job and after each election results pull.
Usage: python3 scripts/build_homecard.py [cd ...]   (default: every district that has a blocks file)"""
import json, gzip, glob, io, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
R = J('data/results/2026-general.json')
OFF = J('app/data/civic/officials.json')
PROPS = {int(q['n']): q['t'] for q in J('app/data/civic/nov-props.json')['q']}
CH = {'council': ('cc', 'Council Member', 'Council'), 'assembly': ('ad', 'Assembly Member', 'Assembly'), 'senate': ('sd', 'State Senator', 'NY Senate'), 'congress': ('cg', 'U.S. Representative', 'Congress')}

ED26 = J('data/blocks-ed2026.json')   # written by scripts/blocks_ed2026.py

def official(chamber, n):
    xs = [o for o in OFF if o.get('chamber') == chamber and str(o.get('district')) == str(n)]
    xs.sort(key=lambda o: ('elect' in (o.get('seat') or '').lower(), o['slug']))
    if not xs: return None
    o = xs[0]; own = 'app/data/civic/officials/%s.png' % o['slug']
    logo = '/' + own if os.path.exists(os.path.join(ROOT, own)) else (o.get('icon') or '')
    return {'n': o['name'], 't': CH[chamber][1], 's': CH[chamber][2], 'd': ('NY-%s' % n) if chamber == 'congress' else 'District %s' % n, 'logo': logo, 'url': 'https://bkcb6.app/%s/' % o['slug']}

def districts(ents):
    out = []
    for e in ents or []:
        k = (e.get('k') or '').lower(); l0 = (e.get('lines') or [''])[0]
        m = re.search(r'(\d+)', l0)
        if not m: continue
        if 'council member' in k: out.append('cc' + m.group(1))
        elif 'assembly member' in k: out.append('ad' + m.group(1))
        elif 'state senator' in k: out.append('sd' + m.group(1))
        elif 'congress' in k: out.append('cg' + m.group(1))
    return out

def contest_rows():
    rows = []
    for c in R['contests']:
        k = c.get('k'); name = c.get('name') or ''
        if k is None:
            # the five charter proposals carry no key in the results file: matched by their title
            for pn, pt in PROPS.items():
                if pt[:40].lower() in name.lower(): k = 'q%d' % pn
        if not k or not re.match(r'^(gov|comp|ag|cd\d+|sd\d+|ad\d+|cc\d+|q\d+)$', k): continue
        n = re.sub(r'\D', '', k)
        label = {'gov': 'Governor', 'comp': 'State Comptroller', 'ag': 'Attorney General'}.get(k) or \
            ('Congress, NY-%s' % n if k.startswith('cd') else 'State Senate %s' % n if k.startswith('sd') else 'Assembly %s' % n if k.startswith('ad') else 'City Council %s' % n if k.startswith('cc') else 'Proposal %s' % n)
        order = (['gov', 'comp', 'ag'].index(k) if k in ('gov', 'comp', 'ag') else 3 + ['cd', 'sd', 'ad', 'cc', 'q'].index(re.match(r'[a-z]+', k).group(0)), int(n or 0))
        rows.append((order, k, label, c))
    return [r[1:] for r in sorted(rows, key=lambda r: r[0])]
CONTESTS = contest_rows()

def party(c, cand):
    n = cand.get('n') or ''; p = (cand.get('p') or '').lower()
    if n.lower() == 'yes': return 'Y'
    if n.lower() == 'no': return 'N'
    if p.startswith('democratic'): return 'D'
    if p.startswith('republican'): return 'R'
    return 'O'
def short(k, n):
    if k == 'gov': n = n.split(' / ')[0]
    return n.capitalize() if k.startswith('q') else n

def ed_results(key):
    out = []
    for k, label, c in CONTESTS:
        e = c['ed'].get(key)
        v = (e or {}).get('v') or []
        if not sum(v): continue
        cands = [[short(k, c['c'][i]['n']), party(c, c['c'][i]), v[i]] for i in range(min(len(v), len(c['c'])))]
        extra = sum(v[len(c['c']):])
        if extra: cands.append(['Other', 'O', extra])
        row = [label, cands]
        if k.startswith('q'): row.append(PROPS.get(int(k[1:]), ''))
        out.append(row)
    return out

def build(cd):
    d = json.loads(gzip.open(os.path.join(ROOT, 'app/data/civic/blocks/%s.json.gz' % cd), 'rt', encoding='utf-8').read())
    bl = d['blocks']; items = bl.items() if isinstance(bl, dict) else [(b.get('slug'), b) for b in bl]
    blocks = {}; reps = {}; eds = {}; pcts = {}
    for slug, b in items:
        if not slug: continue
        x = {}
        ds = (b.get('dsny') or [None])[0]
        if ds: x['t'] = [ds.get('refuse_d') or ds.get('refuse') or '', ds.get('recycling_d') or ds.get('recycling') or '', ds.get('organics_d') or ds.get('organics') or '']
        # two schedules on one block: the app's page picks by the saved address's house number
        if b.get('pick'): x['tn'] = b['pick']; x['tg'] = [[d.get('l') or '', d['refuse_d'], d['recycling_d'], d['organics_d']] for d in b['dsny']]
        if b.get('asp'): x['a'] = [[a.get('side') or '', a.get('sched') or ''] for a in b['asp']]
        pc = (b.get('precinct') or [''])[0]
        if pc:
            x['pc'] = pc; n = re.sub(r'\D', '', pc)
            if n and n not in pcts and os.path.exists(os.path.join(ROOT, 'elected/precinct/%s.png' % n)): pcts[n] = '/elected/precinct/%s.png' % n
        sw = (b.get('subway') or [None])[0]
        if sw: x['s'] = [sw.get('name') or '', sw.get('routes') or [], sw.get('min')]
        if b.get('nearpark'): x['k'] = b['nearpark']
        r = districts(b.get('ents'))
        if r:
            x['r'] = r
            for key in r:
                if key not in reps:
                    ch = {'cc': 'council', 'ad': 'assembly', 'sd': 'senate', 'cg': 'congress'}[key[:2]]
                    o = official(ch, key[2:])
                    if o: reps[key] = o
        ek = ED26.get(str(cd), {}).get(slug) or []   # the 2026 lines, not the block record's older ones
        if ek:
            x['e'] = ek
            for key in ek:
                if key not in eds: eds[key] = ed_results(key)
        blocks[slug] = x
    bp = next((o for o in OFF if o.get('type') == 'bp' and o.get('boro') == {'1': 'Manhattan', '2': 'Bronx', '3': 'Brooklyn', '4': 'Queens', '5': 'Staten Island'}[str(cd)[0]]), None)
    if bp:
        own = 'app/data/civic/officials/%s.png' % bp['slug']
        reps['bp'] = {'n': bp['name'], 't': 'Borough President', 's': 'Boro Pres', 'd': bp['boro'], 'logo': '/' + own if os.path.exists(os.path.join(ROOT, own)) else (bp.get('icon') or ''), 'url': 'https://bkcb6.app/%s/' % bp['slug']}
    out = {'about': 'Written by scripts/build_homecard.py for app/blockcard.html. blocks: t trash/recycling/compost days, a alternate side [side, hours], pc precinct, s nearest subway [station, lines, minutes on foot], k nearest park, r district keys into reps, e election district keys into res.eds. res.eds: per contest [label, [[name, party D/R/O or Y/N, votes]...], proposal title].',
           'cd': int(cd), 'reps': reps, 'pcts': pcts, 'blocks': blocks,
           'res': {'updated': R.get('updated'), 'final': bool(R.get('final')), 'eds': eds}}
    p = os.path.join(ROOT, 'data/homecard/%s.json.gz' % cd)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    s = json.dumps(out, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    old = gzip.open(p, 'rb').read() if os.path.exists(p) else None
    if old != s:
        buf = io.BytesIO()
        with gzip.GzipFile(fileobj=buf, mode='wb', compresslevel=9, mtime=0) as g: g.write(s)   # no timestamp: the same data is the same file
        open(p, 'wb').write(buf.getvalue())
    return out

# bkcb6.app/block/ pages of these districts (assets/blocks/block-cb6.js): results, nearest park, and the days with no alternate side or no collection.
WEB = ['306']

def days_off():
    """Alternate side: the calendar's own suspension entries. Sanitation: the holidays DSNY lists on its holiday schedule page."""
    import datetime as dt
    ev = J('app/data/civic/cal/calendar-bk.json')['events']
    asp = sorted({e['d'] for e in ev if 'asp suspended' in (e.get('l') or '').lower()})
    def nth(y, m, wd, n):
        d = dt.date(y, m, 1); d += dt.timedelta((wd - d.weekday()) % 7 + 7 * (n - 1)); return d
    trash = []
    for y in (dt.date.today().year, dt.date.today().year + 1):
        last = dt.date(y, 5, 31); last -= dt.timedelta(last.weekday())
        trash += [dt.date(y, 1, 1), nth(y, 1, 0, 3), dt.date(y, 2, 12), nth(y, 2, 0, 3), last, dt.date(y, 6, 19), dt.date(y, 7, 4), nth(y, 9, 0, 1),
                  nth(y, 10, 0, 2), nth(y, 11, 0, 1) + dt.timedelta(1), dt.date(y, 11, 11), nth(y, 11, 3, 4), dt.date(y, 12, 25)]
    return asp, [str(d) for d in trash]

def web(cd, d):
    asp, trash = days_off()
    out = {'about': 'Written by scripts/build_homecard.py for assets/blocks/block-cb6.js.', 'res': d['res'],
           'eds': {s: x['e'] for s, x in d['blocks'].items() if x.get('e')},
           'park': {s: x['k'] for s, x in d['blocks'].items() if x.get('k')}, 'noasp': asp, 'notrash': trash}
    # the same days for collection-days.html
    json.dump(trash, open(os.path.join(ROOT, 'data/dsny-holidays.json'), 'w'))
    p = os.path.join(ROOT, 'assets/blocks/extra-%s.json' % cd); s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    if not os.path.exists(p) or open(p, encoding='utf-8').read() != s: open(p, 'w', encoding='utf-8').write(s)

# Member logos carried offline for these districts' blocks; other districts' logos load from the site.
PACK_LOGOS = ['306']
ICONS = ['app/blockcard.html', 'assets/blocks/asp-symbol.png', 'assets/blocks/dsny-trash.png', 'assets/blocks/dsny-recycle.png',
         'assets/blocks/dsny-compost.png', 'site-icons/mta.png', 'site-icons/agencies/dsny.png', 'site-icons/agencies/dpr.png', 'site-icons/agencies/nypd.png']

def pack_sources(built):
    ps = os.path.join(ROOT, 'app/pack-sources.json'); src = json.load(open(ps, encoding='utf-8')); was = json.dumps(src, sort_keys=True)
    src['dirs']['site/data/homecard/'] = 'data/homecard/'
    want = list(ICONS)
    for cd in PACK_LOGOS:
        for r in (built.get(cd) or {}).get('reps', {}).values(): want.append((r.get('logo') or '').lstrip('/'))
        for v in (built.get(cd) or {}).get('pcts', {}).values(): want.append(v.lstrip('/'))
    for f in want:
        if f and os.path.isfile(os.path.join(ROOT, f)): src['files']['site/' + f] = f
    if json.dumps(src, sort_keys=True) != was: json.dump(src, open(ps, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)

if __name__ == '__main__':
    cds = sys.argv[1:] or sorted(os.path.basename(f).split('.')[0] for f in glob.glob(os.path.join(ROOT, 'app/data/civic/blocks/[1-5][0-9][0-9].json.gz')))
    built = {}; nb = 0
    for cd in cds:
        built[cd] = build(cd); nb += len(built[cd]['blocks'])
    if not sys.argv[1:]:
        for cd in PACK_LOGOS:
            if cd not in built: built[cd] = build(cd)
    for cd in WEB:
        if cd in built: web(cd, built[cd])
    pack_sources(built)
    print('homecard', len(cds), 'districts', nb, 'blocks')
