/* The look of every page on brooklyncb6.cityofnewyork.us: the front page's header, a title band, cards, and each committee's
   color, logo, next meeting and explainer. One line on each page loads it:
   <script src="https://bkcb6.app/assets/cb6-site.js"></script>
   Meetings come from the site's own calendar, so nothing on a committee page goes stale. Designed and developed by Mike Racioppo */
(function(){
if(window.CB6SITE)return;window.CB6SITE=1;
var B='https://bkcb6.app/',me=document.currentScript,root=me&&me.parentNode,P=location.pathname.replace(/\/+$/,'')+'/';
if(/wp-admin/.test(P))return;
var FF="'DM Sans',-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif",MF="'DM Mono',ui-monospace,Menlo,monospace";
function n(a,b){var o=[];for(;a<=b;a++)o.push(a);return o;}
var LU='landusecb6/pics/explainer-',DN='districtneeds/pics/',SP='streetsplancb6/pics/',HD='historicdistricts/pics/',BA='assets/committee-explainers/business-affairs/';
function pre(d,s){return s.split(' ').map(function(x){return d+x+'.jpg';});}
var SETS={
land:pre(LU,'01-who-gets-what-when-and-how 02-land-use-in-cb6 03-zoning-districts 04-10-kinds-of-use 05-zoning-and-land-use 06-how-to-read-one-lot 07-ulurp 08-before-ulurp-starts 09-step-1-the-community-board 10-step-2-the-borough-president 11-step-3-city-planning 12-step-4-the-city-council 13-step-5-the-mayor 14-where-a-rezoning-can-be-stopped 15-every-ulurp-in-cb6-since-2009 16-board-of-standards-and-appeals 17-general-project-plan 18-text-amendments 19-how-we-got-here 20-what-changed-in-2025'),
marks:pre(HD,'landmarks-in-cb6-cover who-what-where-why what-it-is check-the-street-sign three-districts park-slope cobble-hill carroll-gardens 18-individual-landmarks the-commission what-we-review approved-by-lpc-staff legalizations all-of-cb6 where-cb6-or-lpc-said-no individual-landmarks-what-came-to-cb6 the-landmarks-law year-by-year what-it-costs homes-lost'),
ba:pre(BA,'01-who-decides 02-the-committee 03-the-state-liquor-authority 04-583-liquor-licenses 05-which-ones-come-to-cb6 06-how-an-application-moves 07-the-30-day-notice 08-questionnaire-and-public-notice 09-two-votes-at-cb6 10-the-state-decides 11-saying-no-is-not-enough 12-why-cb6-negotiates 13-outdoor-hours-come-first 14-what-else-goes-in 15-into-the-license 16-the-500-foot-rule 17-470-applications-since-2010 18-where-cb6-said-no 19-sidewalk-cafes-and-cannabis 20-have-a-say'),
streets:pre(SP,'around-cb6-in-77-miles-cover-v2 daylighting sammys-law school-street bike-boulevard priority-corridor bus-rapid-transit blue-highways barriers bikes-1 bikes-2 bikes-3 bikes-4 bikes-5 bikes-6 bikes-7 ltn-1 ltn-2 ltn-3 trucks-1 trucks-2 trucks-3 trucks-4 trucks-5'),
tneeds:pre(DN,'35-more-transportation-asks 11-parks 10-red-hook-pool 12-union-street-station 13-more-trains 20-bqe-rebuild 25-the-daylighting-law 26-9th-street 27-bike-lane-upkeep 28-flatbush-buses-bergen-dean 15-e-bike-charging 07-it-takes-too-long'),
human:pre(DN,'08-social-services 34-foster-care 18-public-housing 30-services 05-flooding 32-red-hook-after-sandy 14-trucks-and-air 16-sanitation'),
needs:pre(DN,'district-needs-fy2028-cover 01-what-it-is 02-housing 05-flooding 08-social-services 23-the-money-is-there 24-hud-and-the-pentagon 29-money-for-studies 22-next-steps 19-how-the-district-voted'),
board:pre(DN,'district-needs-fy2028-cover 01-what-it-is 22-next-steps 19-how-the-district-voted')};
var C={
'landmarks-land-use':{c:'#853929',t:'#f6ece9',logo:'cb6-landmarks-land-use-housing-committee-logo.png',name:'Landmarks, Land Use & Housing',m:/land ?use|landmarks/i,x:[['Land use, explained','land','landusecb6/'],['Landmarks, explained','marks','historicdistricts/']]},
'permits-licenses':{c:'#0b5e66',t:'#e7f0f1',logo:'cb6-business-affairs-licenses-committee-logo.png',name:'Business Affairs & Licenses',m:/business affairs|licenses/i,x:[['Liquor licenses, explained','ba','liquor-map-cb6.html']]},
'transportation-public-safety':{c:'#006f4b',t:'#e6f1ed',name:'Transportation, Parks & Public Infrastructure',m:/transportation|TPPI/i,x:[['The Streets Plan, explained','streets','streetsplancb6/'],['What CB6 is asking for','tneeds','districtneeds/']]},
'youth-human-services-education':{c:'#1d5fa3',t:'#e8eff6',name:'Human Services & Environmental Sustainability',m:/human services/i,x:[['What CB6 is asking for','human','districtneeds/']]},
'general-board':{c:'#0d224f',a:'#fd890e',t:'#eceef4',logo:'app/data/civic/orgs/logos/cb6-full-board.png',name:'Full Board',m:/full board/i,x:[['What the board asks the City for','board','districtneeds/']]},
'executive':{c:'#0d224f',a:'#fd890e',t:'#eceef4',name:'Executive Committee',m:/executive/i,x:[]},
'budget':{c:'#5b2a86',t:'#efeaf4',name:'Budget Subcommittee',m:/budget/i,x:[['The budget and district needs, explained','needs','districtneeds/']]}};
// pages that belong to a committee's work take its color
var LIKE=[[/\/liquor-licenses\/|\/sidewalk-cafe/,'permits-licenses'],[/\/landmarks-applicants\/|ulurp|\/land-use-resources\/|affordable-housing|197-a/,'landmarks-land-use'],[/road-safety|last-mile|block-parties|co-namings/,'transportation-public-safety'],[/human-resources-and-environmental/,'youth-human-services-education']];
var slug=(P.match(/^\/committees\/([^/]+)\//)||[])[1],com=slug&&C[slug],like=!com&&LIKE.filter(function(l){return l[0].test(P);})[0],K=com||(like&&C[like[1]])||{c:'#0e224f',a:'#fd890e',t:'#eceef4'};
var acc=K.a||K.c,home=P==='/';
var css="@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;700&display=swap');"+
".cb6-top{background:#0e224f!important}.cb6-top-row{position:relative;flex-wrap:nowrap!important;gap:0!important}.cb6-top-row>.wp-block-column:first-child{flex-basis:100%!important}.cb6-top-row>.wp-block-column:last-child{position:absolute;right:0;top:14px;width:auto!important}.cb6-top-row>.wp-block-column:last-child *{margin-right:0!important;padding-right:0!important}"+
".cb6-top-row .cb6-head{display:grid;grid-template-columns:104px minmax(0,1fr);gap:0 20px;align-items:center;max-width:none!important;margin:0!important;padding:10px 0}.cb6-head figure{margin:0!important;line-height:0}.cb6-head figure img{display:block;width:104px!important;height:104px!important}.cb6-serve{color:#fff;font:700 19px/1.35 "+FF+";margin:0;padding-right:120px}.cb6-serve small{display:block;color:#fd890e;font-size:15px;font-weight:700;margin:0 0 2px}.cb6-serve span{white-space:nowrap}"+
"@media(max-width:1111px){.cb6-top-row .cb6-head{padding:10px 16px}.cb6-top-row>.wp-block-column:last-child{right:16px}}@media(max-width:781px){.cb6-top-row>.wp-block-column:last-child{top:8px}.cb6-top-row .cb6-head{grid-template-columns:84px minmax(0,1fr);gap:0 12px;padding:9px 16px}.cb6-head figure img{width:84px!important;height:84px!important}.cb6-serve{font-size:min(13.5px,3.5vw);padding:0 70px 0 0;line-height:1.3}.cb6-serve small{font-size:min(12px,3.1vw)}}"+
".cb6x,.cb6x p,.cb6x li,.cb6x a,.cb6x h1,.cb6x h2,.cb6x h3,.cb6x h4,.cb6x h5,.cb6x h6,.cb6x blockquote{font-family:"+FF+"}.cb6x{--c:"+K.c+";--a:"+acc+";--t:"+K.t+";color:#0d1b4b;font-size:16px;line-height:1.55}"+
"main article nav a{font-family:"+FF+"!important;font-weight:500;color:"+K.c+"!important}main article nav [aria-current],main article nav .current-menu-item>a,main article nav .current_page_item>a{font-weight:700!important;border-color:"+K.c+"!important}"+
".cb6h{box-sizing:border-box;display:flex;gap:18px;align-items:center;background:"+K.c+";color:#fff;border-radius:18px;padding:18px 20px;margin:0 0 16px;border-bottom:5px solid "+(K.a||'#111')+"}.cb6h img{width:118px;height:118px;flex:none;border-radius:8px;display:block}.cb6h h1{color:#fff!important;font:700 clamp(24px,3.4vw,36px)/1.12 "+FF+"!important;margin:0!important;padding:0!important}.cb6x .cb6h h1{position:static!important;width:auto!important;height:auto!important;clip:auto!important;clip-path:none!important;overflow:visible!important;white-space:normal!important}.cb6h .k{font:500 12px/1.3 "+MF+";letter-spacing:.1em;text-transform:uppercase;color:"+(K.a||'#fff')+";margin:0 0 5px}.cb6h .m{font:500 16px/1.4 "+FF+";color:#fff;margin:6px 0 0}"+
".cb6c{box-sizing:border-box;background:#fff;border:1.5px solid #e6e1d8;border-radius:16px;padding:16px 18px;margin:0 0 14px;overflow-wrap:anywhere}.cb6c>*:first-child{margin-top:0!important}.cb6c>*:last-child{margin-bottom:0!important}.cb6c p{margin:0 0 12px}.cb6x .cb6c h1,.cb6x .cb6c h2,.cb6x .cb6c h3,.cb6x .cb6c h4,.cb6x .cb6c h5,.cb6x .cb6c h6{color:var(--c)!important;font-weight:700!important;font-size:21px!important;line-height:1.25!important;margin:0 0 10px!important}.cb6x .cb6c a{color:var(--c);font-weight:700}.cb6c img{max-width:100%;height:auto;border-radius:10px}.cb6c ul{margin:0 0 12px;padding-left:20px}.cb6c li{margin:4px 0}"+
".cb6g{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(230px,100%),1fr));gap:10px;margin:0 0 12px}.cb6x .cb6g a.cb6t{display:flex;align-items:center;justify-content:space-between;gap:8px;box-sizing:border-box;background:var(--t);border-left:5px solid var(--c);border-radius:12px;padding:12px 14px;color:#0d1b4b;text-decoration:none;font:700 15px/1.3 "+FF+"}.cb6x .cb6g a.cb6t:after{content:'\\203A';color:var(--a);font-size:22px;line-height:1;flex:none}.cb6x .cb6g a.cb6t:hover{background:var(--c);color:#fff}"+
".cb6n{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;background:var(--t);border:2px solid var(--c);border-radius:16px;padding:14px 18px;margin:0 0 14px}.cb6n b{display:block;font:700 19px/1.25 "+FF+";color:#0d1b4b}.cb6n i{display:block;font:500 11px/1.3 "+MF+";letter-spacing:.12em;text-transform:uppercase;color:var(--c);margin:0 0 3px}.cb6n span span{display:block;font-size:15px}.cb6x .cb6n a{background:var(--c);color:#fff;text-decoration:none;font:700 15px/1.2 "+FF+";padding:11px 20px;border-radius:999px;white-space:nowrap}"+
".cb6s{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding:0 0 10px;-webkit-overflow-scrolling:touch}.cb6s a{flex:0 0 min(300px,78%);scroll-snap-align:start;line-height:0}.cb6s img{width:100%;height:auto;aspect-ratio:4/5;border-radius:12px;display:block;background:var(--t)}.cb6sh{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 10px}.cb6x .cb6c .cb6sh h2{margin:0!important}.cb6sb{flex:none}.cb6sb button{width:38px;height:38px;border-radius:50%;border:0;background:var(--c);color:#fff;font:700 20px/1 "+FF+";cursor:pointer;margin-left:6px;padding:0}"+
".cb6x details>summary{background:var(--c)!important;color:#fff!important}.cb6x details>div{border-top-color:var(--c)!important}.cb6x details a{color:var(--c)!important}.cb6x iframe{max-width:100%}"+
"#cb6-credit{text-align:center;font:500 12px/1.4 "+FF+";color:#5b6675;margin:18px 0 8px}@media(max-width:600px){.cb6h{padding:14px;gap:13px;border-radius:14px}.cb6h img{width:84px;height:84px}.cb6c{padding:14px}.cb6s a{flex-basis:84%}}";
var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
function el(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e;}
function header(){if(document.querySelector('.cb6-head'))return;var i=document.querySelector('header img[src*="BKCB6-logo"]');if(!i)return;
  var r=i.closest('.wp-block-columns'),f=i.closest('figure');if(!r||!f)return;
  i.src=B+'assets/blocks/logo-cb6-800.png?v=2027';i.removeAttribute('srcset');i.removeAttribute('style');i.alt='CB6, Brooklyn Community Board 6. Chairperson Dillon Shen-Cruz. District Manager Mike Racioppo.';
  var h=el('div','cb6-head'),p=el('p','cb6-serve','<small>Serving the neighborhoods of</small>'+['Park Slope','Carroll Gardens','Cobble Hill','Gowanus','Red Hook','Columbia St Waterfront'].map(function(x){return '<span>'+x+'</span>';}).join('<i style="font-style:normal;color:#fd890e"> \u00b7 </i>'));
  f.parentNode.insertBefore(h,f);h.appendChild(f);h.appendChild(p);r.classList.add('cb6-top-row');r.parentNode.classList.add('cb6-top');}
var blank=function(e){return !e.textContent.replace(/[\s\u00a0]/g,'')&&!e.querySelector('img,iframe,video,input,script,svg,table')&&!/IFRAME|IMG|SCRIPT|STYLE|TABLE/.test(e.tagName);};
var MO='january february march april may june july august september october november december'.split(' ');
function past(t){var m=t.match(/(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})(?:,\s*(\d{4}))/i);return m?new Date(+m[3],MO.indexOf(m[1].toLowerCase()),+m[2],23,59)<new Date():false;}
function lone(p){if(!/^(P|H[4-6])$/.test(p.tagName))return null;var a=p.querySelectorAll('a');if(a.length!==1||p.querySelector('img,iframe'))return null;var t=p.textContent.replace(/[\s\u00a0.]+/g,''),u=a[0].textContent.replace(/[\s\u00a0.]+/g,'');return t===u&&/^https?:|^\//.test(a[0].getAttribute('href')||'')?a[0]:null;}
function tiles(box){var g=null;Array.prototype.slice.call(box.children).forEach(function(e){
  var A=[];if(e.tagName==='UL'&&!e.querySelector('ul')){A=Array.prototype.map.call(e.children,function(li){var a=li.querySelectorAll('a');return a.length===1&&a[0].textContent.trim()===li.textContent.trim()?a[0]:null;});if(!A.length||A.indexOf(null)>=0)A=[];}else{var l=lone(e);if(l)A=[l];}
  if(!A.length){if(!blank(e))g=null;return;}
  if(!g){g=el('div','cb6g');box.insertBefore(g,e);}
  A.forEach(function(a){var t=el('a','cb6t');t.href=a.href;t.textContent=a.textContent.replace(/[\s\u00a0]+/g,' ').trim().replace(/^click here for (the )?(\w)/i,function(_,x,y){return y.toUpperCase();});if(a.target)t.target=a.target;t.rel='noopener';g.appendChild(t);});e.remove();});}
function strip(x){var S=SETS[x[1]],c=el('section','cb6c'),h=el('div','cb6sh','<h2>'+x[0]+'</h2><span class="cb6sb"><button type="button" aria-label="Back">\u2039</button><button type="button" aria-label="Next">\u203a</button></span>'),s=el('div','cb6s');
  S.forEach(function(u){var a=el('a');a.href=B+u;a.target='_blank';a.rel='noopener';var i=el('img');i.loading='lazy';i.alt=u.split('/').pop().replace(/\.jpg$/,'').replace(/^(explainer-)?\d+-/,'').replace(/-/g,' ');i.src=B+u;a.appendChild(i);s.appendChild(a);});
  var b=h.querySelectorAll('button');[-1,1].forEach(function(d,k){b[k].onclick=function(){s.scrollBy({left:d*(s.firstChild.offsetWidth+10),behavior:'smooth'});};});
  c.appendChild(h);c.appendChild(s);var g=el('div','cb6g');g.style.margin='10px 0 0';var t=el('a','cb6t');t.href=B+x[2];t.textContent=x[1]==='ba'?'Every liquor license in CB6 on a map':'See it all';g.appendChild(t);c.appendChild(g);return c;}
function next(box){var z=new Date(),q=z.getFullYear()+'-'+('0'+(z.getMonth()+1)).slice(-2)+'-'+('0'+z.getDate()).slice(-2);
  fetch('/wp-json/tribe/events/v1/events?per_page=50&search=CB6&start_date='+q).then(function(r){return r.json();}).then(function(j){
    var e=(j.events||[]).filter(function(e){return K.m.test(e.title)&&/meeting|board/i.test(e.title)&&new Date(e.end_date.replace(' ','T'))>z&&(slug==='general-board'||!/full board/i.test(e.title));})[0];if(!e)return;
    var d=new Date(e.start_date.replace(' ','T')),vn=e.venue||{},v=vn.address?(!vn.venue||vn.venue.indexOf(vn.address)>=0?vn.address:vn.venue+', '+vn.address):vn.venue||'';
    box.innerHTML='<span><i>Next meeting</i><b>'+d.toLocaleDateString('en-US',{weekday:'long',month:'long',day:'numeric'})+', '+d.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'})+'</b>'+(v?'<span></span>':'')+'</span><a>Agenda and details</a>';
    if(v){var t=document.createElement('textarea');t.innerHTML=v;box.querySelector('span span').textContent=t.value;}box.querySelector('a').href=e.url;box.style.display='';}).catch(function(){});}
// each committee's color on its heading in the minutes and the yearly calendars
var HUE=[[/landmarks|land ?use/i,'#853929'],[/permits|licenses|business affairs/i,'#0b5e66'],[/transportation/i,'#006f4b'],[/youth|human services/i,'#1d5fa3'],[/budget/i,'#5b2a86']];
function hues(){if(!/minutes|calendar-archive/.test(P))return;Array.prototype.forEach.call(root.querySelectorAll('.cb6c h2,.cb6c h3,.cb6c h4,.cb6c h5,.cb6c h6'),function(h){var q=HUE.filter(function(x){return x[0].test(h.textContent);})[0];if(!q)return;h.style.setProperty('color',q[1],'important');var c=h.closest('.cb6c');c.style.borderLeft='6px solid '+q[1];c.style.setProperty('--c',q[1]);});}
function tidy(){var w=document.createTreeWalker(root,4),t;while(t=w.nextNode())if(/\*\*/.test(t.nodeValue)&&!/SCRIPT|STYLE/.test(t.parentNode.tagName))t.nodeValue=t.nodeValue.replace(/\*\*+/g,'');
  Array.prototype.forEach.call(root.querySelectorAll('a[href]'),function(a){var h=a.getAttribute('href');if(/wp-admin\/customize/.test(h)&&/frequently asked/i.test(a.textContent))a.href='/about/frequently-asked-questions/';else if(/^[\w.]+@[\w.]+$/.test(h))a.href='mailto:'+h;});
  Array.prototype.forEach.call(root.querySelectorAll('p'),function(p){if(/^https:\/\/felt\.com\/\S+$/.test(p.textContent.trim())&&!p.querySelector('iframe'))p.remove();});
  Array.prototype.forEach.call(root.querySelectorAll('a[style*="#142850"]'),function(a){var q=a.querySelectorAll('span'),x=(q.length?q[q.length-1]:a).textContent.replace(/\s+/g,' ').trim(),v=a.previousElementSibling,t=el('a','cb6t');if(!x)return;
    if(x===x.toUpperCase())x=x.toLowerCase().replace(/(^|[\s/(&-])([a-z])/g,function(_,b,c){return b+c.toUpperCase();}).replace(/\b(Cb6|Nyc|Gov|Bid|Bqe|Bmt|Dob|Dot|Ulurp|Faq|Ny|Nys|Api|Ltn|Pdf|Ada|Hpd)\b/g,function(y){return y==='Gov'?'Government':y.toUpperCase();});
    t.href=a.href;t.textContent=x;if(a.target)t.target=a.target;t.rel='noopener';if(!v||!v.classList.contains('cb6g')){v=el('div','cb6g');a.parentNode.insertBefore(v,a);}v.appendChild(t);a.remove();});}
// a page with nothing on it lists the pages under it
function kin(after){var id=(document.body.className.match(/page-id-(\d+)/)||[])[1];if(!id)return;var c=el('section','cb6c'),g=el('div','cb6g');g.style.margin='0';c.appendChild(g);function add(u,t){var a=el('a','cb6t',t);a.href=u;g.appendChild(a);}
  fetch('/wp-json/wp/v2/pages?per_page=100&orderby=menu_order&order=asc&_fields=title,link&parent='+id).then(function(r){return r.json();}).then(function(j){(j||[]).forEach(function(p){add(p.link,p.title.rendered);});if(!g.children.length&&/online-tools/.test(P))add('/resources/','Resources');if(g.children.length)after.after(c);}).catch(function(){});}
function build(){header();if(home||!root||root.tagName==='HEAD')return;
  root.classList.add('cb6x');tidy();var T=document.querySelector('main h1'),name=(com&&K.name)||(T?T.textContent.trim():document.title.split(/ [–|] /)[0]);if(T&&root.contains(T)){var tw=T;while(tw.parentNode!==root&&tw.parentNode.children.length===1)tw=tw.parentNode;tw.remove();}
  var H=el('div','cb6h');if(com&&K.logo){var im=el('img');im.src=B+K.logo;im.alt='CB6 '+K.name+' logo';H.appendChild(im);}
  var hb=el('div');hb.appendChild(el('div','k',com?(slug==='general-board'?'Brooklyn Community Board 6':slug==='budget'?'CB6':'CB6 committee'):'Brooklyn Community Board 6'));var h1=el('h1');h1.textContent=name;hb.appendChild(h1);H.appendChild(hb);
  if(T&&!root.contains(T))T.style.display='none';
  var kids=Array.prototype.slice.call(root.children).filter(function(e){return e!==me;}),app=/^\/(calendar\/(community\/)?|directory\/|about\/maps\/|games-quizzes\/)$/.test(P);
  root.insertBefore(H,root.firstChild);
  var foot=el('div',null,'Designed and developed by Mike Racioppo');foot.id='cb6-credit';
  if(app){root.appendChild(foot);return;}
  if(com){ // meeting facts go in the band, dated lines come off
    var drop=false;kids=kids.filter(function(e){var t=e.textContent.replace(/[\s\u00a0]+/g,' ').trim();
      if(/^H[1-4]$/.test(e.tagName)&&/agenda|applications/i.test(t)&&past(t)){drop=true;e.remove();return false;}
      if(drop){drop=false;if(e.tagName==='IFRAME'||e.querySelector('iframe')&&t===''){e.remove();return false;}}
      if(/^Meets:/i.test(t)){var m=el('p','m');m.textContent=t;hb.appendChild(m);e.remove();return false;}
      if(e.tagName==='P'&&/^(Committee |Transportation |Parks |Public Safety |Human Services |Environmental )?(Chairs?|Treasurer) ?[:-]/i.test(t)){var c=el('p','m');c.textContent=t.replace(/^Treasurer ?-/,'Treasurer:');hb.appendChild(c);e.remove();return false;}
      if(/^Next meeting:/i.test(t)||/^View (the )?Calendar/i.test(t)){e.remove();return false;}
      if(e.matches('[data-cb6-until]')){e.remove();return false;}
      if(e.tagName==='FIGURE'&&e.querySelector('img[src*="Email-Header"]')){e.remove();return false;}return true;});}
  var out=el('div'),cur=null,lead=null;
  function flush(){if(cur&&Array.prototype.some.call(cur.children,function(e){return !blank(e)&&(!/^H[1-6]$/.test(e.tagName)||e.querySelector('a'));})){tiles(cur);out.appendChild(cur);if(!lead)lead=cur;}cur=null;}
  kids.forEach(function(e){if(/^(SCRIPT|STYLE|LINK)$/.test(e.tagName))return;
    if(blank(e)||e.tagName==='HR'||e.matches('.wp-block-spacer')){e.remove();return;}
    var fr=e.tagName==='IFRAME'||(e.querySelector('iframe')&&!e.textContent.trim());
    if(fr||e.tagName==='DETAILS'||e.querySelector('.tribe-common')){flush();e.style.margin='0 0 14px';out.appendChild(e);return;}
    if(/^H[1-6]$/.test(e.tagName)&&!lone(e)){var q=cur&&cur.lastElementChild;if(!(q&&/^H[1-6]$/.test(q.tagName)&&+q.tagName[1]<+e.tagName[1]))flush();}else if(e.querySelector(':scope>h2,:scope>h3'))flush();
    if(!cur)cur=el('section','cb6c');cur.appendChild(e);});
  flush();if(!com&&!out.firstChild)kin(H);while(out.firstChild)root.appendChild(out.firstChild);hues();
  if(com){var nb=el('div','cb6n');nb.style.display='none';H.after(nb);next(nb);
    if(lead&&slug!=='budget')nb.after(lead);var at=lead||nb,mp=Array.prototype.filter.call(root.children,function(e){return e.tagName==='IFRAME'||e.querySelector(':scope>iframe');})[0];if(mp&&slug!=='budget'){at.after(mp);at=mp;}K.x.forEach(function(x){var s=strip(x);at.after(s);at=s;});}
  if(P==='/committees/'){var g=el('div','cb6g');g.style.gridTemplateColumns='repeat(auto-fill,minmax(min(300px,100%),1fr))';['landmarks-land-use','permits-licenses','transportation-public-safety','youth-human-services-education','general-board','executive','budget'].forEach(function(k){var q=C[k],a=el('a');a.href='/committees/'+k+'/';a.style.cssText='display:flex;align-items:center;gap:14px;box-sizing:border-box;min-height:104px;background:'+q.c+';color:#fff;text-decoration:none;border-radius:16px;border-bottom:5px solid '+(q.a||'#111')+';padding:12px 16px;font:700 19px/1.25 '+FF;if(q.logo){var i=el('img');i.src=B+q.logo;i.alt='';i.style.cssText='width:76px;height:76px;border-radius:6px;flex:none';a.appendChild(i);}a.appendChild(document.createTextNode(q.name));g.appendChild(a);});
    Array.prototype.forEach.call(root.querySelectorAll('ul a[href*="/committees/"]'),function(a){var l=a.closest('li');if(l&&l.querySelector('ul')){a.remove();}else if(l)l.remove();});Array.prototype.forEach.call(root.querySelectorAll('li'),function(l){var u=l.querySelector(':scope>ul');if(u&&!Array.prototype.some.call(l.childNodes,function(n){return n!==u&&n.textContent.trim();})){while(u.firstChild)l.before(u.firstChild);l.remove();}});H.after(g);}
  root.appendChild(foot);}
header();if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',build);else build();
})();
