#!/usr/bin/env python3
"""Build profile pages for the Gowanus-area community organisations, on the
same template as the Old Stone House: logo header, an intro in Mike's voice,
a map of the block, contact details, what the organisation runs, and links out.

Every fact here comes from the organisation's own site or from a page already
in this repo. Nothing is inferred.
"""
import os
import json

ROOT = os.path.dirname(os.path.abspath(__file__))
CSS = open(os.path.join(ROOT, 'assets/org-profile.css'), encoding='utf-8').read()
MAPJS = 'v=20261016ev'

ORGS = [
{
 'slug':'van-alen-institute',
 'name':'Van Alen Institute',
 'seat':'Community based organisation &middot; Gowanus, Brooklyn',
 'title':'Van Alen Institute',
 'desc':'Van Alen Institute at 303 Bond Street in Gowanus. What it does, how to reach it, and the lot it stands on. Brooklyn Community Board 6 holds its meetings there.',
 'lat':'40.680056','lng':'-73.989233',
 'addr':'303 Bond Street','zip':'11231',
 'addr_note':'Between Union and Sackett Streets, on the west bank of the canal',
 'phone':'212-924-7000','tel':'2129247000',
 'email':'vai@vanalen.org','web':'vanalen.org','weburl':'https://www.vanalen.org',
 'since':'1894',
 'intro':[
   'The <b>Van Alen Institute</b> has been at this since <b>1894</b>, which makes it older than the Gowanus rezoning by about a century and a quarter. It works on community-led urban design, the premise being that the people who live somewhere know things about it that a designer parachuting in does not.',
   'What that means in practice is that it builds coalitions across designers, residents and city agencies, then backs them with scoping, hands-on guidance and seed money. It is explicit that its work is about power imbalances in how cities get made, and it partners with historically disinvested communities rather than the ones already well served.',
   'It moved to <b>303 Bond Street</b> in Gowanus, on the west bank of the canal, inside the area the 2021 rezoning reshaped. <b>Brooklyn Community Board 6 holds our meetings there</b>, which is a good arrangement for everyone: an organisation devoted to community-led design hosting the body whose whole job is community input on land use.',
 ],
 'does':[
   'Van Alen runs design competitions, public space projects, research and fellowships. The through line is that it does not just publish a report and leave; it puts money and staff behind the ideas it generates and stays with them.',
   'For CB6 the relevant thing is proximity and subject matter. This is a district with a Superfund canal, a major rezoning still being built out, a waterfront terminal decision coming, and six historic districts. An institution working on how communities shape the built environment is useful to have on the block.',
 ],
 'kv':[('Founded','1894'),('Community board','<a href="/cb-bk-6.html">Brooklyn Community Board 6</a>'),
       ('CB6 meetings','Brooklyn Community Board 6 holds its meetings here')],
 'evorg':'vanalen','evhref':'/o/vanalen.html','evname':'The Van Alen Institute calendar','evtitle':'Coming up with Van Alen Institute',
 'links':[('Their site','https://www.vanalen.org',True),
          ('The CB6 calendar','/calendar.html',False),
          ('Their calendar','/o/vanalen.html',False),
          ('Brooklyn CB6','/cb-bk-6.html',False),
          ('The Gowanus rezoning','/gowanus.html',False)],
},
{
 'slug':'gowanus-canal-conservancy',
 'unsigned':True,
 'name':'Gowanus Canal Conservancy',
 'seat':'Community based organisation &middot; Gowanus, Brooklyn',
 'title':'Gowanus Canal Conservancy',
 'desc':'Gowanus Canal Conservancy at the Old American Can Factory, 248 Third Street. Stewardship of the canal watershed, the Lowlands Nursery, the Green Team and the Tree Network.',
 'lat':'40.67432','lng':'-73.987762',
 'addr':'The Old American Can Factory<br>248 Third Street','zip':'11215',
 'addr_note':'Third Street at Third Avenue. The city files the lot as 361 3 Avenue',
 'phone':'718-541-4378','tel':'7185414378',
 'email':'info@gowanuscanalconservancy.org',
 'web':'gowanuscanalconservancy.org','weburl':'https://gowanuscanalconservancy.org',
 'since':'',
 'intro':[
   'The <b>Gowanus Canal Conservancy</b> is the group that has done the work on the canal since 2006, out of the Old American Can Factory: volunteers in the rain gardens and tree pits, students in the watershed, and staff at every meeting where the canal&rsquo;s future gets decided, including ours. On the rezoning they were ahead of everyone, with a plan for the waterfront before the City had one, and they&rsquo;re on the Oversight Task Force now making sure the open space and stormwater commitments get built.',
   'Andrea Parker and her excellent team has run and met the moment for over a decade, and her team includes CB6 member Aurelia Casey. If you want to see what stewardship looks like in practice, go to the Salt Lot on a volunteer day.',
 ],
 'does_title':'What GCC does',
 'does':[
   'GCC runs the <b>Lowlands Nursery</b>, growing native urban-adapted plants and selling them to residents, institutions and landscape designers, with proceeds going back into education and stewardship.',
   'GCC runs the <b>Gowanus Green Team</b>, paid high school apprentices doing conservation work, and the <b>Gowanus Tree Network</b>, which trains neighbours as Citizen Pruners to look after the street trees on their own blocks.',
   'The Conservancy works out of the <b>Old American Can Factory</b>, a three storey 1890 complex at Third Street and Third Avenue that now houses artists, makers and non-profits. The lot is zoned <b>M1-4/R7X</b> inside the <b>Gowanus special district</b>, the mixed use zoning the 2021 rezoning brought in.',
 ],
 'kv':[('Community board','<a href="/cb-bk-6.html">Brooklyn Community Board 6</a>'),
       ('The building','<a href="/old-american-can-factory">The Old American Can Factory</a>'),
       ('Zoning','M1-4/R7X, Gowanus special district')],
 'brand':{'dark':'#4d8d96','mid':'#70a8b0','light':'#a0c8d0','wash':'#eef5f6','accent':'#f5a01c','ink':'#2f6a72'},
 'evalso':['President Street Trash Cleanup','President Street Block Party'],
 'evorg':'gcc','evtitle':'Coming up at the Gowanus Canal Conservancy','evhref':'/o/gcc.html','evname':'The Gowanus Canal Conservancy calendar',
 'does_btns':[('Their events','https://gowanuscanalconservancy.org/events/',True),
              ('What is coming up','/o/gcc.html',False),
              ('Zoning and land use for the lot','/old-american-can-factory',False)],
 'extra':[('The rezoning, the BID and the Task Force',
           [('The Gowanus rezoning','/gowanus.html',False),
            ('Gowanus BID formation effort','https://gowanusimprovementdistrict.org/',True),
            ('Gowanus Oversight Task Force','https://gowanustaskforce.net/',True),
            ('Task Force meetings on the calendar','/o/gotf.html',False)])],
 'links':[('Their site','https://gowanuscanalconservancy.org',True),
          ('The Old American Can Factory','/old-american-can-factory',False),
          ('Their calendar','/o/gcc.html',False),
          ('Search an address','/citywide-search.html',False)],
},
{
 'slug':'park-slope-food-coop',
 'unsigned':True,
 'name':'Park Slope Food Coop',
 'seat':'Member-owned food cooperative &middot; Park Slope, Brooklyn',
 'title':'Park Slope Food Coop',
 'desc':'Park Slope Food Coop at 782 Union Street. A member-owned and member-run grocery since 1973: hours, how it works, the monthly General Meeting, and the lot it stands on.',
 'lat':'40.674738','lng':'-73.976816',
 'addr':'782 Union Street','zip':'11215',
 'addr_note':'Between Sixth and Seventh Avenues. The city files the lot as 780 Union Street',
 'phone':'718-622-0560','tel':'7186220560',
 'email':'',
 'web':'foodcoop.com','weburl':'https://www.foodcoop.com',
 'since':'',
 'intro':[
   'The <b>Park Slope Food Coop</b> has been at 782 Union Street since 1973. Members own the store and run it: every member works a shift, only members shop, and the labor is what keeps the prices down. The monthly General Meeting, open to every member with a vote for everyone who shows up, has been the decision-making body from the start.',
   'The Coop is one of the oldest and largest member-run food cooperatives in the country, and it is a Park Slope institution in the plainest sense: a two storey building on a residential block that thousands of households pass through every week.',
 ],
 'does_title':'How the Coop works',
 'does':[
   'The Coop is a <b>member-owned and operated food store</b>. Membership is open to all, only members may shop, and members contribute their labor on recurring work shifts, sharing the responsibilities and the benefits equally. The store buys as an agent for its members, with an emphasis on organic, minimally processed food and local, earth-friendly producers.',
   'The <b>General Meeting</b> is held on the last Tuesday of each month at 7 PM. The agenda, with the location and how to attend, is posted inside the Coop and online about three weeks ahead. The Board of Directors is elected at the <b>Annual Meeting</b> in June.',
   'The building at <b>782 Union Street</b> is a two storey store built in 1920 on a 7,980 square foot lot, owned by the Coop itself. The lot is zoned <b>R6A</b>.',
 ],
 'kv':[('Shopping hours','Mon to Sat 8 AM to 9 PM<br>Sun 8 AM to 8 PM'),
       ('Office hours','Mon, Tue 10:30 AM to 5:30 PM<br>Wed closed<br>Thu to Sat 10:30 AM to 5:30 PM<br>Sun 8 AM to 3:30 PM'),
       ('Fax','718-622-5685'),
       ('Community board','<a href="/cb-bk-6.html">Brooklyn Community Board 6</a>'),
       ('Zoning','R6A')],
 'brand':{'dark':'#4c6028','mid':'#6b7f3c','light':'#b7c48f','wash':'#f1f3e8','accent':'#1a1a1a','ink':'#3b4b1f'},
 'evorg':'psfc','evtitle':'Coming up at the Park Slope Food Coop','evhref':'/o/psfc.html','evname':'The Park Slope Food Coop calendar',
 'does_btns':[('Hours and location','https://www.foodcoop.com/hours',True),
              ('General Meeting agenda','https://www.foodcoop.com/gmagenda',True),
              ('What is coming up','/o/psfc.html',False),
              ('Zoning and land use for the lot','/citywide-search.html?address=782%20Union%20Street%2C%20Brooklyn',False)],
 'links':[('Their site','https://www.foodcoop.com',True),
          ('The Linewaiters&rsquo; Gazette','https://linewaitersgazette.com',True),
          ('Their calendar','/o/psfc.html',False),
          ('Search an address','/citywide-search.html',False)],
},
{
 'slug':'artsgowanus',
 'unsigned':True,
 'name':'Arts Gowanus',
 'seat':'Community based arts organisation &middot; Gowanus, Brooklyn',
 'title':'Arts Gowanus',
 'desc':'Arts Gowanus at 543 Union Street in Gowanus. Gowanus Open Studios, art programming, the Arts Gowanus Fellowship, and advocacy for affordable artist studios in the Gowanus rezoning.',
 'lat':'40.679396','lng':'-73.987502',
 'addr':'543 Union Street, Studio 2B','zip':'11215',
 'phone':'848-225-7217','tel':'8482257217',
 'email':'info@artsgowanus.org',
 'web':'artsgowanus.org','weburl':'https://www.artsgowanus.org',
 'since':'1996',
 'intro':[
   '<b>Arts Gowanus</b> has worked for the artists of Gowanus since <b>1996</b>. In the words of its own mission, Arts Gowanus nurtures a diverse, inclusive creative community that welcomes all artists in the neighborhood, creating new spaces for art to bring people together, build a more vibrant community, and uplift the greater Gowanus area.',
   'Arts Gowanus runs <b>Gowanus Open Studios</b>, which it calls Brooklyn&rsquo;s largest celebration of local art, with more than 400 artists, businesses and venues opening their doors from Pacific Street to 19th Street and from Smith Street to Fifth Avenue. The 30th annual Open Studios is <b>October 17 and 18, 2026</b>.',
   'Executive Director <b>Johnny Thornton</b> leads the organisation.',
 ],
 'does_title':'What Arts Gowanus does',
 'does':[
   'Arts Gowanus runs <b>art programming and partnerships</b> that raise the visibility of Gowanus artists across the city, the <b>Arts Gowanus Fellowship</b>, which covers a selected artist&rsquo;s studio rent, and <b>curatorial services</b>.',
   'On the <b>Gowanus rezoning</b>, Arts Gowanus negotiated a Community Benefits Agreement that secures roughly <b>120 subsidized artist studios</b> across the development sites, starting at $20 a square foot a year, with one studio in each building reserved for a low income artist. The agreement also secures a <b>2,000 square foot community arts center</b> with three residency studios, affordable in perpetuity.',
   'Arts Gowanus works alongside the Gowanus Neighborhood Coalition for Justice, the Gowanus Oversight Task Force, GRACE and the Gowanus Improvement District. The office at <b>543 Union Street</b> is zoned <b>M1-4/R7-2</b> inside the <b>Gowanus special district</b>.',
 ],
 'kv':[('Founded','1996'),('Executive Director','Johnny Thornton'),
       ('Community board','<a href="/cb-bk-6.html">Brooklyn Community Board 6</a>'),
       ('Zoning','M1-4/R7-2, Gowanus special district')],
 'brand':{'dark':'#1a1a1a','mid':'#d9676a','light':'#eeb3b4','wash':'#fbefef','accent':'#ca373a','ink':'#a82a2d'},
 'og':'/og-artsgowanus.jpg',
 'flyer':{'img':'/flyer-arts-gowanus-open-studios-2026-10-17.jpg','href':'/calendar.html?event=2026-10-17-arts-gowanus-open-studios-30th-annual-day-1-of-2','alt':'30th Annual Arts Gowanus Open Studios, October 17 and 18, 2026, noon to 6 PM','until':'2026-10-18'},
 'going':[
   {'img':'','alt':'','kicker':'Saturday and Sunday, October 17 and 18, noon to 6 PM',
    'title':'Open Studios: the map of all 102 stops',
    'text':'The 30th annual Gowanus Open Studios. Every location on the Arts Gowanus map, numbered as on their map, with the artists, studios and venues at each, on one map you can search by name or address.',
    'btns':[('Open the map','/openstudios/','hot'),('Details','https://www.artsgowanus.org/gowanus-open-studios')],'until':'2026-10-18'},
   {'img':'/artsgowanus-threes-briggs.jpg','alt':'Painting by David Briggs','kicker':'On view through December',
    'title':'David Briggs at Threes Brewing',
    'text':'The Threes Brewing curatorial partnership, the quarterly series Arts Gowanus curates at Threes Brewing, 333 Douglass Street, shows work by David Briggs, an architect, artist and community activist in Brooklyn.',
    'btns':[('Details','https://www.artsgowanus.org/threes')],'until':'2026-12-31'},
   {'img':'/artsgowanus-subsidized-studios.jpg','alt':'Arts Gowanus subsidized artist studios','kicker':'Applications open, rolling',
    'title':'Subsidized artist studios',
    'text':'Between 100 and 140 subsidized artist studios, about 130 to 350 square feet each, are coming to the Gowanus development sites under the Arts Gowanus Community Benefits Agreement. Rent starts at $20 a square foot a year, about $332 a month for 200 square feet. Applying through Arts Gowanus is the only way to lease one, and applications are taken on a rolling basis.',
    'btns':[('Apply for a studio','https://form.jotform.com/243084023820043','hot'),('How it works','https://www.artsgowanus.org/studio-allocation')]},
 ],
 'evorg':'artsgowanus','evtitle':'Coming up at Arts Gowanus','evhref':'/o/artsgowanus.html','evname':'The Arts Gowanus calendar',
 'does_btns':[('Open Studios map','/openstudios/',False),
              ('Gowanus Open Studios','https://www.artsgowanus.org/gowanus-open-studios',True),
              ('Their advocacy','https://www.artsgowanus.org/advocacy',True),
              ('What is coming up','/o/artsgowanus.html',False),
              ('Zoning and land use for the lot','/citywide-search.html?address=543%20Union%20Street%2C%20Brooklyn',False)],
 'extra':[('The rezoning and the Task Force',
           [('The Gowanus rezoning','/gowanus.html',False),
            ('Gowanus Oversight Task Force','https://gowanustaskforce.net/',True),
            ('Task Force meetings on the calendar','/o/gotf.html',False)])],
 'links':[('Their site','https://www.artsgowanus.org',True),
          ('Instagram','https://www.instagram.com/artsgowanus/',True),
          ('Their calendar','/o/artsgowanus.html',False),
          ('Search an address','/citywide-search.html',False)],
},
{
 'slug':'sbidc',
 'unsigned':True,
 'name':'SBIDC',
 'seat':'Southwest Brooklyn Industrial Development Corporation &middot; Sunset Park, Red Hook and Gowanus',
 'title':'SBIDC, Southwest Brooklyn Industrial Development Corporation',
 'desc':'SBIDC, the Southwest Brooklyn Industrial Development Corporation, at 4223 1st Avenue. Business support and training, green economy, employee ownership, workforce services and advocacy for the Southwest Brooklyn industrial waterfront since 1978.',
 'lat':'40.654375','lng':'-74.014746',
 'addr':'4223 1st Avenue, Suite 2','zip':'11232',
 'phone':'718-965-3100','tel':'7189653100',
 'email':'info@sbidc.org',
 'web':'sbidc.org','weburl':'https://www.sbidc.org',
 'since':'1978',
 'intro':[
   '<b>SBIDC</b>, the Southwest Brooklyn Industrial Development Corporation, has been creating opportunity in Southwest Brooklyn since <b>1978</b>. In the words of its own mission, SBIDC is a resource that creates equal opportunity for the people, businesses and community of the Southwest Brooklyn industrial waterfront.',
   'SBIDC serves the waterfront neighborhoods of <b>Sunset Park</b>, <b>Red Hook</b> and <b>Gowanus</b>, two of them in CB6.',
   'Executive Director <b>Jesse Tinen Solomon</b> leads the organisation.',
 ],
 'does_title':'What SBIDC does',
 'does':[
   'For businesses, SBIDC offers <b>business support</b>, <b>business training</b>, <b>green economy</b> programs and help with <b>employee ownership</b>.',
   'For workers, SBIDC runs <b>workforce services</b>, job placement and skill development, through the <b>Sunset Park Economic Mobility Network</b>.',
   'SBIDC also provides <b>advocacy support</b>, representing the industrial business community.',
 ],
 'kv':[('Founded','1978'),('Executive Director','Jesse Tinen Solomon'),
       ('Serves','Sunset Park, Red Hook and Gowanus')],
 'brand':{'dark':'#353736','mid':'#66a6f2','light':'#f7b7b3','wash':'#fdf0ef','accent':'#f26861','ink':'#b8423b'},
 'flyer':{'img':'/flyer-sbidc-plan-for-growth-marketing-2026-10-09.jpg','href':'/calendar.html?event=2026-10-09-applications-due-sbidc-plan-for-growth-marketing-edition','alt':'SBIDC Plan for Growth, Marketing Edition. Applications due October 9','until':'2026-10-09'},
 'going':[
   {'img':'','alt':'','kicker':'Applications due October 9',
    'title':'Plan for Growth: Marketing Edition',
    'text':'A four class, hands on program for Brooklyn makers and manufacturers to build a marketing plan and operational roadmap, instructed by Kim Robinson of 3pts. A virtual introductory session on October 22, then classes at Industry City on October 27 and 29 and November 3 and 5. The fee is $275, including a one year SBIDC membership, with payment plans and a sliding scale available.',
    'btns':[('Apply','https://bit.ly/PFGMARKETING','hot'),('Details','https://www.sbidc.org/programs-and-events/plan-for-growth-marketing-edition-fall-2026')],'until':'2026-10-09'},
 ],
 'evorg':'sbidc','evtitle':'Coming up with SBIDC','evhref':'/o/sbidc.html','evname':'The SBIDC calendar',
 'does_btns':[('Business services','https://www.sbidc.org',True),
              ('What is coming up','/o/sbidc.html',False),
              ('Zoning and land use for the lot','/citywide-search.html?address=4223%201st%20Avenue%2C%20Brooklyn',False)],
 'links':[('Their site','https://www.sbidc.org',True),
          ('Instagram','https://www.instagram.com/sbidc__',True),
          ('LinkedIn','https://www.linkedin.com/company/southwest-brooklyn-industrial-development-corporation/',True),
          ('Their calendar','/o/sbidc.html',False),
          ('Search an address','/citywide-search.html',False)],
},
{
 'slug':'fifth-avenue-committee',
 'name':'Fifth Avenue Committee',
 'seat':'Community based organisation &middot; Park Slope and Gowanus, Brooklyn',
 'title':'Fifth Avenue Committee',
 'desc':'Fifth Avenue Committee at 621 DeGraw Street. Affordable housing, organizing, adult education and workforce development since 1978.',
 'lat':'40.679108','lng':'-73.982738',
 'addr':'621 DeGraw Street','zip':'11217',
 'addr_note':'Second office at 132 32nd Street, Suite 106, Brooklyn, NY 11232',
 'phone':'718-237-2017','tel':'7182372017',
 'email':'fac@fifthave.org','web':'fifthave.org','weburl':'https://fifthave.org',
 'since':'1978',
 'intro':[
   'The <b>Fifth Avenue Committee</b> has been at this since <b>1978</b>, and it is one of the few organisations in the district that does development, organizing and services at the same time rather than picking one. It reaches more than <b>6,500</b> low and moderate income New Yorkers a year.',
   'Its stated aim is economic, social and racial justice, pursued through community-centred affordable housing, grassroots organizing, policy advocacy, and education and training. That combination is the point. An organisation that only builds housing does not have tenants organized; one that only organizes does not own anything.',
   'The lot at 621 DeGraw is owned by FAC Center Local Development Corporation, which tells you something. They own the building they organize from.',
 ],
 'does':[
   'On housing it builds and manages affordable and supportive housing, with a pipeline running to as many as <b>1,900 units</b>, and it has done the unglamorous work too: gut renovations of small rental buildings, LEED Gold mixed-income developments, and a public library, a public park and five Pre-K classrooms folded into its projects.',
   'On the ground it runs tenant counseling and organizing, foreclosure prevention and homebuyer counseling, and adult education including GED prep, English classes and digital literacy for over a thousand adults a year.',
   'Workforce development runs through its affiliate <b>Brooklyn Workforce Innovations</b>. <b>South Brooklyn Against Displacement</b> is its organizing arm.',
 ],
 'kv':[('Founded','1978'),('Executive Director','Michelle de la Uz'),
       ('Community board','<a href="/cb-bk-6.html">Brooklyn Community Board 6</a>'),
       ('Second office','132 32nd Street, Suite 106, Brooklyn, NY 11232')],
 'evorg':'fac','evhref':'/o/fac.html','evname':'The Fifth Avenue Committee calendar','evtitle':'Coming up with Fifth Avenue Committee',
 'links':[('Their site','https://fifthave.org',True),
          ('Brooklyn CB6','/cb-bk-6.html',False),
          ('Park Slope 5th Avenue BID','/bid-park-slope-5th-avenue/',False),
          ('Their calendar','/o/fac.html',False),
          ('Search an address','/citywide-search.html',False)],
},
]

