"""Historic districts overview (historicdistricts/index.html).

Top of the page: current CB6 landmarks applications in a historic district with a timeline of
where each stands, what the map shows, and an address search / drop-a-pin lookup above the map.
Map: LPC district signs for Cobble Hill, Park Slope and Carroll Gardens; the extensions show
their own boundary and sign when zoomed in or when their district is tapped.
Run daily (App pack workflow) after scripts/historic_district_pages.py.
"""
import json, os, re, html, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = html.escape
# a disapproval or a denial carries a red X
XR = '<span style="color:#b42318;font-weight:700">&#10005;</span> '
P = os.path.join(ROOT, 'historicdistricts/index.html')
t = open(P).read()

def block(t, start):
    tag = re.match(r'<([a-zA-Z0-9]+)', t[start:]).group(1)
    depth = 0
    for mm in re.compile(r'<(/?)%s\b[^>]*?(/?)>' % tag).finditer(t, start):
        if mm.group(1): depth -= 1
        elif not mm.group(2): depth += 1
        if depth == 0: return mm.end()
    raise ValueError(tag)

# ---------- current applications in a historic district ----------
src = open(os.path.join(ROOT, 'scripts/application_lpc_permits.py')).read()
PAGES = eval(re.search(r'PAGES = (\{.*?\n\})', src, re.S).group(1))
lpc = json.load(open(os.path.join(ROOT, 'app/data/civic/lpc-permits.json')))
lothd = collections.defaultdict(collections.Counter)
for r in lpc:
    if r.get('hd'): lothd[(str(r['bl']).lstrip('0'), str(r['lt']).lstrip('0'))][r['hd']] += 1
APPLOT = {}
cards = []
for slug, lots in PAGES.items():
    p = os.path.join(ROOT, slug, 'index.html')
    if not os.path.exists(p): continue
    a = open(p).read()
    for b, l in lots: APPLOT['3' + b.zfill(5) + l.zfill(4)] = slug
    m = re.search(r'<div class="okb rv"><h3[^>]*>((?:&#1000[35]; )?(?:Under review|Approved by CB6 committee|Disapproved by CB6 committee))[^<]*<small>(.*?)</small>', a)
    if not m: continue
    oc = m.group(1).replace('&#10003; ', '').replace('&#10005; ', '')
    when = m.group(2) if oc.startswith('Under review') else (XR if oc.startswith('Disapproved') else '') + oc + ' ' + m.group(2)
    hd = ''
    for b, l in lots:
        c = lothd.get((b, l))
        if c: hd = c.most_common(1)[0][0]
    if not hd: continue
    addr = re.sub(r'<[^>]+>', '', re.search(r'<h2>(.*?)</h2>', a).group(1))
    work = re.sub(r'<[^>]+>', '', (re.search(r'<p class="pf-sum">(.*?)</p>', a, re.S) or re.search(r'()', '')).group(1)).strip()
    stg = re.search(r'<ol class="stg">(.*?)</ol>', a, re.S).group(1)
    steps = re.findall(r'<li[^>]*class="(\w)"[^>]*>.*?<img class="lg" src="([^"]+)" alt="([^"]*)"><b>(.*?)</b><span class="dt">(.*?)</span></li>', stg, re.S)
    ll = re.search(r'var LAT=([-\d.]+),LNG=([-\d.]+)', a)
    cards.append(dict(slug=slug, addr=addr, hd=hd, when=when, work=work, steps=steps,
                      lat=float(ll.group(1)) if ll else None, lng=float(ll.group(2)) if ll else None))

def card(c):
    st = ''.join(f'<li class="{s}"><span class="dot"><img src="{img}" alt="{alt}"></span><b>{lab}</b><span>{XR if re.match("(Disapproved|Denied)", dt) else ""}{dt}</span></li>' for s, img, alt, lab, dt in c['steps'])
    return (f'<div class="cur"><div class="ch"><img src="/site-icons/agencies/lpc-seal.png" alt=""><div><b>{e(c["addr"])}</b>'
            f'<span>{e(c["hd"])}</span></div></div>'
            + (f'<p class="cw">{c["work"]}</p>' if c['work'] else '')
            + f'<ol class="htl">{st}</ol><p class="cm">{c["when"]}</p>'
            f'<a class="cgo" href="/{c["slug"]}/">Application page, presentation, Zoom and comment form →</a></div>')

