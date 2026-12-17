#!/usr/bin/env python3
"""The pack files for each board's own app (MNCB7 is the model): its screens (ui/<app>), its colors
(variants/<app>/civic/mapstyle.json) and its profile Home (civic/<app>/profile.json).

Screens are MNCB7's (app/data/civic/ui/mn7) with the board's name and neighborhoods in place of Manhattan CB7's;
colors are the board's own from its front door (/<slug>/data.json theme). Run after the MNCB7 files change.

  python3 scripts/build_board_apps.py            every board listed in BOARDS
  python3 scripts/build_board_apps.py 301 302    only those
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BORO = {'1': ('Manhattan', 'MN', 'mn'), '2': ('Bronx', 'BX', 'bx'), '3': ('Brooklyn', 'BK', 'bk'), '4': ('Queens', 'QN', 'qn'), '5': ('Staten Island', 'SI', 'si')}
# The board apps (every Brooklyn board but CB6, which is BKCB6, and Manhattan CB7), plus CB6's focus Home: the
# borough apps (BKCB, BK Borough President) can focus on any one of the 18 Brooklyn boards and draw its ui/bk<n> Home.
BOARDS = ['107'] + [f'3{n:02d}' for n in range(1, 19)] + ['501', '502', '503'] + [f'1{n:02d}' for n in range(1, 13) if n != 7] + [f'4{n:02d}' for n in range(1, 15)] + [f'2{n:02d}' for n in range(1, 13)]


def app_of(cd):
    return BORO[cd[0]][2] + str(int(cd[1:]))


def hexmix(h, w, t):
    h = h.lstrip('#'); a = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(round(x * (1 - t) + w * t) for x in a)


def main(cds):
    mn = os.path.join(ROOT, 'app/data/civic/ui/mn7')
    for cd in cds:
        app = app_of(cd)
        boro, bc, bs = BORO[cd[0]]
        num = int(cd[1:])
        front = json.load(open(os.path.join(ROOT, f'{bs}cb{num}/data.json')))
        label, name = front['label'], front['board']['name']
        hoods = front['board'].get('hoods_text', '')
        th = front['theme']
        if cd != '107':
            rep = [('Manhattan Community Board 7, the Upper West Side and Manhattan Valley, from 59th to 110th Street', f'{name}: {hoods}'),
                   ('Manhattan Community Board 7: the Upper West Side and Manhattan Valley, from 59th to 110th Street', f'{name}: {hoods}'),
                   ('Manhattan Community Board 7', name), ('Manhattan CB7', f'{boro} CB{num}'), ('MNCB7', label),
                   ('opened on board 107', f'opened on board {cd}')]
            out = os.path.join(ROOT, f'app/data/civic/ui/{app}')
            os.makedirs(out, exist_ok=True)
            for f in sorted(os.listdir(mn)):
                s = open(os.path.join(mn, f), encoding='utf-8').read()
                d = json.loads(s)

                def walk(o):
                    if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
                    if isinstance(o, list): return [walk(v) for v in o]
                    if isinstance(o, str) and any(a in o for a, _ in rep):
                        for a, b in rep: o = o.replace(a, b)
                    return o
                d = walk(d)
                if f == 'home.json' and cd[0] == '3':
                    # Every Brooklyn board app carries the Borough President's community board application pill, under the next meeting.
                    bh = json.load(open(os.path.join(ROOT, 'app/data/civic/ui/beyond/home.json')))
                    pill = next(x for x in bh['home@3'] if x.get('id') == 'cb-apply')
                    for k in ('home', 'home@2', 'home@3'):
                        if k in d and not any(x.get('id') == 'cb-apply' for x in d[k]):
                            i = next((j + 1 for j, x in enumerate(d[k]) if x.get('id') == 'next-meeting'), 2)
                            d[k].insert(i, pill)
                s = json.dumps(d, indent=1, ensure_ascii=False)
                # MNCB7's colors written into its screens become this board's
                s = s.replace('#0c306c', th['deep']).replace('#2f7fd0', th['accent'])
                open(os.path.join(out, f), 'w', encoding='utf-8').write(s)
            # colors
            m = json.load(open(os.path.join(ROOT, 'app/data/variants/mn7/civic/mapstyle.json')))
            swap = {'#0c306c': th['deep'], '#0c549c': th['blue'], '#2f7fd0': th['accent'], '#f3f7fc': th['tint']}
            for k, v in list(m['colors'].items()):
                if isinstance(v, str) and v.lower()[:7] in swap: m['colors'][k] = swap[v.lower()[:7]] + v[7:]
            m['colors'].update({'theme.cb6Navy': th['blue'], 'theme.cb6NavyDeep': th['deep'], 'theme.cb6Orange': th['accent'], 'theme.cb6Paper': th['tint']})
            m['about'] = m['about'].replace('app/data/variants/mn7/civic/mapstyle.json', f'app/data/variants/{app}/civic/mapstyle.json').replace("Manhattan CB7's blue", f"{label}'s colors")
            vd = os.path.join(ROOT, f'app/data/variants/{app}/civic')
            os.makedirs(vd, exist_ok=True)
            json.dump(m, open(os.path.join(vd, 'mapstyle.json'), 'w'), indent=1, ensure_ascii=False)
        subprocess.run([sys.executable, os.path.join(ROOT, 'scripts/build_board_app_profile.py'), cd, app], check=True)
        print(cd, app, label)


if __name__ == '__main__':
    main(sys.argv[1:] or BOARDS)
