#!/usr/bin/env python3
"""Boy Luv Girl is one listing, at the address on its own website.

The Directory had the salon twice: an OpenStreetMap pin at 147 Atlantic Avenue (bidosm-425f6cce93) and its state
license at 105 Atlantic Ave under the name "Boy Luv Girl Inc." (bidreg-5a310e7606). Its own site (boyluvgirl.com, read
Dec 15, 2026) gives 109 Atlantic Avenue, between Henry and Hicks, and the phone number the pin carried.
The pin goes on data/directory-removed.json, so the listing passes take it out again if they are rerun, and its page
forwards to the listing that stays. That listing shows the salon's own name, address, phone and website.
Only these two listings' entries are changed. Run once; rerunning changes nothing.
"""
import glob, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
A, B = 'bidosm-425f6cce93', 'bidreg-5a310e7606'
A_URL, B_URL = '/biz/boy-luv-girl-147-atlantic-avenue.html', '/biz/boy-luv-girl-inc-105-atlantic-ave.html'
NAME, ADDR, PHONE, WEB = 'Boy Luv Girl', '109 Atlantic Avenue', '(718) 596-3868', 'https://www.boyluvgirl.com/'
WHAT = 'Boy Luv Girl is a hair salon at 109 Atlantic Avenue in Brooklyn Community District 2, in the Atlantic Avenue BID.'
R = lambda f: open(f, encoding='utf-8').read()
changed = []
def W(f, s, was):
    if s != was: open(f, 'w', encoding='utf-8').write(s); changed.append(f)
def same_text(f, dump):
    """load a JSON file and say how to write it back byte for byte; stop if no known layout reproduces it"""
    raw = R(f); d = json.loads(raw)
    for kw, tail in (({'separators': (',', ':')}, ''), ({'indent': 1}, '\n'), ({'indent': 2}, ''), ({'indent': 2}, '\n'), ({'indent': 1}, ''), ({'indent': 0}, ''), ({'separators': (',', ':')}, '\n')):
        for asc in (False, True):
            if json.dumps(d, ensure_ascii=asc, **kw) + tail == raw:
                return raw, d, (lambda x, kw=kw, tail=tail, asc=asc: json.dumps(x, ensure_ascii=asc, **kw) + tail)
    sys.exit('layout of %s not recognised; nothing written to it' % f)

# 1. the pin is retired for good
f = 'data/directory-removed.json'; raw, d, dump = same_text(f, None)
if A not in d:
    d[A] = {'name': NAME, 'why': 'one listing: the same salon is listed at 109 Atlantic Avenue, the address on its own site (boyluvgirl.com, Dec 15, 2026); this pin was at 147 Atlantic Avenue'}
W(f, dump(d), raw)

# 2. profiles
f = 'app/data/civic/orgs/orgs-profiles.json'; raw, d, dump = same_text(f, None)
d['profiles'] = [p for p in d['profiles'] if p['slug'] != A]
for p in d['profiles']:
    if p['slug'] == B:
        p.update(name=NAME, desc=WHAT, intro=[WHAT], addr=ADDR, phone=PHONE, web='boyluvgirl.com', weburl=WEB)
        p['kv'] = [[k, ('%s, Brooklyn 11201' % ADDR) if k == 'Address' else v] for k, v in p['kv']]
W(f, dump(d), raw)

# 3. the web Directory
f = 'profiles/dir.json'; raw, d, dump = same_text(f, None)
if any(x[1] == A_URL for x in d['E']):
    d['E'] = [x for x in d['E'] if x[1] != A_URL]
    d['sections'][26]['count'] -= 1
for x in d['E']:
    if x[1] == B_URL: x[0] = NAME; x[14] = 'hair · brooklyn 109 atlantic avenue'
W(f, dump(d), raw)
f = 'profiles/tiles.json'; raw, d, dump = same_text(f, None)
d['tiles'] = [x for x in d['tiles'] if x[1] != A_URL]
for x in d['tiles']:
    if x[1] == B_URL: x[0] = NAME
W(f, dump(d), raw)

# 4. the apps: the lists, the count on the tile that opens each list, the nearby lists and the map
for f in sorted(glob.glob('app/data/civic/ui/*/tools.json')):
    raw, d, dump = same_text(f, None); L = d['lists']
    for k, v in L.items():
        if any(isinstance(e, dict) and e.get('dest') == 'org:' + A for e in v):
            was = len(v); L[k] = v = [e for e in v if not (isinstance(e, dict) and e.get('dest') == 'org:' + A)]
            for vv in L.values():
                for e in vv:
                    if isinstance(e, dict) and e.get('dest') == 'screen:tools:' + k and e.get('title', '').endswith(' · %d' % was):
                        e['title'] = e['title'][:-len(str(was))] + str(len(v))
        for e in v:
            if isinstance(e, dict) and e.get('dest') == 'org:' + B: e['title'] = NAME
    W(f, dump(d), raw)
