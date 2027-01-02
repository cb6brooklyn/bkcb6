#!/usr/bin/env python3
"""Seat changes: when a new member takes a seat, the site and the apps' files name the new member.

Reads data/seat-changes.json. Every change there whose date has come (New York time) and that has not been applied yet
is carried through, once, and marked applied:
  - wherever a page or a data file names the old member as the holder of the seat (with the title, next to the district,
    next to the seat's profile link, in the address lookups, on block cards), it names the new member;
  - the seat's profile moves to the new member's address (/amsiffert/), without the old member's committees, bills and
    district office; the old address (/amglick/) forwards there, so every existing link still works;
  - the apps' officials file, the Directory's entry and the government profiles are updated the same way, without the
    old member's office address and phone;
  - the seat's logos (elected/, site-icons/, the apps' copies) become the chamber's logo, or the new member's own logo
    when one is on file in elected/; the old member's logos are kept in elected/former/;
  - a "board" entry runs scripts/update_board_leadership.py, which writes a new board chair through the board profiles.
Election results, minutes, calendars, the news archive and the old member's district office lot page are records and
are never rewritten. Share images in og/ are not redrawn.

The daily App pack job runs this with --stage; it does nothing on days with no change due.
Usage: python3 scripts/seat_changes.py [--asof YYYY-MM-DD] [--check] [--left] [--stage]
  --check   report, write nothing     --left   list what still names an old member     --stage   git add what was written"""
import datetime, html as htmllib, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
ARGS = sys.argv[1:]
try:
    from zoneinfo import ZoneInfo
    TODAY = datetime.datetime.now(ZoneInfo('America/New_York')).date().isoformat()
except Exception:
    TODAY = (datetime.datetime.utcnow() - datetime.timedelta(hours=5)).date().isoformat()
ASOF = ARGS[ARGS.index('--asof') + 1] if '--asof' in ARGS else TODAY
CHECK, STAGE = '--check' in ARGS, '--stage' in ARGS

DOC = json.load(open('data/seat-changes.json', encoding='utf-8'))
ORDER = {'assembly': 0, 'senate': 1, 'congress': 2, 'statewide': 3, 'board': 4}
DUE = sorted([c for c in DOC['changes'] if c['date'] <= ASOF and not c.get('applied')], key=lambda c: (c['date'], ORDER.get(c['type'], 9)))
if not DUE:
    print('seat changes: none due as of', ASOF)
    sys.exit(0)

CH = {
    'assembly': dict(titles=['Assembly Member', 'Assemblymember', 'Assemblywoman', 'Assemblyman'], house=r'in the (?:State )?Assembly',
                     dir='https://nyassembly.gov/mem/', logo='assets/agency-logos/nys/new-york-assembly.png', key='ad',
                     labels=lambda n: [r'(?:State )?Assembly District %d' % n, r'AD[ -]?%d' % n]),
    'senate': dict(titles=['State Senator', 'Senator'], house=r'in the State Senate',
                   dir='https://www.nysenate.gov/senators-committees', logo='assets/agency-logos/nys/new-york-state-senate.png', key='sd',
                   labels=lambda n: [r'(?:State )?Senate District %d' % n, r'SD[ -]?%d' % n]),
    'congress': dict(titles=['U.S. Representative', 'Representative', 'Congressman', 'Congresswoman', 'Congressmember', 'Congress Member', 'Rep.'],
                     house=r'in Congress', dir='https://www.house.gov/representatives', logo='assets/map-chips/congress.png', key='cd',
                     labels=lambda n: [r'NY[ -]?%d' % n, r'(?:New York(?:’|\')s )?%d(?:st|nd|rd|th) Congressional District' % n, r'Congressional District %d' % n]),
    'statewide': dict(titles=['Lieutenant Governor', 'Lt. Governor', 'Lt. Gov.'], house=None, dir='https://www.governor.ny.gov/', logo=None, key=None,
                      labels=lambda n: []),
}
# records, never rewritten
EXC = re.compile(r'^(data/(edhistory|ballots|results|certified|edresults|zap|districthistory|guide|hcr|cal-archive|daymap|minutes-text|seat-changes)'
                 r'|data/[a-z]+-cb\d+-ed\.geojson|assets/lpc/|lpc/|minutes/|minutes\.html|news/|newsletter/|press/|scripts/|tools/|\.github/|electionexplainer/'
                 r'|elections/|fhgs/|.*/elections/|comptroller-|bk/comptroller-|primary-|bk/primary-|\d{4}primary|\d{4}/|app/data/variants/'
                 r'|app/data/civic/(cal/|minutes\.json|votes\.json|nov-ballot\.json|eds\.geojson)|app/manifest\.json|app/index/'
                 r'|(bk/)?(assembly|senate|congressional|council)-district-\d+(/|\.html)|cb\d+_v\d+\.html|(mn|bx|bk|qn|si)cb\d+/|og/)')
