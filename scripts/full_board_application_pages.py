#!/usr/bin/env python3
"""One page per Full Board meeting with the applications voted on that night.

Each page is the same layout as /dec2026fbapplications/ (map, key, one folded
card per application, each linking to its application page). That page is the
template: this script copies its styles and map code and swaps in the meeting.

Run from the repo root:  python3 scripts/full_board_application_pages.py
"""
import html, os, re, itertools

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(REPO, 'dec2026fbapplications', 'index.html')

SLA = '/assets/agency-logos/nysla.png'
DCP = '/site-icons/agencies/dcp.png'
LPC = '/site-icons/agencies/lpc-seal.png'
BP = '/elected/BP3.png'
KIND = {
    'liq': dict(color='#0b5b63', logo=SLA, alt='NYS Liquor Authority', key='Liquor license'),
    'lu': dict(color='#d96b27', logo=DCP, alt='NYC Planning', key='Land use'),
    'lm': dict(color='#853929', logo=LPC, alt='Landmarks Preservation Commission', key='Landmarks'),
}
LM_HEAD = 'Landmarks · Certificate of Appropriateness'
SLA_ROW = 'State Liquor Authority'
LPC_ROW = 'Landmarks Preservation Commission'


def liq(slug, addr, wh, ds, sla, pop, **kw):
    return dict(slug=slug, kind='liq', head='Liquor license', addr=addr, wh=wh, ds=ds,
                rows=[(SLA, SLA_ROW, sla)], pop=pop, **kw)


def lm(slug, addr, wh, ds, lpc, pop, **kw):
    return dict(slug=slug, kind='lm', head=LM_HEAD, addr=addr, wh=wh, ds=ds,
                rows=[(LPC, LPC_ROW, lpc)], pop=pop, **kw)