DASH = ('<section id="now"><h2 class="sec">Now before CB6</h2><div class="dash">'
        + (('<details class="nowd"><summary><b>' + str(len(cards)) + (' applications' if len(cards) != 1 else ' application') + '</b><span>' + ' · '.join(e(c['addr']) for c in cards) + '</span><span class="sw">' + e(re.sub(r'<[^>]+>', '', cards[0]['when']).split(' · ')[-1]) + '</span></summary>' + ''.join(card(c) for c in cards) + '</details>') if cards else '<p class="none">No landmarks applications in a historic district are before CB6 right now.</p>')
        + '<details class="how"><summary>How an application moves</summary><ol>'
        '<li><b>Filed with Landmarks.</b> The owner applies to the Landmarks Preservation Commission (LPC).</li>'
        '<li><b>CB6 committee.</b> Work that needs a Certificate of Appropriateness comes to CB6\'s Landmarks, Land Use &amp; Housing Committee. The applicant presents and the public can comment. The committee votes on a recommendation.</li>'
        '<li><b>CB6 Full Board.</b> The board votes and sends CB6\'s recommendation to the LPC.</li>'
        '<li><b>LPC decides.</b> The LPC holds a public hearing and approves, approves with changes, or denies.</li></ol></details>'
        '<details class="how"><summary>What the map shows</summary><p>CB6\'s boundary in dark blue and its historic districts in brown, each marked with its Landmarks sign. '
        'Zoom in, or tap Park Slope or Cobble Hill, to see the extensions. An LPC logo marks an application before CB6 now. '
        'Search an address or tap anywhere on the map to see whether it is in a historic district and its Landmarks record.</p></details>'
        '<div class="srch"><input id="hq" type="search" autocomplete="off" placeholder="Search an address in CB6"><div id="hsug"></div></div>'
        '<div id="hres"></div></div></section>\n')

