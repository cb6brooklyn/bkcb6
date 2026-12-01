#!/usr/bin/env python3
"""bkcb6.app/agencies/: one directory of city and state agencies, from data/guide/agency-directory.json.
Three ways to look at it (by issue, by who runs it, everything as a wall of logos) and one search over names,
initials, who leads it and what it does. The page's head (meta tags, app banner, analytics) is kept from the page
as it stands. Rerunnable."""
import json, os, re, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
D = json.load(open(P('data/guide/agency-directory.json'), encoding='utf-8'))
E = sorted(D['entries'], key=lambda e: re.sub(r'^(new york city |new york state |nyc |mayor\'s |office of the |office of |office for the |office for |office to |department of |department for the |division of |the )', '', e['n'].lower()))
old = open(P('agencies/index.html'), encoding='utf-8').read()
body_open = re.search(r'</head><body>.*?</script>\n', old, re.S).group(0)
beacon = (re.search(r"<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->", old, re.S) or re.search(r"<script[^>]*cloudflareinsights[^>]*></script>", old))
beacon = beacon.group(0) if beacon else ''
n = len(E); nc = sum(e['g'] == 'c' for e in E); ns = n - nc
TITLE = 'Government Agency Directory'
DESC = '%d New York City and New York State agencies in one place. Search by what you need, or look by issue.' % n
LINK = 'style="color:var(--navy);font-weight:700;text-decoration:underline;text-underline-offset:2px" target="_blank" rel="noopener"'
GOV = [
 ('c', 'New York City', [
  ('mayoral-agencies', 'Mayoral agencies', 'These are the departments. Each one is set up in law, like DCAS in <a %s href="https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCcharter/0-0-0-17">Chapter 35 of the City Charter and OATH in Chapter 45-A</a>. <a %s href="https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCcharter/0-0-0-10">The mayor appoints the commissioner</a> who runs it.' % (LINK, LINK)),
  ('mayoral-offices', 'Mayoral offices', 'These are part of the Mayor&rsquo;s Office itself. The Charter lets the mayor <a %s href="https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCcharter/0-0-0-58">create or abolish them by executive order at any time</a>, so the list changes from one mayor to the next. That is the difference. A few are also written into the Charter, which requires the office and lets the mayor <a %s href="https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCcharter/0-0-0-22">put it inside the Mayor&rsquo;s Office or another agency</a>.' % (LINK, LINK)),
  ('elected-offices', 'Elected offices', 'The people New Yorkers vote for.'),
  ('boards-and-commissions', 'Boards and commissions', 'Boards that advise, regulate or keep watch.'),
  ('divisions', 'Divisions', 'Offices that sit inside a bigger agency.'),
  ('public-benefit-corporations', 'Public benefit corporations', 'Corporations and authorities the city set up.'),
  ('pension-funds', 'Pension funds', 'The retirement systems for city workers.'),
  ('affiliated-nonprofits', 'Affiliated nonprofits', 'Nonprofits that work with the city.'),
  ('state-law', 'City offices under state government', 'On the city&rsquo;s list, but the city files them under state government.')]),
 ('s', 'New York State', [
  ('nys-statewide-elected-officials', 'Elected officials and the Legislature', ''),
  ('nys-health-and-human-services', 'Health and human services', ''),
  ('nys-transportation-and-utilities', 'Transportation and utilities', ''),
  ('nys-recreation-and-environment', 'Parks and environment', ''),
  ('nys-public-safety', 'Public safety', ''),
  ('nys-business', 'Business, work and money', ''),
  ('nys-education', 'Education', ''),
  ('nys-local-and-regional-authorities', 'Local and regional authorities', ''),
  ('nys-administration', 'Administration and oversight', '')])]
data = {'issues': D['issues'], 'gov': [[g, lab, [[i, l, b] for i, l, b in secs]] for g, lab, secs in GOV],
        'e': [[e['s'], e['g'], e['n'], e['h'], e['i'], e['a'], e['l'], e['r'], e['w'], e['t'], e['x']] for e in E]}
