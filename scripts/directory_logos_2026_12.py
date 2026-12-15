#!/usr/bin/env python3
"""Nineteen Directory listings get their real logo: CUNY (it showed the School of Professional Studies mark) and
eighteen whose tile was a blank white square because no usable logo was on file.

Each logo is the one the organization uses on its own website (address beside each entry below) and is kept in
app/data/civic/orgs/logos/. Where the Drive folders "NYC Council Funded Organizations - Logos" and "Health system
logos" already hold the logo, the tile follows that copy: the same mark on the same background color (BG below),
and Maimonides Midwood uses the same Maimonides logo as the Medical Center. The tile is drawn exactly as scripts/app_directory_tiles.py draws it (white and very
pale logos on the site's navy), and only that listing's entries are pointed at it: the web Directory, the apps'
Directory lists and map, the link logos, the profile and the listing's own page. Run once; rerunning changes nothing.
"""
import glob, hashlib, io, json, os, re
from PIL import Image, ImageChops, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
L = 'app/data/civic/orgs/logos/'
# listing: (logo file, taken from, 'file' = the profile names the logo file / 'tile' = the profile names the drawn tile)
LOGOS = {
 '/agencies/cuny/': ('agency-cuny.png', 'https://www.cuny.edu/wp-content/uploads/sites/4/media-assets/logo-sq.png', 'file'),
 '/cbo/aid-for-life-international/': ('logo-cbo-aid-for-life-international.png', 'https://aidforlifeintl.org/wp-content/uploads/2026/02/aid_for_life_negativo.png', 'tile'),
 '/cbo/a-very-special-place/': ('logo-cbo-a-very-special-place.png', 'https://img1.wsimg.com/isteam/ip/ec8c8460-0f39-402d-bd10-012e17294d39/AVSP%20White%20transparent.png', 'tile'),
 '/cbo/brooklyn-bridge-manhattan/': ('logo-cbo-brooklyn-bridge-manhattan.png', 'https://img1.wsimg.com/isteam/ip/318be5b8-4155-420d-a82e-bb330765f248/GothamPark_RGB_KOW_OneLine.png', 'tile'),
 '/cbo/collective-focus-resource-hub/': ('logo-cbo-collective-focus-resource-hub.png', 'https://freight.cargo.site/t/original/i/O2969229331260223603167767892902/CollectiveFocus_BrandBook_R1-06.ico', 'tile'),
 '/cbo/drive-change/': ('logo-cbo-drive-change.png', 'https://i0.wp.com/drivechangenyc.org/wp-content/uploads/2025/11/Drive-change-logo-black.png', 'tile'),
 '/cbo/film-fleadh-foundation/': ('logo-cbo-film-fleadh-foundation.png', 'https://thecraicfest.com/media_cache/userFiles/uploads/logos/max800/craicfest_logo_lg.png', 'tile'),
 '/cbo/liberated-success/': ('logo-cbo-liberated-success.png', 'https://img1.wsimg.com/isteam/ip/487f3578-34ba-45b6-871b-40ab4107d5dc/LS_Logo_Vert_Tag_White_NOT_FINAL%404x.png', 'tile'),
 '/cbo/people-s-theatre-project/': ('logo-cbo-people-s-theatre-project.png', 'https://thepeoplestheatre.org/wp-content/uploads/2025/02/the-peoples-theatre-logo.png', 'tile'),
 '/cbo/queens-jewish-community-council/': ('logo-cbo-queens-jewish-community-council.png', 'https://qjcc.org/wp-content/uploads/2022/03/QJCCTransp2_WHITE.png', 'tile'),
 '/cbo/the-american-museum-of-lesbian-gay-bisexual-transgender-history-cultur/': ('logo-cbo-the-american-museum-of-lesbian-gay-bisexual-transgender-history-cultur.png', 'https://americanlgbtqmuseum.org/ (the lockup in the page header, drawn in white)', 'tile'),
 '/cbo/united-war-veterans-council/': ('logo-cbo-united-war-veterans-council.png', 'https://www.uwvc.org/logos/uwvc-white.png', 'tile'),
 '/hospital/maimonides-medical-center-1305': ('health-maimonides-medical-center.png', 'https://maimo.org/wp-content/uploads/2022/03/Maimonides-Logo_MMC_Horizontal-CMYK.png', 'tile'),
 '/hospital/maimonides-midwood-community-hospital-1293': ('health-maimonides-medical-center.png', 'https://maimo.org/wp-content/uploads/2022/03/Maimonides-Logo_MMC_Horizontal-CMYK.png', 'tile'),
 '/biz/the-biggie-experience-503-atlantic-avenue.html': ('biz-the-biggie-experience.png', 'https://images.squarespace-cdn.com/content/v1/65baad00217f4e681bc58b2a/8c07593d-57e9-4c50-98ca-6ce236ac7467/TBE_LOGO_FINAL.pdf+%281%29.png', 'file'),
 '/biz/boy-luv-girl-147-atlantic-avenue.html': ('biz-boy-luv-girl.png', 'https://images.squarespace-cdn.com/content/v1/61c36446d1ea20119cd78370/f8b88932-61dd-443f-81c2-25ac8386d126/new_logo.png', 'file'),
 '/biz/boy-luv-girl-inc-105-atlantic-ave.html': ('biz-boy-luv-girl.png', 'https://images.squarespace-cdn.com/content/v1/61c36446d1ea20119cd78370/f8b88932-61dd-443f-81c2-25ac8386d126/new_logo.png', 'file'),
 '/biz/the-brazen-head-228-230-atlantic-avenue.html': ('biz-the-brazen-head.png', 'https://static.spotapps.co/web/brazenheadbrooklyn--com/custom/logo.png', 'file'),
 '/supermarket/food-garden-market-740672': ('mkt-food-garden-market.png', 'https://foodgardenmarket.com/wp-content/uploads/2023/12/fgm_logo-2.png', 'file'),
}
# the background each of these logos sits on in the copy kept in Drive
BG = {
 '/cbo/a-very-special-place/': (59, 132, 187), '/cbo/aid-for-life-international/': (4, 95, 192),
 '/cbo/queens-jewish-community-council/': (62, 47, 23), '/cbo/united-war-veterans-council/': (30, 61, 105),
 '/cbo/the-american-museum-of-lesbian-gay-bisexual-transgender-history-cultur/': (79, 190, 180),
 '/cbo/brooklyn-bridge-manhattan/': (111, 121, 62),
}
# links to these websites show the listing's logo too
WEB = {'thebiggieexperience.com': '/biz/the-biggie-experience-503-atlantic-avenue.html', 'priorityfitnesstraining.com': '/biz-priority-fitness/',
       'ferrarocollision.com': '/biz/r-ferraro-collision.html', 'boyluvgirl.com': '/biz/boy-luv-girl-147-atlantic-avenue.html'}
