#!/usr/bin/env python3
"""Profile pages for the DSNY sanitation districts, one for each of the other 58 districts, on the model of the
Brooklyn 6 page (/dsny-brooklyn-6/, which build_org_pages.py makes from data/gov-profiles.json), and the list of all 59 at /dsny/.
Facts come from data/dsny-district-profiles.json. The page head, the bar at the top and the calendar script are taken from the
Brooklyn 6 page as it stands, so run this after build_org_pages.py.   python3 scripts/dsny_district_profiles.py"""
import html, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = lambda s: html.escape(str(s if s is not None else ''), quote=True)
S = json.load(open(os.path.join(ROOT, 'data', 'dsny-district-profiles.json'), encoding='utf-8')); D = S['districts']; W = S['windows']; CITY = S['city']
T = open(os.path.join(ROOT, 'dsny-brooklyn-6', 'index.html'), encoding='utf-8').read()
HEAD = T[:T.index('<body>')]; TOP = T[T.index('<body>'):T.index('<div class="pwrap">')]; TAIL = T[T.index('<script src="/assets/profile-map.js'):]
n0 = lambda v: '{:,}'.format(int(round(v)))
pct = lambda v: ('%.1f' % v).rstrip('0').rstrip('.') + '%'
ordn = lambda n: '%d%s' % (n, 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))
def join(a): return a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]
def head(title, desc, slug, image):
    h = HEAD
    h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s &mdash; bkcb6.app</title>' % E(title), h, count=1, flags=re.S)
    for pat in (r'(<meta name="description" content=")[^"]*(")', r'(<meta property="og:description" content=")[^"]*(")'): h = re.sub(pat, lambda m: m.group(1) + E(desc) + m.group(2), h, count=1)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + E(title) + m.group(2), h, count=1)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + 'https://bkcb6.app/' + slug + m.group(2), h, count=1)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + 'https://bkcb6.app/' + slug + m.group(2), h, count=1)
    for pat in (r'(<meta property="og:image" content=")[^"]*(")', r'(<meta name="twitter:image" content=")[^"]*(")'): h = re.sub(pat, lambda m: m.group(1) + 'https://bkcb6.app' + image + m.group(2), h, count=1)
    return h + '<style>.dq{display:grid;grid-template-columns:repeat(auto-fill,minmax(58px,1fr));gap:8px;margin:6px 0 14px}.dq a{display:block;line-height:0}.dq img{width:100%;height:auto;display:block;border-radius:50%}.dq a.on img{outline:3px solid #f47920;outline-offset:2px}.dqh{font-size:.8rem;font-weight:800;color:var(--navy);margin:10px 0 2px}.dl{list-style:none;margin:0;padding:0}.dl li{border-top:1px solid var(--border)}.dl a{display:flex;gap:12px;align-items:center;padding:9px 2px;text-decoration:none;color:inherit}.dl img{width:46px;height:46px;border-radius:50%;flex:none}.dl b{display:block;color:var(--navy)}.dl span span{font-size:.78rem;color:var(--muted);line-height:1.35;display:block}</style>\n'
BOROS = ['Brooklyn', 'Manhattan', 'Bronx', 'Queens', 'Staten Island']
def quilt(cur=''):
    out = ''
    for b in BOROS:
        out += '<div class="dqh">%s</div><div class="dq">%s</div>' % ('The Bronx' if b == 'Bronx' else b, ''.join('<a%s href="/%s" title="DSNY %s"><img src="/elected/dsny/%s.png" alt="DSNY %s" loading="lazy" width="200" height="200"></a>' % (' class="on"' if d['code'] == cur else '', d['slug'], E(d['name']), d['code'], E(d['name'])) for d in sorted((x for x in D if x['boro'] == b), key=lambda x: x['cd'])))
    return out
FOOT = ('<div class="pfoot">Garages from DSNY&rsquo;s garage list on NYC Open Data. Zoning and lot records from the Department of City Planning.<br>\n'
        '  <a href="/govhub.html">The Government Hub</a> &middot; <a href="/directory">The Address Directory</a> &middot; <a href="/citywide-search.html">Search any address</a></div>')
