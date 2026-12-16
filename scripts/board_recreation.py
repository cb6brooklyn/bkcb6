#!/usr/bin/env python3
"""Things to do in each community district, for the layer pills on the board profile's map.

Reads data/nyc-recreation.json (NYC Parks athletic facilities, the file behind bkcb6.app/activities.html) and writes one
small file per board, data/recreation/cb-<borocd>.json. Courts or fields of the same kind that sit side by side
(within 120 meters) become one marker with a count. The labels, icons and colors are read from activities.html so
both maps use the same ones. Run from the repo root:  python3 scripts/board_recreation.py
"""
import json, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'data/nyc-recreation.json'
PAGE = ROOT / 'activities.html'
OUT = ROOT / 'data/recreation'
NEAR = 120.0      # meters


def js_map(page, name):
    m = re.search(name + r"\s*=\s*\{(.*?)\};", page, re.S)
    out = {}
    for k, v in re.findall(r"'([A-Z]+)'\s*:\s*'((?:\\.|[^'\\])*)'", m.group(1)):
        out[k] = json.loads('"' + v + '"')      # 🏀 pairs become the character
    return out


def meters(a, b):
    ky = 111320.0
    kx = ky * math.cos(math.radians((a[0] + b[0]) / 2))
    return math.hypot((a[0] - b[0]) * ky, (a[1] - b[1]) * kx)


def main():
    page = PAGE.read_text(encoding='utf-8')
    labels, icons, colors = js_map(page, 'ACT_LABELS'), js_map(page, 'ACT_ICONS'), js_map(page, 'ACT_COLORS')
    rows = json.loads(SRC.read_text(encoding='utf-8'))
    by_cd = {}
    for r in rows:
        by_cd.setdefault(str(r.get('c') or ''), []).append(r)
    OUT.mkdir(parents=True, exist_ok=True)
    boards = [b * 100 + n for b, top in ((1, 12), (2, 12), (3, 18), (4, 14), (5, 3)) for n in range(1, top + 1)]
    made, total = 0, 0
    for cd in boards:
        recs = by_cd.get(str(cd), [])
        acts = []
        for code in labels:                       # the page's own order
            mine = [r for r in recs if code in r['a']]
            if not mine:
                continue
            groups = []                           # [lat sum, lng sum, count, park]
            for r in sorted(mine, key=lambda r: (r['n'], r['y'], r['x'])):
                for g in groups:
                    if g[3] == r['n'] and meters((g[0] / g[2], g[1] / g[2]), (r['y'], r['x'])) <= NEAR:
                        g[0] += r['y']; g[1] += r['x']; g[2] += 1
                        break
                else:
                    groups.append([r['y'], r['x'], 1, r['n']])
            pts = [[round(g[0] / g[2], 5), round(g[1] / g[2], 5), g[3], g[2]] for g in groups]
            assert sum(p[3] for p in pts) == len(mine)
            acts.append({'k': code, 'l': labels[code], 'i': icons.get(code, ''), 'c': colors.get(code, '#3fa35a'),
                         'n': len(mine), 'parks': len({r['n'] for r in mine}), 'p': pts})
        doc = {'cd': str(cd), 'total': len(recs), 'parks': len({r['n'] for r in recs}), 'acts': acts}
        (OUT / ('cb-%d.json' % cd)).write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
        made += 1; total += len(recs)
    in_boards = sum(len(v) for k, v in by_cd.items() if k.isdigit() and int(k) in boards)
    assert total == in_boards
    print('wrote', made, 'files;', total, 'facilities in the 59 boards of', len(rows), 'citywide;',
          len(rows) - total, 'are in parks and joint areas outside any board')


if __name__ == '__main__':
    sys.exit(main())