MEETINGS = [
    dict(
        slug='dec2025fbapplications', date=(2025, 12, 10), short='Dec 10',
        back=('/minutes/2025-12-10-full-board.html', 'Dec 10 minutes'),
        intro='The Full Board voted on one application at the Van Alen Institute and approved it unanimously.',
        apps=[
            lm('362clinton', '362 Clinton Street', 'Cobble Hill Historic District', 'Rear yard extension.',
               'Certificate of Appropriateness issued July 1, 2026.', 'Cobble Hill Historic District: rear yard extension'),
        ]),
    dict(
        slug='jan2026fbapplications', date=(2026, 1, 14), short='Jan 14',
        back=('/minutes/2026-01-14-full-board.html', 'Jan 14 minutes'),
        intro='The Full Board voted on five applications at the Van Alen Institute and approved all five, one of them with conditions.',
        apps=[
            dict(slug='46nelson', kind='lu', head='Land use · Rezoning', addr='46 Nelson Street', wh='Red Hook',
                 vote='Approved with conditions',
                 ds='Rezoning from M1-1 to M1-2A/R7A and M1-2A/R6A (MX-5) for a 7-story mixed-use building with 108 apartments.',
                 conds=['The building is constructed as currently designed, except as necessary to incorporate setbacks or other shifts of bulk to reduce the massing of the building.',
                        'Reduce the number of studios and add more 2- and 3-bedroom apartments.'],
                 detail='The Full Board approved it 32 to 0. David Briggs abstained.',
                 rows=[(BP, 'Brooklyn Borough President', 'Antonio Reynoso recommended approval with conditions. His review ended February 25, 2026.'),
                       (DCP, 'City Planning Commission', 'Voted to approve it April 1, 2026.'),
                       ('/elected/aviles.png', 'City Council', 'Adopted it with modifications May 14, 2026.')],
                 pop='Rezoning from M1-1 to M1-2A/R7A and M1-2A/R6A (MX-5)'),
            liq('520henry', '520 Henry Street', 'Carroll Gardens · Bar Bruno',
                'Liquor license application for Bar Bruno, which was passing from one owner to another.',
                'License issued July 16, 2026.', 'Bar Bruno: liquor license',
                detail='The Full Board voted unanimously to approve it.'),
            liq('424vanbrunt', '424 Van Brunt Street', "Red Hook · Pony's NYC",
                "Liquor license application for Pony's NYC, a new cocktail bar with small plates in a space that was a yoga studio. No outdoor space.",
                'License issued July 29, 2026.', "Pony's NYC: liquor license",
                detail='The Full Board voted unanimously to approve it.'),
            liq('291nevins', '291 Nevins Street', 'Gowanus · Hidden Rivers BK',
                'Liquor license application for Hidden Rivers BK, a bar spotlighting a different brewery each week, next to Liar Liar.',
                'License issued May 26, 2026.', 'Hidden Rivers BK: liquor license',
                detail='The Full Board voted to approve it, with one no vote and three abstentions.'),
            liq('565th', '56 5th Avenue', 'Park Slope · Drum & Flats',
                "Liquor license application for a wing bar from the owners of Uncle Barry's, in the former Alchemy space. The lease requires closing by midnight.",
                'License issued July 15, 2026.', 'Drum & Flats: liquor license',
                detail='The Full Board voted to approve it, with one no vote.'),
        ]),
    dict(
        slug='feb2026fbapplications', date=(2026, 2, 11), short='Feb 11',
        back=('/minutes/2026-02-11-full-board.html', 'Feb 11 minutes'),
        intro='The Full Board voted on six applications at the Van Alen Institute and approved all six unanimously. The five liquor licenses passed in one vote.',
        apps=[
            lm('10prospect', '10 Prospect Place', 'Park Slope Historic District Extension II', 'Rear deck and changes to rear windows.',
               'Certificate of Appropriateness issued April 28, 2026.', 'Park Slope Historic District Extension II: rear deck and rear windows'),
            liq('244flatbush', '244 Flatbush Avenue', "Park Slope · Pies 'N' Thighs",
                "Liquor license application for a new Pies 'N' Thighs, in the former Pecking House space. No outdoor seating.",
                'License issued June 24, 2026.', "Pies 'N' Thighs: liquor license"),
            liq('2615th', '261-263 5th Avenue', 'Park Slope · La Villa Park Slope',
                'Application by La Villa Park Slope, an existing restaurant, to change from a beer and wine license to a full liquor license.',
                'Full liquor license issued June 3, 2026.', 'La Villa Park Slope: full liquor license'),
            liq('305nevins', '305 Nevins Street', "Gowanus · Paulie Gee's Slice Shop Gowanus",
                "Liquor license application for Paulie Gee's Slice Shop Gowanus in the former Ample Hills space, with rooftop seating.",
                'Conditionally approved. No license has been issued yet.', "Paulie Gee's Slice Shop Gowanus: liquor license"),
            liq('3173rd', '317 3rd Avenue', 'Gowanus · Max Bet',
                'Liquor license application for an Atlantic City themed bar from Max Bet LLC, in the former Dirty Precious space.',
                'License issued July 20, 2026.', 'Max Bet: liquor license'),
            liq('3975th', '397 5th Avenue', 'Park Slope · Komenori',
                'Liquor license application for Komenori, a Japanese restaurant in a former steak house. No outdoor space.',
                'License issued July 28, 2026.', 'Komenori: liquor license'),
        ]),
    dict(
        slug='mar2026fbapplications', date=(2026, 3, 11), short='Mar 11',
        back=('/minutes/2026-03-11-full-board.html', 'Mar 11 minutes'),
        intro='The Full Board voted on three applications at the Van Alen Institute and approved all three, two of them with conditions.',
        apps=[
            lm('152atlantic', '152 Atlantic Avenue', 'Cobble Hill Historic District',
               'Rooftop addition with skylights, a stair bulkhead, a deck and railings.',
               'Status update letter issued March 27, 2026. No Certificate of Appropriateness has been issued yet.',
               'Cobble Hill Historic District: rooftop addition',
               vote='Approved with a condition',
               conds=['The railing facing Atlantic Avenue is set back an additional 2 feet.'],
               detail='Daniel Kummer and David Briggs abstained.'),
            dict(slug='1753rd', kind='lu', head='Land use · Certification and authorization', addr='175 3rd Street', wh='Gowanus',
                 vote='Approved with conditions',
                 ds='City Planning certifications and authorizations to transfer floor area from Powerhouse Arts and modify bulk and waterfront access rules for a 28-story mixed-use development with about 1,071 apartments.',
                 conds=['The Powerhouse Arts promenade is opened to the public as a direct result of the floor area transfer.',
                        '30% of the 1,071 apartments meet affordability requirements, averaging 60% of area median income (Mandatory Inclusionary Housing Option 1).'],
                 detail='Karyn Broughton, Mandi Spishak-Thomas and Reema Sharma voted no. Pauline Blake and Tiffany Reid abstained.',
                 rows=[(DCP, 'City Planning Commission', 'Voted to approve it April 1, 2026.')],
                 pop='Floor area transfer from Powerhouse Arts and bulk changes'),
            liq('475th', '47 5th Avenue', 'Park Slope · The Lay Up Bar',
                "Liquor license application for a women's sports bar in the former That Bar space. No outdoor space.",
                'License issued September 21, 2026.', 'The Lay Up Bar: liquor license',
                detail='The Full Board voted to approve it, with no abstentions.'),
        ]),
    dict(
        slug='apr2026fbapplications', date=(2026, 4, 8), short='Apr 8',
        back=('/minutes/2026-04-08-full-board.html', 'Apr 8 minutes'),
        intro='The Full Board voted on one application at the Van Alen Institute and approved it unanimously.',
        apps=[
            lm('17montgomery', '17 Montgomery Place', 'Park Slope Historic District',
               'Two-story rear yard addition with a bay and balcony.',
               'Certificate of Appropriateness issued June 3, 2026.', 'Park Slope Historic District: two-story rear yard addition'),
        ]),
    dict(
        slug='may2026fbapplications', date=(2026, 5, 13), short='May 13',
        back=None,
        intro='The Full Board voted on six applications at the Van Alen Institute and approved all six unanimously.',
        apps=[
            lm('9cheever', '9 Cheever Place', 'Cobble Hill Historic District',
               'New two-story building in the rear yard of 136 Kane Street, facing Cheever Place, with a garage below and an apartment above.',
               'Certificate of Appropriateness issued August 25, 2026.', 'Cobble Hill Historic District: new two-story garage and apartment'),
            liq('18010th', '180 10th Street', 'Gowanus · Urban Golf',
                'Liquor license application for Urban Golf, a family business with indoor golf simulators, bar food and drinks.',
                'Conditionally approved. No license has been issued yet.', 'Urban Golf: liquor license'),
            liq('212flatbush', '212 Flatbush Avenue', 'Park Slope · Badshah',
                'Liquor license application for Badshah, an Indian restaurant from owners of other Indian restaurants in the city.',
                'License issued July 15, 2026.', 'Badshah: liquor license'),
            liq('2913rd', '291 3rd Avenue', 'Gowanus · Valentinos',
                'Liquor license application for Valentinos, a pizzeria with slices and pies and early hours.',
                'Conditionally approved. No license has been issued yet.', 'Valentinos: liquor license'),
            liq('2287th', '228 7th Avenue', "Park Slope · Brewer's Row",
                "Application by Brewer's Row, open for over three years with beer and wine, to expand to a full liquor license.",
                'License issued September 24, 2026.', "Brewer's Row: full liquor license"),
            liq('347vanbrunt', '347 Van Brunt Street', "Red Hook · Val's",
                "Liquor license application for Val's, a diner style restaurant and bar from three owners with industry experience.",
                'License issued October 8, 2026.', "Val's: liquor license"),
        ]),
    dict(
        slug='jun2026fbapplications', date=(2026, 6, 10), short='June 10',
        back=('/minutes/2026-06-10-full-board.html', 'June 10 minutes'),
        intro='The Full Board voted on two applications at the Van Alen Institute. It approved one and disapproved one.',
        apps=[
            lm('184lincoln', '184 Lincoln Place', 'Park Slope Historic District', 'Rooftop addition.',
               'Certificate of Appropriateness issued August 20, 2026.', 'Park Slope Historic District: rooftop addition',
               vote='Disapproved', no=True,
               detail='The Full Board voted to disapprove it. Katie Bishop voted no. Tony Melone and Max Bernstein abstained.'),
            liq('1702nd', '170 2nd Avenue', 'Gowanus · Judgy Baby',
                'Liquor license application for Judgy Baby, a music venue on three floors (jazz, rock and speakeasy) with light food and a full bar. No outdoor space.',
                'No license at 170 2nd Avenue in the State Liquor Authority’s records as of December 1, 2026.', 'Judgy Baby: liquor license',
                detail='The Full Board voted unanimously to approve it.'),
        ]),
    dict(
        slug='sep2026fbapplications', date=(2026, 9, 9), short='Sept 9',
        back=('/minutes/2026-09-09-full-board.html', 'Sept 9 minutes'),
        intro='The Full Board voted on one application at the Van Alen Institute and approved it unanimously, with a condition.',
        apps=[
            lm('226kane', '226 Kane Street', 'Cobble Hill Historic District · Kane Street Synagogue',
               'Rooftop enclosure for mechanical equipment, a change to the sanctuary window and new courtyard lighting.',
               'Approved it with some changes October 6, 2026.', 'Kane Street Synagogue: roof, courtyard and sanctuary window',
               vote='Approved with a condition',
               conds=['The lights are shielded to prevent light spillage onto Kane Street.']),
        ]),
    dict(
        slug='oct2026fbapplications', date=(2026, 10, 14), short='Oct 14',
        back=('/101426/', 'Oct 14 Full Board'),
        intro='The Full Board voted on seven applications at the Van Alen Institute and approved all seven unanimously, in one vote.',
        apps=[
            liq('508degraw', '508 Degraw Street', 'At Bond Street and the Gowanus Canal · SakeBrooklyn',
                'Liquor license application for SakeBrooklyn, a sake brewery and taproom.',
                'Pending. SakeBrooklyn applied October 5, 2026.', 'SakeBrooklyn: liquor license'),
            liq('744clinton', '744 Clinton Street', 'Between Halleck and Bryant Streets · Dink Court Pickleball',
                'Liquor license application for Dink Court Pickleball, an indoor pickleball club with a cafe and bar.',
                'Pending. Dink Court Pickleball applied November 4, 2026.', 'Dink Court Pickleball: liquor license'),
            liq('446adean', '446A Dean Street', 'Between 5th Avenue and Flatbush Avenue · Nacho Macho Cantina',
                'Liquor license application for Nacho Macho Cantina, a taco restaurant, mostly take-out.',
                'License issued October 27, 2026, a temporary permit good through April 25, 2027.', 'Nacho Macho Cantina: liquor license'),
            liq('420carroll', '420 Carroll Street', 'Between the Gowanus Canal and Nevins Street · Focal Point Beer',
                'Liquor license application for Focal Point Beer, a brewery taproom with a kitchen.',
                'Focal Point Beer has not applied yet.', 'Focal Point Beer: liquor license'),
            liq('348douglass', '348 Douglass Street', 'At 4th Avenue · Flamingo Baby Brunch & Bar',
                'Liquor license application for Flamingo Baby Brunch & Bar, a Caribbean brunch restaurant.',
                'License issued October 20, 2026, a temporary permit good through April 18, 2027.', 'Flamingo Baby Brunch & Bar: liquor license'),
            liq('3817th', '381 7th Avenue', "Between 11th and 12th Streets · ZoZo's",
                "Liquor license application for ZoZo's, a wine bar, formerly Brookvin.",
                "Pending. ZoZo's applied October 22, 2026.", "ZoZo's: liquor license"),
            liq('2565th', '256 5th Avenue', 'Between Carroll Street and Garfield Place · Sesilya',
                'Liquor license application for Sesilya, a Georgian bakery and restaurant.',
                'Pending. Sesilya applied October 8, 2026.', 'Sesilya: liquor license'),
        ]),
    dict(
        slug='nov2026fbapplications', date=(2026, 11, 18), short='Nov 18',
        back=('/111826/', 'Nov 18 Full Board'),
        intro='The Full Board voted on three applications at the Van Alen Institute and approved all three, each with a 1 AM closing time.',
        apps=[
            liq('445court', '445 Court Street', 'Between 3rd and 4th Places · Javier',
                'Liquor license application for Javier, a Mexican restaurant.',
                'Javier has not applied yet.', 'Javier: liquor license'),
            liq('5226th', '522 6th Avenue', 'Between 13th and 14th Streets · Piccoli Trattoria',
                'Liquor license application for Piccoli Trattoria, an Italian restaurant.',
                'Piccoli Trattoria has an active license, good through December 31, 2026. The new application was filed November 4, 2026.',
                'Piccoli Trattoria: liquor license'),
            liq('44beard', '44-46 Beard Street', "Between Dwight and Otsego Streets · Lundy's",
                "Liquor license application for Lundy's, a seafood and steak restaurant.",
                "Lundy's has an active license, good through December 31, 2026.", "Lundy's: liquor license"),
        ]),
]