ACC = {'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u', 'ñ': 'n', 'ü': 'u'}
FIRST = {'Dan': ['Dan', 'Daniel'], 'Jerry': ['Jerry', 'Jerrold'], 'Michael': ['Michael', 'Mike'], 'Stephen': ['Stephen', 'Steve'],
         'Steven': ['Steven', 'Steve'], 'Edward': ['Edward', 'Eddie', 'Ed'], 'Alec': ['Alec', 'Alexander'], 'Nydia': ['Nydia']}
APOS = r"(?:’|'|&rsquo;|&#39;|\\u2019)"
SP = r'(?:\s|&nbsp;)+'


def flex(s):
    out = ''
    for ch in s:
        if ch in ACC: out += '(?:%s|%s|\\\\u00%02x)' % (ch, ACC[ch], ord(ch))
        elif ch == ' ': out += ' '
        else: out += re.escape(ch)
    return out


def split_name(full):
    t = [x for x in full.split() if x not in ('Jr.', 'III', 'Sr.')]
    rest = t[1:]
    while len(rest) > 1 and re.match(r'^[A-Z]\.$', rest[0]): rest = rest[1:]
    return t[0], ' '.join(rest)


def name_re(full):
    first, last = split_name(full)
    firsts = '|'.join(re.escape(x) for x in FIRST.get(first, [first]))
    return r'(?<![A-Za-z])(?:%s)(?: [A-Z]\.| [A-Z][a-z]+)? %s(?: (?:Jr\.|III))?(?![A-Za-z])(?!-[A-Z])' % (firsts, flex(last))


def tre(titles):
    return '(?:' + '|'.join(re.escape(t) for t in titles) + ')'


