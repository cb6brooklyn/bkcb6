#!/usr/bin/env python3
"""Full text of every set of minutes, for the site search.

Writes data/minutes-text.json: [[url, title, text], ...] for every page in minutes/, newest first.
/search/ loads it when someone searches, so ?q=LTN finds every meeting where LTNs came up.
The deploy job runs this before each deploy, so new minutes are searchable as soon as they go up.

Run from the repo root: python3 tools/build_minutes_text.py
"""
import os, re, json, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'minutes')

TITLE_RE = re.compile(r'<title[^>]*>(.*?)</title>', re.I | re.S)
BODY_RES = [re.compile(r'<article[^>]*>(.*?)</article>', re.I | re.S),
            re.compile(r'<main[^>]*>(.*?)</main>', re.I | re.S),
            re.compile(r'<body[^>]*>(.*?)</body>', re.I | re.S)]
DROP = re.compile(r'<(script|style|nav|header|footer)[^>]*>.*?</\1>', re.I | re.S)
TAGS = re.compile(r'<[^>]+>')
BLOCK = re.compile(r'</?(p|div|li|h[1-6]|tr|br|section|article)[^>]*>', re.I)


def clean(s):
    s = html.unescape(TAGS.sub(' ', s or ''))
    return re.sub(r'\s+', ' ', s).strip()


def main():
    out = []
    for f in sorted(os.listdir(DIR)):
        if not f.endswith('.html') or f.startswith('index'):
            continue
        b = open(os.path.join(DIR, f), encoding='utf-8', errors='ignore').read()
        if 'http-equiv="refresh"' in b:
            continue
        m = TITLE_RE.search(b)
        title = clean(m.group(1)) if m else f[:-5]
        title = re.sub(r'\s*·\s*Brooklyn Community Board 6\s*$', '', title)
        body = ''
        for r in BODY_RES:
            m = r.search(b)
            if m:
                body = m.group(1)
                break
        body = DROP.sub(' ', body)
        body = BLOCK.sub(' ', body)
        text = clean(body)
        if not text:
            continue
        out.append(['/minutes/' + f, title, text])
    out.sort(key=lambda r: r[0], reverse=True)
    path = os.path.join(ROOT, 'data', 'minutes-text.json')
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
    print(len(out), 'sets of minutes;', os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    main()