for f in sorted(glob.glob('app/data/civic/directory-in/*.json')):
    if A not in R(f) and B not in R(f): continue
    raw, d, dump = same_text(f, None)
    gone = [e for e in d['items'] if e.get('dest') == 'org:' + A]
    d['items'] = [e for e in d['items'] if e.get('dest') != 'org:' + A]
    for e in gone:
        for c in d['cats']:
            if c['k'] == e.get('k'): c['n'] -= 1
    for e in d['items']:
        if e.get('dest') == 'org:' + B: e['title'] = NAME
    W(f, dump(d), raw)
for f in sorted(glob.glob('app/data/civic/directory-map/*.geojson')):
    if A not in R(f): continue
    raw, d, dump = same_text(f, None)
    d['features'] = [x for x in d['features'] if x['properties'].get('d') != 'org:' + A]
    W(f, dump(d), raw)

# 5. the Atlantic Avenue BID page
f = 'atlanticavebid/index.html'; s = was = R(f)
s = re.sub(r'\["Boy Luv Girl","[^\]]*?"%s"[^\]]*\],' % re.escape(A_URL), '', s)
s = re.sub(r'\["Boy Luv Girl(?: Inc\.)?","[^\]]*?"%s"[^\]]*\]' % re.escape(B_URL),
           lambda m: json.dumps([NAME, 'Hair, beauty and personal care', 'Hairdresser', ADDR, 40.69111, -73.99668, WEB, B_URL, '/app/data/civic/orgs/logos/biz-boy-luv-girl.png', 0, ''], ensure_ascii=False, separators=(',', ':')), s)
W(f, s, was)

# 6. the two pages: one forwards, one is the salon's page
f = A_URL.strip('/')
fwd = ('<!DOCTYPE html>\n<html lang="en"><head><meta name="apple-itunes-app" content="app-id=6813967208"><meta charset="UTF-8">\n'
       '<link rel="canonical" href="https://bkcb6.app%s">\n<meta http-equiv="refresh" content="0; url=%s">\n<title>%s &mdash; bkcb6.app</title>\n'
       '<script>location.replace("%s"+location.search+location.hash);</script>\n</head><body></body></html>\n') % (B_URL, B_URL, NAME, B_URL)
W(f, fwd, R(f) if os.path.exists(f) else '')
f = B_URL.strip('/'); s = was = R(f)
s = s.replace('Boy Luv Girl Inc.', NAME)
s = s.replace('Boy Luv Girl is a salon or barber shop at 105 Atlantic Ave in Brooklyn Community District 2, in the Atlantic Avenue BID.', WHAT)
s = s.replace('<li><span class="k">Address</span><span class="v">105 Atlantic Ave, Brooklyn, NY 11201</span></li></ul>',
              '<li><span class="k">Address</span><span class="v">109 Atlantic Avenue, Brooklyn, NY 11201</span></li><li><span class="k">Phone</span><span class="v"><a href="tel:7185963868">(718) 596-3868</a></span></li>'
              '<li><span class="k">Website</span><span class="v"><a href="https://www.boyluvgirl.com/" target="_blank" rel="noopener">boyluvgirl.com &#8599;</a></span></li></ul>')
s = s.replace('<span class="v">105 Atlantic Ave, Brooklyn 11201</span>', '<span class="v">109 Atlantic Avenue, Brooklyn 11201</span>')
s = s.replace('<div class="mapttl">105 Atlantic Ave <span>', '<div class="mapttl">109 Atlantic Avenue <span>')
s = s.replace('Business details from NYS Department of State licenses. Precinct', 'Business details from NYS Department of State licenses; address, phone and website from the salon\'s own site, boyluvgirl.com. Precinct')
W(f, s, was)

# 7. the logo script names both pages: keep it runnable
f = 'scripts/directory_logos_2026_12.py'; s = was = R(f)
s = re.sub(r" '/biz/boy-luv-girl-147-atlantic-avenue\.html': \([^\n]*\n", '', s)
s = s.replace("'boyluvgirl.com': '/biz/boy-luv-girl-147-atlantic-avenue.html'", "'boyluvgirl.com': '/biz/boy-luv-girl-inc-105-atlantic-ave.html'")
W(f, s, was)
print('files changed:', len(changed))
for c in changed: print('  ', c)
