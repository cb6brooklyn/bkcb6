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


def main():
    f = P('app/data/civic/orgs/orgs-profiles.json')
    D = json.load(open(f, encoding='utf-8'))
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
    for t in ORDER + [t for t in sorted(after) if t not in ORDER]: print('  %5d  %s' % (after[t], t))


if __name__ == '__main__':
    main()