CW = CH = 300


def tile(src, bg_color=None):
    im = Image.open(src).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); flat = Image.alpha_composite(bg, im).convert('RGB')
    box = ImageChops.difference(flat, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 18 else 0).getbbox()
    solid = im.getchannel('A').point(lambda v: 255 if v > 40 else 0); ab = solid.getbbox(); n_solid = solid.histogram()[255]
    navy = bool(ab) and n_solid < 0.9 * im.width * im.height and sum(im.convert('L').histogram(mask=solid)[:200]) < 0.05 * n_solid
    if bg_color and ab: navy = True
    if navy: im = im.crop(ab)
    elif box and (box[2] - box[0]) * (box[3] - box[1]) > 0.05 * im.width * im.height: im = im.crop(box)
    c = Image.new('RGB', (CW, CH), (bg_color or (13, 27, 75)) if navy else (255, 255, 255))
    sc = min((CW - 30) / im.width, (CH - 30) / im.height)
    im = im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.LANCZOS)
    c.paste(im, ((CW - im.width) // 2, (CH - im.height) // 2), im)
    buf = io.BytesIO(); c.quantize(colors=128, method=Image.Quantize.FASTOCTREE).save(buf, format='PNG', optimize=True)
    data = buf.getvalue(); name = 'dir-' + hashlib.sha1(data).hexdigest()[:12]
    out = 'app/data/civic/icons/%s.png' % name
    if not os.path.exists(out): open(out, 'wb').write(data)
    return name


R = lambda f: open(f, encoding='utf-8').read()
touched = set()
def W(f, s, was):
    if s != was: open(f, 'w', encoding='utf-8').write(s); touched.add(f)
q = lambda v: json.dumps(v, ensure_ascii=False)

dirj = json.loads(R('profiles/dir.json')); rows = {x[1]: x for x in dirj['E']}
prof_text = R('app/data/civic/orgs/orgs-profiles.json'); profs = json.loads(prof_text)['profiles']
by_url, site = {}, {}
for p in profs:
    links = p.get('links') or []
    full = [l[1].replace('https://bkcb6.app', '') for l in links if l[1].startswith('https://bkcb6.app/')]
    web = [l[1] for l in links if l[0] in ('Website', 'Their website')]
    if full: by_url.setdefault(full[0], p)
    if full and web: site[full[0]] = re.sub(r'^https?://(www\.)?', '', web[0]).rstrip('/')
todo = []   # (name, url, old tile, new tile)
for u, (fn, src, mode) in LOGOS.items():
    old = rows[u][2]; new = tile(L + fn, BG.get(u))
    todo.append((rows[u][0], u, old, new))
    # the profile's own logo
    p = by_url.get(u.replace('.html', '') if u not in by_url else u) or by_url.get(u)
    if p is None: print('no profile for', u); continue
    want = fn if mode == 'file' else '../../icons/%s.png' % new
    i = prof_text.find('"slug": %s' % q(p['slug'])); j = prof_text.find('"logo": ', i); k = prof_text.find('"slug": ', i + 8)
    if i < 0 or j < 0 or (0 < k < j): print('profile logo not found for', u); continue
    e = prof_text.find('\n', j); cur = prof_text[j:e]; neu = '"logo": %s,' % q(want)
    if cur != neu: prof_text = prof_text[:j] + neu + prof_text[e:]
W('app/data/civic/orgs/orgs-profiles.json', prof_text, R('app/data/civic/orgs/orgs-profiles.json'))
for extra_url in WEB.values():
    if extra_url not in LOGOS: todo.append((rows[extra_url][0], extra_url, None, rows[extra_url][2]))

# 1. the web Directory row, and the logo the tiles view names
s = was = R('profiles/dir.json')
for n, u, old, new in todo:
    if old and old != new: s = s.replace('%s,"%s"' % (q(u), old), '%s,"%s"' % (q(u), new))
W('profiles/dir.json', s, was)
s = was = R('profiles/tiles.json')
for n, u, old, new in todo:
    if u not in LOGOS: continue
    fn, src, mode = LOGOS[u]; want = '/' + L + (fn if mode == 'file' else '../../icons/%s.png' % new)
    s = re.sub(re.escape(q(u)) + r',"[^"]*"', lambda m: '%s,%s' % (q(u), q(want)), s)
W('profiles/tiles.json', s, was)
# 2. the apps' lists (title and dest) and map pins (dest)
FLAT = re.compile(r'\{[^{}]*\}')
files = glob.glob('app/data/civic/ui/*/tools.json') + glob.glob('app/data/civic/directory-in/*.json') + glob.glob('app/data/civic/directory-map/*.geojson')
text = {f: R(f) for f in files}
dest = {}
olds = {}
for n, u, old, new in todo:
    if old and old != new: olds.setdefault(old, []).append((n, u, new))
for f in files:
    for m in FLAT.finditer(text[f]):
        b = m.group(0)
        for old, rs in olds.items():
            if old not in b: continue
            for n, u, new in rs:
                if re.search(r'"title":\s*' + re.escape(q(n)) + r'\s*[,}]', b):
                    d = re.search(r'"dest":\s*("(?:[^"\\]|\\.)*")', b)
                    if d: dest[(old, d.group(1))] = (new, u)
count = {}
for f in files:
    def sub(m):
        b = m.group(0)
        for old in olds:
            if old in b:
                d = re.search(r'"(?:dest|d)":\s*("(?:[^"\\]|\\.)*")', b)
                hit = dest.get((old, d.group(1))) if d else None
                if hit: count[hit[1]] = count.get(hit[1], 0) + 1; return b.replace(old, hit[0])
        return b
    W(f, FLAT.sub(sub, text[f]), text[f])
# 3. link logos: by the listing's own path, and by its website
for f in glob.glob('assets/link-logos/*.json'):
    s = was = R(f); m = json.loads(s)
    for k, v in m.items():
        if not isinstance(v, str): continue
        for n, u, old, new in todo:
            path = re.sub(r'(\.html|/)$', '', u)
            if k == path or WEB.get(k) == u or (site.get(u) and (site[u] == k or site[u].startswith(k + '/'))):
                if v != new + '.png': s = s.replace('%s:%s' % (q(k), q(v)), '%s:%s' % (q(k), q(new + '.png')))
                break
    W(f, s, was)
# 4. the listing's own page
for n, u, old, new in todo:
    if not old or old == new: continue
    f = u.strip('/'); f = f if f.endswith('.html') else (f + '/index.html' if os.path.isdir(f) else f + '.html')
    if os.path.exists(f):
        s = R(f); W(f, s.replace(old, new), s)
    print('   %-60s %s -> %s  app entries %d' % (n[:60], old, new, count.get(u, 0)))

# CUNY in the Agency Directory: the same logo on its 700x700 tile, as scripts/build_agencies.py draws it
src = json.loads(R('assets/agency-logos/sources.json'))
if src.get('cuny', {}).get('url') != LOGOS['/agencies/cuny/'][1]:
    src['cuny'] = {'url': LOGOS['/agencies/cuny/'][1], 'ext': '.png'}
    raw = R('assets/agency-logos/sources.json'); ind = 1 if raw.startswith('{\n "') else 2 if raw.startswith('{\n  "') else None
    W('assets/agency-logos/sources.json', json.dumps(src, ensure_ascii=False, indent=ind) if ind else json.dumps(src, ensure_ascii=False, separators=(',', ':')), raw)
lg = Image.open('assets/agency-logos/cuny.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
a = lg.getchannel('A').point(lambda v: 255 if v > 30 else 0); h = lg.convert('L').histogram(mask=a); bright = sum(i * v for i, v in enumerate(h)) / max(1, sum(h))
NAVY, ORANGE, LINE = (13, 27, 75), (244, 121, 32), (229, 226, 219); S = 700
bg = NAVY if bright > 225 else (255, 255, 255)
im = Image.new('RGB', (S, S), bg); d = ImageDraw.Draw(im)
sc = min((S - 140) / lg.width, (S - 180) / lg.height); lg = lg.resize((max(1, int(lg.width * sc)), max(1, int(lg.height * sc))), Image.LANCZOS)
im.paste(lg, ((S - lg.width) // 2, (S - 28 - lg.height) // 2), lg); d.rectangle([0, S - 28, S, S], fill=ORANGE)
if bg != NAVY: d.rectangle([0, 0, S - 1, S - 1], outline=LINE, width=2)
buf = io.BytesIO(); im.convert('P', palette=Image.ADAPTIVE, colors=128).save(buf, format='PNG', optimize=True)
if not os.path.exists('site-icons/agencies/cuny.png') or open('site-icons/agencies/cuny.png', 'rb').read() != buf.getvalue():
    open('site-icons/agencies/cuny.png', 'wb').write(buf.getvalue()); touched.add('site-icons/agencies/cuny.png')
print('files changed:', len(touched))
