"""Remove meeting buttons from the apps' Home once their date has passed.
Any Home item whose id is meet-YYYY-MM-DD is dropped the day after that date (New York time)."""
import json, os, re, datetime
from zoneinfo import ZoneInfo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
today = datetime.datetime.now(ZoneInfo('America/New_York')).date().isoformat()
pat = re.compile(r'^meet-(\d{4}-\d{2}-\d{2})$')
for app in ('cb6', 'bk', 'beyond'):
    p = os.path.join(ROOT, 'app/data/civic/ui', app, 'home.json')
    if not os.path.exists(p):
        continue
    d = json.load(open(p))
    changed = False
    for k, v in d.items():
        if k.startswith('home') and isinstance(v, list):
            keep = [x for x in v if not (pat.match(str(x.get('id', ''))) and pat.match(x['id']).group(1) < today)]
            if len(keep) != len(v):
                d[k] = keep
                changed = True
    if changed:
        with open(p, 'w') as f:
            json.dump(d, f, indent=1, ensure_ascii=False)
            f.write('\n')
        print('expired past meetings in', p)