WHERE = """  <div class="sec"><h2>Where it is</h2>
    <details class="mapwrap" open><summary>Map of the block<span class="msub">zoning, boundary, overlaps, land use</span><span class="marr2">&#9660;</span></summary>
    <div class="mapinner">
      <div class="mapttl">{addrflat} <span>the building, its block and the zoning around it</span></div>
      <div class="msearch"><input type="search" placeholder="Search an address to drop a pin" autocomplete="off"><button type="button">Find</button><button type="button" class="mreset" data-map-reset>Reset</button></div>
      <div class="pmap" id="map" data-profile-map data-bid-slug="park-slope-5th-avenue" data-point-lat="{lat}" data-point-lng="{lng}" data-point-zoom="17" data-point-icon="/site-icons/{slug}.png" data-point-icon-w="200" data-point-icon-h="200" data-cb6="1"{evpin}></div>
      <div class="mstat" data-map-status></div>
      <button type="button" class="mtoggle" aria-expanded="false" data-map-toggle-btn><span style="flex:1;text-align:left">Add to the map</span><span class="marr">&#9660;</span></button>
      <div class="mtools" data-map-toggles hidden></div>
      <div class="mhint">Tap the map anywhere to drop a pin and open that lot.</div>
    </div></details>
  </div>

"""

