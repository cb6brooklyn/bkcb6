#!/usr/bin/env python3
"""Every Directory logo grid in every app drawn like the Quilts (bkcb6.app/quilts/): squares four across, edge to edge, no
captions, the logo filling its square. Where a logo is shared by more than one listing in the same grid (a chain, a school
system), the square shows the logo smaller with the listing's name under it, as the Quilts do.

Finds the logo-card grids in civic/ui/*/screens.json (an "each" whose item is a tapped logo image with its title under it)
and redraws them; marks "qn" on the rows of the files those grids read whose logo is shared. Rerunnable."""
import glob, json, os, re

def dump(raw, D):
    """Write D back in the file's own format, so only what changed shows as changed."""
    m = re.match(r'\{\n( +)', raw)
    if m: out = json.dumps(D, ensure_ascii=False, indent=len(m.group(1)))
    elif re.match(r'\{"[^"]*": ', raw): out = json.dumps(D, ensure_ascii=False)
    else: out = json.dumps(D, ensure_ascii=False, separators=(',', ':'))
    return out + ('\n' if raw.endswith('\n') else '')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
SQ = 90   # a square, four across a phone screen

def quilt_item(field):
    t = '{%s}' % field
    return {'type': 'v', 'spacing': 0, 'dest': '{dest}', 'maxWidth': 'full', 'bg': 'white', 'children': [
        {'type': 'image', 'tile': t, 'fit': 'fill', 'height': SQ, 'maxWidth': 'full', 'when': {'empty': 'qn'}},
        {'type': 'v', 'spacing': 2, 'height': SQ, 'pad': [4, 4], 'maxWidth': 'full', 'align': 'top', 'when': {'has': 'qn'}, 'children': [
            {'type': 'image', 'tile': t, 'height': 50, 'maxWidth': 'full', 'align': 'center'},
            {'type': 'text', 'text': '{qn}', 'size': 9, 'weight': 'bold', 'lines': 3, 'scale': 0.8, 'color': 'ink',
             'textAlign': 'center', 'maxWidth': 'full', 'align': 'center'}]}]}

def card_field(item):
    """The tile field of a logo card ({tile} or {cover}), or None if this is not one."""
    if not isinstance(item, dict) or item.get('dest') != '{dest}': return None
    kids = item.get('children') or []
    if not kids or kids[0].get('type') != 'image': return None
    m = re.fullmatch(r'\{(\w+)\}', str(kids[0].get('tile', '')))
    if not m: return None
    if item.get('type') == 'v' and any(k.get('type') == 'text' and k.get('text') == '{title}' for k in kids[1:]): return m.group(1)
    if item.get('children') and item['children'][0].get('fit') == 'fill' and len(kids) == 2: return m.group(1)   # already a quilt
    return None

sources = {}   # data file -> {at path: tile field}
def walk(o):
    n = 0
    if isinstance(o, dict):
        if o.get('type') == 'each':
            fld = card_field(o.get('item'))
            if fld:
                o['columns'] = 4; o['spacing'] = 0; o['item'] = quilt_item(fld); n += 1
                d = o.get('data') or {}
                if d.get('file') and d.get('at'): sources.setdefault(d['file'], {})[d['at']] = fld
        for v in o.values(): n += walk(v)
    elif isinstance(o, list):
        for v in o: n += walk(v)
    return n

total = 0
for f in sorted(glob.glob(P('app/data/civic/ui/*/screens.json'))):
    raw = open(f, encoding='utf-8').read(); S = json.loads(raw)
    n = walk(S)
    if n:
        open(f, 'w', encoding='utf-8').write(dump(raw, S))
        total += n

def mark(rows, fld):
    if not isinstance(rows, list): return 0
    from collections import Counter
    c = Counter(r.get(fld) for r in rows if isinstance(r, dict) and r.get(fld))
    k = 0
    for r in rows:
        if not isinstance(r, dict): continue
        if r.get(fld) and c[r[fld]] > 1:
            if r.get('qn') != r.get('title'): r['qn'] = r.get('title', ''); k += 1
        elif 'qn' in r: del r['qn']; k += 1
    return k

marked = 0
for rel, ats in sources.items():
    fp = P('app/data', rel)
    if not os.path.exists(fp): continue
    raw = open(fp, encoding='utf-8').read(); D = json.loads(raw); ch = 0
    for at, fld in ats.items():
        o = D
        for part in at.split('.'):
            o = o.get(part) if isinstance(o, dict) else None
        ch += mark(o, fld)
    if ch:
        open(fp, 'w', encoding='utf-8').write(dump(raw, D))
        marked += ch
print('quilt grids:', total, '| data files:', len(sources), '| shared-logo rows marked:', marked)