class Change:
    def __init__(s, c):
        s.c, s.type, s.n = c, c['type'], c.get('district') or 0
        s.cfg = CH[s.type]
        s.old, s.new = c['old']['name'], c['new']['name']
        s.oslug, s.nslug = c['old']['slug'], c['new'].get('slug') or c['old']['slug']
        s.NV = name_re(s.old)
        s.olast, s.nlast = split_name(s.old)[1], split_name(s.new)[1]
        s.T = tre(s.cfg['titles'])
        s.L = '(?:' + '|'.join(s.cfg['labels'](s.n)) + ')' if s.cfg['labels'](s.n) else None
        s.slug_re = re.compile(r'(?<![A-Za-z0-9])%s(?![A-Za-z0-9])' % re.escape(s.oslug))
        s.self_re = re.compile(r'(?:(?<![A-Za-z0-9_\-/.])|(?<=bkcb6\.app))/%s(?![A-Za-z0-9_\-.])' % re.escape(s.oslug))
        s.quick = re.compile(flex(s.olast) + '|' + re.escape(s.oslug))
        s.site = c['new'].get('site') or s.cfg['dir']
        s.osite = None
        s.hits = 0

    def set_site(s, site):
        s.osite = site
        if site: s.quick = re.compile(s.quick.pattern + '|' + re.escape(site))

    def rules(s, text, light=False):
        """Names the new member wherever the text names the old one as the holder of this seat."""
        if not s.quick.search(text): return text
        if len(text) < 20000: return s._rules(text, light)
        spans, last = [], None                  # a long file: only the stretches around each mention are worked on
        for m in s.quick.finditer(text):
            a, b = max(0, m.start() - 1200), min(len(text), m.end() + 1200)
            if last and a <= last[1]: last[1] = max(last[1], b)
            else:
                last = [a, b]; spans.append(last)
        parts, pos = [], 0
        for a, b in spans:
            parts.append(text[pos:a]); parts.append(s._rules(text[a:b], light)); pos = b
        parts.append(text[pos:])
        return ''.join(parts)

    def _rules(s, text, light=False):
        n0 = [0]
        def sub(pat, rep, t, flags=0):
            t2, k = re.subn(pat, rep, t, flags=flags)
            n0[0] += k
            return t2
        new, NV = s.new, s.NV
        # the old member's district office is a record of that office: those mentions keep the old name
        held = []
        def hold(m):
            held.append(m.group(0)); return '\x00%d\x00' % (len(held) - 1)
        text = re.sub(r'%s(?=(?:%ss|s%s)? (?:district )?office)' % (NV, APOS, APOS), hold, text)
        text = re.sub(r'(?<=office of )(?:%s%s)?%s' % (s.T, SP, NV), hold, text)
        kw = {'assembly': 'assembly', 'senate': 'senator', 'congress': 'Congress'}.get(s.type)
        if kw and s.L and not light:                                       # block cards: the card keeps the district, not the old office
            lab = '(?:District %d|%s)' % (s.n, s.L[3:-1])
            text = sub(r'("k":"This block[^"]*%s[^"]*","name":")%s(","lines":\["%s")(?:,"[^"\]]*")*(\])' % (kw, NV, lab), lambda m: m.group(1) + new + m.group(2) + m.group(3), text)
            text = re.sub(r'("name":"%s","lines":\["%s"\],"logo":"[^"]*","url":")/[a-z]+-district-%d/?(")' % (re.escape(new), lab, s.n), lambda m: m.group(1) + '/' + s.nslug + '/' + m.group(2), text)
            text = sub(r'(<span class="nm">)%s(</span><span class="kd">[^<]*</span>)<span class="ad">[^<]*</span>' % NV, lambda m: m.group(1) + new + m.group(2), text)
        if not light:                                                      # lists of district offices: the old member's office comes off
            text = sub(r"\{name:'%s',title:'[^']*',addr:'[^']*'[^{}]*\},?\s*" % NV, lambda m: '', text)
            if 'District office' in text:
                text = sub(r'<li class="row"><a class="rowlink"[^>]*>(?:(?!</li>).)*?<span class="nm">(?:%s%s)?%s</span><span class="kd">District office(?:(?!</li>).)*?</li>' % (s.T, SP, NV), lambda m: '', text, re.S)
        text = sub(r'(%s%s)%s' % (s.T, SP, NV), lambda m: m.group(1) + new, text)                         # Assembly Member Deborah J. Glick
        text = sub(r'(%s%s)%s(?![A-Za-z])(?!-[A-Za-z])' % (s.T, SP, flex(s.olast)), lambda m: m.group(1) + s.nlast, text)   # Assembly Member Glick
        text = sub(r'(%s\s*[—–·:-]\s*)%s' % (s.T, NV), lambda m: m.group(1) + new, text)                                      # Lieutenant Governor — Antonio Delgado
        if not light:
            text = sub(r'%s((?:\s*[·|,–—-]\s*|"\s*,\s*"(?:title|t|role|seat|sub|office)"\s*:\s*"|</span><span[^>]*>)%s)' % (NV, s.T), lambda m: new + m.group(1), text)   # Glick · Assembly Member
            if s.L:
                sep = r'[^A-Za-z0-9]{1,10}(?:(?:name|n)[^A-Za-z0-9]{1,6})?'
                text = sub(r'((?<![A-Za-z])%s(?![0-9])%s)%s' % (s.L, sep, NV), lambda m: m.group(1) + new, text)               # Assembly District 66 · Glick
                text = sub(r'%s((?:[^A-Za-z0-9]{1,8}|"\s*,\s*"office"\s*:\s*")%s(?![0-9]))' % (NV, s.L), lambda m: new + m.group(1), text)   # Glick, AD-66
                text = sub(r'(?<![A-Za-z] )(?<![A-Za-z])%s(\s*[·,(–—-]\s*\(?%s(?![0-9]))' % (flex(s.olast), s.L), lambda m: s.nlast + m.group(1), text)   # Glick · AD66
                text = sub(r'((?<![A-Za-z])%s(?![0-9])[^A-Za-z0-9]{1,4})%s(?![A-Za-z])(?!-[A-Za-z])' % (s.L, flex(s.olast)), lambda m: m.group(1) + s.nlast, text)   # NY-10 Goldman
                text = sub(r'("%s%d"\s*:\s*\{\s*"name"\s*:\s*")%s' % (s.cfg['key'], s.n, NV), lambda m: m.group(1) + new, text, re.I)
                text = sub(r'("title"\s*:\s*")%s(?="[^\n]{0,220}?(?<![A-Za-z])%s(?![0-9]))' % (NV, s.L), lambda m: m.group(1) + new, text)     # app screens
                text = sub(r'(/(?:assembly|senate|congress)-member-%d(?:\.html|/)?"\s*,\s*"t"\s*:\s*")%s' % (s.n, NV), lambda m: m.group(1) + new, text)
            if s.cfg['house']:
                text = sub(r'%s(%s%s)' % (NV, SP, s.cfg['house']), lambda m: new + m.group(1), text)                           # ... Glick in the Assembly
            if s.n:                                                                                                            # 66:["Deborah Glick","https://..."] and "66":"Deborah J. Glick"
                text = sub(r'((?<![0-9A-Za-z])"?%d"?\s*:\s*\[\s*")%s("\s*,\s*")[^"]*("\s*\])' % (s.n, NV), lambda m: m.group(1) + new + m.group(2) + s.site + m.group(3), text)
                text = sub(r'((?<![0-9A-Za-z])"%d"\s*:\s*")%s(")' % (s.n, NV), lambda m: m.group(1) + new + m.group(2), text)
            if s.osite:
                text = sub(r'(\[\s*")%s("\s*,\s*")%s("\s*\])' % (NV, re.escape(s.osite)), lambda m: m.group(1) + new + m.group(2) + s.site + m.group(3), text)
            # next to the seat's profile link
            spans, last = [], None
            for m in s.slug_re.finditer(text):
                a, b = max(0, m.start() - 220), min(len(text), m.end() + 220)
                if last and a <= last[1]: last[1] = b
                else:
                    last = [a, b]; spans.append(last)
            if spans:
                out, pos = [], 0
                for a, b in spans:
                    seg, k = re.subn(NV, lambda m: new, text[a:b])
                    n0[0] += k
                    out.append(text[pos:a]); out.append(seg); pos = b
                out.append(text[pos:])
                text = ''.join(out)
            party = s.c['new'].get('party')
            if party:                                                                                                          # the org chart's party letter
                text = re.sub(r'(<a href="/?%s"[^>]*>%s</a> <span style="font-size:\.6rem;color:)#[0-9a-fA-F]{6}(">)[A-Z](</span>)' % (re.escape(s.oslug), re.escape(new)),
                              lambda m: m.group(1) + ('#b91c1c' if party == 'R' else '#1d4ed8') + m.group(2) + party + m.group(3), text)
        if s.osite:
            text = sub(re.escape(s.osite.rstrip('/')) + r'/?(?=["\'\s<>)\]]|$)', lambda m: s.site, text)     # the member's own page, never a document on it
        if held:
            text = re.sub('\x00(\\d+)\x00', lambda m: held[int(m.group(1))], text)
        s.hits += n0[0]
        return text