CSS = ('<style id="now-css">#now .cur{background:#fff;border:1px solid #e2dfd6;border-left:4px solid #953f28;border-radius:10px;padding:12px 14px;margin:10px 0}'
       '#now .ch{display:flex;gap:10px;align-items:center}#now .ch img{width:40px;height:40px;border-radius:8px;border:2px solid #953f28}'
       '#now .ch b{display:block;font-size:1.05rem;color:#06024D}#now .ch span{font-size:.8rem;color:#666}'
       '#now .cw{font-size:.86rem;line-height:1.45;color:#222;margin:8px 0 0}#now .cm{font-size:.82rem;color:#444;margin:6px 0 0}'
       '#now .htl{list-style:none;display:flex;margin:12px 0 0;padding:0;overflow-x:auto}'
       '#now .htl li{flex:1;min-width:84px;position:relative;text-align:center;font-size:.72rem;line-height:1.25;color:#444;padding:0 2px}'
       '#now .htl li:before{content:"";position:absolute;top:17px;left:-50%;width:100%;height:3px;background:#d9d4c8;z-index:0}#now .htl li:first-child:before{display:none}'
       '#now .htl li.d:before,#now .htl li.p:before{background:#953f28}'
       '#now .htl .dot{position:relative;z-index:1;display:inline-block;width:36px;height:36px;border-radius:50%;background:#fff;border:3px solid #d9d4c8;overflow:hidden}'
       '#now .htl .dot img{width:100%;height:100%;object-fit:cover}#now .htl li.d .dot{border-color:#953f28}#now .htl li.p .dot{border-color:#f47920;box-shadow:0 0 0 3px rgba(244,121,32,.3)}'
       '#now .htl li.n .dot img{opacity:.45}#now .htl b{display:block;color:#06024D;margin-top:4px;font-size:.72rem}#now .htl li.p b{color:#f47920}#now .htl span{display:block}'
       '#now .cgo{display:inline-block;margin-top:8px;font-weight:700;font-size:.86rem;color:#06024D;text-decoration:none;border-bottom:1.5px solid #953f28}'
       '#now .how{background:#fff;border:1px solid #e2dfd6;border-radius:10px;padding:10px 14px;margin:10px 0;font-size:.86rem;line-height:1.5}'
       '#now details>summary{cursor:pointer;list-style:none}#now details>summary::-webkit-details-marker{display:none}'
       '#now .nowd{background:#fff;border:1px solid #e2dfd6;border-left:4px solid #953f28;border-radius:10px;margin:10px 0}'
       '#now .nowd>summary{padding:12px 40px 12px 14px;position:relative}#now .nowd>summary b{display:block;color:#953f28;font-size:1rem}#now .nowd>summary span{display:block;font-size:.88rem;color:#06024D;font-weight:600}#now .nowd>summary .sw{font-weight:400;color:#555;font-size:.8rem}'
       '#now details>summary:after{content:"+";position:absolute;right:14px;top:50%;transform:translateY(-50%);font:700 1.3rem "DM Sans";color:#953f28}#now details[open]>summary:after{content:"\\2212"}'
       '#now .nowd .cur{border:0;border-top:1px solid #eee;border-radius:0;margin:0}'
       '#now .how>summary{font-weight:700;color:#06024D;position:relative;padding-right:30px}'
       '#now .how ol{margin:4px 0 0 18px;padding:0}#now .how li{margin:3px 0}#now .how p{margin:4px 0 0}'
       '#now .srch{position:relative;margin:10px 0 0}#now #hq{width:100%;box-sizing:border-box;padding:11px 12px;font:400 1rem "DM Sans",sans-serif;border:1.5px solid #953f28;border-radius:8px}'
       '#hsug{position:absolute;left:0;right:0;top:100%;background:#fff;border:1px solid #e2dfd6;border-radius:8px;z-index:1000;box-shadow:0 4px 14px rgba(0,0,0,.15)}#hsug:empty{display:none}'
       '#hsug div{padding:9px 12px;cursor:pointer;font-size:.9rem;border-top:1px solid #f0ede6}#hsug div:first-child{border-top:0}#hsug div:hover{background:#faf6f0}'
       '#hres:empty{display:none}#hres{background:#fff;border:1px solid #e2dfd6;border-left:4px solid #06024D;border-radius:10px;padding:10px 14px;margin:10px 0;font-size:.88rem;line-height:1.5}'
       '#hres b{color:#06024D}#hres a{color:#06024D;font-weight:700}#hres .ln{display:flex;flex-wrap:wrap;gap:12px;margin-top:6px}'
       '.vsw{position:absolute;width:0;height:0;left:0;top:0}.vsw .vsg{position:absolute}.vsw.c .vsg{left:0;top:0;transform:translate(-50%,-50%)}.vsw.e .vsg{left:5px;top:0;transform:translateY(-50%)}.vsw.w .vsg{right:5px;top:0;transform:translateY(-50%)}.vsw.s .vsg{left:0;top:5px;transform:translateX(-50%)}'
       '.vsg{font-size:6px;width:6.2em;background:#953f28;border:1px solid #fff;border-radius:2px;box-shadow:0 1px 4px rgba(0,0,0,.45);overflow:hidden;cursor:pointer;text-align:center;color:#fff}'
       '.vsw{display:none}.zin .vsw{display:block}.tlb{position:absolute;left:0;top:3px;transform:translateX(-50%);white-space:nowrap;font:800 12px/1.15 "DM Sans",sans-serif;color:#7a2f1c;text-shadow:0 0 3px #fff,0 0 3px #fff,0 0 3px #fff,0 0 3px #fff;pointer-events:none}.zin .tlb{display:none}.vsg{font-size:5.5px !important}.vsg .tp{background:#2c3440;font:700 .55em/1.2 "DM Sans",sans-serif;padding:.3em .2em}.vsg img{display:block;width:3em;height:3em;margin:.4em auto .2em;border-radius:50%;background:#fff}'
       '.vsg .nm{font:700 1em/1.15 "DM Sans",sans-serif;letter-spacing:.03em;padding:.2em .2em .5em;text-transform:uppercase}.vsg.ex{width:5.6em}.vsg.ex .nm{font-size:.9em}'
       '.apin{display:flex;flex-direction:column;align-items:center;cursor:pointer}.apin img{width:26px;height:26px;border-radius:50%;border:2px solid #953f28;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.4)}'
       '.apin .lb{margin-top:2px;background:rgba(149,63,40,.92);color:#fff;font:700 10px/1.2 "DM Sans",sans-serif;padding:2px 7px;border-radius:5px;white-space:nowrap;text-align:center}'
       '.apin .lb{display:none}.zin .apin .lb{display:block}.apin .lb small{display:block;font:600 9px/1.2 "DM Mono",monospace;text-transform:uppercase}'
       '.secd{background:#fff;border:1px solid #e2dfd6;border-radius:10px;margin:10px 15px;padding:0 14px}.secd>summary{list-style:none;cursor:pointer;padding:13px 30px 13px 0;position:relative;font:700 1.05rem "DM Sans",sans-serif;color:#06024D}.secd>summary::-webkit-details-marker{display:none}.secd>summary:after{content:"+";position:absolute;right:0;top:50%;transform:translateY(-50%);font-size:1.3rem;color:#953f28}.secd[open]>summary:after{content:"\\2212"}.secd[open]{padding-bottom:12px}'
       '#dists{margin:14px 15px}#dists .dl{padding-bottom:0 !important;margin-bottom:0}#dists .hd[open]>summary b:after{content:"  \\2212"}#dists .hd:not([open])>summary b:after{content:"  +"}'
       '#dists .extl{margin:16px 0 4px !important;font:700 .72rem "DM Sans",sans-serif !important;letter-spacing:.08em;text-transform:uppercase;color:#7a2f1c}'
       '#dists .hd.sub{margin:6px 0;border-color:#d9c6bf}#dists .hd.sub>summary{background:#c98a78}#dists .hd.sub>summary b{font-size:.98rem;padding:6px 12px 8px}'
       '@media(max-width:520px){#now .htl li{min-width:74px;font-size:.66rem}}</style>')