def page(d):
    g = d['garage']; name = 'DSNY ' + d['name']; logo = '/elected/dsny/%s.png' % d['code']
    where = g['addr'] + ((', %s %s' % ('between' if ' and ' in g['cross'] else 'at', g['cross'])) if g['cross'] else '')
    cdname = '%s Community District %d' % (d['boro'], d['cd']); board = '%s Community Board %d' % (d['boro'], d['cd'])
    desc = '%s, sanitation district in the %s zone. Trash, recycling and compost pickup and street cleaning in %s: %s. Garage at %s.' % (name, d['zone'], cdname, d['hoods'], g['addr'])
    p2 = 'Its garage is at <b>%s</b>.' % E(where)
    if d['share']: p2 += ' The garage is shared with %s.' % E(join(d['share']))
    if not g['inside']: p2 += ' It sits outside the district, in %s.' % E(g['in'])
    for a in d['second']: p2 += ' %s also has a second site at %s.' % (E(d['name']), E(a))
    if d['also']: p2 += ' ' + E(d['also'])
    if d['guests']: p2 += ' Also in the district: %s.' % E(join(d['guests']))
    t = d['tons']; rk = d['rank']
    stats = [(n0(t['total']), 'tons picked up, %s' % W['tons']), (pct(d['diversion']), 'kept out of landfill%s; the city as a whole kept %s' % ((', %s of %d districts' % (ordn(rk[0]), rk[1])) if rk else '', pct(CITY['diversion']))),
             (n0(t['refuse']), 'tons of trash'), (n0(t['paper']), 'tons of paper and cardboard'), (n0(t['mgp']), 'tons of metal, glass and plastic'), (n0(t['organics']), 'tons of compost'),
             (pct(d['clean']), 'of streets rated clean, %s; citywide %s' % (W['clean'], pct(CITY['clean'][0]))), (n0(d['c311n']), '311 sanitation complaints, %s' % W['c311']),
             (n0(d['summ']), 'sanitation summonses, %s' % W['summonses']), ('$' + n0(d['fines'] or 0), 'in fines on those summonses')]
    if d['bask']: stats.append((n0(d['bask']), 'litter baskets'))
    if d['fs']: stats.append((n0(d['fs']), 'food scrap drop-off %s' % ('site' if d['fs'] == 1 else 'sites')))
    stats.append((n0(d['pop']), 'people living in the district, 2024'))
    most = 'The most common 311 complaints were %s.' % E(join(['%s (%s)' % (a.lower(), n0(b)) for a, b in d['c311']])) if d['c311'] else ''
    note = '%s district garage.%s Headquarters at 125 Worth Street, Manhattan.' % (E(d['name']), (' Shared with %s.' % E(join(d['share']))) if d['share'] else '')
    body = '''<div class="pwrap">

  <div class="phead">
    <span class="pmark"><img src="%(logo)s" alt="%(name)s"></span>
    <span>
      <div class="pcrumb"><a href="/" style="color:inherit">bkcb6.app</a> &middot; <a href="/govhub.html" style="color:inherit">Government</a> &middot; <a href="/dsny/" style="color:inherit">Sanitation districts</a></div>
      <h1>%(name)s</h1>
      <div class="pseat">Sanitation district &middot; %(zone)s zone</div>
    </span>
  </div>

  <div class="sec introsec"><div class="bio dmintro"><p><b>%(name)s</b> picks up trash, recycling and compost and cleans the streets in %(cdname)s: %(hoods)s. It is one of %(zn)d districts in the NYC Department of Sanitation&rsquo;s %(zone)s zone.</p><p>%(p2)s</p></div></div>

  <div class="sec"><h2>Where it is</h2>
    <details class="mapwrap" open><summary>Map of the district<span class="msub">its lines, its garage, zoning, overlaps, land use</span><span class="marr2">&#9660;</span></summary>
    <div class="mapinner">
      <div class="mapttl">%(name)s <span>the district and its garage at %(addr)s</span></div>
      <div class="msearch"><input type="search" placeholder="Search an address to drop a pin" autocomplete="off"><button type="button">Find</button><button type="button" class="mreset" data-map-reset>Reset</button></div>
      <div class="pmap" id="map" data-profile-map data-chamber="cb" data-district="%(cdcode)s" data-fit-own="1" data-point-lat="%(lat)s" data-point-lng="%(lng)s" data-point-zoom="17" data-point-icon="%(logo)s" data-point-icon-w="200" data-point-icon-h="200"></div>
      <div class="mstat" data-map-status></div>
      <button type="button" class="mtoggle" aria-expanded="false" data-map-toggle-btn><span style="flex:1;text-align:left">Add to the map</span><span class="marr">&#9660;</span></button>
      <div class="mtools" data-map-toggles hidden></div>
      <div class="mhint">Tap the map anywhere to drop a pin and open that lot.</div>
    </div></details>
  </div>

  <div class="sec"><h2>%(short)s in numbers</h2><div class="stats">%(stats)s</div>%(most)s<div class="srcnote">From NYC Open Data, as gathered on <a href="/sanitation-policy/nyc/">Sanitation by the numbers</a>.</div></div>

  <div class="sec evsec"><h2>Coming up with NYC Department of Sanitation</h2><div id="orgEvents"><div class="evcard"><div class="evline">Loading from the CB6 calendar&hellip;</div></div></div><div class="secnote" id="orgMore"></div></div>

  <div class="sec"><h2>What %(name)s does</h2><div class="bio"><p>For missed collections, dirty lots, illegal dumping and bulk item pickups, call or report to <b>311</b>.</p><div class="contact"><a class="cbtn" href="/o/dsny.html">What is coming up</a></div></div></div>

  <div class="sec"><h2>Contact</h2><div class="bio"><ul class="kv">
    <li><span class="k">Garage</span><span class="v">%(addr)s<br>%(city)s, NY %(zip)s<br><span style="font-size:.78rem;color:var(--muted)">%(note)s</span></span></li>
    <li><span class="k">Zone</span><span class="v">%(zone)s</span></li>
    <li><span class="k">Website</span><span class="v"><a href="https://www.nyc.gov/site/dsny/index.page" target="_blank" rel="noopener">nyc.gov/dsny &#8599;</a></span></li>
    <li><span class="k">Community board</span><span class="v"><a href="%(boardurl)s">%(board)s</a></span></li>
  </ul></div></div>

  <div class="sec"><h2>Go on</h2><div class="btns"><a class="btn hot" href="https://www.nyc.gov/site/dsny/index.page" target="_blank" rel="noopener">DSNY &#8599;</a><a class="btn" href="%(boardurl)s">%(board)s</a><a class="btn" href="/sanitation-policy/nyc/">Sanitation by the numbers</a><a class="btn" href="/o/dsny.html">Their calendar</a><a class="btn" href="/citywide-search.html">Search an address</a></div></div>

  <div class="sec" id="districts"><h2>Every sanitation district</h2>%(quilt)s</div>

  %(foot)s
</div>
''' % {'logo': logo, 'name': E(name), 'short': E(d['name']), 'zone': E(d['zone']), 'zn': d['zone_n'], 'cdname': E(cdname), 'hoods': E(d['hoods']), 'p2': p2, 'addr': E(g['addr']), 'cdcode': d['cdcode'], 'lat': g['lat'], 'lng': g['lng'],
       'stats': ''.join('<div class="stat"><div class="sv">%s</div><div class="sl">%s</div></div>' % (a, E(b)) for a, b in stats), 'most': ('<p class="srcnote" style="font-size:.86rem;color:inherit">%s</p>' % most) if most else '',
       'city': E(g['city']), 'zip': E(g['zip']), 'note': note, 'boardurl': d['board'], 'board': E(board), 'quilt': quilt(d['code']), 'foot': FOOT}
    tail = TAIL.replace("LOGO='/site-icons/dsny-brooklyn-6.png'", "LOGO='%s'" % logo); assert tail != TAIL
    return head(name, desc, d['slug'], logo) + TOP + body + tail