def longdate(iso):
    d = datetime.date.fromisoformat(iso)
    return '%s %d, %d' % (d.strftime('%B'), d.day, d.year)


def cut_section(html, start_pat):
    m = re.search(start_pat, html)
    if not m: return html
    ends = [x.start() for x in (re.compile(p).search(html, m.start() + 10) for p in (r'<div class="sec', r'<details class="sec', r'<!--')) if x]
    return html[:m.start()] + html[min(ends):] if ends else html


def profile_page(html, ch):
    """The seat's profile, for the new member: nothing that was the old member's own stays on it."""
    c = ch.c
    for pat in (r'<div class="sec" id="committees">', r'<div class="sec" id="legislation">', r'<div class="sec"><h2>District office</h2>',
                r'<div class="sec"><h2>The office</h2>', r'<div class="sec"><h2>Office</h2>'):
        html = cut_section(html, pat)
    line = c.get('line') or ('<b>%s</b> took office on <b>%s</b>, after %s.' % (ch.new, longdate(c['date']), ch.old))
    html, k = re.subn(r'<p><b>%s</b> won this seat on <b>[^<]*</b> and takes office [^<]*?term ends then\.</p>' % re.escape(ch.new), lambda m: '<p>' + line + '</p>', html, count=1)
    if not k:
        html, k = re.subn(r'<p>(?:(?!</p>).)*takes office as Lieutenant Governor on(?:(?!</p>).)*</p>', lambda m: '<p>' + line + '</p>', html, count=1, flags=re.S)
    for d in c.get('drop', []): html = re.sub(d, '', html)
    html = re.sub(r'<a class="btn" href="[^"]*">The office address card</a>', '', html)
    html = re.sub(r'<a class="btn" href="/citywide-search\.html\?address=[^"]*">Full lot record</a>', '', html)
    html = re.sub(r'\s*Office address from .*?geocoder\.', '', html, flags=re.S)
    if ch.cfg['logo']:
        html = html.replace('https://bkcb6.app/og/officials/%s.jpg' % ch.oslug, 'https://bkcb6.app/' + ch.cfg['logo'])
    html = re.sub(r'(ALSO=\[)[^\]]*(\])', lambda m: m.group(1) + json.dumps(ch.new, ensure_ascii=False) + m.group(2), html)
    return html


