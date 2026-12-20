"""Brooklyn's borough page (brooklyn.html): the sections every community board profile has, for the whole borough.
Homes and historic districts, registration by party, every community district compared (map, chart, each board's
top three issues), land use applications across the borough, and the Comprehensive Plan by district.
Each block sits between <!--boro:NAME--> markers, so running this again replaces it."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H2 = '<h2 style="font-family:\'DM Sans\',sans-serif;font-weight:800;color:#0d1b4b;font-size:1.25rem;margin:0 0 8px">%s</h2>'
WRAP = '<div id="%s" style="max-width:1400px;margin:16px auto;padding:0 16px">%s</div>'
FRAME = ('<iframe id="%s" src="%s" title="%s" loading="lazy" style="width:100%%;height:%dpx;border:1px solid #e5e2db;'
         'border-radius:12px;background:#f8f7f4;display:block"></iframe>'
         '<script>window.addEventListener("message",function(e){if(e.data&&e.data.%s){var f=document.getElementById("%s");'
         'if(f&&e.source===f.contentWindow)f.style.height=(e.data.%s+4)+"px";}});</script>')
B = '3'
blocks = [
    ('boards', WRAP % ('sec-boroboards', H2 % 'Every community district in Brooklyn'
        + FRAME % ('bbFrame', '/boroboards/?embed=1&amp;boro=' + B, 'Every community district in Brooklyn', 2200, 'bbH', 'bbFrame', 'bbH'))),
    ('homes', WRAP % ('sec-homes', H2 % 'Homes and historic districts'
        + '<div data-district-housing="boro-' + B + '"></div><script src="/assets/district-dash.js?v=20261216b" defer></script>')),
    ('registration', WRAP % ('sec-registration', H2 % 'Brooklyn registration by party'
        + FRAME % ('regFrame', '/enrollment-preview/?embed=1&amp;boro=' + B, 'Brooklyn registration by party', 1900, 'regH', 'regFrame', 'regH'))),
    ('landuse', WRAP % ('sec-landuseapps', H2 % 'Land use applications across Brooklyn'
        + '<iframe src="/cdlanduse/?cd=' + B + '" title="Land use applications across Brooklyn" loading="lazy" style="width:100%;height:1100px;border:1px solid #e5e2db;border-radius:12px;background:#f8f7f4;display:block"></iframe>')),
    ('compplan', WRAP % ('sec-compplan', H2 % 'The Comprehensive Plan for Brooklyn, district by district'
        + '<p style="font-family:\'DM Sans\',sans-serif;color:#0d1b4b;margin:0 0 10px">Every place the Borough President\u2019s plan names each community district\u2019s neighborhoods, with its 113 maps.</p>'
        + '<a href="/bkcompplan/?needs=0#cb6" style="display:inline-block;font:700 .95rem \'DM Sans\',sans-serif;background:#0d1b4b;color:#fff;text-decoration:none;padding:10px 16px;border-radius:10px">Open it by district \u2192</a>')),
]
f = os.path.join(ROOT, 'brooklyn.html')
s = open(f, encoding='utf-8').read()
for name, _ in blocks:
    s = re.sub(r'<!--boro:%s-->.*?<!--/boro:%s-->\n?' % (name, name), '', s, flags=re.S)
i = s.find('<!--/atlas-->')
assert i > -1
i += len('<!--/atlas-->')
ins = '\n' + ''.join('<!--boro:%s-->%s<!--/boro:%s-->\n' % (n, b, n) for n, b in blocks)
s = s[:i] + ins + s[i:]
open(f, 'w', encoding='utf-8').write(s)
print('brooklyn.html:', len(blocks), 'sections')