TPL = """<!DOCTYPE html>
<html lang="en"><head><meta name="apple-itunes-app" content="app-id=6813967208"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} &mdash; bkcb6.app</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://bkcb6.app/{slug}">
<meta property="og:site_name" content="Brooklyn Community Board 6"><meta property="og:type" content="profile">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://bkcb6.app/{slug}">
{ogmeta}
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
<script src="https://cdn.apple-mapkit.com/mk/5.x.x/mapkit.js"></script><script src="/assets/mapkit-leaflet.js"></script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,700;9..40,800;9..40,900&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/org-profile.css?v=1">{brandcss}
</head>
<body><script src="/assets/site-bar.js?v=1" defer></script><a id="asb" href="https://apps.apple.com/us/app/bkcb6/id6813967208" target="_blank" rel="noopener" style="display:block;background:#0d1b4b;text-align:center;padding:8px 0;line-height:0;text-decoration:none"><img src="/appstore-badge.png" alt="Download BKCB6 on the App Store" width="121" height="40" style="height:40px;width:auto;border:0;display:inline-block"></a><script>(function(){{try{{var a=document.getElementById("asb"),q=/[?&]app=1\\b/.test(location.search);if(q)sessionStorage.setItem("bkapp","1");if(location.protocol==="bkcb:"||q||sessionStorage.getItem("bkapp")==="1"||/^bkcb:/.test(document.referrer)){{a.style.display="none"}}}}catch(e){{}}}})();</script>
<div class="pwrap">

  <div class="phead">
    <span class="pmark"><img src="/site-icons/{slug}.png" alt="{name}"></span>
    <span>
      <div class="pcrumb"><a href="/" style="color:inherit">bkcb6.app</a> &middot; <a href="/govhub.html" style="color:inherit">Government</a></div>
      <h1>{name}</h1>
      <div class="pseat">{seat}</div>
    </span>
  </div>

{flyer}  <div class="sec introsec"><div class="bio dmintro">{intro}{sig}</div></div>
{going}
{wheresec}{events}{numsec}{doessec}{past}
{extra}
  <div class="sec"><h2>Contact</h2><div class="bio"><ul class="kv">
    {addrli}
    {phone}{email}
    {webli}
    {kv}
  </ul></div></div>

  <div class="sec"><h2>Go on</h2><div class="btns">{links}</div></div>

  <div class="pfoot">Mission, contact details and programme descriptions from the organisation&rsquo;s own site. Zoning and lot records from the Department of City Planning. Logos are the organisations&rsquo; own, used to identify them.<br>
  <a href="/govhub.html">The Government Hub</a> &middot; <a href="/directory">The Address Directory</a> &middot; <a href="/citywide-search.html">Search any address</a></div>
</div>
<script src="/assets/profile-map.js?{mapjs}"></script>
{evjs}</body></html>
"""


