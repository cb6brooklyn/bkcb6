"""Remove meeting buttons from the apps' Home once the meeting is over.
A Home item with "until" (New York time, e.g. "2026-12-16T20:00") is dropped once that time has passed.
Any other item whose id is meet-YYYY-MM-DD is dropped the day after that date (New York time).
When a Home file changes, its line in app/manifest.json is updated in the same run, so phones accept it."""
import json, os, re, datetime, hashlib
from zoneinfo import ZoneInfo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NY = ZoneInfo('America/New_York')
now = datetime.datetime.now(NY)
today = now.date().isoformat()
pat = re.compile(r'^meet-(\d{4}-\d{2}-\d{2})$')

def over(x):
    u = x.get('until')
    if u:
        return now >= datetime.datetime.fromisoformat(u).replace(tzinfo=NY)
    m = pat.match(str(x.get('id', '')))
    return bool(m) and m.group(1) < today

changed_files = {}
for app in ('cb6', 'bk', 'beyond'):
    p = os.path.join(ROOT, 'app/data/civic/ui', app, 'home.json')
    if not os.path.exists(p):
        continue
    d = json.load(open(p))
    changed = False
    for k, v in d.items():
        if k.startswith(('home', 'cb6home')) and isinstance(v, list):
            keep = [x for x in v if not over(x)]
            if len(keep) != len(v):
                d[k] = keep
                changed = True
    if changed:
        out = json.dumps(d, indent=1, ensure_ascii=False) + '\n'
        with open(p, 'w') as f:
            f.write(out)
        changed_files['civic/ui/%s/home.json' % app] = out.encode('utf-8')
        print('expired past meetings in', p)

mp = os.path.join(ROOT, 'app/manifest.json')
if changed_files and os.path.exists(mp):
    raw = open(mp, encoding='utf-8').read()
    man = json.loads(raw)
    for rel, b in changed_files.items():
        e = man['files'].get(rel)
        if isinstance(e, dict) and 'sha' in e:
            e['sha'] = hashlib.sha256(b).hexdigest()
            e['size'] = len(b)
    with open(mp, 'w', encoding='utf-8') as f:
        f.write(json.dumps(man, indent=0))
