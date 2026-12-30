#!/usr/bin/env python3
"""The logo for every link: assets/link-logos/<first path part>.json maps each page a link can open to the logo of what
it opens (the Directory tile of that place, org, official or district), and assets/link-logos/_web.json maps outside
websites (each listing's own website) to the same logo. assets/site-bar.js reads them and puts the logo beside the link.
Run after the Directory rebuild (profiles/dir.json)."""
import json, os, re, glob, html
from urllib.parse import urlparse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
ICONS = 'app/data/civic/icons'
EXT = {f.rsplit('.', 1)[0]: f for f in os.listdir(ICONS)}
def norm(h):
    h = h.split('#')[0].split('?')[0]
    if h.endswith('/index.html'): h = h[:-10]
    if h.endswith('.html'): h = h[:-5]
    return h.rstrip('/') or '/'
def shard(h): p = h.strip('/').split('/'); return p[0] if len(p) > 1 else '_root'
def webkey(u):
    try: q = urlparse(u if re.match(r'https?://', u) else 'https://' + u)
    except Exception: return ''
    host = (q.hostname or '').lower()
    if host.startswith('www.'): host = host[4:]
    if not host: return ''
    seg = [s for s in q.path.lower().split('/') if s]
    # shared government hosts: the office is the first part (or two) of the path
    if host in ('nyc.gov', 'ny.gov', 'council.nyc.gov', 'nysenate.gov', 'assembly.state.ny.us', 'nyassembly.gov', 'house.gov', 'senate.gov', 'linktr.ee', 'facebook.com', 'instagram.com', 'sites.google.com'):
        return host + '/' + '/'.join(seg[:2 if seg[:1] == ['site'] else 1])
    return host
# CB6's own pages: the only pages that carry CB6's logo when they have no logo of their own (link-logos.js reads
# assets/link-logos/_cb6.json). Any other page with no logo gets none, so CB6's logo never stands in for a park, a
# school, a business, an official or another district. A page is CB6's own when its address or its own title names CB6:
# not another borough's CB6, and not the site labels "CB6 & Beyond", "CB6 Calendar" or a closing "BKCB6".
CB6_SECTIONS = ['applications', 'districtneeds', 'landusecb6', 'lpc', 'minutes', 'news', 'newsletter', 'streetsplancb6', 'treepruning']
OTHER6 = re.compile(r'\b(Bronx|Manhattan|Queens|Staten Island|BX|MN|QN|SI)\s*CB\s*6\b', re.I)
def title_cb6(t):
    t = html.unescape(t or '').replace('CB6 & Beyond', '').strip()
    t = re.sub(r'[\u2014\u2013|\u00b7-]\s*(CB6 Calendar|BKCB6)\s*$', '', t)
    return not OTHER6.search(t) and bool(re.search(r'\bCB6\b|\bBKCB6\b|Community Board 6\b', t))
def name_cb6(k):
    n = k.strip('/').split('/')[0].lower()
    return 'cb6' in n and not re.search(r'(^|[-_])(bx|mn|qn|si)[-_]?cb6', n)
def title_of(fn):
    m = re.search(r'<title>(.*?)</title>', open(fn, encoding='utf-8', errors='ignore').read(8000), re.S)
    return m.group(1) if m else ''
def cb6_own():
    pages = {}
    for fn in glob.glob('*.html') + glob.glob('*/index.html'):
        k = norm('/' + fn)
        if k != '/' and (name_cb6(k) or title_cb6(title_of(fn))): pages[k] = 1
    return {'sections': {x: 1 for x in CB6_SECTIONS if os.path.isdir(x)}, 'pages': dict(sorted(pages.items()))}
def main():
    D = json.load(open('profiles/dir.json'))
    out = {}; byname = {}
    for r in D['E']:
        name, href, cover = r[0], r[1], r[2]
        f = EXT.get(cover)
        if not f or not href.startswith('/'): continue
        k = norm(href); out.setdefault(shard(k), {}).setdefault(k, f)
        byname.setdefault(name.lower(), set()).add(f)
    # pages the site already shows a picture for (hub tiles and the like), where the Directory has none
    rx = re.compile(r'<a\b[^>]*href="([^"#:][^"]*)"[^>]*>\s*(?:<[^>]+>\s*){0,3}<img\b[^>]*src="([^"]+)"', re.I)
    pics = {}
    for fn in glob.glob('*.html') + glob.glob('*/index.html'):
        base = '/' + os.path.dirname(fn) + '/' if os.path.dirname(fn) else '/'
        for h, s in rx.findall(open(fn, encoding='utf-8', errors='ignore').read()):
            if '?' in h or re.match(r'(data:|https?:)', s) or re.search(r'app-?store|badge|google-?play|play-store|arrow|chevron|spinner|qr', s, re.I): continue
            h = h if h.startswith('/') else base + h; s = os.path.normpath(s if s.startswith('/') else base + s)
            if not os.path.isfile(s[1:]): continue
            pics.setdefault(norm(os.path.normpath(h) + ('/' if h.endswith('/') else '')), {}).setdefault(s, 0); pics[norm(os.path.normpath(h))][s] = pics[norm(os.path.normpath(h))].get(s, 0) + 1 if norm(os.path.normpath(h)) in pics else 1
    for k, c in pics.items():
        m = out.setdefault(shard(k), {})
        if k not in m and c: m[k] = max(c, key=c.get)
    # a park's own page carries the park's own logo where it has one; every other park page carries NYC Parks' (below)
    for k, f in (('/park/prospect-park', 'dir-1066f8b6d9b4.png'), ('/park/brooklyn-bridge-park', 'dir-604b6f210fe0.png'), ('/park/central-park', 'dir-2d01ec5d35b4.png')):
        if os.path.isfile(os.path.join(ICONS, f)): out.setdefault(shard(k), {}).setdefault(k, f)
    # every other park page carries the NYC Parks logo, not the site's
    nycparks = out.get('_root', {}).get('/nyc-parks-brooklyn')
    if nycparks:
        for k in ('/park', '/park-place'): out['_root'].setdefault(k, nycparks)
    for k, v in (('/', '/app/data/Logos/cb306.png'),):
        out.setdefault(shard(k), {})[k] = v
    web = {}
    P = json.load(open('app/data/civic/orgs/orgs-profiles.json', encoding='utf-8'))['profiles']
    for p in P:
        u = p.get('weburl') or p.get('web') or ''
        fs = byname.get((p.get('name') or '').lower())
        if not u or not fs or len(fs) != 1: continue
        k = webkey(u)
        if k: web.setdefault(k, set()).add(next(iter(fs)))
    web = {k: next(iter(v)) for k, v in web.items() if len(v) == 1}
    os.makedirs('assets/link-logos', exist_ok=True)
    for f in glob.glob('assets/link-logos/*.json'): os.remove(f)
    for s, m in out.items(): json.dump(m, open('assets/link-logos/%s.json' % s, 'w'), separators=(',', ':'))
    json.dump(web, open('assets/link-logos/_web.json', 'w'), separators=(',', ':'))
    own = cb6_own(); json.dump(own, open('assets/link-logos/_cb6.json', 'w'), separators=(',', ':'))
    print("CB6's own pages:", len(own['pages']), 'and', len(own['sections']), 'sections')
    print('pages with a logo:', sum(len(m) for m in out.values()), 'in', len(out), 'files | websites:', len(web))
if __name__ == '__main__': main()
