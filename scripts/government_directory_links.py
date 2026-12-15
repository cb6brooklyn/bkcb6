#!/usr/bin/env python3
"""The Government and Elected Official Directory (directory/government/) links every elected official's profile.

Before this, the U.S. House rows linked out to house.gov ("No bkcb6.app profile yet") and the page had no rows for
NY-3, the two U.S. Senators, the four statewide officials, the five District Attorneys and State Senate District 36.
Names, seats, logos and office addresses come from app/data/civic/officials.json.

Idempotent. Usage: python3 scripts/government_directory_links.py"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
P = 'directory/government/index.html'
O = json.load(open('app/data/civic/officials.json', encoding='utf-8'))
s = open(P, encoding='utf-8').read()
e = lambda t: html.escape(t, quote=False).replace('·', '&middot;').replace('’', '&rsquo;')


def linked(slug):
    return re.search(r'href="/%s/?"' % re.escape(slug), s) is not None


def row(o, nm=None, kd=None):
    icon = o['icon'] if os.path.exists(o['icon'].lstrip('/')) else ''
    ad = (o.get('office') or {}).get('a1') or ''
    return ('<li class="row"><a class="rowlink" href="/%s"><span class="ico">%s</span><span class="txt"><span class="nm">%s</span>'
            '<span class="kd">%s</span><span class="ad">%s</span></span></a></li>'
            % (o['slug'], '<img src="%s" alt="" loading="lazy">' % icon if icon else '', e(nm or o['name']), e(kd or o['seat']), e(ad)))


def section(sid, name, rows):
    return ('<section class="dsub" id="%s"><button type="button" class="shead" aria-expanded="false"><span class="sname">%s</span>'
            '<span class="scount">%d</span><span class="sarr">&#9660;</span></button><div class="sbody" hidden>'
            '<input class="ssearch" type="search" placeholder="Search %s" autocomplete="off"><ul class="rows">%s</ul>'
            '<div class="snone" hidden>No match in this list.</div></div></section>' % (sid, name, len(rows), name.lower(), ''.join(rows)))


def recount(sid):
    global s
    m = re.search(r'(<section class="dsub" id="%s">.*?<span class="scount">)\d+(</span>)(.*?)</section>' % sid, s, flags=re.S)
    n = m.group(3).count('<li class="row">')
    s = s[:m.start()] + m.group(1) + str(n) + m.group(2) + m.group(3) + '</section>' + s[m.end():]


# ---- U.S. House: every row goes to the member's profile; NY-3 is added
house = sorted([o for o in O if o['type'] == 'congress'], key=lambda o: o['district'])
for o in house:
    pat = re.compile(r'<li class="row"><a class="rowlink" href="https?://[^"]*" target="_blank" rel="noopener">((?:(?!</li>).)*?<span class="kd">Representative &middot; Congressional District %d</span>)<span class="ad">[^<]*</span>' % o['district'], re.S)
    s = pat.sub(lambda m: '<li class="row"><a class="rowlink" href="/%s">%s<span class="ad">%s</span>' % (o['slug'], m.group(1), e((o.get('office') or {}).get('a1') or '')), s, count=1)
for o in house:
    if linked(o['slug']): continue
    r = row(o, kd='Representative · Congressional District %d' % o['district'])
    after = [x for x in house if x['district'] > o['district'] and linked(x['slug'])]
    if after:
        i = s.index('href="/%s"' % after[0]['slug']); i = s.rfind('<li class="row">', 0, i)
    else:
        a = s.index('id="us-house"'); i = s.index('</ul>', a)
    s = s[:i] + r + s[i:]
recount('us-house')
n = len(house)
words = {12: 'twelve', 13: 'thirteen', 14: 'fourteen'}
s = re.sub(r'<p class="blurb">The \w+ congressional districts that reach into New York City\.[^<]*</p>',
           '<p class="blurb">The %s congressional districts that reach into New York City, and the state&rsquo;s two U.S. Senators.</p>' % words.get(n, str(n)), s, count=1)

# ---- State Senate: any NYC senator without a row
for o in sorted([o for o in O if o['type'] == 'senate'], key=lambda o: o['district']):
    if linked(o['slug']): continue
    r = row(o, nm='State Senator ' + o['name'], kd='District office for State Senate District %d' % o['district'])
    a = s.index('id="state-senate"'); i = s.index('</ul>', a)
    s = s[:i] + r + s[i:]
recount('state-senate')

# ---- sections the page did not have
def add_section(sid, name, people, before_id=None, after_id=None):
    global s
    if 'id="%s"' % sid in s: return
    block = section(sid, name, [row(o) for o in people])
    if before_id:
        i = s.index('<section class="dsub" id="%s">' % before_id)
    else:
        a = s.index('<section class="dsub" id="%s">' % after_id); i = s.index('</section>', a) + len('</section>')
    s = s[:i] + block + s[i:]

by = lambda t: [o for o in O if o['type'] == t]
add_section('us-senate', 'U.S. Senate', by('ussenate'), before_id='us-house')
add_section('statewide-elected', 'Statewide elected', by('statewide'), before_id='state-senate')
add_section('district-attorneys', 'District Attorneys', by('da'), after_id='borough-presidents')

# ---- a seat that has changed hands does not keep the former member's district office under the new member's name
for c in json.load(open('data/seat-changes.json', encoding='utf-8'))['changes']:
    if not c.get('applied') or c['type'] not in ('assembly', 'senate', 'congress'): continue
    s = re.sub(r'(<a class="rowlink" href="/%s/?">(?:(?!</li>).)*?<span class="nm">[^<]*%s</span><span class="kd">)District office[^<]*(</span><span class="ad">)[^<]*(</span>)' % (re.escape(c['old']['slug']), re.escape(c['new']['name'])),
               lambda m: m.group(1) + e(c.get('label') or '') + m.group(2) + m.group(3), s, flags=re.S)

# ---- the totals on each level
def level_counts(text):
    out = text
    for m in re.finditer(r'<section class="lvl" id="([^"]*)"><div class="lhead"><span class="lname">[^<]*</span><span class="lcount">(\d+)</span>', text):
        a = m.start(); nxt = text.find('<section class="lvl"', m.end()); b = nxt if nxt != -1 else len(text)
        n = text[a:b].count('<li class="row">')
        out = out.replace(m.group(0), m.group(0)[:m.group(0).rindex('>' + m.group(2)) + 1] + str(n) + '</span>', 1)
    return out
s = level_counts(s)

open(P, 'w', encoding='utf-8').write(s)
missing = [o['slug'] for o in O if not linked(o['slug'])]
print('officials linked: %d of %d' % (len(O) - len(missing), len(O)), missing)