def forward(slug, tail, title):
    to = '/%s/%s' % (slug, tail)
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta name="apple-itunes-app" content="app-id=6813967208"><meta charset="UTF-8">\n'
            '<link rel="canonical" href="https://bkcb6.app%s">\n<meta http-equiv="refresh" content="0; url=%s">\n<title>%s &mdash; bkcb6.app</title>\n'
            '<script>location.replace(%s+location.search+location.hash);</script>\n</head><body></body></html>\n' % (to.rstrip('/'), to, title, json.dumps(to)))


out, binaries, removed = {}, {}, []        # path -> new text; path -> source path to copy from
def rd(p):
    return out[p] if p in out else open(p, encoding='utf-8').read()
def tracked(*pathspec):
    return [f for f in subprocess.run(['git', 'ls-files', '--'] + list(pathspec), capture_output=True, text=True).stdout.split('\n') if f]


cand, own = [], {}
seats = [Change(c) for c in DUE if c['type'] != 'board']
boards = [c for c in DUE if c['type'] == 'board']
OFF_RAW = open('app/data/civic/officials.json', encoding='utf-8').read()
OFF = json.loads(OFF_RAW)
for ch in seats:
    o = next((x for x in OFF if x['slug'] == ch.oslug), None)
    ch.osite = ((o or {}).get('office') or {}).get('site') or None
    if ch.osite and (ch.osite.rstrip('/') in (ch.cfg['dir'].rstrip('/'), 'https://www.governor.ny.gov') or ch.type == 'statewide'): ch.osite = None
    ch.set_site(ch.osite)