MAPJS = r'''<script>(function(){function go(){if(typeof map==="undefined"||typeof DIST==="undefined"||!window.L)return setTimeout(go,300);
if(typeof openD!=="undefined"){var _o=openD;openD=function(slug){var d=document.getElementById('s-'+slug);var pp=d&&d.parentNode&&d.parentNode.closest?d.parentNode.closest('details.hd'):null;if(pp){pp.open=true;if(typeof load==='function')load(pp)}_o(slug)};window.openD=openD}if(typeof SGN!=="undefined")SGN.length=0;if(typeof sgnOn!=="undefined")sgnOn.forEach(function(m){map.removeLayer(m)});var NOW=window.HDNOW||[],AL=window.APPLOT||{},PS={},T=function(s){return String(s||"").replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
fetch("/lpc/slugs.json").then(function(r){return r.json()}).then(function(d){PS=d}).catch(function(){});
/* district layers: rebuild with signs; extensions merge into their district until zoomed in or tapped */
var polys={},exts=[],extOn=false;map.eachLayer(function(l){if(l instanceof L.Marker&&l.getElement&&l.getElement()&&l.getElement().querySelector(".lbl"))map.removeLayer(l)});
map.eachLayer(function(l){if(l instanceof L.Polygon&&l.options.fillColor==="#a7493e"){map.removeLayer(l)}});
function inner(rs,la0,la1,lo0,lo1){var k=Math.cos(la0*Math.PI/180),best=null,bd=-1;function inR(a,b,p){var ins=false;for(var i=0,j=p.length-1;i<p.length;j=i++){var yi=p[i][0],xi=p[i][1],yj=p[j][0],xj=p[j][1];if((yi>a)!=(yj>a)&&b<(xj-xi)*(a-yi)/(yj-yi)+xi)ins=!ins}return ins}
function sd(a,b,p,q){var x=b*k,y=a,x1=p[1]*k,y1=p[0],x2=q[1]*k,y2=q[0],dx=x2-x1,dy=y2-y1,t=((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy||1);t=Math.max(0,Math.min(1,t));var ex=x1+t*dx-x,ey=y1+t*dy-y;return ex*ex+ey*ey}
for(var gi=0;gi<=30;gi++)for(var gj=0;gj<=30;gj++){var a=la0+(la1-la0)*gi/30,b=lo0+(lo1-lo0)*gj/30,n=0;rs.forEach(function(p){if(inR(a,b,p))n++});if(n%2!==1)continue;var m=1e9;rs.forEach(function(p){for(var i=0,j=p.length-1;i<p.length;j=i++)m=Math.min(m,sd(a,b,p[j],p[i]))});if(m>bd){bd=m;best=[a,b]}}return best||[(la0+la1)/2,(lo0+lo1)/2]}function rg(r){return typeof r[0][0]==="number"?[r]:[].concat.apply([],r.map(rg))}function ctr(r){var p=r;while(typeof p[0][0]!=="number")p=p[0];var a=0,b=0;p.forEach(function(q){a+=q[0];b+=q[1]});return[a/p.length,b/p.length]}
DIST.forEach(function(d){var ex=!!d[8];var p=L.polygon(d[3],ex?{color:"#a7493e",weight:0,fillColor:"#a7493e",fillOpacity:.75}:{color:"#2a2a2a",weight:1.5,fillColor:"#a7493e",fillOpacity:.75}).addTo(map);
var pop='<div class="pop"><b>'+d[1]+'</b><div>Designated '+d[4]+'</div><a class="go" href="/historicdistricts/'+d[0]+'/">Open its page</a></div>';p.bindPopup(pop);
var R=[].concat.apply([],rg(d[3])),la0=1e9,la1=-1e9,lo0=1e9,lo1=-1e9;R.forEach(function(q){la0=Math.min(la0,q[0]);la1=Math.max(la1,q[0]);lo0=Math.min(lo0,q[1]);lo1=Math.max(lo1,q[1])});
var nm=d[1].replace(/ Historic District.*/,"").split(" ").concat(["Historic","District"]);if(ex)nm.push(/extension-ii$/.test(d[0])?"Ext. II":"Ext.");
var side="c",pos=inner(rg(d[3]),la0,la1,lo0,lo1);
var mk=L.marker(pos,{icon:L.divIcon({className:"",iconSize:[1,1],iconAnchor:[0,0],html:'<div class="vsw '+side+'"><div class="vsg'+(ex?' ex':'')+'"><div class="tp">NEW YORK CITY<br>LANDMARKS PRESERVATION COMMISSION</div><img src="/site-icons/agencies/lpc-seal.png" alt=""><div class="nm">'+nm.join("<br>")+'</div></div></div>'})}).bindPopup(pop);
if(!ex)L.marker([la0,(lo0+lo1)/2],{interactive:false,icon:L.divIcon({className:"",iconSize:[1,1],iconAnchor:[0,0],html:'<div class="tlb">'+d[1]+'</div>'})}).addTo(map);
if(ex)exts.push({p:p,m:mk,parent:d[0].replace(/-extension(-ii)?$/,"")});else{mk.addTo(map);p.on("click",function(){tapped=true;showExt(d[0])})}polys[d[0]]=p});
function showExt(parent){exts.forEach(function(x){if(!parent||x.parent===parent){x.p.setStyle({color:"#2a2a2a",weight:1.5,fillOpacity:.45});if(!map.hasLayer(x.m))x.m.addTo(map)}})}
function hideExt(){exts.forEach(function(x){x.p.setStyle({color:"#a7493e",weight:0,fillOpacity:.75});if(map.hasLayer(x.m))map.removeLayer(x.m)})}
var tapped=false;function zchk(){var mc=document.getElementById("map");if(mc)mc.classList.toggle("zin",map.getZoom()>=15);if(map.getZoom()>=15)showExt();else if(!tapped)hideExt()}window._hd={exts:exts,showExt:showExt};map.on("zoomend moveend viewreset",zchk);try{map.fitBounds(L.polygon(CB).getBounds(),{padding:[8,8]})}catch(_){}setInterval(zchk,800);
/* current applications */
NOW.forEach(function(a){if(a.lat==null)return;L.marker([a.lat,a.lng],{zIndexOffset:1000,icon:L.divIcon({className:"",html:'<div class="apin"><img src="/site-icons/agencies/lpc-seal.png" alt=""><div class="lb">'+T(a.addr)+'</div></div>',iconSize:[120,46],iconAnchor:[60,46],popupAnchor:[0,-44]})}).addTo(map).bindPopup('<div class="pop"><b>'+T(a.addr)+'</b><div>Current application before CB6</div><div>'+a.when+'</div><a class="go" href="/'+a.slug+'/">Application page</a></div>')});
/* address lookup */
function inRing(lat,lng,p){var ins=false;for(var i=0,j=p.length-1;i<p.length;j=i++){var yi=p[i][0],xi=p[i][1],yj=p[j][0],xj=p[j][1];if((yi>lat)!=(yj>lat)&&lng<(xj-xi)*(lat-yi)/(yj-yi)+xi)ins=!ins}return ins}
function rings(r){return typeof r[0][0]==="number"?[r]:[].concat.apply([],r.map(rings))}function inPoly(lat,lng,r){return rings(r).some(function(q){return inRing(lat,lng,q)})}
var pin=null,res=document.getElementById("hres");
function show(lat,lng,label,bbl){if(pin)map.removeLayer(pin);pin=L.marker([lat,lng]).addTo(map);map.setView([lat,lng],Math.max(map.getZoom(),16));
var inD=DIST.filter(function(d){return inPoly(lat,lng,d[3])}),inCB=inPoly(lat,lng,CB);
var h='<b>'+T(label)+'</b><div>'+(inD.length?'In the <a href="/historicdistricts/'+inD[0][0]+'/">'+inD[0][1]+'</a>. Exterior work here needs Landmarks approval.':(inCB?'Not in a historic district.':'Outside Community Board 6.'))+'</div><div class="ln">';
if(bbl&&PS[bbl])h+='<a href="/lpc/'+PS[bbl]+'/">LPC permits at this address</a>';else if(bbl)h+='<span>No LPC permit records for this lot.</span>';
if(bbl&&AL[bbl])h+='<a href="/'+AL[bbl]+'/">CB6 application page</a>';
h+='</div>';res.innerHTML=h;pin.bindPopup('<b>'+T(label)+'</b>').openPopup()}
function geo(url,cb){fetch(url).then(function(r){return r.json()}).then(cb).catch(function(x){console.log("geo",x&&x.stack)})}
function feat(f){var p=f.properties,c=f.geometry.coordinates,b=((p.addendum||{}).pad||{}).bbl||"";return{label:p.label,lat:c[1],lng:c[0],bbl:b}}
var q=document.getElementById("hq"),sug=document.getElementById("hsug"),tm;
if(q)q.oninput=function(){clearTimeout(tm);var s=q.value.trim();if(s.length<3){sug.innerHTML="";return}tm=setTimeout(function(){geo("https://geosearch.planninglabs.nyc/v2/autocomplete?text="+encodeURIComponent(s+", Brooklyn"),function(d){var F=(d.features||[]).slice(0,6).map(feat);sug.innerHTML=F.map(function(f,i){return'<div data-i="'+i+'">'+T(f.label)+'</div>'}).join("");[].forEach.call(sug.children,function(el){el.onclick=function(){var f=F[+el.getAttribute("data-i")];sug.innerHTML="";q.value=f.label;show(f.lat,f.lng,f.label,f.bbl)}})})},250)};
map.on("click",function(ev){geo("https://geosearch.planninglabs.nyc/v2/reverse?size=1&point.lat="+ev.latlng.lat+"&point.lon="+ev.latlng.lng,function(d){var f=(d.features||[])[0];if(f){f=feat(f);show(ev.latlng.lat,ev.latlng.lng,f.label,f.bbl)}else show(ev.latlng.lat,ev.latlng.lng,"Dropped pin","")})});
}go()})();</script>'''

