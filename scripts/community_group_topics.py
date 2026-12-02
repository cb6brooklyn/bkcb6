#!/usr/bin/env python3
"""The Directory's community groups, in categories that make sense (Dec 1, 2026).

Every profile in the "Community groups" group of app/data/civic/orgs/orgs-profiles.json gets one of 18 categories:
duplicated categories are merged, "Parks, gardens and the environment" is split into parks and gardens, environment,
waste and reuse, and animals, veterans' groups get their own category, and groups filed in the wrong place are moved
by name. Also updates the category list of the group, the Orgs tab's own lists (civic/lists.json and its per-app
copies), so the same names are used everywhere.

Rerunnable: run after any script that adds community groups (cbo_profiles.py, calendar_org_profiles.py), before
app_directory_tiles.py. Every group stays in the Directory; only its category changes.
"""
import json, os, re, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

ORDER = ['Civic and neighborhood groups', 'Housing and community development', 'Streets and transportation',
         'Parks and gardens', 'Environment, waste and reuse', 'Animals', 'Arts and culture', 'Education and youth',
         'Sports and recreation', 'Human services and food', 'Health and mental health', 'Faith organizations',
         'Legal services and justice', 'Jobs and workforce', 'Public safety', 'Veterans', 'Philanthropy', 'International']

# categories that said the same thing twice
MERGE = {'Community and support': 'Civic and neighborhood groups',
         'Housing and tenants': 'Housing and community development',
         'Business and economic development': 'Housing and community development',
         'Safe streets advocacy': 'Streets and transportation',
         'Education': 'Education and youth', 'Youth, schools and libraries': 'Education and youth',
         'Sports': 'Sports and recreation',
         'Human and social services': 'Human services and food', 'Food and mutual aid': 'Human services and food'}

OLD_PARKS = 'Parks, gardens and the environment'
PARKS = set('''6/15 Green Community Garden|Astoria Park Alliance|Bay Ridge Bensonhurst Beautification and Preservation Alliance|Beazers Garden Urban Environmental Education Services|Bissel Gardens|Bloomfield Conservancy|Broadway Mall Association|Bronx Land Trust|Brooklyn Alliance of Neighborhood Gardens Land Trust|Brooklyn Botanic Garden|Brooklyn Bridge Park|Brooklyn Greenway Initiative|CEC Stuyvesant Cove|Cobble Hill Tree Fund|Coney Island Beautification Project|East New York 4 Gardens|Federated Garden Clubs of New York State, Inc. First District "The Healing Garden Living Memorial"|Forest Park Trust|Friends of Abandoned Cemeteries|Friends of Bogardus Plaza|Friends of Brower Park|Friends of Carroll Park|Friends of Downtown Parks NYC|Friends of Fort Totten Parks|Friends of Graniteville Quarry|Friends of Kaiser Park|Friends of Kivlehan Park|Friends of Memorial Circle|Friends of Mosholu Parkland|Friends of Mount Manresa Park|Friends of Pool|Friends of Sunnyside Gardens Parks|Friends of Thomas Greene Park Inc.|Friends of Westerleigh Park|Friends of Wingate Park|Gowanus Canal Conservancy|Grasmere and Cameron Lakes Bluebelt Conservancy|Greenbelt Conservancy|Greenpoint Waterfront Association For Parks & Planning|Harlem Grown|Isham Park Restoration Program 1970|Jackson Square Alliance|Juniper Valley Park Conservancy|Kings Highway Beautification Association|Loisaida United Neighborhood Gardens|Manhattan Land Trust|More Gardens! Fund|Narrows Botanical Garden|New York City Community Garden Coalition|New York Restoration Project|New Yorkers for Parks|Open Space Alliance for North Brooklyn|Open Space Institute|Prospect Park Alliance|Queens Botanical Garden Society|RPCC/M'finda Kalunga Community Garden|Randall's Island Park Alliance|Riverside Park Conservancy|Riverside-Inwood Neighborhood Gardens|Shore Road Parks Conservancy|Silver Mount Cemetery Association|Snug Harbor Cultural Center and Botanical Garden|St. Vartan Park Conservancy|The Bronx is Blooming|The Green-Wood Cemetery|The Horticultural Society of New York|The Secret Garden|Trees New York|Turtle Bay Tree Fund|Upper Green Side|Urban Meadow Community Garden|Van Cortlandt Park Conservancy|Village Committee For The Jefferson Market Area|Wave Hill|West 181 Street Beautification Project|West Side Community Garden'''.split('|'))
ANIMALS = set('''And-Hof Animals, Sanctuary for Farm Animals|Animal Care and Control of New York City|Bideawee|Bobbi and the Strays|Bronx Community Cats|Brooklyn Aquarium Society|Brooklyn Bridge Animal Welfare Coalition|Flatbush Cats|Humane Education Advocates Reaching Teachers|Humane Society of New York|Itty Bitty City Kitties|Louie's Legacy Animal Rescue|Meowsquad|NYC Teens for Animals|New York City Audubon Society|New York City Cat Coalition|PURR RBNY|Puppy Kitty NY City|Pups Runway|Roxys Sanctuary|Staten Island Zoological Society|Timber's Legacy|Unwanted NYC Pets|Wild Bird Fund|Wildlife Conservation Society|Zion's Mission Animal Rescue'''.split('|'))