BRANDCSS = """
<style>
/* {name} brand palette: teal and orange from their own mark */
.phead{{background:{dark};border-bottom:4px solid {accent}}}
.pmark{{border-color:rgba(255,255,255,.5)}}
.pcrumb,.pcrumb a{{color:rgba(255,255,255,.8)}}
.pseat{{color:rgba(255,255,255,.9)}}
.dmintro{{border-left-color:{accent};background:{wash}}}
.dmintro b{{color:{ink}}}
.dmintro .sig a{{color:{ink};border-bottom-color:{accent}}}
.sec h2{{color:{ink}}}
.evsec h2{{color:{ink}}}
.evcard{{background:{dark};box-shadow:0 3px 14px rgba(77,141,150,.28)}}
.evthen li{{border-color:{light}}}
.evthen .ed{{background:{dark}}}
.evthen .eb .et{{color:{ink}}}
.evall{{color:{ink};border-bottom-color:{mid}}}
.evbtn{{border-color:rgba(255,255,255,.75)}}
.bio b{{color:{ink}}}
.bio a,.kv .v a{{text-decoration-color:{accent}}}
.cbtn{{border-color:{mid};color:{ink}}}
.btn{{border-color:{dark};color:{ink}}}
.btn.hot{{background:{accent};border-color:{accent};color:#fff}}
.mapwrap>summary{{border-color:{light};color:{ink}}}
.msearch button{{background:{accent}}}
.msearch input:focus{{border-color:{mid}}}
.mtog.on{{background:{dark};border-color:{dark}}}
.mtoggle{{border-color:{light};color:{ink}}}
.mapttl{{color:{ink}}}
.zoninglink{{border-left-color:{accent}}}
.pfoot a{{color:{ink}}}
</style>"""