SECJS = r'''<script>(function(){function wrap(title,nodes,ref){var d=document.createElement("details");d.className="secd";var sm=document.createElement("summary");sm.textContent=title;d.appendChild(sm);ref.parentNode.insertBefore(d,ref);nodes.forEach(function(n){d.appendChild(n)})}
var ld=document.querySelector(".lead");if(ld&&!ld.closest(".secd"))wrap("What a historic district is",[ld],ld);
[].slice.call(document.querySelectorAll("h2.sec")).forEach(function(h){if(h.closest("#now")||h.closest(".secd")||/^The districts$/.test(h.textContent.trim()))return;var ns=[],n=h.nextSibling;while(n&&!(n.nodeType===1&&(n.matches("h2.sec")||n.id==="map")))  {ns.push(n);n=n.nextSibling}wrap(h.textContent,ns,h);h.parentNode.removeChild(h)})})();</script>'''

# ---------- districts list: right under the map, three districts, extensions inside their district ----------
def districts_list(t):
    hs = t.find('<h2 class="sec">The districts</h2>')
    if hs < 0: return t
    ds = t.find('<div class="dl">', hs); de = block(t, ds)
    dl = t[ds:de]
    se = t.find('<section id="dists">')
    if se >= 0 and se < hs:
        t = t[:se] + t[block(t, se):]
    else:
        t = t[:hs] + t[de:]
    if 'class="hd sub"' not in dl:
        items = {}
        for m in re.finditer(r'<details class="hd" id="s-([a-z0-9-]+)"', dl):
            items[m.group(1)] = dl[m.start():block(dl, m.start())]
        out = []
        for slug, h in items.items():
            if 'extension' in slug: continue
            subs = [items[k].replace('<details class="hd"', '<details class="hd sub"', 1) for k in items if k.startswith(slug + '-extension')]
            if subs:
                h = h[:h.rfind('</div></details>')] + '<p class="extl">Extensions</p>' + ''.join(subs) + '</div></details>'
            out.append(h)
        dl = '<div class="dl">' + ''.join(out) + '</div>'
    sec = '<section id="dists"><h2 class="sec">The districts</h2>' + dl + '</section>'
    me = block(t, t.find('<div id="map">', t.find('<!--map-moved-->')))
    return t[:me] + '\n' + sec + t[me:]