# groups filed in the wrong place, by name
MOVE = {}
for names, topic in (
    ('''Boerum Hill Association|Dumbo Neighborhood Alliance|Elmhurst United|Gerritsen Beach Cares|Kew Gardens Hills Civic Association|Kew Gardens Hills Community Foundation|Kips Bay Neighborhood Alliance|Merrill Park Civic Association of Springfield Gardens|Murray Hill Committee|Prospect Lefferts Gardens Neighborhood Association|Riverside Edgecombe Neighborhood Association|Sac Sutton Area Community|Town Hall Civic Association of Springfield Gardens|Treadwell Farm Historic District Association|Riverbay Fund|Center for Urban Pedagogy''', 'Civic and neighborhood groups'),
    ('''Inwood Merchant Association|Local Development Corporation Of Laurelton Rosedale & Springfield Gardens|Merchant Association of Rosedale, Laurelton & Springfield Gardens|Park Slope Fifth Avenue BID''', 'Housing and community development'),
    ('''Goddard Riverside Community Center|Riverdale Community Center|Riverdale Jewish Community Council|Young Men & Young Women's Hebrew Association of the Bronx dba Riverdale YM/YWHA|Domain Community Services D/B/A Spring Creek Gardens Senior Center|The Arab-American Family Support Center''', 'Human services and food'),
    ('''Museum at Eldridge Street|Waterfront Museum|PortSide NewYork|Groundswell Community Mural Project''', 'Arts and culture'),
    ('''Gowanus Dredgers Canoe Club|Gateway Bike & Boathouse|Brooklyn Boulders Foundation''', 'Sports and recreation'),
    ('''New York City Outward Bound Center''', 'Education and youth'),
    ('''Recycle-A-Bicycle|Times Up''', 'Streets and transportation'),
    ('''New York Legal Assistance Group''', 'Legal services and justice'),
    ('''Brooklyn Creative Reuse|Brooklyn Solid Waste Advisory Board|Big Initiatives|New York League of Conservation Voters''', 'Environment, waste and reuse'),
    ('''Bicentennial Veterans Memorial Park''', 'Parks and gardens'),
    # placed from their own mission statements and public records (Dec 1, 2026)
    ('''OSS Project|Connectemonos''', 'Parks and gardens'),
    ('''Beautiful Heartbeats|Dare 2 Dream''', 'Education and youth'),
    ('''Detective Wenjian Liu Foundation''', 'Philanthropy'),
    ('''Outside with Recess Village''', 'Sports and recreation'),
    ('''Esplanade Gardens''', 'Housing and community development'),
):
    for n in names.split('|'): MOVE[n] = topic

VETS = re.compile(r'veteran|american legion|\bvfw\b|marine corps league|military order of the purple heart', re.I)
NOT_VETS = {'Bicentennial Veterans Memorial Park', 'Veterans Daddy Daughter Dance'}