EVJS = r"""
<script>
/* The next few events, read live out of calendar.html and data/calendar-events.json,
   the same two sources the calendar itself uses. Each one is checked against the
   clock and not just the date, so an event that started earlier today has
   already dropped off by the evening and the next one has taken its place. */
(function(){
  var ORG='__EVORG__', HREF='__EVHREF__', NAME='__EVNAME__', LOGO='/site-icons/__SLUG__.png', ALSO=__EVALSO__, LOC=__EVLOC__;
  var slot=document.getElementById('orgEvents'), more=document.getElementById('orgMore');
  if(!slot) return;
  var MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  var DAY=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
  var AHEAD=4;
  var bust='?_='+Math.floor(Date.now()/60000);
  function esc(v){ return String(v==null?'':v).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];}); }
  function literal(src, opener, closer){
    var i=src.indexOf(opener); if(i===-1) return null;
    var j=src.indexOf(closer,i); if(j===-1) return null;
    try { return (new Function('return '+src.slice(i+opener.length-1, j+closer.length)))(); } catch(e){ return null; }
  }
  function starts(e){
    var p=String(e.date||'').split('-');
    if(p.length!==3) return null;
    var d=new Date(+p[0], +p[1]-1, +p[2]);
    if(isNaN(d)) return null;
    var m=/^\s*(\d{1,2}):(\d{2})\s*([AaPp])/.exec(e.time||'');
    if(m){ var h=+m[1]%12; if(/[Pp]/.test(m[3])) h+=12; d.setHours(h, +m[2], 0, 0); }
    else { d.setHours(23,59,59,999); }
    return d;
  }
  function label(d, time){
    var t=new Date(); t.setHours(0,0,0,0);
    var days=Math.round((new Date(d.getFullYear(),d.getMonth(),d.getDate())-t)/86400000);
    var w = days===0 ? 'Today' : days===1 ? 'Tomorrow' : DAY[d.getDay()]+', '+MON[d.getMonth()]+' '+d.getDate();
    return w + (time ? ' \u00b7 '+esc(time) : '');
  }
  function empty(msg){
    slot.innerHTML='<div class="evcard"><div class="evkick">Coming up</div><div class="evline">'+msg+' <a href="'+HREF+'" style="color:#fff;font-weight:700">See their calendar</a>.</div></div>';
    more.innerHTML='<a class="evall" href="'+HREF+'">'+esc(NAME)+'</a>';
  }
  Promise.all([
    fetch('/calendar.html'+bust).then(function(r){ return r.ok ? r.text() : ''; }).catch(function(){ return ''; }),
    fetch('/data/calendar-events.json'+bust).then(function(r){ return r.ok ? r.json() : null; }).catch(function(){ return null; })
  ]).then(function(res){
    var src=res[0], live=res[1];
    var EVENTS = src ? literal(src, 'const EVENTS = {', '\n};') : null;
    if(!EVENTS){ empty('The calendar did not load.'); return; }
    var rows=[], seen={};
    function add(date, ev){
      if(!ev || !ev.label) return;
      if(ev.type!==ORG && (ev.orgs||[]).indexOf(ORG)<0 && !ALSO.some(function(a){ return String(ev.label).toLowerCase().indexOf(a.toLowerCase())!==-1; })) return;
      if(LOC && String(ev.location||'').toLowerCase().indexOf(LOC.toLowerCase())===-1) return;
      var k=date+'|'+String(ev.label).replace(/\s+/g,' ').trim().toLowerCase();
      if(seen[k]) return; seen[k]=1;
      rows.push({date:date, title:ev.label, time:ev.time||'', loc:ev.location||'', href:ev.href||'', link:ev.linkText||'', desc:ev.desc||'', flyer:ev.flyer||''});
    }
    Object.keys(EVENTS).forEach(function(d){ (EVENTS[d]||[]).forEach(function(ev){ add(d, ev); }); });
    if(live && Array.isArray(live.events)) live.events.forEach(function(ev){ if(ev && ev.date) add(ev.date, ev); });
    var now=new Date();
    var prog=rows.map(function(e){ e.__at=starts(e); return e; })
      .filter(function(e){ return e.__at && e.__at>now; })
      .sort(function(a,b){ return a.__at-b.__at; });
    if(!prog.length){ empty('Nothing on the calendar right now.'); return; }
    var e=prog[0];
    // The next flyer on their calendar, above the intro, linked to that event (pages that place one by hand keep theirs).
    if(!document.getElementById('orgFlyer')){ var fe=prog.slice(0,AHEAD).filter(function(x){ return x.flyer; })[0]; var intro=document.querySelector('.introsec');
      if(fe && intro){ var slugify=function(s){ return String(s||'').toLowerCase().replace(/[\u2018\u2019']/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'').slice(0,80); };
        var fd=document.createElement('div'); fd.className='sec flyersec'; fd.id='orgFlyer';
        fd.innerHTML='<a href="/calendar.html?event='+esc(fe.date+'-'+slugify(fe.title))+'" style="display:block"><img src="'+esc(fe.flyer)+'" alt="'+esc(fe.title)+'" style="display:block;width:100%;max-width:560px;margin:0 auto;border-radius:10px;box-shadow:0 3px 14px rgba(0,0,0,.18)"></a>';
        intro.parentNode.insertBefore(fd, intro); } }
    // With something coming up, the next event sits right under the introduction (who they are and where), ahead of the map and the rest.
    (function(){ var sec=slot.parentNode, intro=document.querySelector('.introsec'), first=document.querySelector('.sec:not(.flyersec)');
      if(!sec || !sec.classList || !sec.classList.contains('evsec')) return;
      if(intro && intro.parentNode){ if(intro.nextElementSibling!==sec) intro.parentNode.insertBefore(sec, intro.nextSibling); }
      else if(first && first!==sec && first.parentNode) first.parentNode.insertBefore(sec, first); })();
    var html='<div class="evcard"><div class="evkick">Next up</div>'
      +'<div class="evhead"><span class="evlogo"><img src="'+LOGO+'" alt=""></span><span class="evttl">'+esc(e.title)+'</span></div>'
      +'<div class="evline">\uD83D\uDD52 '+label(e.__at, e.time)+'</div>'
      +(e.loc?'<div class="evline">\uD83D\uDCCD '+esc(e.loc)+'</div>':'')
      +(e.desc?'<div class="evdesc">'+esc(e.desc)+'</div>':'')
      +'<div class="evbtns">'
      +(e.href?'<a class="evbtn" href="'+esc(e.href)+'" target="_blank" rel="noopener">'+esc(e.link||'Details \u2197')+'</a>':'')
      +'<a class="evbtn" href="'+HREF+'">Their full calendar</a></div></div>';
    var rest=prog.slice(1, AHEAD);
    if(rest.length){
      html+='<ul class="evthen">';
      rest.forEach(function(x){
        var row='<span class="ed"><span class="em">'+MON[x.__at.getMonth()]+'</span><span class="en">'+x.__at.getDate()+'</span></span>'
          +'<span class="eb"><span class="et">'+esc(x.title)+'</span><span class="ew">'+label(x.__at, x.time)+'</span></span>';
        html+='<li>'+(x.href ? '<a href="'+esc(x.href)+'" target="_blank" rel="noopener">'+row+'</a>' : row)+'</li>';
      });
      html+='</ul>';
    }
    slot.innerHTML=html;
    var left=prog.length-Math.min(prog.length,AHEAD);
    more.innerHTML = left>0
      ? '<a class="evall" href="'+HREF+'">'+left+' more event'+(left===1?'':'s')+' on their CB6 calendar &rarr;</a>'
      : '<a class="evall" href="'+HREF+'">'+esc(NAME)+' &rarr;</a>';
  }).catch(function(){ empty('The calendar did not load.'); });
})();
</script>
"""

