#!/usr/bin/env python3
"""Changes among state legislators that the site's records had not caught up with, as of December 14, 2026.

1. State Senate District 35: Andrea Stewart-Cousins died on November 27, 2026. The seat is vacant: the members
   lists, the org chart, the address lookup and her profile say so.
2. Senate Democrats chose Shelley B. Mayer (District 37) as Majority Leader and Temporary President on
   December 4, 2026: her profile, and the State Government quiz clue about who leads the Senate.
3. State Senate District 12: Michael Gianaris resigned in August 2026 and the Senate now lists Aber Kawas, who won
   the seat on November 3, 2026, as the district's senator (nysenate.gov/district/12). The org chart and the address
   lookup name her; scripts/seat_changes.py carries the change through the rest of the site.

Idempotent. Usage: python3 scripts/officials_updates_2026_12.py"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
DIED = 'https://www.cityandstateny.com/personality/2026/11/andrea-stewart-cousins-dies-76/417444/'
CHOSEN = 'https://www.cityandstateny.com/politics/2026/12/after-unanimous-vote-lead-state-senate-mayer-unveils-leadership-team/417577/'
changed = []


def edit(p, fn):
    raw = open(p, encoding='utf-8').read()
    new = fn(raw)
    if new != raw:
        open(p, 'w', encoding='utf-8').write(new)
        changed.append(p)


NOW = {35: ('Vacant', 'https://www.nysenate.gov/district/35'), 12: ('Aber Kawas', 'https://www.nysenate.gov/senators/aber-kawas')}
WAS = {35: 'Andrea Stewart-Cousins', 12: 'Michael Gianaris'}

# ---- the roster of record for out-of-city legislators
def roster(raw):
    rows = json.loads(raw)
    for r in rows:
        if r['chamber'] == 'senate' and r['district'] == 35 and not r.get('vacant'):
            r.update({'name': None, 'vacant': True, 'former': 'Andrea Stewart-Cousins', 'former_slug': 'senstewartcousins'})
            for k in ('key', 'party', 'site', 'existing', 'slug'):
                r.pop(k, None)
        if r['chamber'] == 'senate' and r['district'] == 37:
            r['role'] = 'Senate Majority Leader'
    return json.dumps(rows, ensure_ascii=False, indent=1) + ('\n' if raw.endswith('\n') else '')
_raw = open('data/state-legislators.json', encoding='utf-8').read()
_same = lambda **kw: json.dumps(json.loads(_raw), ensure_ascii=False, **kw)
if _same(indent=1) + ('\n' if _raw.endswith('\n') else '') == _raw:
    edit('data/state-legislators.json', roster)
else:       # the file keeps its own layout: change the two rows in place
    def roster_text(raw):
        raw = re.sub(r'\{\s*"chamber":\s*"senate",\s*"district":\s*35,\s*"name":\s*"Andrea Stewart-Cousins",\s*"key":\s*"stewartcousins",\s*"party":\s*"[^"]*",\s*"site":\s*"[^"]*",\s*"existing":\s*false,\s*"slug":\s*"senstewartcousins",',
                     '{ "chamber": "senate", "district": 35, "name": null, "vacant": true, "former": "Andrea Stewart-Cousins", "former_slug": "senstewartcousins",', raw)
        raw = re.sub(r'("chamber":\s*"senate",\s*"district":\s*37,\s*"name":\s*"Shelley B\. Mayer",)(?!\s*"role")', r'\1 "role": "Senate Majority Leader",', raw)
        return raw
    edit('data/state-legislators.json', roster_text)

# ---- the Senate's page: every senator by district (the list and the copy of it the page carries)
def senate_page(raw):
    raw = raw.replace('<li><span class="mn">35</span> <a href="/senstewartcousins/">Andrea Stewart-Cousins</a></li>',
                      '<li><span class="mn">35</span> Vacant</li>')
    raw = raw.replace('&lt;li&gt;&lt;span class=\\&quot;mn\\&quot;&gt;35&lt;/span&gt; &lt;a href=\\&quot;/senstewartcousins/\\&quot;&gt;Andrea Stewart-Cousins&lt;/a&gt;&lt;/li&gt;',
                      '&lt;li&gt;&lt;span class=\\&quot;mn\\&quot;&gt;35&lt;/span&gt; Vacant&lt;/li&gt;')
    return raw
edit('agencies/nys/new-york-state-senate/index.html', senate_page)

# ---- the org chart, the Government Hub and My Districts: the address lookup's list and the chart's cells
def lookup(raw):
    for n, (name, url) in NOW.items():
        raw = re.sub(r'("?%d"?:\s*\[)"%s",\s*"[^"]*"(\])' % (n, re.escape(WAS[n])), lambda m: '%s"%s","%s"%s' % (m.group(1), name, url, m.group(2)), raw)
        def cell(m):
            style = re.search(r'style="[^"]*"', m.group(2)).group(0)
            return '%s<a href="%s" target="_blank" %s>%s</a>%s' % (m.group(1), url, style, name, '' if name == 'Vacant' else m.group(3))
        raw = re.sub(r'(<div class="leg-cell"><div class="dist">SD %d</div><div class="name">)<a href="[^"]*"([^>]*)>%s</a>( <span style="font-size:\.6rem;color:#1d4ed8">D</span>)' % (n, re.escape(WAS[n])), cell, raw)
    return raw
for p in ('app/data/civic/orgchart/orgchart.html', 'govhub.html', 'mydistricts.html'):
    edit(p, lookup)

def gov(raw):
    G = json.loads(raw)
    for n, (name, url) in NOW.items():
        if (G['people']['senate'].get(str(n)) or [''])[0] == WAS[n]:
            G['people']['senate'][str(n)] = [name, url]
    out = json.dumps(G, ensure_ascii=False, separators=(',', ':'))
    return out.replace('"Andrea Stewart-Cousins D SD 36Jamaal T. Bailey D', '"SD 35 Vacant SD 36Jamaal T. Bailey D')
edit('app/data/civic/gov.json', gov)

# ---- her profile
def asc(raw):
    if 'died on' in raw:
        return raw
    raw = raw.replace('<title>State Senator Andrea Stewart-Cousins &mdash; State Senate District 35 &mdash; bkcb6.app</title>',
                      '<title>Andrea Stewart-Cousins &mdash; State Senate District 35 &mdash; bkcb6.app</title>')
    desc = 'Andrea Stewart-Cousins represented State Senate District 35 from 2007 until her death on November 27, 2026, and led the Senate as Majority Leader from 2019. The seat is vacant.'
    raw = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), raw, count=1)
    raw = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), raw, count=1)
    raw = raw.replace('<meta property="og:title" content="State Senator Andrea Stewart-Cousins &middot; State Senate District 35">',
                      '<meta property="og:title" content="Andrea Stewart-Cousins &middot; State Senate District 35">')
    raw = raw.replace('<div class="pseat">State Senator &middot; State Senate District 35</div>',
                      '<div class="pseat">State Senator, State Senate District 35 &middot; 2007 to 2026</div>')
    raw = re.sub(r'<div class="bio"><p><b>State Senator Andrea Stewart-Cousins</b> represents <b>State Senate District 35</b>, which takes in ([^<]*?)\.</p>\s*<p>Members of the State Senate serve two year terms\.</p></div>',
                 lambda m: ('<div class="bio"><p><b>Andrea Stewart-Cousins</b> represented <b>State Senate District 35</b>, which takes in ' + m.group(1) +
                            ', from 2007 until she <a href="' + DIED + '" target="_blank" rel="noopener">died on November 27, 2026</a>. She led the Senate as Majority Leader from 2019, '
                            'the first woman to lead a legislative chamber in Albany.</p>\n<p>The seat is vacant. Senate Democrats chose <a href="/senmayer/">Shelley B. Mayer</a> as Majority Leader on '
                            '<a href="' + CHOSEN + '" target="_blank" rel="noopener">December 4, 2026</a>.</p></div>'), raw, count=1)
    raw = raw.replace('<span>State Senator Stewart-Cousins</span>', '<span>Vacant</span>')
    raw = re.sub(r'<!--oneprofile-->.*?<!--/oneprofile-->\n?', '', raw, flags=re.S)       # no "Coming up with" section
    return raw
edit('senstewartcousins/index.html', asc)
edit('senstewartcousins.html', lambda raw: raw.replace('<title>State Senator Andrea Stewart-Cousins &mdash; bkcb6.app</title>', '<title>Andrea Stewart-Cousins &mdash; bkcb6.app</title>'))

# ---- Shelley B. Mayer's profile
def mayer(raw):
    if 'Senate Majority Leader' in raw:
        return raw
    raw = raw.replace('<div class="pseat">State Senator &middot; State Senate District 37</div>',
                      '<div class="pseat">State Senator &middot; State Senate District 37 &middot; Senate Majority Leader</div>')
    raw = raw.replace('<p>Members of the State Senate serve two year terms.</p></div>',
                      '<p>Senate Democrats chose her as <b>Majority Leader</b> and Temporary President on <a href="' + CHOSEN + '" target="_blank" rel="noopener">December 4, 2026</a>, '
                      'after the death of <a href="/senstewartcousins/">Andrea Stewart-Cousins</a>.</p>\n<p>Members of the State Senate serve two year terms.</p></div>', 1)
    return raw
edit('senmayer/index.html', mayer)

# ---- the State Government quiz: who leads the Senate
OLD_CLUE = 'Andrea Stewart-Cousins leads the State Senate with this title, the first woman to hold it.'
NEW_CLUE = 'Shelley Mayer was chosen in December 2026 to lead the State Senate with this title, after the death of Andrea Stewart-Cousins, the first woman to hold it.'
OLD_REV = 'Majority Leader. Andrea Stewart-Cousins is Senate Majority Leader and Temporary President, the first woman to lead a legislative chamber in Albany.'
NEW_REV = ('Majority Leader. Senate Democrats chose Shelley Mayer as Majority Leader and Temporary President on December 4, 2026. Andrea Stewart-Cousins, who held the post '
           'from 2019 until her death on November 27, 2026, was the first woman to lead a legislative chamber in Albany.')
def quiz(raw):
    if OLD_CLUE not in raw:
        return raw
    i = raw.index(OLD_CLUE)
    j = raw.index('}', i)
    blk = raw[i:j].replace(OLD_CLUE, NEW_CLUE).replace(OLD_REV, NEW_REV)
    blk = re.sub(r'("src_title":\s*)"Andrea Stewart-Cousins"', r'\1"Shelley Mayer"', blk)
    blk = blk.replace('https://en.wikipedia.org/wiki/Andrea_Stewart-Cousins', 'https://en.wikipedia.org/wiki/Shelley_Mayer')
    return raw[:i] + blk + raw[j:]
for p in ('jeopardy-stategov.html', 'scripts/stategov_jeopardy_categories.json'):
    edit(p, quiz)

print('changed', len(changed), 'files')
for p in changed:
    print('  ', p)