def topic_for(name, topic):
    if name in MOVE: return MOVE[name]
    if VETS.search(name) and name not in NOT_VETS: return 'Veterans'
    if topic == OLD_PARKS:
        return 'Parks and gardens' if name in PARKS else 'Animals' if name in ANIMALS else 'Environment, waste and reuse'
    return MERGE.get(topic, topic)


# The BKCB6 listings that sat under the catch-all headings "Nonprofits", "Community organizations" and "Community
# services": each one goes under a real category. Order of authority: the hand-checked classification
# (data/cb6-audit/reclass.json), the names below, then the activity code the group filed with the IRS (data/cb6-audit/irs.json).
CATCHALL = ('Nonprofits', 'Community organizations', 'Community services')
HAND = {}
for names, topic in (
    ("Annual Gowanus Artists Studio Tour", 'Arts and culture'),
    ("Brooklyn Foot & Ankle|Baltic Street AEH, Inc.", 'Health and mental health'),
    ("Brooklyn Greenway Initiative, Inc.|The Cobble Hill Tree Fund|Gowanus Canal Conservancy Inc.|Friends of Thomas Greene Park Inc.", 'Parks and gardens'),
    ("Cypress Hills Local Development Corp. Inc.", 'Housing and community development'),
    ("EMS Station 32", 'Public safety'),
    ("Fedcap Rehabilitation Services Inc.|Green City Force", 'Jobs and workforce'),
    ("Learning Through An Expanded Arts Program Inc.|Open House Nursery School|Park Slope Child Care Collective|Parent-Teacher Association of P.S. 372|Citizen Science Association Inc.", 'Education and youth'),
    ("Older Adults Technology Services Inc.|Catholic Charities Neighborhood Services Inc.", 'Human services and food'),
    ("Outstanding Renewal Enterprises Inc.", 'Environment, waste and reuse'),
    ("Street Soccer USA Inc.|YMCA of Greater New York|Low Tide Motors Inc.", 'Sports and recreation'),
    ("In Our Backyards Inc.|Freedom of the Press Foundation|Brooklyn Neighbors Inc.", 'Civic and neighborhood groups'),
    ("Humanity for Relief and Development", 'International'),
):
    for n in names.split('|'): HAND[n] = topic
NTEE = {'A': 'Arts and culture', 'B': 'Education and youth', 'C': 'Environment, waste and reuse', 'D': 'Animals', 'E': 'Health and mental health',
        'F': 'Health and mental health', 'G': 'Health and mental health', 'H': 'Health and mental health', 'I': 'Legal services and justice',
        'J': 'Jobs and workforce', 'K': 'Human services and food', 'L': 'Housing and community development', 'M': 'Public safety',
        'N': 'Sports and recreation', 'O': 'Education and youth', 'P': 'Human services and food', 'Q': 'International',
        'R': 'Civic and neighborhood groups', 'S': 'Housing and community development', 'T': 'Philanthropy', 'U': 'Education and youth',
        'V': 'Civic and neighborhood groups', 'W': 'Civic and neighborhood groups', 'X': 'Faith organizations', 'Y': 'Civic and neighborhood groups'}
SUBSECTION = {'05': 'Jobs and workforce', '06': 'Housing and community development', '07': 'Sports and recreation', '19': 'Veterans', '04': 'Civic and neighborhood groups'}
_norm = lambda s: re.sub(r'[^a-z0-9]', '', re.sub(r'\b(inc|incorporated|corp|corporation|ltd|the|co)\b\.?', '', s.lower().replace('&', 'and')))

