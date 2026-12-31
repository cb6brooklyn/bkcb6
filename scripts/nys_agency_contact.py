#!/usr/bin/env python3
"""New York State agency profiles (/agencies/nys/<slug>/): the Contact box was empty on every one. This puts the
agency's own website in it, taken from the page's own "Official site" button. Rerunnable. Pages that forward
elsewhere are left alone."""
import glob, html, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
done = skipped = 0; nosite = []
for f in sorted(glob.glob(os.path.join(ROOT, 'agencies/nys/*/index.html'))):
    s = open(f, encoding='utf-8').read()
    if 'http-equiv="refresh"' in s or '<h1>' not in s: skipped += 1; continue
    off = re.search(r'<a class="btn[^"]*" href="([^"]+)"[^>]*>Official site', s)
    c = re.search(r'(<h2>Contact</h2><div class="bio"><ul class="kv">)(.*?)(</ul>)', s, re.S)
    if not off or not c: nosite.append(os.path.basename(os.path.dirname(f))); continue
    if 'class="k">Website<' not in c.group(2):
        host = re.sub(r'^https?://(www\.)?', '', off.group(1)).rstrip('/')
        li = '\n    <li><span class="k">Website</span><span class="v"><a href="%s" target="_blank" rel="noopener">%s &#8599;</a></span></li>' % (off.group(1), html.escape(host))
        s = s[:c.start(2)] + li + '\n  ' + s[c.end(2):]
        open(f, 'w', encoding='utf-8').write(s)
    done += 1
print('State agency pages with their website under Contact:', done, '| forwarding pages left alone:', skipped, '| no official site on the page:', nosite)