made = 0
for d in D:
    if d['slug'] == 'dsny-brooklyn-6': continue           # build_org_pages.py makes that one
    os.makedirs(os.path.join(ROOT, d['slug']), exist_ok=True)
    open(os.path.join(ROOT, d['slug'], 'index.html'), 'w', encoding='utf-8').write(page(d)); made += 1
# the list of all 59
rows = ''
for b in BOROS:
    rows += '<div class="sec"><h2>%s</h2><ul class="dl">%s</ul></div>\n' % ('The Bronx' if b == 'Bronx' else b, ''.join('<li><a href="/%s"><img src="/elected/dsny/%s.png" alt="" loading="lazy" width="200" height="200"><span><b>DSNY %s</b><span>%s</span><span>Garage: %s</span></span></a></li>' % (d['slug'], d['code'], E(d['name']), E(d['hoods']), E(d['garage']['addr'])) for d in sorted((x for x in D if x['boro'] == b), key=lambda x: x['cd'])))
idx = head('DSNY sanitation districts', 'All 59 DSNY sanitation districts, each with its garage, a map and its numbers. A sanitation district has the same lines and the same number as its community district.', 'dsny', '/app/data/civic/icons/dir-b9b750743db5.png') + TOP + '''<div class="pwrap">

  <div class="phead">
    <span class="pmark"><img src="/app/data/civic/icons/dir-b9b750743db5.png" alt="NYC Department of Sanitation"></span>
    <span>
      <div class="pcrumb"><a href="/" style="color:inherit">bkcb6.app</a> &middot; <a href="/govhub.html" style="color:inherit">Government</a></div>
      <h1>DSNY sanitation districts</h1>
      <div class="pseat">59 districts &middot; 7 zones</div>
    </span>
  </div>

  <div class="sec introsec"><div class="bio dmintro"><p>A sanitation district has the same lines and the same number as its community district: Brooklyn Community District 6 is <a href="/dsny-brooklyn-6">DSNY Brooklyn 6</a>. Each one has its garage, a map and its numbers.</p></div></div>

%s
  %s
</div>
<script src="/assets/site-bar.js?v=1" defer></script>
</body></html>''' % (rows, FOOT)
os.makedirs(os.path.join(ROOT, 'dsny'), exist_ok=True); open(os.path.join(ROOT, 'dsny', 'index.html'), 'w', encoding='utf-8').write(idx)
print('district pages', made, '| list page 1')
