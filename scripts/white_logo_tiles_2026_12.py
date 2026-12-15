#!/usr/bin/env python3
"""White logos were blank squares in the Directory and the Quilt: a white logo drawn on a white tile shows nothing.

For every listing whose tile is blank and whose logo file is a white logo (its shape is in the transparency),
this draws the tile on the site's navy, exactly as scripts/app_directory_tiles.py now does, and points that
listing's entries at the new tile: the web Directory, the apps' Directory lists and map, the link logos and the
listing's own page. Listings that share the blank tile but have no logo file to draw are left as they are and
printed. Run once; rerunning changes nothing.
"""
import glob, hashlib, io, json, os, re
from PIL import Image, ImageChops
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CW = CH = 300


def tile(src):
    """The tile for a logo file, or None when the logo would not be drawn on navy."""
    im = Image.open(src).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); flat = Image.alpha_composite(bg, im).convert('RGB')
    box = ImageChops.difference(flat, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 18 else 0).getbbox()
    if box: return None
    solid = im.getchannel('A').point(lambda v: 255 if v > 40 else 0); ab = solid.getbbox()
    if not ab or solid.histogram()[255] >= 0.9 * im.width * im.height: return None
    im = im.crop(ab)
    c = Image.new('RGB', (CW, CH), (13, 27, 75))
    sc = min((CW - 30) / im.width, (CH - 30) / im.height)
    im = im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.LANCZOS)
    c.paste(im, ((CW - im.width) // 2, (CH - im.height) // 2), im)
    buf = io.BytesIO(); c.quantize(colors=128, method=Image.Quantize.FASTOCTREE).save(buf, format='PNG', optimize=True)
    data = buf.getvalue(); name = 'dir-' + hashlib.sha1(data).hexdigest()[:12]
    out = 'app/data/civic/icons/%s.png' % name
    if not os.path.exists(out): open(out, 'wb').write(data)
    return name


def is_blank(icon):
    f = 'app/data/civic/icons/%s.png' % icon
    if not os.path.exists(f): return False
    h = Image.open(f).convert('L').histogram()
    return sum(h[:236]) < 0.004 * sum(h)


J = lambda f: json.load(open(f, encoding='utf-8'))
dirj = J('profiles/dir.json')
logo = {}
for r in J('profiles/tiles.json')['tiles']: logo.setdefault(r[1], r[2])
site = {}
for p in J('app/data/civic/orgs/orgs-profiles.json')['profiles']:
    links = p.get('links') or []
    full = [l[1] for l in links if l[1].startswith('https://bkcb6.app/')]; web = [l[1] for l in links if l[0] in ('Website', 'Their website')]
    if full and web: site[full[0].replace('https://bkcb6.app', '')] = re.sub(r'^https?://(www\.)?', '', web[0]).rstrip('/')
blank_cache = {}
todo, left = [], []
for x in dirj['E']:
    ic = x[2]
    if ic.startswith('dir-k-'): continue
    if ic not in blank_cache: blank_cache[ic] = is_blank(ic)
    if not blank_cache[ic]: continue
    src = (logo.get(x[1]) or '').lstrip('/')
    new = tile(src) if src and os.path.exists(src) and '/icons/' not in src else None
    (todo if new else left).append((x[0], x[1], ic, new))
print(len(todo), 'white logos redrawn on navy;', len(left), 'blank tiles with no logo file to draw:')
for n, u, ic, _ in left: print('   ', n, u)

by_old = {}
for n, u, old, new in todo: by_old.setdefault(old, []).append((n, u, new))
R = lambda f: open(f, encoding='utf-8').read()
def W(f, s, was):
    if s != was: open(f, 'w', encoding='utf-8').write(s)
    return s != was
q = lambda v: json.dumps(v, ensure_ascii=False)
touched = set()
# 1. the web Directory: the listing's own row
s = was = R('profiles/dir.json')
for n, u, old, new in todo: s = s.replace('%s,"%s"' % (q(u), old), '%s,"%s"' % (q(u), new))
if W('profiles/dir.json', s, was): touched.add('profiles/dir.json')
# 2. the apps' lists and map. Their entries are flat objects: a list entry names the listing by title and by
#    where it opens (dest); a map pin only by where it opens. The title gives the dest, the dest finds the pins.
FLAT = re.compile(r'\{[^{}]*\}')
files = glob.glob('app/data/civic/ui/*/tools.json') + glob.glob('app/data/civic/directory-in/*.json') + glob.glob('app/data/civic/directory-map/*.geojson')
text = {f: R(f) for f in files}
dest = {}
for f in files:
    for m in FLAT.finditer(text[f]):
        b = m.group(0)
        for old, rows in by_old.items():
            if old not in b: continue
            for n, u, new in rows:
                if re.search(r'"title":\s*' + re.escape(q(n)) + r'\s*[,}]', b):
                    d = re.search(r'"dest":\s*("(?:[^"\\]|\\.)*")', b)
                    if d: dest[(old, d.group(1))] = new
n_changed = 0
for f in files:
    def sub(m):
        global n_changed
        b = m.group(0)
        for old in by_old:
            if old in b:
                d = re.search(r'"(?:dest|d)":\s*("(?:[^"\\]|\\.)*")', b)
                new = dest.get((old, d.group(1))) if d else None
                if new: n_changed += 1; return b.replace(old, new)
        return b
    if W(f, FLAT.sub(sub, text[f]), text[f]): touched.add(f)
print('app list and map entries changed:', n_changed)
# 3. link logos: by the listing's own path, and by its website
for f in glob.glob('assets/link-logos/*.json'):
    s = was = R(f); m = json.loads(s)
    for k, v in m.items():
        if not isinstance(v, str): continue
        for n, u, new in by_old.get(v.split('.')[0], []):
            path = re.sub(r'(\.html|/)$', '', u)
            if k == path or (site.get(u) and (site[u] == k or site[u].startswith(k + '/'))):
                s = s.replace('%s:%s' % (q(k), q(v)), '%s:%s' % (q(k), q(new + '.png'))); break
    if W(f, s, was): touched.add(f)
# 4. the listing's own page
for n, u, old, new in todo:
    f = u.strip('/'); f = f if f.endswith('.html') else f + '/index.html'
    if not os.path.exists(f) and os.path.exists(u.strip('/') + '.html'): f = u.strip('/') + '.html'
    if os.path.exists(f):
        s = R(f)
        if W(f, s.replace(old, new), s): touched.add(f)
    print('   ', n, old, '->', new)
print('files changed:', len(touched))