# the Council workbook's own category names, as the Directory's categories
WORKBOOK = {'Arts & Culture': 'Arts and culture', 'Human & Social Services': 'Human services and food', 'Education': 'Education and youth',
            'Religious Organizations': 'Faith organizations', 'Community & Economic Development': 'Housing and community development',
            'Health & Mental Health': 'Health and mental health', 'Youth Development': 'Education and youth', 'Sports & Recreation': 'Sports and recreation',
            'Housing & Shelter': 'Housing and community development', 'Environment & Animals': OLD_PARKS, 'Philanthropy & Foundations': 'Philanthropy',
            'Legal Services & Justice': 'Legal services and justice', 'Food & Nutrition': 'Human services and food',
            'Civil Rights & Advocacy': 'Civic and neighborhood groups', 'Public Safety & Emergency Services': 'Public safety',
            'Public & Civic Benefit': 'Civic and neighborhood groups', 'Employment & Workforce': 'Jobs and workforce', 'International': 'International',
            'Other': 'Civic and neighborhood groups'}
_low = lambda c: c.lower().replace('&', 'and')


def catchall(D):
    """BKCB6 listings under the catch-all headings -> Community groups, each in a real category."""
    rc = json.load(open(P('data/cb6-audit/reclass.json'), encoding='utf-8'))
    irs = {}
    for r in json.load(open(P('data/cb6-audit/irs.json'), encoding='utf-8')): irs.setdefault(_norm(r['NAME']), r)
    moved = collections.Counter(); left = []
    for p in D['profiles']:
        if p.get('group') != 'Schools, parks and facilities' or p.get('topic') not in CATCHALL: continue
        t = next((x[1] for x in rc.get(p['name'], []) if x[0] == 'BKCB6 community groups' and x[1] in ORDER), None) or HAND.get(p['name'])
        if not t:
            r = irs.get(_norm(p['name'])) or {}
            code = (r.get('NTEE_CD') or '').strip()
            t = ('Civic and neighborhood groups' if code[:2] == 'S2' else NTEE.get(code[:1])) or SUBSECTION.get(r.get('SUBSECTION'))
        if VETS.search(p['name']): t = 'Veterans'
        if not t: left.append(p['name']); continue
        p['group'] = 'Community groups'; p['topic'] = t; moved[t] += 1
    return moved, left


def workbook_labels(D):
    """Each Council-workbook organization shows the Directory's category wherever it showed the workbook's: its app
    profile, the organizations index (data/cbo/index.json) and its page on the site (/cbo/<slug>/)."""
    import html
    topic = {}
    for p in D['profiles']:
        topic[p['slug']] = p.get('topic') if p.get('group') == 'Community groups' else None
        if not p['slug'].startswith('cbo-') or not topic[p['slug']]: continue
        t = topic[p['slug']]; kv = p.get('kv') or []
        old = next((v for k, v in kv if k == 'Category'), None)
        if not old or old == t: continue
        p['kv'] = [[k, t] if k == 'Category' else [k, v] for k, v in kv]
        if (p.get('seat') or '').startswith(old): p['seat'] = t + p['seat'][len(old):]
        for key in ('desc',):
            if isinstance(p.get(key), str) and p[key].endswith(': %s.' % _low(old)): p[key] = p[key][:-len(_low(old)) - 1] + t.lower() + '.'
        if isinstance(p.get('intro'), list):
            p['intro'] = [(x[:-len(_low(old)) - 1] + t.lower() + '.') if isinstance(x, str) and x.endswith(': %s.' % _low(old)) else x for x in p['intro']]
    f = P('data/cbo/index.json')
    if not os.path.exists(f): return 0, 0
    raw = open(f, encoding='utf-8').read(); rows = json.loads(raw); pages = 0; changed = 0
    for r in rows:
        u = r.get('u') or ''; slug = u.strip('/').split('/')[-1]
        t = topic.get('cbo-' + slug) if u.startswith('/cbo/') else topic.get(slug)
        if not t: t = topic_for(r['n'], WORKBOOK.get(r['c'], r['c']))
        old = r['c']
        if old == t: continue
        r['c'] = t; changed += 1
        pg = P('cbo', slug, 'index.html')
        if not u.startswith('/cbo/') or not os.path.exists(pg): continue
        h = open(pg, encoding='utf-8').read(); oe = html.escape(old); h0 = h
        h = re.sub(r'(<title>[^<]*?&mdash; )' + re.escape(oe) + r'(?= &mdash;| &middot;)', lambda m: m.group(1) + t, h, count=1)
        h = h.replace('<div class="pseat">' + oe, '<div class="pseat">' + t, 1)
        h = h.replace('<span class="k">Category</span><span class="v">' + oe + '<', '<span class="k">Category</span><span class="v">' + t + '<', 1)
        h = h.replace(', %s organization' % html.escape(_low(old)), ', %s organization' % t.lower())
        h = h.replace(': %s.</p>' % html.escape(_low(old)), ': %s.</p>' % t.lower())
        if h != h0: open(pg, 'w', encoding='utf-8').write(h); pages += 1
    for kw in (dict(ensure_ascii=False, separators=(',', ':')), dict(ensure_ascii=False), dict(ensure_ascii=False, indent=1), dict(ensure_ascii=False, indent=2)):
        if json.dumps(json.loads(raw), **kw) == raw.rstrip('\n'): break
    open(f, 'w', encoding='utf-8').write(json.dumps(rows, **kw) + ('\n' if raw.endswith('\n') else ''))
    return changed, pages