MONTHS = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
          'September', 'October', 'November', 'December']
NUM = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine']


def e(s):
    return html.escape(s, quote=False).replace("'", '&#39;')


def latlng(slug):
    p = open(os.path.join(REPO, slug, 'index.html'), encoding='utf-8').read()
    m = (re.search(r'var LAT=([-\d.]+),LNG=([-\d.]+)', p) or re.search(r'lat:([-\d.]+),lng:([-\d.]+)', p)
         or re.search(r'setView\(\[([-\d.]+),([-\d.]+)\]', p))
    assert m, slug
    return float(m.group(1)), float(m.group(2))


# ---- label sides: pick the side of each pin where its label covers the least ----
# Measured on the rendered map (same view on every page): phone 364x400, desktop 614x440.
CLAT, CLNG = 40.68042, -73.99454
LAYOUTS = (
    dict(w=364.0, h=400.0, kx=5828.0, ky=7675.0, half=16.0, lh=18.0, cw=6.3, pad=8.0, abbr=True,
         fixed=((75, 255, 64, 21), (99, 55, 114, 12), (280, 326, 77, 12))),
    dict(w=614.0, h=440.0, kx=8246.0, ky=10881.0, half=21.0, lh=21.5, cw=7.2, pad=4.0, abbr=False,
         fixed=((168, 304, 64, 21), (213, 17, 114, 12), (461, 400, 77, 12))),
)
SIDES = ('right', 'left', 'top', 'bottom', 'tr', 'tl', 'br', 'bl')