if seats:
    # ---- 1. every page and data file that names an old member or links to the seat's profile
    pat = '|'.join(sorted({re.sub(r'[^\x00-\x7f]', '.{1,6}', re.escape(ch.olast)) for ch in seats} | {ch.oslug for ch in seats}))
    cand = [f for f in subprocess.run(['git', 'grep', '-I', '-l', '-E', pat], capture_output=True, text=True).stdout.split('\n') if f and not EXC.match(f)]
    own = {}                                    # the profiles' own files are handled in step 2
    for ch in seats:
        for f in tracked(ch.oslug + '/', 'bk/' + ch.oslug + '/'):
            own[f] = ch
    for f in cand:
        if f in own: continue
        try: text = open(f, encoding='utf-8').read()
        except (UnicodeDecodeError, FileNotFoundError): continue
        new = text
        for ch in seats: new = ch.rules(new)
        if new != text: out[f] = new

    # ---- 2. the profile moves to the new member's address; the old address forwards
    for ch in seats:
        moved = ch.nslug != ch.oslug
        for f in sorted(x for x, c2 in own.items() if c2 is ch):
            text = open(f, encoding='utf-8').read()
            base = f[3:] if f.startswith('bk/') else f
            pre = 'bk/' if f.startswith('bk/') else ''
            tail = base[len(ch.oslug) + 1:]                      # index.html, elections/index.html
            main = tail == 'index.html'
            new = ch.rules(text, light=not main)
            if main:                                 # the page is the seat's: every mention of its holder is the new member
                new = re.sub(ch.NV, ch.new, new)
                for c2 in seats:
                    if c2 is not ch: new = c2.rules(new)
                new = profile_page(new, ch)
            if moved:
                new = ch.self_re.sub('/' + ch.nslug, new)
                out[pre + ch.nslug + '/' + tail] = new
                out[f] = forward(pre + ch.nslug, tail[:-len('index.html')], ch.new)
            elif new != text:
                out[f] = new
        if moved:
            for pre in ('', 'bk/'):
                p = pre + ch.oslug + '.html'
                if os.path.exists(p):
                    t = ch.slug_re.sub(ch.nslug, re.sub(ch.NV, ch.new, open(p, encoding='utf-8').read()))
                    out[pre + ch.nslug + '.html'] = t
                    out[p] = t

    # ---- 2b. the app's web pages for the seat (bkcball18/official/<slug>.html): the page is the seat's, so it is the new member's
    for ch in seats:
        line = re.sub(r'<[^>]+>', '', ch.c.get('line') or '%s took office on %s, after %s.' % (ch.new, longdate(ch.c['date']), ch.old))
        for p in tracked('*/official/%s.html' % ch.oslug):
            if EXC.match(p): continue
            t = rd(p)
            t = re.sub(ch.NV, ch.new, t)
            t = re.sub(r'<h2[^>]*>Contact</h2><div class="card">.*?</div>', '', t, count=1, flags=re.S)
            for d in ch.c.get('drop', []): t = re.sub(d, '', t)
            t = re.sub(r'<p>%s won this seat on [^<]*?term ends then\.</p>' % re.escape(ch.new), lambda m: '<p>' + line + '</p>', t, count=1)
            if ch.osite: t = t.replace(ch.osite, ch.site)
            out[p] = t
    # ---- 2c. the Directory's and the government profiles' entry for the seat: the new member, without the old member's
    #          office, phone and committees
    for p, rows_of in (('app/data/civic/orgs/orgs-profiles.json', lambda P: P.get('profiles', [])), ('data/gov-profiles.json', lambda P: P)):
        if not os.path.exists(p): continue
        raw = rd(p); P = json.loads(raw); hit = False
        fmt = next((kw for kw in (dict(indent=1), dict(indent=0), dict(indent=2), dict(separators=(',', ':')), dict())
                    if json.dumps(json.loads(open(p, encoding='utf-8').read()), ensure_ascii=False, **kw) == open(p, encoding='utf-8').read().rstrip('\n')), None)
        if fmt is None:
            out.pop(p, None)                      # leave the file whole rather than half changed
            print('  not rewritten (layout not recognised):', p); continue
        for e in rows_of(P):
            if not isinstance(e, dict): continue
            for ch in seats:
                if not any(re.fullmatch(ch.NV, x) or x == ch.new for x in (str(e.get('name', '')), str(e.get('title', '')))): continue
                seat = htmllib.unescape(str(e.get('seat', '')))
                if not any(tt in seat for tt in ch.cfg['titles']): continue
                if ch.n and not re.search(r'(?<![0-9])%d(?![0-9])' % ch.n, seat): continue
                line = re.sub(r'<[^>]+>', '', ch.c.get('line') or '%s took office on %s, after %s.' % (ch.new, longdate(ch.c['date']), ch.old))
                gone = [x for x in (e.get('addr'), e.get('phone'), e.get('tel')) if x]
                for k in ('addr', 'zip', 'addr_note', 'cityline', 'phone', 'tel', 'email', 'fax'):
                    if k in e: e[k] = ''
                for k in ('lat', 'lng'):
                    if k in e: e[k] = '' if isinstance(e[k], str) else None
                if 'weburl' in e: e['weburl'] = ch.site
                if 'web' in e: e['web'] = re.sub(r'^https?://(www\.)?', '', ch.site).rstrip('/')
                if 'does' in e: e['does'] = []
                stale = r'won this seat|term ends|takes office|Appointed Lieutenant Governor|running mate'
                added = False
                for k, v in list(e.items()):
                    if isinstance(v, str) and k not in ('slug', 'weburl', 'web'):
                        e[k] = re.sub(ch.NV, ch.new, v)
                    elif isinstance(v, list) and v and all(isinstance(x, str) for x in v):
                        kept = [re.sub(ch.NV, ch.new, x) for x in v if not re.search(stale, x)]
                        if k in ('intro', 'about') and not added:
                            kept.append(line); added = True
                        e[k] = kept
                if isinstance(e.get('kv'), list):
                    e['kv'] = [r for r in e['kv'] if not any(g in json.dumps(r, ensure_ascii=False) for g in gone)]
                hit = True
        if hit: out[p] = json.dumps(P, ensure_ascii=False, **fmt) + ('\n' if raw.endswith('\n') else '')

    # ---- 3. the apps' officials file: the seat's entry is the new member's
    text = out.get('app/data/civic/officials.json', OFF_RAW)
    O2 = json.loads(text)
    for ch in seats:
        for o in O2:
            if o['slug'] != ch.oslug: continue
            o['name'] = ch.new
            o['committees'], o['bills'], o['about'] = [], [], []
            o['extra'] = [x for x in (o.get('extra') or []) if str(x.get('t', '')).startswith('Homes and historic districts')]     # the district's own figures stay
            o['office'] = {k: (ch.site if k == 'site' else '') for k in (o.get('office') or {'site': ''})}
            line = re.sub(r'<[^>]+>', '', ch.c.get('line') or '%s took office on %s, after %s.' % (ch.new, longdate(ch.c['date']), ch.old))
            bio = [b for b in o.get('bio', []) if not re.search(r'won this seat|takes office|term ends|Appointed Lieutenant Governor', b) and not re.search(ch.NV, b)]
            if ch.type == 'statewide':
                bio = ['%s is the Lieutenant Governor, elected statewide on a ticket with the Governor.' % ch.new] + [b for b in bio if b.startswith('Second in line')]
            o['bio'] = bio + [line]
    out['app/data/civic/officials.json'] = json.dumps(O2, ensure_ascii=False, separators=(',', ':'))

    # ---- 4. the old member's office pins come off
    for ch in seats:
        p = 'data/official-offices.json'
        t = rd(p); t2 = re.sub(r'"%s"\s*:\s*\{[^{}]*\}\s*,?' % re.escape(ch.oslug), '', t)
        t2 = re.sub(r',\s*\}\s*$', '}', t2)
        if t2 != t: out[p] = t2
        p = 'app/data/civic/districtmaps/offices.json'
        t = rd(p)          # the district map list keeps the seat, named for the new member, without the old office address
        t2 = re.sub(r'("title"\s*:\s*")(?:%s)("\s*,\s*"sub"\s*:\s*")[^"]*(")' % ch.NV, lambda m: m.group(1) + ch.new + m.group(2) + (ch.c.get('label') or '') + m.group(3), t)
        if t2 != t: out[p] = t2

    # ---- 5. logos: the chamber's, or the new member's own when one is on file
    for ch in seats:
        key = ch.cfg['key']
        if not key or not ch.cfg['logo']: continue
        newlast = re.sub(r'[^a-z]', '', ch.nlast.lower())
        src = next((p for p in ('elected/%s.png' % newlast, 'elected/%s.png' % ch.nslug) if os.path.exists(p)), ch.cfg['logo'])
        K = '%s%d' % (key, ch.n)
        folder = {'ad': 'assembly', 'sd': 'senate', 'cd': 'congress'}[key]
        oldlast = re.sub(r'[^a-z]', '', re.sub(r'[^\x00-\x7f]', lambda m: ACC.get(m.group(0), ''), ch.olast.lower()))
        targets = ['elected/%s.png' % K.upper(), 'site-icons/%s/%s.png' % (folder, K), 'app/data/civic/replogos/%s.png' % K,
                   'app/data/civic/officials/%s.png' % ch.oslug, 'bkcball18/img/o/%s.png' % ch.oslug, 'cb6app10226/img/o/%s.png' % ch.oslug]
        m = re.search(r'"/%s/?"\s*,\s*"(dir-[0-9a-f]+)"' % re.escape(ch.oslug), open('profiles/dir.json', encoding='utf-8').read())
        if m: targets.append('app/data/civic/icons/%s.png' % m.group(1))
        nslug = re.sub(r'[^a-z]+', '-', ''.join(ACC.get(x, x) for x in ch.old.lower())).strip('-')
        targets.append('site-icons/%s.png' % nslug)
        if key == 'cd':        # elected/CD10.png is the Council's; a House member's logo there goes by name
            targets = ['site-icons/congress/cd%d.png' % ch.n, 'app/data/civic/replogos/cd%d.png' % ch.n, 'elected/%s.png' % oldlast] + targets[3:]
        for t in targets:
            if os.path.exists(t) and os.path.abspath(t) != os.path.abspath(src):
                keep = 'elected/former/%s-%s' % (ch.oslug, t.replace('/', '_'))
                if not os.path.exists(keep): binaries[keep] = t
                binaries[t] = src

    # ---- 6. the Legislature's member lists
    p = 'data/state-legislators.json'
    rows = json.load(open(p, encoding='utf-8')); raw = open(p, encoding='utf-8').read(); touched = False
    for ch in seats:
        if ch.type not in ('assembly', 'senate'): continue
        for r in rows:
            if r['chamber'] == ch.type and r['district'] == ch.n:
                r['name'], r['slug'], r['existing'] = ch.new, ch.nslug, True
                r['key'] = re.sub(r'[^a-z]', '', ch.nlast.lower()); r['site'] = ch.c['new'].get('site') or ''
                r.pop('vacant', None); touched = True
        ap = 'agencies/nys/new-york-%s/index.html' % ('state-senate' if ch.type == 'senate' else 'assembly')
        t = rd(ap)
        li = '<li><span class="mn">%d</span> <a href="/%s/">%s</a></li>' % (ch.n, ch.nslug, ch.new)
        t2 = t.replace('<li><span class="mn">%d</span> Vacant</li>' % ch.n, li)
        t2 = t2.replace('&lt;li&gt;&lt;span class=\\&quot;mn\\&quot;&gt;%d&lt;/span&gt; Vacant&lt;/li&gt;' % ch.n,
                        li.replace('"', '\\&quot;').replace('<', '&lt;').replace('>', '&gt;'))
        if t2 != t: out[ap] = t2
    if touched:
        out[p] = json.dumps(rows, ensure_ascii=False, indent=1) + ('\n' if raw.endswith('\n') else '')