# ---------- explainer additions: street sign rule, staff approvals, individual landmarks ----------
def individual_landmarks():
    f = os.path.join(ROOT, 'data/lpc_individual_cb6.json')
    try:
        import urllib.request, urllib.parse
        q = urllib.parse.urlencode({'$limit': 5000, '$where': "cd='306'"})
        rows = json.load(urllib.request.urlopen('https://data.cityofnewyork.us/resource/buis-pvji.json?' + q, timeout=60))
        r = [dict(name=x['lpc_name'], lp=x['lpc_lpnumb'], address=x['address'], date=x['desdate'], bbl=x.get('bbl', ''),
                  lat=float(x['latitude']), lon=float(x['longitude'])) for x in rows if x.get('latitude')]
        if r:
            r.sort(key=lambda x: (int(x['date'].split('/')[2]), int(x['date'].split('/')[0]), int(x['date'].split('/')[1])))
            json.dump(r, open(f, 'w'), indent=0)
    except Exception as ex:
        print('individual landmarks: kept saved list', ex)
    return json.load(open(f))
MON = ['January','February','March','April','May','June','July','August','September','October','November','December']
def lm_section():
    L = individual_landmarks()
    try: slugs = json.load(open(os.path.join(ROOT, 'lpc/slugs.json')))
    except Exception: slugs = {}
    rows = ''
    for x in L:
        m, dd, y = x['date'].split('/')
        sl = slugs.get(x['bbl'])
        link = f' <a href="/lpc/{sl}/">LPC permits</a>' if sl else ''
        rows += (f'<li><b>{e(x["name"])}</b><span>{e(x["address"])} · designated {MON[int(m)-1]} {int(dd)}, {y}{link}</span></li>')
    return ('<!--hd-ind--><h2 class="sec">Individual landmarks in CB6</h2>'
            '<div class="indl"><p>A historic district protects a whole area, every building in it. An <b>individual landmark</b> is one building or site, '
            'designated on its own, inside a historic district or outside one. The rules are the same: changing its outside needs LPC approval, '
            'from staff or at a public hearing, and Certificates of Appropriateness come to CB6 first.</p>'
            '<p>The other kinds of designation are <b>interior landmarks</b> (interiors customarily open to the public) and <b>scenic landmarks</b> '
            '(city-owned parks and landscapes, such as Prospect Park).</p>'
            f'<p class="indn">{len(L)} individual landmarks in CB6</p><ul>' + rows + '</ul></div><!--/hd-ind-->\n')