def short(a):
    return a.replace(' Street', ' St').replace(' Place', ' Pl').replace(' Avenue', ' Ave')


def box(L, x, y, w, side):
    h, half = L['lh'], L['half']
    if side == 'right':
        return (x + half + 5, y - h / 2, x + half + 5 + w, y + h / 2)
    if side == 'left':
        return (x - half - 5 - w, y - h / 2, x - half - 5, y + h / 2)
    if side == 'top':
        return (x - w / 2, y - half - 4 - h, x + w / 2, y - half - 4)
    if side == 'bottom':
        return (x - w / 2, y + half + 4, x + w / 2, y + half + 4 + h)
    x0 = x + half + 2 if side in ('tr', 'br') else x - half - 2 - w
    y0 = y - half - 2 - h if side in ('tr', 'tl') else y + half + 2
    return (x0, y0, x0 + w, y0 + h)


def ov(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def sides(apps_ll):
    """apps_ll: [(lat, lng, address)] -> one label side per pin, good on phone and desktop."""
    n, S = len(apps_ll), len(SIDES)
    unary = [[0.0] * S for _ in range(n)]
    pair = [[[[0.0] * S for _ in range(n)] for _ in range(S)] for _ in range(n)]
    for L in LAYOUTS:
        pts = []
        for lat, lng, addr in apps_ll:
            t = short(addr) if L['abbr'] else addr
            pts.append((L['w'] / 2 + (lng - CLNG) * L['kx'], L['h'] / 2 - (lat - CLAT) * L['ky'], len(t) * L['cw'] + L['pad']))
        pins = [(x - L['half'], y - L['half'], x + L['half'], y + L['half']) for x, y, _ in pts]
        fixed = [(a, b, a + c, b + d) for a, b, c, d in L['fixed']]
        frame = (2, 2, L['w'] - 2, L['h'] - 2)
        bx = [[box(L, x, y, w, sd) for sd in SIDES] for x, y, w in pts]
        for i in range(n):
            for a in range(S):
                b = bx[i][a]
                c = 20 * ((b[2] - b[0]) * (b[3] - b[1]) - ov(b, frame))
                c += sum(4 * ov(b, pn) for k, pn in enumerate(pins) if k != i)
                c += sum(ov(b, f) for f in fixed)
                c += 25 if a >= 4 else 0
                unary[i][a] += c
                for k in range(i + 1, n):
                    for t in range(S):
                        pair[i][a][k][t] += 6 * ov(b, bx[k][t])
    best = [float('inf'), None]
    pick = [0] * n

    def go(i, cost):
        if cost >= best[0]:
            return
        if i == n:
            best[0], best[1] = cost, tuple(pick)
            return
        opts = []
        for a in range(S):
            c = unary[i][a] + sum(pair[k][pick[k]][i][a] for k in range(i))
            opts.append((c, a))
        for c, a in sorted(opts):
            pick[i] = a
            go(i + 1, cost + c)

    go(0, 0.0)
    return tuple(SIDES[a] for a in best[1])


def build():
    T = open(TEMPLATE, encoding='utf-8').read()

    def cut(a, b, s=T):
        i = s.index(a)
        j = s.index(b, i + len(a))
        return i, j

    made = []
    for M in MEETINGS:
        y, mo, d = M['date']
        long = f'{MONTHS[mo]} {d}, {y}'
        slug = M['slug']
        url = f'https://bkcb6.app/{slug}/'
        img = f'full-board-applications-{MONTHS[mo].lower()}-{d}-{y}.jpg'
        apps = M['apps']
        addrs = [a['addr'] for a in apps]
        listed = addrs[0] if len(addrs) == 1 else ', '.join(addrs[:-1]) + ' and ' + addrs[-1]
        title = f'Applications at the {long} Full Board'
        P = T
        P = P.replace('<title>Applications at the December 9, 2026 Full Board | CB6</title>', f'<title>{title} | CB6</title>')
        for name, val in (
            ('<meta name="description" content="', f'How Brooklyn Community Board 6 voted on {long}: {e(listed)}, and what happened next.'),
            ('<meta property="og:title" content="', title),
            ('<meta property="og:description" content="', f'How CB6 voted on {e(listed)}, and what happened next.'),
            ('<meta property="og:image" content="', url + img),
            ('<meta property="og:url" content="', url),
            ('<meta name="twitter:image" content="', url + img),
            ('<link rel="canonical" href="', url),
        ):
            i = P.index(name) + len(name)
            j = P.index('"', i)
            P = P[:i] + val + P[j:]
        # top bar
        i, j = cut('<a class="back"', '</a>', P)
        back = f'<a class="back" href="{M["back"][0]}">&larr; {M["back"][1]}</a>' if M['back'] else ''
        P = P[:i] + back + P[j + 4:]
        # heading
        i, j = cut('<div class="hd">', '</div>', P)
        P = P[:i] + f'<div class="hd"><h2>{title}</h2><p>{e(M["intro"])}</p>' + P[j:]
        # key
        i, j = cut('<div class="key">', '</div>', P)
        key = ''
        for k in ('liq', 'lu', 'lm'):
            n = sum(1 for a in apps if a['kind'] == k)
            if not n:
                continue
            lab = KIND[k]['key']
            if k == 'lu' and all('Rezoning' in a['head'] for a in apps if a['kind'] == 'lu'):
                lab = 'Rezoning'
            key += f'<span><img src="{KIND[k]["logo"]}" alt="">{lab} ({n})</span>'
        key += '<span><i></i>BKCB6 boundary</span>'
        P = P[:i] + '<div class="key">' + key + P[j:]
        # cards
        i = P.index('<details class="ap"')
        j = P.index('</div>\n<div class="foot">')
        cards = []
        pins = []
        geo = []
        for a in apps:
            k = KIND[a['kind']]
            lat, lng = latlng(a['slug'])
            no = a.get('no', False)
            vote = a.get('vote', 'Approved') + f' by the Full Board, {M["short"]}'
            mark = '&#10005;' if no else '&#10003;'
            more = ''
            if a.get('conds'):
                lab = 'The condition' if len(a['conds']) == 1 else 'The conditions'
                more += f'<div class="cn"><b>{lab}</b><ol>' + ''.join(f'<li>{e(c)}</li>' for c in a['conds']) + '</ol></div>\n'
            if a.get('detail'):
                more += f'<div class="cn"><b>The vote</b><p>{e(a["detail"])}</p></div>\n'
            for logo, lab, text in a['rows']:
                more += f'<div class="nx"><img src="{logo}" alt=""><span><b>{e(lab)}</b>{e(text)}</span></div>\n'
            cards.append(
                f'<details class="ap" id="{a["slug"]}" style="--c:{k["color"]}">\n'
                f'<summary><span class="aph"><img src="{k["logo"]}" alt="{k["alt"]}">{a["head"]}</span>\n'
                f'<span class="apb">\n'
                f'<h3><a href="/{a["slug"]}/">{e(a["addr"])}</a></h3>\n'
                f'<span class="wh">{e(a["wh"])}</span>\n'
                f'<span class="vt{" no" if no else ""}">{mark} {vote}</span>\n'
                f'<span class="ds">{e(a["ds"])}</span>\n'
                f'</span></summary>\n'
                f'<div class="more">\n{more}'
                f'<a class="go" href="/{a["slug"]}/">{e(a["addr"])} page &rarr;</a>\n'
                f'</div></details>\n')
            geo.append((lat, lng, a['addr']))
            pins.append((a, k, lat, lng, vote, no))
        P = P[:i] + '\n'.join(cards) + P[j:]
        # pins
        side = sides(geo)
        js = []
        for (a, k, lat, lng, vote, no), s in zip(pins, side):
            q = lambda t: t.replace('\\', '\\\\').replace("'", "\\'")
            js.append("{id:'%s',addr:'%s',what:'%s',dir:'%s',logo:'%s',color:'%s',lat:%s,lng:%s,vote:'%s'%s}" % (
                a['slug'], q(a['addr']), q(e(a['pop'])), s, k['logo'], k['color'], lat, lng, q(vote), ',no:1' if no else ''))
        i = P.index('var PINS=[')
        j = P.index('];', i)
        P = P[:i] + 'var PINS=[\n' + ',\n'.join(js) + P[j:]
        assert 'December 9' not in P and 'Dec 9' not in P and '661sackett' not in P, slug
        os.makedirs(os.path.join(REPO, slug), exist_ok=True)
        open(os.path.join(REPO, slug, 'index.html'), 'w', encoding='utf-8').write(P)
        made.append((slug, long, len(apps), img))
    return made


if __name__ == '__main__':
    for row in build():
        print(*row)
