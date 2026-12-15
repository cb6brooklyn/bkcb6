#!/usr/bin/env python3
"""The District Attorneys' own logos on their Directory tiles, profile pages and in the apps.

Four of the five (Bragg, Clark, Katz, McMahon) showed a borough seal in the Directory, the Quilt and the apps,
while the site already holds each one's logo in elected/. This copies those logos to where the apps and the
Directory read an official's logo, draws the Directory tile from it the same way scripts/app_directory_tiles.py
does, and points every file that named the old tile at the new one. Run once; rerunning changes nothing.
"""
import hashlib, io, json, os, subprocess, sys
from PIL import Image, ImageChops
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
DAS = {'dabragg': 'bragg', 'daclark': 'clark', 'dakatz': 'katz', 'damcmahon': 'mcmahon'}
CW = CH = 300


def tile(src):
    im = Image.open(src).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); flat = Image.alpha_composite(bg, im).convert('RGB')
    box = ImageChops.difference(flat, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 18 else 0).getbbox()
    if box and (box[2] - box[0]) * (box[3] - box[1]) > 0.05 * im.width * im.height: im = im.crop(box)
    c = Image.new('RGB', (CW, CH), (255, 255, 255))
    sc = min((CW - 30) / im.width, (CH - 30) / im.height)
    im = im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.LANCZOS)
    c.paste(im, ((CW - im.width) // 2, (CH - im.height) // 2), im)
    buf = io.BytesIO(); c.quantize(colors=128, method=Image.Quantize.FASTOCTREE).save(buf, format='PNG', optimize=True)
    data = buf.getvalue()
    name = 'dir-' + hashlib.sha1(data).hexdigest()[:12]
    out = 'app/data/civic/icons/%s.png' % name
    if not os.path.exists(out): open(out, 'wb').write(data)
    return name


d = json.load(open('profiles/dir.json', encoding='utf-8'))
rows = {x[1]: x for x in d['E']}
used = {}
for x in d['E']: used[x[2]] = used.get(x[2], 0) + 1
changed = 0
for slug, last in DAS.items():
    src = 'elected/%s.png' % last
    for dst in ('app/data/civic/officials/%s.png' % slug, 'app/data/civic/orgs/logos/off-%s.png' % slug):
        im = Image.open(src).convert('RGB'); buf = io.BytesIO(); im.save(buf, format='PNG', optimize=True)
        if not os.path.exists(dst) or open(dst, 'rb').read() != buf.getvalue(): open(dst, 'wb').write(buf.getvalue())
    old = rows['/%s/' % slug][2]; new = tile('app/data/civic/officials/%s.png' % slug)
    if old == new: print(slug, 'already', new); continue
    if used.get(old, 0) != 1: sys.exit('%s: tile %s is shared by %d listings; not replaced' % (slug, old, used.get(old, 0)))
    files = [f for f in subprocess.run(['git', 'grep', '-l', old], capture_output=True, text=True).stdout.split('\n') if f and f != 'app/manifest.json']
    for f in files:
        s = open(f, encoding='utf-8').read(); open(f, 'w', encoding='utf-8').write(s.replace(old, new))
    changed += len(files); print(slug, old, '->', new, len(files), 'files')
print('files changed:', changed)