def route_section(o):
    r = o['route']
    color = r.get('color') or (o.get('brand') or {}).get('accent', '#f47920')
    return ('  <div class="sec"><h2>The route</h2>\n'
            '    <div class="pmap" id="routemap" style="height:300px;border-radius:12px;overflow:hidden"></div>\n'
            '    <div class="mhint">' + ' &middot; '.join('<b style="color:%s">&#9644;</b> %s' % (color, l['name']) for l in r['lines']) + '</div>\n'
            '  </div>\n'
            '  <script>(function(){var R=' + json.dumps(r, ensure_ascii=False) + ';'
            'function go(){var m=L.map("routemap",{scrollWheelZoom:false});'
            'L.tileLayer("https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png?key=cb1_2hyw_1_9cda1572a3817275ed412c0e",{maxZoom:19,attribution:"&copy; OpenStreetMap &copy; CARTO"}).addTo(m);'
            'var all=[],top=[];R.lines.forEach(function(l){top.push(L.polyline(l.coords,{color:"#fff",weight:12,opacity:.9}).addTo(m));'
            'top.push(L.polyline(l.coords,{color:"' + color + '",weight:7,opacity:1}).bindTooltip(l.name).addTo(m));all=all.concat(l.coords);});'
            'R.stops.forEach(function(s){top.push(L.circleMarker(s.c,{radius:6,color:"#1a1a1a",weight:2,fillColor:"#fff",fillOpacity:1})'
            '.bindTooltip(s.name+(s.time?" &middot; "+s.time:""),{direction:"top"}).addTo(m));});'
            'var b=L.latLngBounds(all);'
            'fetch("/data/districts/cb-306.geojson").then(function(r){return r.json();}).then(function(g){'
            'L.geoJSON(g,{interactive:false,style:{stroke:false,fillColor:"#0d1b4b",fillOpacity:.05}}).addTo(m);'
            'L.geoJSON(g,{interactive:false,style:{color:"#fff",weight:6,opacity:.9,fill:false}}).addTo(m);'
            'var cb=L.geoJSON(g,{interactive:false,style:{color:"#0d1b4b",weight:3.5,fill:false}}).addTo(m);'
            'L.geoJSON(g,{interactive:false,style:{color:"#f47920",weight:1.4,fill:false,dashArray:"6 5"}}).addTo(m);'
            'L.marker([40.6760,-74.0085],{interactive:false,icon:L.divIcon({className:"",iconSize:[40,40],iconAnchor:[20,20],'
            'html:\'<img src="/cb6-logo-square.png" alt="Brooklyn Community Board 6" style="width:40px;height:40px;display:block;border-radius:7px;box-shadow:0 2px 6px rgba(0,0,0,.3)">\'})}).addTo(m);'
            'top.forEach(function(x){x.bringToFront();});m.fitBounds(b.extend(cb.getBounds()).pad(.04));}).catch(function(){});'
            'm.fitBounds(b.pad(.06));}'
            'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();})();</script>\n\n')


for _f in ('org-profiles-cal.json', 'gov-profiles.json', 'place-profiles.json', 'health-profiles.json'):
    _extra = os.path.join(ROOT, 'data', _f)
    if os.path.exists(_extra):
        ORGS += json.load(open(_extra, encoding='utf-8'))