def main():
    f = P('app/data/civic/orgs/orgs-profiles.json')
    D = json.load(open(f, encoding='utf-8'))
    moved, left = catchall(D)
    before = collections.Counter(); after = collections.Counter(); n = 0
    for p in D['profiles']:
        if p.get('group') != 'Community groups': continue
        n += 1; before[p.get('topic')] += 1
        p['topic'] = topic_for(p['name'], p.get('topic'))
        after[p['topic']] += 1
    for o in D.get('orgs', []):
        if o.get('group') == 'Community groups': o['topic'] = topic_for(o['name'], o.get('topic'))
    for g in D['groups']:
        if g['name'] == 'Community groups':
            g['topics'] = ORDER + [t for t in sorted(after) if t not in ORDER]
    assert sum(after.values()) == n == sum(before.values())
    idx, pages = workbook_labels(D)
    open(f, 'w', encoding='utf-8').write(json.dumps(D, ensure_ascii=False, indent=1) + '\n')
    # the Orgs tab's own lists
    for lf in ['app/data/civic/lists.json'] + ['app/data/variants/%s/civic/lists.json' % a for a in ('cb6', 'bk', 'beyond')]:
        if not os.path.exists(P(lf)): continue
        raw = open(P(lf), encoding='utf-8').read(); L = json.loads(raw); ls = L.get('lists', {})
        names = {p['slug']: p['name'] for p in D['profiles']}
        names.update({p.get('type'): p['name'] for p in D['profiles'] if p.get('type')})
        if isinstance(ls.get('OrgsTabView.bySlug'), dict):
            ls['OrgsTabView.bySlug'] = {s: topic_for(names.get(s, ''), t) for s, t in ls['OrgsTabView.bySlug'].items()}
        if isinstance(ls.get('OrgsTabView.order'), list):
            old = ls['OrgsTabView.order']; seen = []; out = []
            for t in old:
                t2 = 'Parks and gardens' if t == OLD_PARKS else MERGE.get(t, t)
                if t2 not in out: out.append(t2)
            for t in ORDER:
                if t not in out:
                    i = max([out.index(x) for x in ORDER[:ORDER.index(t)] if x in out] + [-1]); out.insert(i + 1, t)
            ls['OrgsTabView.order'] = out
        for kw in (dict(ensure_ascii=False, indent=1), dict(ensure_ascii=False, indent=2), dict(ensure_ascii=False), dict(ensure_ascii=False, separators=(',', ':'))):
            if json.dumps(json.loads(raw), **kw) == raw.rstrip('\n'): break
        open(P(lf), 'w', encoding='utf-8').write(json.dumps(L, **kw) + ('\n' if raw.endswith('\n') else ''))
    print('community groups:', n)
    print('moved out of the catch-all headings:', sum(moved.values()), dict(moved), '| still there:', left)
    print('organizations index rows relabeled:', idx, '| pages relabeled:', pages)
    for t in ORDER + [t for t in sorted(after) if t not in ORDER]: print('  %5d  %s' % (after[t], t))


if __name__ == '__main__':
    main()
