#!/usr/bin/env python3
"""The board profile pages (/cb-xx-n.html) wear the same look as the board front doors.

Reads assets/boardfront/front.css and writes assets/boardfront/profile.css: every rule scoped under #bpa
(the app shell board-profile.js builds), so the styles cannot reach the data sections further down the page.
Run from the repo root after any change to front.css:  python3 scripts/board_profile_css.py
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'assets/boardfront/front.css'
OUT = ROOT / 'assets/boardfront/profile.css'
SCOPE = '#bpa'
PRE = 'bpf-'                      # board-profile.js gives the map card's elements this prefix
IDS = ['map']                     # ids named in front.css


def split_rules(css):
    """Top-level rules of a stylesheet as (prelude, body) pairs; body is None for a bare statement."""
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find('{', i)
        if j < 0:
            break
        depth, k = 1, j + 1
        while k < n and depth:
            if css[k] == '{':
                depth += 1
            elif css[k] == '}':
                depth -= 1
            k += 1
        out.append((css[i:j].strip(), css[j + 1:k - 1]))
        i = k
    return out


def scope_selector(sel):
    sel = sel.strip()
    for i in IDS:
        sel = re.sub(r'#%s\b' % re.escape(i), '#' + PRE + i, sel)
    if sel in (':root', 'body'):
        return SCOPE
    if sel == 'html':
        return None
    if sel == '*':
        return SCOPE + ' *'
    if sel == 'main':
        return SCOPE + ' .bpmain'
    return SCOPE + ' ' + sel


def scope_block(rules):
    out = []
    for prelude, body in rules:
        if prelude.startswith('@media'):
            out.append('%s{%s}' % (prelude, scope_block(split_rules(body))))
            continue
        if prelude.startswith('@'):
            out.append('%s{%s}' % (prelude, body))
            continue
        sels = [s for s in (scope_selector(x) for x in prelude.split(',')) if s]
        if not sels:
            continue
        if prelude.strip() == 'body':
            # the page keeps its own body; only the type, ink and background carry over, and room for the tab bar is set by the script
            body = ';'.join(d for d in body.split(';') if d.strip() and not d.strip().startswith('padding-bottom'))
        out.append('%s{%s}' % (','.join(sels), body.strip()))
    return '\n'.join(out)


def main():
    css = re.sub(r'/\*.*?\*/', '', SRC.read_text(encoding='utf-8'), flags=re.S)
    head = '/* Built from front.css by scripts/board_profile_css.py. Do not edit: change front.css and run the script. */\n'
    OUT.write_text(head + scope_block(split_rules(css)) + '\n', encoding='utf-8')
    print('wrote', OUT.relative_to(ROOT), OUT.stat().st_size, 'bytes')


if __name__ == '__main__':
    sys.exit(main())