CSS = """
:root{--navy:#0d1b4b;--orange:#f47920;--white:#fff;--off:#f8f7f4;--border:#e5e2db;--muted:#6b6760}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'DM Sans',sans-serif;background:var(--off);color:var(--navy)}
.wrap{max-width:920px;margin:0 auto;background:var(--white);min-height:100vh}
@media(min-width:1100px){.wrap{max-width:1040px}}
header{background:var(--navy);color:#fff;padding:18px 16px 20px;border-bottom:4px solid var(--orange)}
.crumb{font-family:'DM Mono',monospace;font-size:.62rem;text-transform:uppercase;letter-spacing:.12em;color:rgba(255,255,255,.55)}
.crumb a{color:rgba(255,255,255,.75);text-decoration:none}
h1{font-size:1.85rem;font-weight:900;letter-spacing:-.02em;margin-top:6px;line-height:1.1}
h1 span{color:var(--orange)}
.sub{font-size:.92rem;color:rgba(255,255,255,.8);margin-top:6px;line-height:1.45}
.tools{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid var(--border);padding:10px 12px}
.tools input{width:100%;font-family:'DM Sans',sans-serif;font-size:1rem;padding:11px 12px;border:1.5px solid var(--border);border-radius:8px;color:var(--navy)}
.tools input:focus{outline:none;border-color:var(--orange)}
.views{display:flex;gap:6px;margin-top:9px;flex-wrap:wrap}
.views button{font-family:'DM Sans',sans-serif;font-size:.82rem;font-weight:700;color:var(--navy);background:#fff;border:1.5px solid var(--border);border-radius:999px;padding:7px 13px;cursor:pointer}
.views button[aria-pressed=true]{background:var(--navy);color:#fff;border-color:var(--navy)}
.none{padding:22px 16px;font-size:.95rem;color:var(--muted)}
.lhead{padding:16px 14px 6px;font-size:1.15rem;font-weight:900}
.dsub{border-bottom:1px solid var(--border)}
.shead{width:100%;display:flex;align-items:center;gap:9px;background:#fff;border:0;padding:14px 14px;cursor:pointer;text-align:left;font-family:'DM Sans',sans-serif;color:var(--navy)}
.sname{flex:1;font-size:1rem;font-weight:800}
.scount{font-family:'DM Mono',monospace;font-size:.72rem;color:var(--muted)}
.sarr{font-size:.6rem;color:var(--orange);transition:transform .15s}
.shead[aria-expanded=true] .sarr{transform:rotate(180deg)}
.sbody{padding:0 12px 16px}
.blurb{font-size:.86rem;color:#444;line-height:1.55;margin:0 2px 12px;max-width:68ch}
.rows{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;list-style:none}
@media(min-width:760px){.rows{grid-template-columns:repeat(4,1fr)}}
@media(max-width:560px){.rows{grid-template-columns:repeat(2,1fr);gap:10px}}
.rowlink{display:block;text-decoration:none}
.ico{display:flex;align-items:center;justify-content:center;aspect-ratio:1/1;width:100%;background:#fff;border:1px solid #d6d3d1;border-radius:12px;overflow:hidden;transition:transform .15s ease,box-shadow .15s ease,border-color .15s ease}
.rowlink:hover .ico,.rowlink:focus-visible .ico{transform:translateY(-2px);box-shadow:0 6px 18px rgba(0,0,0,.08);border-color:#a8a29e;outline:none}
.ico img{display:block;width:100%;height:100%;object-fit:contain}
.txt{display:block;padding:7px 2px 0}
.nm{display:block;font-size:.82rem;font-weight:800;color:var(--navy);line-height:1.3}
.ad{display:block;font-family:'DM Mono',monospace;font-size:.6rem;color:var(--muted);line-height:1.4;margin-top:2px;text-transform:uppercase;letter-spacing:.05em}
.does{display:block;font-size:.74rem;color:#555;line-height:1.4;margin-top:3px}
#results{padding:12px}
.quilt{display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:3px;padding:3px;background:var(--navy)}
.quilt a{display:block;aspect-ratio:1/1;background:#fff;overflow:hidden}
.quilt img{display:block;width:100%;height:100%;object-fit:contain}
.foot{padding:16px;font-size:.8rem;color:var(--muted);line-height:1.7;border-top:1px solid var(--border)}
.foot a{color:var(--navy);font-weight:700}
"""
JS = r"""
(function(){
var D=JSON.parse(document.getElementById('dirdata').textContent),E=D.e,q=document.getElementById('q'),main=document.getElementById('main'),res=document.getElementById('results'),none=document.getElementById('none');
var IL={};D.issues.forEach(function(i){IL[i[0]]=i[1];});
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
E.forEach(function(e){e.hay=(e[2]+' '+e[5]+' '+e[6]+' '+e[7]+' '+e[8]+' '+e[10].map(function(x){return IL[x];}).join(' ')+' '+(e[1]=='c'?'city nyc':'state nys')).toLowerCase();});
function tile(e,full){return '<li class="row"><a class="rowlink" href="'+e[3]+'"><span class="ico"><img src="'+e[4]+'" alt="" loading="lazy" width="700" height="700"></span><span class="txt"><span class="nm">'+esc(e[2])+'</span><span class="ad">'+(e[1]=='c'?'NYC':'NYS')+(e[5]?' &middot; '+esc(e[5]):'')+'</span>'+(full?'<span class="does">'+esc(e[7])+'</span>':'')+'</span></a></li>';}
function sec(id,label,blurb,list){return '<section class="dsub" id="'+id+'"><button type="button" class="shead" aria-expanded="false"><span class="sname">'+esc(label)+'</span><span class="scount">'+list.length+'</span><span class="sarr">&#9660;</span></button><div class="sbody" hidden>'+(blurb?'<p class="blurb">'+blurb+'</p>':'')+'<ul class="rows" data-n="'+id+'"></ul></div></section>';}
var LISTS={};
function byIssue(){var h='';D.issues.forEach(function(i){var l=E.filter(function(e){return e[10].indexOf(i[0])>=0;});LISTS['issue-'+i[0]]=l;h+=sec('issue-'+i[0],i[1],'',l);});return h;}
function byGov(){var h='';D.gov.forEach(function(g){h+='<div class="lhead">'+esc(g[1])+'</div>';g[2].forEach(function(s){var l=E.filter(function(e){return e[9]==s[0];});if(!l.length)return;LISTS[s[0]]=l;h+=sec(s[0],s[1],s[2],l);});});return h;}
function quilt(){return '<div class="quilt">'+E.map(function(e){return '<a href="'+e[3]+'" title="'+esc(e[2])+'" aria-label="'+esc(e[2])+'"><img src="'+e[4]+'" alt="'+esc(e[2])+'" loading="lazy" width="700" height="700"></a>';}).join('')+'</div>';}
var view='issue';
function open(s,on){var b=s.querySelector('.sbody'),u=s.querySelector('.rows');if(on&&!u.innerHTML)u.innerHTML=LISTS[u.dataset.n].map(function(e){return tile(e);}).join('');s.querySelector('.shead').setAttribute('aria-expanded',on?'true':'false');b.hidden=!on;}
function show(v,target){view=v;[].forEach.call(document.querySelectorAll('.views button'),function(b){b.setAttribute('aria-pressed',b.dataset.v==v?'true':'false');});
 main.innerHTML=v=='gov'?byGov():v=='all'?quilt():byIssue();
 [].forEach.call(main.querySelectorAll('.dsub'),function(s){s.querySelector('.shead').addEventListener('click',function(){open(s,s.querySelector('.sbody').hidden);});});
 if(target){var t=document.getElementById(target);if(t){open(t,true);t.scrollIntoView();}}
 try{history.replaceState(null,'',v=='issue'?location.pathname:location.pathname+'?v='+v);}catch(e){}}
[].forEach.call(document.querySelectorAll('.views button'),function(b){b.addEventListener('click',function(){q.value='';search();show(b.dataset.v);});});
function search(){var t=q.value.trim().toLowerCase();if(!t){res.hidden=true;none.hidden=true;main.hidden=false;return;}
 var words=t.split(/\s+/),hits=E.filter(function(e){return words.every(function(w){return e.hay.indexOf(w)>=0;});});
 hits.sort(function(a,b){var an=a[2].toLowerCase().indexOf(t)>=0||a[5].toLowerCase()==t,bn=b[2].toLowerCase().indexOf(t)>=0||b[5].toLowerCase()==t;return (bn?1:0)-(an?1:0);});
 main.hidden=true;none.hidden=hits.length>0;res.hidden=!hits.length;res.innerHTML='<ul class="rows">'+hits.map(function(e){return tile(e,true);}).join('')+'</ul>';}
q.addEventListener('input',search);
var m=/[?&]v=(issue|gov|all)/.exec(location.search),hash=location.hash.replace('#','');
var govIds={};D.gov.forEach(function(g){g[2].forEach(function(s){govIds[s[0]]=1;});});
if(hash&&govIds[hash])show('gov',hash);else if(hash&&hash.indexOf('issue-')==0)show('issue',hash);else show(m?m[1]:'issue');
var qq=/[?&]q=([^&]+)/.exec(location.search);if(qq){q.value=decodeURIComponent(qq[1].replace(/\+/g,' '));search();}
})();
"""
page = ('<!DOCTYPE html>\n<html lang="en"><head><meta name="apple-itunes-app" content="app-id=6813967208"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
 '<title>%s &mdash; bkcb6.app</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="https://bkcb6.app/agencies">\n'
 '<meta property="og:site_name" content="Brooklyn Community Board 6"><meta property="og:type" content="website">\n'
 '<meta property="og:title" content="%s"><meta property="og:url" content="https://bkcb6.app/agencies">\n<meta property="og:description" content="%s">\n'
 '<meta property="og:image" content="https://bkcb6.app/og-agencies.jpg"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://bkcb6.app/og-agencies.jpg">\n'
 '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
 '<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;700;900&display=swap" rel="stylesheet">\n<style>%s</style>\n' % (TITLE, DESC, TITLE, DESC, CSS)
 + body_open +
 '<div class="wrap">\n<header>\n  <div class="crumb"><a href="/">CB6 &amp; Beyond</a> &middot; <a href="/government/">Government</a></div>\n'
 '  <h1>Government Agency <span>Directory</span></h1>\n  <div class="sub">%d city and state agencies. Find the one that handles your problem.</div>\n</header>\n' % n +
 '<div class="tools"><input id="q" type="search" placeholder="Try rats, rent, pothole, DMV" autocomplete="off">'
 '<div class="views"><button type="button" data-v="issue" aria-pressed="true">By issue</button><button type="button" data-v="gov" aria-pressed="false">City and state</button><button type="button" data-v="all" aria-pressed="false">Everything</button></div></div>\n'
 '<div class="none" id="none" hidden>Nothing matches that.</div>\n<div id="results" hidden></div>\n<div id="main"></div>\n'
 '<div class="foot"><a href="/govhub.html">Org charts</a> &middot; <a href="/electeds">Who represents you</a> &middot; <a href="/directory">The Directory</a></div>\n</div>\n'
 '<script type="application/json" id="dirdata">%s</script>\n<script>%s</script>\n%s\n</body></html>\n' % (json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'), JS, beacon))
open(P('agencies/index.html'), 'w', encoding='utf-8').write(page)
print('agency directory:', n, 'entries |', nc, 'city |', ns, 'state |', len(page), 'bytes')