SIGNS = ('<!--hd-signs--><div class="rsg"><div><span class="ss br">CARROLL ST</span><b>Brown</b> likely in a historic district</div>'
         '<div><span class="ss gr">CARROLL ST</span><b>Green</b> likely not</div></div><!--/hd-signs-->')
STAFF = ('<!--hd-staff--><div class="stf"><b class="h">Approved by LPC staff (most work, does not come to CB6)</b><ul>'
         '<li><b>Certificate of No Effect.</b> Work, often inside, that does not affect the building\'s protected features.</li>'
         '<li><b>Permit for Minor Work.</b> Exterior work that follows the Commission\'s rules, like restoring windows or a stoop.</li>'
         '<li><b>FasTrack and Expedited Certificate of No Effect.</b> Faster versions for some kinds of work.</li>'
         '<li><b>No permit needed</b> for routine upkeep: replacing broken glass in kind, new window and door hardware, re-caulking, touching up paint in the same color.</li>'
         '</ul></div><!--/hd-staff-->')
XCSS = ('<style id="hdx-css">.rsg{display:flex;gap:12px;margin:10px 0 4px;flex-wrap:wrap}.rsg>div{font-size:.84rem;color:#333;display:flex;align-items:center;gap:8px}'
        '.rsg .ss{display:inline-block;color:#fff;font:800 .78rem/1 "DM Sans",sans-serif;letter-spacing:.06em;padding:6px 10px;border-radius:4px;border:2px solid #fff;outline:1px solid #bbb}'
        '.rsg .br{background:#8b3a22}.rsg .gr{background:#1f6b3a}'
        '.stf{background:#fff;border:1px solid #e2dfd6;border-left:4px solid #953f28;border-radius:8px;padding:10px 14px;margin:10px 0;font-size:.86rem;line-height:1.45}'
        '.stf .h{display:block;color:#0d1b4b;margin-bottom:4px}.stf ul{margin:0 0 0 18px;padding:0}.stf li{margin:3px 0}'
        '.indl{font-size:.88rem;line-height:1.5}.indl p{margin:0 0 8px}.indl .indn{font:700 .72rem "DM Sans",sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#7a2f1c;margin-top:12px}'
        '.indl ul{list-style:none;margin:0;padding:0}.indl li{padding:7px 0;border-top:1px solid #eee4da}.indl li b{display:block;color:#0d1b4b;font-size:.9rem}'
        '.indl li span{font-size:.8rem;color:#555}.indl li a{color:#953f28;font-weight:700;margin-left:4px}</style>')