for o in ORGS:
    intro = ''.join('<p>' + p + '</p>' for p in o['intro'])
    does = ''.join('<p>' + p + '</p>' for p in o['does'])
    note = ('<br><span style="font-size:.78rem;color:var(--muted)">' + o['addr_note'] + '</span>') if o.get('addr_note') else ''
    phone = ('<li><span class="k">Phone</span><span class="v"><a href="tel:%s">%s</a></span></li>' % (o['tel'], o['phone'])) if o.get('phone') else ''
    email = ('<li><span class="k">Email</span><span class="v"><a href="mailto:%s">%s</a></span></li>' % (o['email'], o['email'])) if o.get('email') else ''
    kv = ''.join('<li><span class="k">%s</span><span class="v">%s</span></li>' % (k, v) for k, v in o['kv'])
    links = ''.join(
        '<a class="btn%s" href="%s"%s>%s%s</a>' % (
            ' hot' if hot else '', href,
            ' target="_blank" rel="noopener"' if hot else '',
            label, ' &#8599;' if hot else '')
        for label, href, hot in o['links'])
    def cbtns(items):
        return ''.join(
            '<a class="cbtn" href="%s"%s>%s%s</a>' % (
                href, ' target="_blank" rel="noopener"' if hot else '',
                label, ' &#8599;' if hot else '')
            for label, href, hot in items)
    events = ''
    evjs = ''
    if o.get('evorg'):
        events = ('  <div class="sec evsec"><h2>%s</h2><div id="orgEvents"><div class="evcard">'
                  '<div class="evline">Loading from the CB6 calendar\u2026</div></div></div>'
                  '<div class="secnote" id="orgMore"></div></div>\n\n') % o['evtitle']
        evjs = (EVJS.replace('__EVORG__', o['evorg']).replace('__EVHREF__', o['evhref'])
                .replace('__EVNAME__', o['evname']).replace('__SLUG__', o['slug'])
                .replace('__EVALSO__', json.dumps(o.get('evalso', []))).replace('__EVLOC__', json.dumps(o.get('evloc', ''))))
    doesbtns = ('<div class="contact">' + cbtns(o['does_btns']) + '</div>') if o.get('does_btns') else ''
    extra = ''.join(
        '\n  <div class="sec"><h2>%s</h2><div class="contact" style="margin-top:0">%s</div></div>\n' % (title, cbtns(items))
        for title, items in o.get('extra', []))
    flyer = ''
    if o.get('flyer'):
        f = o['flyer']
        flyer = ('  <div class="sec flyersec" id="orgFlyer" data-until="%s"><a href="%s" style="display:block">'
                 '<img src="%s" alt="%s" style="display:block;width:100%%;max-width:560px;margin:0 auto;border-radius:10px;box-shadow:0 3px 14px rgba(0,0,0,.18)"></a></div>\n'
                 '  <script>(function(){var f=document.getElementById(\'orgFlyer\');var u=f.getAttribute(\'data-until\').split(\'-\');'
                 'if(new Date()>new Date(+u[0],+u[1]-1,+u[2],23,59,59))f.remove();})();</script>\n\n') % (f['until'], f['href'], f['img'], f['alt'])
    going = ''
    if o.get('going'):
        cards = ''
        for g in o['going']:
            hotcss = 'background:%s;border-color:%s;color:#fff;font-weight:700' % ((o.get('brand') or {}).get('accent', '#f47920'), (o.get('brand') or {}).get('accent', '#f47920'))
            btns = ''.join('<a class="cbtn" href="%s"%s%s>%s%s</a>' % (b[1], '' if b[1].startswith('/') else ' target="_blank" rel="noopener"', ' style="%s"' % hotcss if len(b) > 2 else '', b[0], '' if b[1].startswith('/') else ' &#8599;') for b in g['btns'])
            gimg = '<img src="%s" alt="%s">' % (g['img'], g['alt']) if g.get('img') else ''
            cards += ('<div class="gocard"%s>%s<div class="gobody"><div class="gokick">%s</div>'
                      '<div class="gottl">%s</div><p>%s</p><div class="contact">%s</div></div></div>') % (
                ' data-until="%s"' % g['until'] if g.get('until') else '', gimg, g['kicker'], g['title'], g['text'], btns)
        going = ('  <div class="sec gosec"><h2>Going on now</h2>'
                 '<style>.gocard{background:#fff;border:1px solid var(--rule,#e5e2db);border-radius:14px;overflow:hidden;margin-bottom:14px}'
                 '.gocard img{display:block;width:100%%;max-height:420px;object-fit:cover}.gobody{padding:14px 16px}'
                 '.gokick{font-family:"DM Mono",monospace;font-size:.7rem;letter-spacing:.06em;text-transform:uppercase;opacity:.75}'
                 '.gottl{font-weight:800;font-size:1.15rem;margin:4px 0 6px}.gobody p{font-size:.92rem;line-height:1.5}</style>'
                 '%s</div>\n  <script>document.querySelectorAll(\'.gocard[data-until]\').forEach(function(c){var u=c.getAttribute(\'data-until\').split(\'-\');'
                 'if(new Date()>new Date(+u[0],+u[1]-1,+u[2],23,59,59))c.remove();});</script>\n\n') % cards
    if o.get('og'):
        ogmeta = ('<meta property="og:image" content="https://bkcb6.app%s">\n<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
                  '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="https://bkcb6.app%s">') % (o['og'], o['og'])
    else:
        ogmeta = ('<meta property="og:image" content="https://bkcb6.app/site-icons/%s.png">\n<meta name="twitter:card" content="summary">') % o['slug']
    brandcss = BRANDCSS.format(name=o['name'], **o['brand']) if o.get('brand') else ''
    does_title = o.get('does_title','What it does')
    sig = '' if o.get('unsigned') else '\n    <p class="sig">&mdash;<a href="mailto:Mike@bkcb6.org">Mike Racioppo</a></p>'
    fields = dict(o)
    # the record's own phone/email are raw values; the template wants the
    # rendered rows, so the built ones win
    if o.get('addr'):
        addrli = '<li><span class="k">Address</span><span class="v">%s<br>%s%s</span></li>' % (o['addr'], o.get('cityline') or ('Brooklyn, NY ' + o.get('zip', '')), note)
    elif o.get('addr_note'):
        addrli = '<li><span class="k">Where</span><span class="v">%s</span></li>' % o['addr_note']
    else:
        addrli = ''
    webli = ('<li><span class="k">Website</span><span class="v"><a href="%s" target="_blank" rel="noopener">%s &#8599;</a></span></li>' % (o['weburl'], o.get('web') or 'Their site')) if o.get('weburl') else ''
    doessec = ('  <div class="sec"><h2>%s</h2><div class="bio">%s%s</div></div>' % (does_title, does, doesbtns)) if (o.get('does') or doesbtns) else ''
    if not o.get('addr') and o.get('addr_note'):
        note = ''
    numsec = ('  <div class="sec"><h2>By the numbers</h2><div class="bio"><div class="stats">%s</div></div></div>\n' % ''.join(
        '<div class="stat"><div class="sv">%s</div><div class="sl">%s</div></div>' % (v, l) for v, l in o['nums'])) if o.get('nums') else ''
    past = ''
    if o.get('past'):
        pc = ''
        for g in o['past']:
            pimg = '<a href="%s"><img src="%s" alt="%s"></a>' % (g['img'], g['img'], g['alt']) if g.get('img') else ''
            pb = ''.join('<a class="cbtn" href="%s"%s>%s%s</a>' % (b[1], '' if b[1].startswith('/') else ' target="_blank" rel="noopener"', b[0], '' if b[1].startswith('/') else ' &#8599;') for b in g.get('btns', []))
            pc += ('<div class="pastcard">%s<div class="pastbody"><div class="pastkick">%s</div><div class="pastttl">%s</div><p>%s</p>%s</div></div>') % (
                pimg, g['kicker'], g['title'], g['text'], ('<div class="contact">%s</div>' % pb) if pb else '')
        past = ('  <div class="sec pastsec"><h2>Past events</h2>'
                '<style>.pastcard{background:#fff;border:1px solid var(--rule,#e5e2db);border-radius:14px;overflow:hidden;margin-bottom:14px}'
                '.pastcard img{display:block;width:100%%;max-width:560px;margin:0 auto}.pastbody{padding:14px 16px}'
                '.pastkick{font-family:"DM Mono",monospace;font-size:.7rem;letter-spacing:.06em;text-transform:uppercase;opacity:.75}'
                '.pastttl{font-weight:800;font-size:1.05rem;margin:4px 0 6px}.pastbody p{font-size:.92rem;line-height:1.5}</style>'
                '%s</div>\n') % pc
    fields.update(addrli=addrli, webli=webli, doessec=doessec, numsec=numsec)
    fields['past'] = past
    fields.update(intro=intro, does=does, note=note, phone=phone, email=email,
                  kv=kv, links=links, mapjs=MAPJS, events=events, evjs=evjs,
                  doesbtns=doesbtns, extra=extra, flyer=flyer, going=going, ogmeta=ogmeta, brandcss=brandcss, does_title=does_title, sig=sig,
                  addrflat=(o.get('addr') or o.get('addr_note') or o['name']).replace('<br>', ', '))
    if o.get('route'):
        fields['wheresec'] = route_section(o)
    elif o.get('nomap'):
        # a website, not a place: no map of a block; the profile can carry its own section instead
        fields['wheresec'] = o.get('wherehtml', '')
    else:
        ep = o.get('evpin')
        evpin = (' data-event-lat="%s" data-event-lng="%s" data-event-img="%s" data-event-href="%s" data-event-label="%s" data-event-until="%s"'
                 % (ep['lat'], ep['lng'], ep['img'], ep['href'], ep['label'], ep['until'])) if ep else ''
        w = WHERE.format(lat=o['lat'], lng=o['lng'], slug=o['slug'], addrflat=fields['addrflat'], evpin=evpin)
        if o.get('area'):
            # a police precinct or a school district: the map is its own boundary, with the office pinned in it
            a = o['area']
            w = (w.replace('data-bid-slug="park-slope-5th-avenue" ', 'data-chamber="%s" data-district="%s" data-fit-own="1" ' % (a['chamber'], a['district']))
                  .replace(' data-cb6="1"', '')
                  .replace('Map of the block<span class="msub">zoning, boundary, overlaps, land use</span>', 'Map of the %s<span class="msub">its boundary, the office, overlaps, land use</span>' % a['noun'])
                  .replace('<span>the building, its block and the zoning around it</span>', '<span>%s</span>' % a['caption']))
        fields['wheresec'] = w
    html = TPL.format(**fields)
    if o.get('nocrumb'):
        html = html.replace(' &middot; <a href="/govhub.html" style="color:inherit">Government</a></div>', '</div>', 1)
    if o.get('closeup'):
        # no single address but one home spot: open the map on the spot, not the whole district
        html = html.replace(' data-cb6="1"', '', 1)
        html = html.replace('data-bid-slug="park-slope-5th-avenue" ', '', 1)   # no zoning or BID overlay
        html = html.replace('profile-map.js?v=20261016ev', 'profile-map.js?v=20261026lbl')   # the label-under-pin version
        html = html.replace('data-point-zoom="17"', 'data-point-zoom="17" data-point-label="%s"' % o['closeup'], 1)
        # the map only shows where it is based: no title, address search, layer toggles or lot hint
        import re as _re
        html = _re.sub(r'<summary>Map of the block<span class="msub">[^<]*</span>', '<summary>Map', html, 1)
        html = _re.sub(r'\s*<div class="mapttl">.*?</div>\n', '\n', html, 1)
        html = _re.sub(r'\s*<div class="msearch">.*?</div>\n', '\n', html, 1)
        html = _re.sub(r'\s*<button type="button" class="mtoggle".*?</button>\n\s*<div class="mtools"[^>]*></div>\n', '\n', html, 1, flags=_re.S)
        html = _re.sub(r'\s*<div class="mhint">.*?</div>\n', '\n', html, 1)
    if o.get('nologo'):
        # no logo of its own exists (a small practice or shop with no site or mark): no logo slot, a plain pin, the CB6 card for sharing
        import re as _re
        html = _re.sub(r'<span class="pmark"><img src="/site-icons/%s.png"[^>]*></span>' % _re.escape(o['slug']), '', html)
        html = html.replace('data-point-icon="/site-icons/%s.png"' % o['slug'], 'data-point-icon=""')
        html = html.replace('https://bkcb6.app/site-icons/%s.png' % o['slug'], 'https://bkcb6.app/og-image.png')
    if o.get('logov'):
        html = html.replace('/site-icons/%s.png' % o['slug'], '/site-icons/%s.png?v=%s' % (o['slug'], o['logov']))
    d = os.path.join(ROOT, o['slug'])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(html)
    print('built /%s' % o['slug'])

# One page per official and agency: the Directory pages just built forward to the one page (scripts/one_profile.py).
import subprocess, sys as _sys
subprocess.run([_sys.executable, os.path.join(ROOT, "scripts/one_profile.py")], check=False)
# What each agency does goes into its page itself, under its name, and the headquarters map starts folded shut.
subprocess.run([_sys.executable, os.path.join(ROOT, "scripts/agency_glance_inline.py")], check=False)