for c in DUE: c['applied'] = ASOF
out['data/seat-changes.json'] = json.dumps(DOC, ensure_ascii=False, indent=1) + '\n'

# ---- what still names an old member in the files this run looked at
left = {}
for ch in (seats if '--left' in ARGS else []):
    rx = re.compile(ch.NV)
    for f in cand:
        if f in own: continue
        try: t = rd(f)
        except (UnicodeDecodeError, FileNotFoundError): continue
        k = len(rx.findall(t)) if ch.quick.search(t) else 0
        if k: left.setdefault(ch.old, []).append((f, k))

print('seat changes as of %s: %d due' % (ASOF, len(DUE)))
for ch in seats:
    print('  %-22s %-28s -> %-26s named in %4d places' % (ch.c.get('label') or ch.c.get('title'), ch.old, ch.new, ch.hits))
print('files to write: %d text, %d images%s' % (len(out), len(binaries), ' (check only, nothing written)' if CHECK else ''))
if '--left' in ARGS:
    for name, fs in left.items():
        print('LEFT', name, ' '.join('%s:%d' % x for x in sorted(fs, key=lambda x: -x[1])[:40]))
if CHECK: sys.exit(0)

for p, src in sorted(binaries.items(), key=lambda x: not x[0].startswith('elected/former/')):     # keep the old logos first
    os.makedirs(os.path.dirname(p), exist_ok=True)
    shutil.copyfile(src, p)
for p, t in out.items():
    if os.path.dirname(p): os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(t)
for c in boards:
    subprocess.run([sys.executable, 'scripts/update_board_leadership.py', '--asof', ASOF], check=False)
if STAGE:                                   # only what this run wrote
    paths = sorted(set(out) | set(binaries))
    for i in range(0, len(paths), 400):
        subprocess.run(['git', 'add', '--'] + paths[i:i + 400], check=False)
    if boards: subprocess.run(['git', 'add', '-u'], check=False)
print('written')
# the app's block card files, surname-only logo lists and map screens
subprocess.run([sys.executable, 'scripts/seat_changes_more.py'] + (['--stage'] if STAGE else []), check=False)