def explainers(t):
    t = re.sub(r'<!--hd-signs-->.*?<!--/hd-signs-->', '', t, flags=re.S)
    t = re.sub(r'<!--hd-staff-->.*?<!--/hd-staff-->', '', t, flags=re.S)
    t = re.sub(r'<!--hd-ind-->.*?<!--/hd-ind-->\n?', '', t, flags=re.S)
    t = re.sub(r'<style id="hdx-css">.*?</style>', '', t, flags=re.S)
    i = t.find('<h2 class="sec">How to tell you are in a historic district</h2>')
    if i >= 0:
        pass
    i = t.find('<h2 class="sec">Certificates of Appropriateness and legalizations</h2>')
    if i >= 0:
        k = t.find('Not everything needs a hearing', i)
        if k >= 0:
            j = t.find('</p>', k) + 4
            t = t[:j] + STAFF + t[j:]
        n = t.find('<h2 class="sec">', i + 10)
        t = t[:n] + lm_section() + t[n:]
    return t.replace('</head>', XCSS + '</head>', 1)
# ---------- write ----------
t = re.sub(r'<section id="now">.*?</section>\n', '', t, flags=re.S)
t = re.sub(r'<style id="now-css">.*?</style>', '', t, flags=re.S)
t = re.sub(r'<!--hd-now-->.*?<!--/hd-now-->\n?', '', t, flags=re.S)
hi = t.find('</header>') + len('</header>')
t = t[:hi] + '\n' + DASH + t[hi:]
# map right after the dashboard
if '<!--map-moved-->' not in t:
    mi = t.find('<div id="map">'); me = block(t, mi); mp = t[mi:me]
    t = t[:mi] + t[me:]
    ni = block(t, t.find('<section id="now">'))
    t = t[:ni] + '\n<!--map-moved-->' + mp + t[ni:]
t = districts_list(t)
t = explainers(t)
t = t.replace('</head>', CSS + '</head>', 1)
data = ('<!--hd-now--><script>window.HDNOW=' + json.dumps([{k: c[k] for k in ('slug', 'addr', 'when', 'lat', 'lng')} for c in cards], ensure_ascii=False)
        + ';window.APPLOT=' + json.dumps(APPLOT) + ';</script>' + MAPJS + SECJS + '<!--/hd-now-->\n')
t = t.replace('</body>', data + '</body>', 1)
import hd_banners
t = hd_banners.apply(t)
open(P, 'w').write(t)
print('overview: current applications', [c['addr'] for c in cards])
