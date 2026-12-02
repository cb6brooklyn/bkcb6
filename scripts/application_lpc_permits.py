"""LPC permits for each landmarks application page.

Reads app/data/civic/lpc-permits.json (refreshed daily by the App pack workflow)
and writes app/data/civic/application-lpc-permits.json: every LPC permit record on
each application's lot, newest first. Pages load it into their "LPC permits" section.
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# page slug: [(block, lot), ...]
PAGES = {
 '362clinton': [('324', '55')], '10prospect': [('938', '12')], '152atlantic': [('285', '25')],
 '17montgomery': [('1072', '65')], '9cheever': [('322', '27')], '184lincoln': [('1061', '7503')],
 '113congress': [('295', '38')], '309president': [('436', '66')], '226kane': [('326', '28')],
 '138kane': [('322', '29')], '240berkeley': [('1063', '35')],
 '14sterling': [('944', '13')], '287th': [('945', '40')], '168pacific': [('292', '13')],
 '1868th': [('1074', '40')], '92prospect': [('1083', '45')], '220court': [('307', '31')],
 '155warren': [('301', '44')], '27strong': [('324', '15')], '229kane': [('312', '50')],
 '30sterling': [('944', '21')], '5341st': [('1077', '12')], '132kane': [('321', '40')],
 '3223rdcmp': [('967', '7501')], '26verandah': [('301', '16')],
}
src = json.load(open(os.path.join(ROOT, 'app/data/civic/lpc-permits.json')))
idx = {}
for r in src:
    idx.setdefault((str(r.get('bl', '')).lstrip('0'), str(r.get('lt', '')).lstrip('0')), []).append(r)
out = {}
for slug, lots in PAGES.items():
    rows = []
    for b, l in lots:
        rows += idx.get((b.lstrip('0'), l.lstrip('0')), [])
    rows.sort(key=lambda r: (r.get('i') or '', r.get('rc') or ''), reverse=True)
    out[slug] = [{k: r.get(k, '') for k in ('d', 'a', 'rt', 'w', 'i', 'rc')} for r in rows]
json.dump(out, open(os.path.join(ROOT, 'app/data/civic/application-lpc-permits.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print('application-lpc-permits', {k: len(v) for k, v in out.items()})
