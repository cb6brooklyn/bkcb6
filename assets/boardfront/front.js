/* The front door page of every community board (/mncb1/ ... /sicb3/).
   One script for all 59: everything board-specific comes from the page's own data.json,
   built by scripts/build_board_fronts.py. */
(function(){
'use strict';
var CS=document.currentScript;
var SRC=(CS&&CS.getAttribute('data-board'))||(location.pathname.replace(/[^\/]*$/,'')+'data.json');
/* A board's profile page (assets/board-profile.js) loads this file with data-lib and draws the same parts itself:
   nothing runs on its own then, and the parts' elements carry a prefix so they cannot meet the page's own ids. */
var LIB=!!(CS&&CS.hasAttribute('data-lib')),PRE='';
function $(id){return document.getElementById(PRE+id);}
function esc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function num(n){return Math.round(n).toLocaleString('en-US');}
function usd(n){return '$'+num(n);}
function ord(n){var s=['th','st','nd','rd'],v=n%100;return n+(s[(v-20)%10]||s[v]||s[0]);}
function list(a){a=a.slice();if(a.length<2)return a.join('');var l=a.pop();return a.join(', ')+' and '+l;}
var MON=['January','February','March','April','May','June','July','August','September','October','November','December'];
var DOW=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
function dparts(iso){var p=iso.split('-'),d=new Date(+p[0],+p[1]-1,+p[2]);return {d:d,mon:MON[d.getMonth()],day:d.getDate(),dow:DOW[d.getDay()],y:d.getFullYear()};}
function todayISO(){var n=new Date(new Date().toLocaleString('en-US',{timeZone:'America/New_York'}));return n.getFullYear()+'-'+('0'+(n.getMonth()+1)).slice(-2)+'-'+('0'+n.getDate()).slice(-2);}

/* ---------- tabs ---------- */
var VIEWS=['home','meetings','board','reps','district'],map=null;
function show(v,push){
  if(VIEWS.indexOf(v)<0)v='home';
  VIEWS.forEach(function(x){$('v-'+x).classList.toggle('on',x===v);});
  Array.prototype.forEach.call(document.querySelectorAll('.tabs button'),function(b){b.classList.toggle('on',b.getAttribute('data-v')===v);});
  if(push){try{history.replaceState(null,'',v==='home'?location.pathname+location.search:'#'+v);}catch(e){}}
  window.scrollTo(0,0);
  if(v==='home'&&map){setTimeout(function(){map.invalidateSize();},60);}
}
if(LIB){
  window.BoardFront={prefix:function(p){PRE=p||'';},mapcard:function(D){mapcard(D);return map;},reps:reps,numbers:numbers,groups:groups,charts:charts,crashes:crashes,map:function(){return map;}};
}else{
Array.prototype.forEach.call(document.querySelectorAll('.tabs button'),function(b){b.addEventListener('click',function(){show(b.getAttribute('data-v'),true);});});
document.addEventListener('click',function(e){var a=e.target.closest('a[data-go]');if(!a)return;e.preventDefault();show(a.getAttribute('data-go'),true);});
window.addEventListener('hashchange',function(){show(location.hash.slice(1),false);});

fetch(SRC).then(function(r){return r.json();}).then(function(D){
  meetings(D);board(D);reps(D);numbers(D);groups(D);
  if(!$('dash')&&$('groups'))$('groups').insertAdjacentHTML('beforebegin','<div id="dash"></div><div class="card pad dash" id="c311" hidden></div><div id="built"></div>');
  try{charts(D);}catch(e){if(window.console)console.error(e);}
  if(!$('crash')&&$('c311'))$('c311').insertAdjacentHTML('afterend','<div class="card pad dash" id="crash" hidden></div>');
  try{crashes(D);}catch(e){if(window.console)console.error(e);}
  if(location.hash.length>1)show(location.hash.slice(1),false);
  try{mapcard(D);}catch(e){if(window.console)console.error(e);}
  live(D);
});
}

/* ---------- meetings ---------- */
/* a board whose meetings sit in the site's own calendar file is read from it each time the page opens,
   so a meeting that is moved or taken off the calendar changes here too */
function live(D){
  var lv=D.meetings.live;if(!lv)return;
  fetch(lv.url,{cache:'no-cache'}).then(function(r){return r.json();}).then(function(c){
    var today=todayISO();
    if(lv.board){
      /* the board's own calendar, read into the borough's calendar file every day. Nothing from it that day: the dates on file stay. */
      var bd=c.boards&&c.boards[lv.board],fe=((bd&&bd.events)||[]).filter(function(e){return e.source==='feed'&&e.date>=today;});
      if(!fe.length)return;
      D.meetings.upcoming=fe.map(function(e){return [e.date,e.time||'',e.label,String(e.location||'').replace(/,?\s*(NY|New York),?\s*\d{5}(-\d{4})?$/,''),/\bfull board\b/i.test(e.label)?1:0];});
      D.meetings.later=[];D.meetings.fed=1;
      meetings(D);return;
    }
    var ev=(c.events||[]).filter(function(e){return e.ty===lv.ty&&e.d>=today;}).sort(function(a,b){return a.d<b.d?-1:a.d>b.d?1:0;});
    D.meetings.upcoming=ev.map(function(e){return [e.d,e.t||'',e.l,e.loc||'',e.k==='board'?1:0];});
    meetings(D);
  }).catch(function(){});
}
function mname(D,l){
  if(!D.meetings.live)return l;
  l=String(l).replace(/^CB\d+\s+/,'');
  var m=l.match(/^Committee Meeting\s*[–—:-]*\s*(.+)$/);
  if(m)return m[1].replace(/\s+Committee$/,'')+' Committee';
  return l;
}
function rule(r){
  /* "Fourth Tuesday, 6:00 PM" reads as "the fourth Tuesday of the month at 6:00 PM" */
  var m=r.match(/^(First|Second|Third|Fourth|Last) (Monday|Tuesday|Wednesday|Thursday|Friday), (\d{1,2}:\d\d [AP]M)$/);
  return m?'The '+m[1].toLowerCase()+' '+m[2]+' of the month at '+m[3]:r;
}
function meetings(D){
  var M=D.meetings,today=todayISO();
  var all=M.upcoming.concat(M.later).filter(function(m){return m[0]>=today;});
  var nx=all[0],fb=all.filter(function(m){return m[4];})[0];
  function chip(m){var p=dparts(m[0]);return '<div class="dchip"><b>'+p.mon.slice(0,3).toUpperCase()+'</b><span>'+p.day+'</span></div>';}
  function when(m){var p=dparts(m[0]);return p.dow+', '+p.mon+' '+p.day+', '+p.y+(m[1]?' at '+m[1]:'');}
  function sched(link){
    var body='<div class="eyebrow">Full Board meetings</div><div class="t">'+(M.rule?esc(rule(M.rule)):'Dates are on the board&rsquo;s site')+'</div>'+
      '<div class="s">'+(M.rule?'The board&rsquo;s regular schedule, from the city&rsquo;s community board listing. ':'')+'Dates, place and agendas are on the board&rsquo;s site.</div>';
    return link?'<a class="sched schedl" data-go="meetings" href="#meetings">'+body+'</a>':'<div class="sched">'+body+'</div>';
  }
  function nextCard(link){
    if(!nx)return sched(link);
    var h='<'+(link?'a data-go="meetings" href="#meetings"':'div')+' class="next">'+chip(nx)+'<div><div class="eyebrow">Next meeting</div><div class="t">'+esc(mname(D,nx[2]))+'</div><div class="s">'+esc(when(nx))+(nx[3]?'<br>'+esc(nx[3]):'')+'</div></div>'+(link?'<span class="go">&rsaquo;</span>':'')+'</'+(link?'a':'div')+'>';
    if(fb&&fb!==nx)h+='<div class="fbline">Next Full Board meeting: <b>'+esc(when(fb))+'</b>'+(fb[3]?', '+esc(fb[3]):'')+'</div>';
    return h;
  }
  $('home-next').innerHTML=nextCard(true);
  $('mt-next').innerHTML=nextCard(false);
  /* a calendar that runs a year ahead is listed for this month and the two after it; the rest are counted and linked */
  var shown=all,more=0;
  if(M.fed&&all.length>30){
    var tp=today.split('-'),cy=+tp[0],cm=+tp[1]+3;if(cm>12){cm-=12;cy++;}
    var cut=cy+'-'+('0'+cm).slice(-2)+'-01';
    shown=all.filter(function(m){return m[0]<cut;});more=all.length-shown.length;
  }
  var h='',cur='';
  shown.forEach(function(m){
    var p=dparts(m[0]),k=p.mon+' '+p.y;
    if(k!==cur){cur=k;h+='<div class="mo">'+k+'</div>';}
    h+='<div class="row'+(m[4]?' fb':'')+'">'+chip(m)+'<div><div class="t">'+esc(mname(D,m[2]))+'</div><div class="s">'+p.dow+(m[1]?' at '+m[1]:'')+(m[3]?' &middot; '+esc(m[3]):'')+'</div></div></div>';
  });
  if(more){var lp=dparts(all[all.length-1][0]);h+='<div class="note"><b>'+more+' more</b>, through '+lp.mon+' '+lp.y+', are on <a href="/gov/'+esc(D.slug)+'.html" style="color:var(--blue);font-weight:700">the full calendar &rsaquo;</a></div>';}
  if(all.length&&nx&&M.rule&&!M.later.length&&!M.fed)h+='<div class="note">Full Board regular schedule: '+esc(rule(M.rule)).replace(/^The /,'the ')+'.</div>';
  h+='<div class="btns">'+M.links.map(function(l,i){return '<a class="btn'+(i?' alt':'')+'" href="'+esc(l[1])+'" target="_blank" rel="noopener">'+esc(l[0])+'</a>';}).join('')+'</div>';
  $('mt-list').innerHTML=h;
  function comm(el,items,title){
    if(!items||!items.length){el.hidden=true;return;}
    var s='<summary>'+title+' <small>'+items.length+'</small><span class="arr">&#9660;</span></summary>';
    items.forEach(function(c){s+='<div class="crow"><b>'+esc(c[0])+'</b>'+(c[1]?'<span>'+esc(c[1])+'</span>':'')+'<em>'+esc(c[2])+'</em></div>';});
    el.innerHTML=s;el.hidden=false;
  }
  var C=D.committees||{};
  comm($('mt-comm'),C.standing,'Standing committees');
  comm($('mt-task'),C.task,'Task forces');
}

/* ---------- board ---------- */
function board(D){
  var B=D.board,O=B.office;
  function row(k,v){return '<div class="irow"><span class="k">'+k+'</span><span class="v">'+v+'</span></div>';}
  var h='<div class="bhead"><div><h3>'+esc(B.name)+'</h3><p>'+esc(B.hoods_text)+'</p></div></div><div class="info">';
  if(B.bounds_text)h+=row('Covers',esc(B.bounds_text));
  if(O.addr)h+=row('Office',(O.maps?'<a href="https://maps.apple.com/?address='+encodeURIComponent(O.maps)+'" target="_blank" rel="noopener">'+esc(O.addr)+'</a>':esc(O.addr))+(O.cross?'<small>'+esc(O.cross)+'</small>':''));
  if(O.phone)h+=row('Phone','<a href="tel:'+esc(O.tel)+'">'+esc(O.phone)+'</a>');
  if(O.email)h+=row('Email','<a href="mailto:'+esc(O.email)+'">'+esc(O.email)+'</a>');
  if(O.web)h+=row('Website','<a href="'+esc(O.web)+'" target="_blank" rel="noopener">'+esc(O.weblabel)+'</a>');
  $('bd-card').innerHTML=h+'</div>';
  h='';
  /* a row can carry a first day and a last day (o[3], o[4]), so a change of officers shows on its date */
  var today=todayISO();
  B.people.filter(function(o){return (!o[3]||today>=o[3])&&(!o[4]||today<=o[4]);}).forEach(function(o){h+='<div class="irow"><span class="k" style="width:132px">'+esc(o[0])+'</span><span class="v"><b>'+esc(o[1])+'</b>'+(o[2]?'<em>'+esc(o[2])+'</em>':'')+'</span></div>';});
  if(B.people_note)h+='<div class="note">'+esc(B.people_note)+'</div>';
  $('bd-people').innerHTML=h;
  function names(el,items,title){
    if(!items||!items.length){el.hidden=true;return;}
    el.innerHTML='<summary>'+title+' <small>'+items.length+'</small><span class="arr">&#9660;</span></summary><div class="names">'+items.map(function(n){return '<div>'+esc(n)+'</div>';}).join('')+'</div>';
    el.hidden=false;
  }
  names($('bd-members'),B.members,'Board members');
  names($('bd-public'),B.public_members,'Public members');
}

/* ---------- who represents ---------- */
function reps(D){
  var h='';
  function card(it,sub,note){
    var tag=it.h?'a':'div';
    return '<'+tag+' class="rep"'+(it.h?' href="'+esc(it.h)+'"':'')+'><img src="'+esc(it.logo)+'" alt="" loading="lazy"><div><b>'+esc(it.n)+'</b><span>'+esc(sub)+'</span>'+(note?'<em>'+esc(note)+'</em>':'')+'</div></'+tag+'>';
  }
  /* a seat that changes hands carries the next member and the day they take office: until that day the sitting
     member is shown with a line naming who is coming, from that day on the new member is shown */
  var today=todayISO();
  function longdate(iso){var p=dparts(iso);return p.mon+' '+p.day+', '+p.y;}
  D.reps.forEach(function(g){
    h+='<div class="rk">'+esc(g[0])+'</div><div class="rgrid">';
    g[1].forEach(function(it){
      var sub=it.r+(it.eds?' · '+it.eds+' of '+D.total_eds+' election districts':''),nx=it.next;
      if(nx&&today>=nx.from)h+=card({n:nx.n,logo:nx.logo,h:nx.h||it.h},sub);
      else if(nx)h+=card(it,sub,nx.n+' takes office '+longdate(nx.from));
      else h+=card(it,sub);
    });
    h+='</div>';
  });
  h+='<div class="rk">Districts that serve '+esc(D.label)+'</div><div class="rgrid">';
  D.districts.forEach(function(it){h+=card(it,it.r);});
  h+='</div>';
  $('rp').innerHTML=h;
}

/* ---------- the district in numbers ---------- */
function numbers(D){
  var S=D.stats,c=S.cd,b=S.boro,n=S.city,BN=esc(D.boro.cmp),L=esc(D.label);
  function pct(v){return v.toFixed(1)+'%';}
  function cmp(f){return BN+' <b>'+f(b)+'</b> &middot; New York City <b>'+f(n)+'</b>';}
  var rows=[
    ['Residents',num(c.pop),cmp(function(x){return num(x.pop);})],
    ['Median age',c.median_age.toFixed(1),cmp(function(x){return x.median_age.toFixed(1);})],
    ['Median household income',usd(c.median_income),cmp(function(x){return usd(x.median_income);})],
    ['Homes',num(c.units),'<b>'+pct(c.renter_pct)+'</b> of households rent. '+cmp(function(x){return pct(x.renter_pct);})],
    ['Median rent paid',usd(c.median_rent),'What renters pay now, leases of every age. '+cmp(function(x){return usd(x.median_rent);})],
    ['Rent burdened',pct(c.rent_burden_pct),'Renters paying 30% or more of income in rent. '+cmp(function(x){return pct(x.rent_burden_pct);})],
    ['Median home value',usd(c.median_home_value),cmp(function(x){return usd(x.median_home_value);})],
    ['Below the poverty line',pct(c.poverty_pct),cmp(function(x){return pct(x.poverty_pct);})],
    ['Unemployment',pct(c.unemployment_pct),cmp(function(x){return pct(x.unemployment_pct);})]
  ];
  var h='<div class="sgrid">';
  rows.forEach(function(r){h+='<div class="stat"><div class="l">'+r[0]+'</div><div class="n">'+r[1]+'</div><div class="c">'+r[2]+'</div></div>';});
  h+='</div><div class="src">'+esc(S.acs)+', U.S. Census Bureau.'+(S.shared?' The Census Bureau reports '+esc(S.shared)+' as one area, so these figures cover both.':'')+'</div>';

  var R=S.rent,beds=[['studio','Studio'],['1br','One bedroom'],['2br','Two bedrooms'],['3br','Three or more']];
  if(R){
    h+='<h2 class="vt">Asking rents</h2><div class="sgrid">';
    beds.forEach(function(x){var r=R[x[0]];if(!r)return;h+='<div class="stat"><div class="l">'+x[1]+'</div><div class="n">'+usd(r.rent)+'</div><div class="c"><b>'+ord(r.city)+'</b> highest of the city&rsquo;s 59 community districts, <b>'+ord(r.boro)+'</b> of '+esc(D.boro.poss)+' '+D.boro.n+(r.month?'. Latest figure: '+esc(r.month):'')+'</div></div>';});
    h+='</div><div class="src">Median asking rent for apartments listed in '+esc(S.rent_month)+', StreetEasy'+
      (S.rent_hoods.length>1?': the middle of its figures for '+esc(list(S.rent_hoods)):' ('+esc(S.rent_hoods[0])+')')+
      '. <a href="/cd/'+esc(D.slug)+'/" style="color:var(--blue);font-weight:700">Rents and housing in '+L+' &rsaquo;</a></div>';
  }

  var E=D.e2025.mayor,FULL={Mamdani:'Zohran Mamdani',Cuomo:'Andrew Cuomo',Sliwa:'Curtis Sliwa'};
  var C=[['Zohran Mamdani',E.mamdani_pct,E.mamdani_votes,'#0c549c'],['Andrew Cuomo',E.cuomo_pct,E.cuomo_votes,'#e08a1e'],['Curtis Sliwa',E.sliwa_pct,E.sliwa_votes,'#b3261e']];
  h+='<h2 class="vt">How '+L+' voted for mayor</h2><div class="card pad"><div class="eyebrow">November 4, 2025 general election</div>'+
    '<div class="bar">'+C.map(function(x){return '<i style="width:'+x[1]+'%;background:'+x[3]+'"></i>';}).join('')+'</div>'+
    '<div class="leg">'+C.map(function(x){return '<span><i style="background:'+x[3]+'"></i><b>'+x[0]+' '+x[1]+'%</b><em>'+num(x[2])+' votes</em></span>';}).join('')+'</div>'+
    '<div class="src" style="margin:12px 0 0">'+esc((FULL[E.winner_name]||E.winner_name).split(' ').pop())+' carried '+E.winner_ed_count+' of the district&rsquo;s '+E.total_eds+' election districts. <a href="/'+esc(D.profile)+'/elections/" style="color:var(--blue);font-weight:700">Every contest, by election district &rsaquo;</a></div></div>';
  $('nums').innerHTML=h;
}

/* ---------- the district in charts ---------- */
/* Home's chart cards, the same on a board's profile and on its own page: the district against the borough and the
   city, who lives here and how it voted as circle graphs, 311 by kind with a switch between the year so far and the
   last full year, and homes built and lost year by year.
   o.dash, o.c311 and o.built are the three elements to fill (the page's own unless given); o.hx and o.part are the
   district's housing record and the year still being counted when the page already has them, else they are fetched;
   o.numbers and o.homes are where the two "more" links go. */
var CATC={parking:'#c1121f',housing:'#2f5fa8',noise:'#e8a33d',streets:'#1f8a80',sanitation:'#5c9a3a',social:'#5f6b7a',snow:'#7fd4e8',food:'#8e4ec6',graffiti:'#d9558f',trees:'#2f6b3f',other:'#a8a49c'};
var CATL={noise:'Noise',parking:'Parking and vehicles',housing:'Housing and buildings',streets:'Streets and infrastructure',sanitation:'Sanitation',social:'Social and police',snow:'Snow and weather',food:'Food and business',graffiti:'Graffiti',trees:'Trees and parks',other:'Other'};
var PAL=['#2f5fa8','#e8a33d','#1f8a80','#8e4ec6','#c1121f','#5c9a3a','#7fd4e8','#d9558f','#5f6b7a','#2f6b3f','#a8a49c'];
function fmt(n){return Number(n).toLocaleString('en-US');}
function jget(u){return fetch(u).then(function(r){return r.ok?r.json():null;}).catch(function(){return null;});}
/* a circle graph: [label, value, color] parts, with the legend beside or under it */
function ring(parts,big,small){
  var tot=parts.reduce(function(t,x){return t+x[1];},0)||1,R=44,C=2*Math.PI*R,off=0;
  var s='<svg class="ring" viewBox="0 0 120 120" role="img" aria-label="'+esc(parts.map(function(x){return x[0]+' '+(x[1]/tot*100).toFixed(1)+'%';}).join(', '))+'"><circle cx="60" cy="60" r="'+R+'" fill="none" stroke="#eef1f5" stroke-width="17"/>';
  parts.forEach(function(x){
    var len=x[1]/tot*C;if(len<=0)return;
    var gap=len>3?1.2:0;
    s+='<circle cx="60" cy="60" r="'+R+'" fill="none" stroke="'+x[2]+'" stroke-width="17" stroke-dasharray="'+(len-gap).toFixed(2)+' '+(C-len+gap).toFixed(2)+'" stroke-dashoffset="'+(-off).toFixed(2)+'" transform="rotate(-90 60 60)"><title>'+esc(x[0])+'</title></circle>';
    off+=len;
  });
  return s+(big?'<text x="60" y="'+(small?59:65)+'" text-anchor="middle" class="rb">'+esc(big)+'</text>':'')+(small?'<text x="60" y="74" text-anchor="middle" class="rs">'+esc(small)+'</text>':'')+'</svg>';
}
function legend(parts,val){return '<ul class="rl">'+parts.map(function(x){return '<li><em style="background:'+x[2]+'"></em><span>'+esc(x[0])+'</span><b>'+val(x)+'</b></li>';}).join('')+'</ul>';}
function pie(title,parts,val,big,small,src){return '<div class="pie"><h4>'+esc(title)+'</h4>'+ring(parts,big,small)+legend(parts,val)+(src?'<p>'+src+'</p>':'')+'</div>';}
function charts(D,o){
  o=o||{};
  var eD=o.dash||$('dash'),e3=o.c311||$('c311'),eB=o.built||$('built');
  if(!D||!eD||!e3||!eB)return;
  var S0=D.stats,cd=String(D.cd),code=D.label,hour=Math.floor(Date.now()/3600000),h='';
  var BORO={1:'MANHATTAN',2:'BRONX',3:'BROOKLYN',4:'QUEENS',5:'STATEN ISLAND'}[cd.charAt(0)];
  if(S0&&S0.cd&&S0.boro&&S0.city){
    var c=S0.cd,usd=function(v){return '$'+fmt(Math.round(v));},pc=function(v){return (+v).toFixed(1)+'%';};
    var M=[['Median household income','median_income',usd],['Median rent paid','median_rent',usd],['Renters paying 30% or more of income in rent','rent_burden_pct',pc],['Below the poverty line','poverty_pct',pc]];
    h+='<div class="card pad dash"><div class="eyebrow">'+esc(code)+' in numbers</div>'+
      '<div class="trio"><div><b>'+fmt(Math.round(c.pop))+'</b><span>Residents</span></div><div><b>'+fmt(Math.round(c.units))+'</b><span>Homes</span></div><div><b>'+pc(c.renter_pct)+'</b><span>of households rent</span></div></div>'+
      M.map(function(x){
        var mx=Math.max(c[x[1]],S0.boro[x[1]],S0.city[x[1]])||1;
        var bar=function(lab,v,cls){return '<div class="cb '+cls+'"><span>'+lab+'</span><i><u style="width:'+Math.max(2,v/mx*100).toFixed(1)+'%"></u></i><b>'+x[2](v)+'</b></div>';};
        return '<div class="cmp"><h4>'+x[0]+'</h4>'+bar(esc(code),c[x[1]],'me')+bar(esc(D.boro.cmp),S0.boro[x[1]],'bo')+bar('New York City',S0.city[x[1]],'ci')+'</div>';
      }).join('')+
      '<div class="pies"'+(o.piesId?' id="'+o.piesId+'"':'')+'></div>'+
      '<div class="src">'+esc(S0.acs)+', U.S. Census Bureau.'+(S0.shared?' The Census Bureau reports '+esc(S0.shared)+' as one area, so these figures cover both.':'')+' <a href="'+(o.numbers||'#district')+'">All the numbers &rsaquo;</a></div></div>';
  }
  eD.innerHTML=h;
  /* who lives here and how they voted, as circle graphs */
  var pies=eD.querySelector('.pies');
  if(pies){
    var P=[],p1=function(v){return (+v).toFixed(1)+'%';},c0=S0.cd;
    if(c0.renter_pct!=null)P[2]=pie('Rent or own',[['Rent',+c0.renter_pct,PAL[0]],['Own',100-c0.renter_pct,PAL[1]]],function(x){return p1(x[1]);},Math.round(c0.renter_pct)+'%','rent');
    var mv=D.e2025&&D.e2025.mayor;
    if(mv&&mv.total_votes){
      var cand=Object.keys(mv).filter(function(k){return /_votes$/.test(k)&&k!=='total_votes';}).map(function(k){var n=k.replace(/_votes$/,'');return [n.charAt(0).toUpperCase()+n.slice(1),+mv[k]];}).sort(function(a,b){return b[1]-a[1];});
      var named=cand.reduce(function(t,x){return t+x[1];},0);if(mv.total_votes>named)cand.push(['Others',mv.total_votes-named]);
      var VC=[PAL[0],PAL[1],PAL[4],PAL[8],PAL[10]];
      P[3]=pie('Vote for mayor, 2025',cand.map(function(x,i){return [x[0],x[1],VC[i]||PAL[10]];}),function(x){return p1(x[1]/mv.total_votes*100);},fmt(mv.total_votes),'votes');
    }
    var draw=function(){pies.innerHTML=P.filter(Boolean).join('');};
    draw();
    jget('/data/dashboards/_cd.json').then(function(H){
      var x=H&&H.cd&&H.cd[cd];if(!x)return;
      var pick=function(keys){return keys.filter(function(k){return x[k[1]]!=null;}).map(function(k,i){return [k[0],+x[k[1]],PAL[i]];});};
      var race=pick([['White','Race_White'],['Latino','Race_Latino'],['Black','Race_Black'],['Asian','Race_Asian'],['Other','Race_Other']]).sort(function(a,b){return b[1]-a[1];}).map(function(r,i){return [r[0],r[1],r[0]==='Other'?PAL[10]:PAL[i]];});
      var age=pick([['Under 18','Age0to17'],['18 to 24','Age18to24'],['25 to 44','Age25to44'],['45 to 64','Age45to64'],['65 and over','Age65plus']]);
      if(race.length)P[0]=pie('Race and ethnicity',race,function(r){return p1(r[1]);},'','');
      if(age.length)P[1]=pie('Age',age,function(r){return p1(r[1]);},'','');
      draw();
      var sr=eD.querySelector('.src');
      if(sr&&(race.length||age.length))sr.insertAdjacentHTML('afterbegin','Race, ethnicity and age: NYC Health, Community Health Profiles 2026. Rent or own, income, rent and poverty: ');
    });
  }

  /* homes built and lost, a column for each year on one scale */
  function built(hx,hxPart){
    var ys=hx?Object.keys(hx.built||{}).sort():[];
    if(!ys.length)return;
    var sum=function(q){var t=0;for(var k in (q||{}))t+=+q[k]||0;return t;};
    var mb=Math.max.apply(null,ys.map(function(y){return +hx.built[y]||0;}))||1,ml=Math.max.apply(null,ys.map(function(y){return +(hx.lost||{})[y]||0;})),UP=92,DN=Math.max(6,Math.round(UP*ml/mb));
    var cols=ys.map(function(y){
      var b=+hx.built[y]||0,l=+(hx.lost||{})[y]||0;
      return '<div'+(y===hxPart?' class="part"':'')+' title="'+y+': '+fmt(b)+' built, '+fmt(l)+' lost"><div class="up" style="height:'+UP+'px"><i style="height:'+(b?Math.max(1,b/mb*UP):0).toFixed(1)+'px"></i></div><div class="dn" style="height:'+DN+'px"><i style="height:'+(l?Math.max(1,l/mb*UP):0).toFixed(1)+'px"></i></div></div>';
    }).join('');
    eB.innerHTML='<div class="card pad dash"><div class="eyebrow">Homes built and lost</div>'+
      '<div class="trio"><div><b>'+fmt(sum(hx.built))+'</b><span>Built, '+ys[0]+' to '+ys[ys.length-1]+'</span></div><div><b>'+fmt(sum(hx.lost))+'</b><span>Lost, '+ys[0]+' to '+ys[ys.length-1]+'</span></div>'+
      (hx.under!=null?'<div><b>'+fmt(hx.under)+'</b><span>Being built now</span></div>':'<div></div>')+'</div>'+
      '<div class="hc">'+cols+'</div><div class="yl"><span>'+ys[0]+'</span><span>'+ys[Math.floor((ys.length-1)/2)]+'</span><span>'+ys[ys.length-1]+'</span></div>'+
      '<div class="lg"><span><em style="background:var(--blue)"></em>Built</span><span><em style="background:#cc3340"></em>Lost</span>'+(hxPart&&ys.indexOf(hxPart)>=0?'<span>'+hxPart+' is the year so far</span>':'')+'</div>'+
      (function(){
        var k=(hx.lu||[]).filter(function(r){return r[1]>0;}).map(function(r){return [r[0],r[1]];}).sort(function(a,b){return b[1]-a[1];});if(!k.length)return '';
        var tot=k.reduce(function(t,r){return t+r[1];},0),main=k.filter(function(r){return r[1]/tot>=0.02;}),minor=k.filter(function(r){return r[1]/tot<0.02;});
        var parts=main.map(function(r,i){return [r[0]==='00'?'No use on record':r[0],r[1],PAL[i]];});if(minor.length)parts.push(['Every other kind of lot',minor.reduce(function(t,r){return t+r[1];},0),PAL[10]]);
        return '<div class="pies one">'+pie('Homes by kind of building',parts,function(r){return fmt(r[1]);},fmt(tot),'homes','Counted lot by lot from the City’s tax lot record (PLUTO), so the total differs from the Census estimate above.')+'</div>';
      })()+
      '<div class="src">NYC Department of City Planning, Housing Database and PLUTO. <a href="'+(o.homes||'/'+esc(D.profile)+'.html#sec-homes')+'">Year by year, and each historic district &rsaquo;</a></div></div>';
  }
  if(o.hx!==undefined)built(o.hx,String(o.part||''));
  else jget('/data/dashboards/_housing.json').then(function(H){built(H&&H.d&&H.d['cb-'+cd],String((H&&H.partial_year)||''));});

  /* 311: what the district reports, by kind, with a switch between the year so far and the last full year, and every year's total */
  Promise.all([jget('/33159by5-rank.json?_='+hour),jget('/33159by5-cats.json?_='+hour)]).then(function(x){
    var R=x[0],C=x[1];if(!R||!C||!R.years||!C.years)return;
    var key=('0'+(+cd%100)).slice(-2)+' '+BORO,by=+String(R.built||'').slice(0,4),years=Object.keys(R.years).sort().filter(function(y){return R.years[y][key]!=null&&C.years[y]&&C.years[y][key];});
    var full=years.filter(function(y){return !by||+y<by;}),part=years.filter(function(y){return full.indexOf(y)<0;});if(!years.length)return;
    var asOf=R.built?new Date(R.built+'T12:00:00').toLocaleDateString('en-US',{month:'long',day:'numeric'}):'';
    var link='';(D.tiles||[]).forEach(function(g){g[2].forEach(function(t){if(t[0]==='311')link=t[2];});});
    var mx=Math.max.apply(null,years.map(function(y){return R.years[y][key];}))||1;
    /* the year so far leads once half the year is in; before that the last full year does */
    var cur=part.length&&+String(R.built).slice(5,7)>=7?part[0]:(full[full.length-1]||years[years.length-1]);
    function show311(Y){
      var tot=R.years[Y][key],cats=C.years[Y][key],isPart=part.indexOf(Y)>=0;
      var rows=Object.keys(cats).filter(function(k){return k.charAt(0)!=='_';}).map(function(k){return [CATL[k]||k,cats[k],CATC[k]||'#a8a49c'];}).sort(function(a,b){return b[1]-a[1];});
      var all=Object.keys(R.years[Y]).map(function(k){return R.years[Y][k];}).sort(function(a,b){return b-a;}),place=all.indexOf(tot)+1;
      var pctOf=function(n){var p=n/tot*100;return (p<10?p.toFixed(1):Math.round(p))+'%';};
      var opts=(part.length?[part[0]]:[]).concat(full.length?[full[full.length-1]]:[]);
      e3.innerHTML='<div class="eyebrow">311 in '+esc(code)+'</div>'+
        (opts.length>1?'<div class="seg yrsw">'+opts.map(function(y){return '<button type="button" data-y="'+y+'"'+(y===Y?' class="on"':'')+'>'+y+(part.indexOf(y)>=0?' so far':'')+'</button>';}).join('')+'</div>':'')+
        '<div class="big"><b>'+fmt(tot)+'</b><span>reports to 311 in '+Y+(isPart?' so far'+(asOf?', counted '+esc(asOf):''):'')+'</span></div>'+
        '<div class="sub2">'+(place?'<b>'+ord(place)+'</b> most of the city’s '+all.length+' community districts'+(isPart?' so far this year.':'.'):'')+(cats._t?' The most common: <b>'+esc(cats._t)+'</b>, '+fmt(cats._tn)+'.':'')+'</div>'+
        '<div class="pies one">'+'<div class="pie">'+ring(rows,pctOf(rows[0][1]),rows[0][0].split(' ')[0].toLowerCase())+'<ul class="rl">'+rows.map(function(r){return '<li><em style="background:'+r[2]+'"></em><span>'+esc(r[0])+'</span><b>'+fmt(r[1])+'</b><small>'+pctOf(r[1])+'</small></li>';}).join('')+'</ul></div></div>'+
        '<div class="h4">Reports a year, '+years[0]+' to '+years[years.length-1]+'</div>'+
        '<div class="yrs">'+years.map(function(y){var v=R.years[y][key];return '<i class="'+(full.indexOf(y)<0?'part':'')+(y===Y?' sel':'')+'" style="height:'+Math.max(3,v/mx*100).toFixed(1)+'%" title="'+y+': '+fmt(v)+'"></i>';}).join('')+'</div>'+
        '<div class="yl"><span>'+years[0]+'</span><span>'+years[Math.floor((years.length-1)/2)]+'</span><span>'+years[years.length-1]+'</span></div>'+
        (part.length?'<div class="sub2">'+part[0]+' is the year so far'+(asOf?', counted '+esc(asOf):'')+': <b>'+fmt(R.years[part[0]][key])+'</b>.'+(full.length?' All of '+full[full.length-1]+': <b>'+fmt(R.years[full[full.length-1]][key])+'</b>.':'')+'</div>':'')+
        '<div class="src">NYC Open Data, 311 Service Requests. Updated daily.'+(link?' <a href="'+link.replace('{FROM}',Y).replace('{TO}',Y)+'">The full 311 breakdown &rsaquo;</a>':'')+'</div>';
      Array.prototype.forEach.call(e3.querySelectorAll('.yrsw button'),function(b){b.addEventListener('click',function(){show311(b.getAttribute('data-y'));});});
    }
    show311(cur);e3.hidden=false;
  });
}

/* ---------- crashes in the district ---------- */
/* The Crashes card, the same on a board's profile and on its own page: this year so far and all of last year, from the
   district's crash file (scripts/board_crashes.py, NYPD crash reports on NYC Open Data, rebuilt daily). el is the card
   to fill; the page's own unless given. */
var CRSQ=[[0,'#fde7d3','1 to 3 injured'],[4,'#f8b98a','4 to 9'],[10,'#f4893f','10 to 19'],[20,'#d9661c','20 to 39'],[40,'#7a2e05','40 or more']];
function crashYear(c){if(!c||!c.years)return null;var k=Object.keys(c.years).sort().reverse()[0];if(!k)return null;var y=c.years[k];y.y=k;return y;}
function longDay(iso,year){return new Date(iso+'T12:00:00').toLocaleDateString('en-US',year?{month:'long',day:'numeric',year:'numeric'}:{month:'long',day:'numeric'});}
function clock(t){var m=/^(\d{1,2}):(\d{2})/.exec(t||'');if(!m)return esc(t||'');var h=+m[1];return (h%12||12)+':'+m[2]+' '+(h<12?'AM':'PM');}
function crashes(D,el){
  el=el||$('crash');if(!D||!D.cd||!el)return;
  var code=D.label,cd=String(D.cd),hour=Math.floor(Date.now()/3600000);
  jget('/data/boardmap/crash-'+cd+'.json?_='+hour).then(function(c){
    if(!c||!c.years)return;
    var ys=Object.keys(c.years).sort().reverse();if(!ys.length)return;
    function show(Y){
      var y=c.years[Y],part=!!y.part,MON=['J','F','M','A','M','J','J','A','S','O','N','D'],lastM=+y.to.slice(5,7);
      var who=[['People in vehicles',y.veh,PAL[0]],['Pedestrians',y.ped,PAL[4]],['Cyclists',y.cyc,PAL[2]],['Others',y.other,PAL[10]]];
      var inj=who.filter(function(x){return x[1][0]>0;}).map(function(x){return [x[0],x[1][0],x[2]];}).sort(function(a,b){return b[1]-a[1];});
      var pctOf=function(n){var p=y.injured?n/y.injured*100:0;return (p<10?p.toFixed(1):Math.round(p))+'%';};
      var mx=Math.max.apply(null,y.months)||1;
      var dead=(c.deaths&&c.deaths[Y])||[];
      var h='<div class="eyebrow">Crashes in '+esc(code)+'</div>'+
        (ys.length>1?'<div class="seg yrsw">'+ys.map(function(k){return '<button type="button" data-y="'+k+'"'+(k===Y?' class="on"':'')+'>'+k+(c.years[k].part?' so far':'')+'</button>';}).join('')+'</div>':'')+
        '<div class="trio"><div><b>'+fmt(y.crashes)+'</b><span>Crashes</span></div><div><b>'+fmt(y.injured)+'</b><span>People injured</span></div><div><b>'+fmt(y.killed)+'</b><span>People killed</span></div></div>'+
        '<div class="sub2">'+(part?'January 1 to '+longDay(y.to)+'. ':'')+'<b>'+ord(y.rank)+'</b> most people injured of the city&rsquo;s '+y.of+' community districts'+(part?' so far this year.':' in '+Y+'.')+'</div>';
      if(inj.length)h+='<div class="pies one"><div class="pie"><h4>People injured, by how they were traveling</h4>'+ring(inj,fmt(y.injured),'injured')+
        '<ul class="rl">'+inj.map(function(r){return '<li><em style="background:'+r[2]+'"></em><span>'+esc(r[0])+'</span><b>'+fmt(r[1])+'</b><small>'+pctOf(r[1])+'</small></li>';}).join('')+'</ul></div></div>';
      h+='<div class="h4">People injured each month</div><div class="yrs">'+y.months.map(function(v,i){
        var past=!part||i<lastM;return '<i class="'+(part&&i===lastM-1?'part':'')+'" style="height:'+(past?Math.max(3,v/mx*100).toFixed(1):0)+'%'+(past?'':';min-height:0')+'" title="'+MON[i]+': '+fmt(v)+'"></i>';}).join('')+'</div>'+
        '<div class="ml">'+MON.map(function(m){return '<span>'+m+'</span>';}).join('')+'</div>'+
        (part?'<div class="sub2">'+longDay(y.to).split(' ')[0]+' is counted through '+longDay(y.to)+'.</div>':'');
      if(y.killed){
        h+='<div class="h4">People killed: '+fmt(y.killed)+'</div>'+dead.map(function(d){
          return '<div class="kl"><b>'+esc(d[4])+'</b><span>'+esc(d[2])+(d[3]?' &middot; '+clock(d[3]):'')+'</span><small>'+(d[7]?esc(d[7])+' killed':d[5]+' killed')+(d[6]?' &middot; '+d[6]+' injured':'')+'</small></div>';}).join('');
      }
      if(y.causes&&y.causes.length)h+='<div class="h4">What police recorded as the cause, most often</div><ul class="rl">'+y.causes.map(function(r){return '<li><span>'+esc(r[0])+'</span><b>'+fmt(r[1])+'</b></li>';}).join('')+'</ul>'+
        '<div class="sub2">Police recorded a cause for '+fmt(y.with_cause)+' of the '+fmt(y.crashes)+' crashes.</div>';
      h+='<div class="src">NYPD Motor Vehicle Collisions, NYC Open Data, '+(part?'January 1 to '+longDay(y.to,true):Y)+'. A crash is counted in the district where it happened. Of the city&rsquo;s '+fmt(y.citywide)+' crashes, '+fmt(y.nolocation)+' have no location on record'+(y.outside?' and '+fmt(y.outside)+' happened outside the 59 districts (parks, airports, bridges and water)':'')+'; those are in no district&rsquo;s count. Updated daily. '+
        ($('pills')&&part?'<a href="#" data-crashmap>See them on the map &rsaquo;</a> ':'')+
        '<a href="https://crashcount.nyc/community-board/'+cd+'/?source=bkcb6.app" target="_blank" rel="noopener">'+esc(code)+' on CrashCount &rsaquo;</a></div>';
      el.innerHTML=h;
      Array.prototype.forEach.call(el.querySelectorAll('.yrsw button'),function(b){b.addEventListener('click',function(){show(b.getAttribute('data-y'));});});
      var go=el.querySelector('[data-crashmap]');
      if(go)go.addEventListener('click',function(e){
        e.preventDefault();
        var b=$('pills')&&$('pills').querySelector('[data-l="crashes"]');
        if(b&&!b.classList.contains('on'))b.click();
        if($('map'))$('map').scrollIntoView({behavior:'smooth',block:'center'});
      });
    }
    show(ys[0]);el.hidden=false;
  });
}

/* ---------- every tool for the district ---------- */
/* The tools, one row per subject, folded the way the app's Home folds its hubs: the row says what is inside, a tap
   opens its links, and opening one closes the one that was open. */
function groups(D){
  var now=new Date(),TO=now.getFullYear(),FROM=TO-(now.getMonth()<2?1:0);
  var h='<div class="card folds">';
  D.tiles.forEach(function(g,i){
    var logo=String(g[1]||'').replace(/^\/assets\/agency-logos\/(dcp|hpd|311|dpr|nyc-dot|boe)\.png$/,'/assets/boardfront/logos/$1.png');   /* the square of the same logo */
    if(g[2].length===1){   /* a subject with one page is that page's own row: nothing to open */
      var o=g[2][0];
      h+='<div class="fold"><a class="fh" href="'+o[2].replace('{FROM}',FROM).replace('{TO}',TO)+'"><img src="'+esc(logo)+'" alt=""><span class="ft"><b>'+esc(o[0])+'</b>'+(o[1]?'<small>'+esc(o[1])+'</small>':'')+'</span><i class="go">&rsaquo;</i></a></div>';
      return;
    }
    h+='<div class="fold"><button type="button" class="fh" aria-expanded="false" aria-controls="'+PRE+'fold'+i+'"><img src="'+esc(logo)+'" alt="">'
      +'<span class="ft"><b>'+esc(g[0])+'</b><small>'+esc(g[2].map(function(t){return t[0];}).join(', '))+'</small></span><i class="chev"></i></button>'
      +'<div class="fb" id="'+PRE+'fold'+i+'"><div class="fbi">';
    g[2].forEach(function(t){h+='<a class="fl" href="'+t[2].replace('{FROM}',FROM).replace('{TO}',TO)+'"><span><b>'+esc(t[0])+'</b>'+(t[1]?'<small>'+esc(t[1])+'</small>':'')+'</span><i>&rsaquo;</i></a>';});
    h+='</div></div></div>';
  });
  h+='</div>';
  var box=$('groups');box.innerHTML=h;
  Array.prototype.forEach.call(box.querySelectorAll('button.fh'),function(btn){btn.addEventListener('click',function(){
    var f=btn.parentNode,open=!f.classList.contains('open');
    Array.prototype.forEach.call(box.querySelectorAll('.fold.open'),function(o){o.classList.remove('open');o.firstChild.setAttribute('aria-expanded','false');});
    if(open){f.classList.add('open');btn.setAttribute('aria-expanded','true');}
  });});
}

/* ---------- the map ---------- */
function mapcard(D){
  var T=D.theme,LBL=esc(D.label);
  map=L.map($('map'),{zoomControl:false,scrollWheelZoom:false,attributionControl:true,zoomSnap:.25});
  map.fitBounds(D.bounds,{padding:[8,8]});
  L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png?key=cb1_2hyw_1_9cda1572a3817275ed412c0e',{subdomains:'abcd',maxZoom:20,attribution:'&copy; OpenStreetMap &copy; CARTO'}).addTo(map);
  L.control.zoom({position:'topright'}).addTo(map);
  map.on('click',function(){map.scrollWheelZoom.enable();});
  function zcls(){$('map').classList.toggle('zlow',map.getZoom()<14.5);}
  map.on('zoomend',zcls);zcls();

  function zColor(z){z=String(z||'').toUpperCase();if(/^R/.test(z))return'#f5a55a';if(/^C/.test(z))return'#2f6fe0';if(/^M/.test(z))return'#9b5de5';if(/PARK/.test(z))return'#7cc47c';return'#b8bec6';}
  function zLabel(z){z=String(z||'').toUpperCase();if(/^R/.test(z))return'Residential';if(/^C/.test(z))return'Commercial';if(/^M/.test(z))return'Manufacturing';if(/PARK/.test(z))return'Park';return'Other';}
  function feat(g,p){return {type:'Feature',properties:p||{},geometry:g};}
  var LY={};

  LY.zoning=L.geoJSON({type:'FeatureCollection',features:D.zoning.map(function(z){return feat(z.g,{z:z.z});})},{
    style:function(f){var c=zColor(f.properties.z);return{color:c,weight:1,opacity:.75,fillColor:c,fillOpacity:.3};},
    onEachFeature:function(f,l){var z=f.properties.z;l.bindTooltip(/PARK/i.test(z)?'Park':esc(z)+' · '+zLabel(z)+' zoning',{sticky:true});}
  });

  LY.parks=L.featureGroup();
  D.parks.forEach(function(p){
    var g={type:'MultiPolygon',coordinates:p.r.map(function(r){return [r];})};
    var tip='<b>'+esc(p.n)+'</b><br>'+esc(p.t)+(p.ac?' · '+(+p.ac).toFixed(+p.ac<10?1:0)+' acres':'');
    L.geoJSON(feat(g),{style:{color:'#1d6b33',weight:1.5,fillColor:'#3fa35a',fillOpacity:.45},onEachFeature:function(f,l){l.bindTooltip(tip,{sticky:true});}}).addTo(LY.parks);
  });

  var RC=D.routes||{};
  function bullet(r){var c=RC[r]||{c:'#555',t:'#fff'};return '<b style="background:'+c.c+';color:'+c.t+'">'+esc(r)+'</b>';}
  LY.subway=L.featureGroup();
  D.subway.forEach(function(s){
    var w=s.r.reduce(function(a,r){return a+(r.length>1?31:21);},0);
    var m=L.marker(s.ll,{icon:L.divIcon({className:'',html:'<div class="sub">'+s.r.map(bullet).join('')+'</div>',iconSize:[w,19],iconAnchor:[w/2,9]})});
    m.bindTooltip('<b>'+esc(s.n)+'</b><br>'+(s.r.length===1&&s.r[0]==='SIR'?'Staten Island Railway':esc(s.r.join(' '))+' train'+(s.r.length>1?'s':'')));
    m.addTo(LY.subway);
  });

  LY.schools=L.featureGroup();
  D.schools.forEach(function(s){
    var m=L.marker(s.ll,{icon:L.divIcon({className:'',html:'<div class="sch" style="background-image:url('+s.logo+')"></div>',iconSize:[26,26],iconAnchor:[13,13]})});
    m.bindTooltip('<b>'+esc(s.n)+'</b>');
    m.addTo(LY.schools);
  });

  LY.historic=L.featureGroup();
  D.historic.forEach(function(x){
    var tip='<b>'+esc(x.n)+'</b>'+(x.y?'<br>Designated '+x.y:'');
    L.geoJSON(feat(x.g),{style:{color:'#8e4424',weight:2,dashArray:'5 4',fillColor:'#8e4424',fillOpacity:.14},onEachFeature:function(f,l){l.bindTooltip(tip,{sticky:true});}}).addTo(LY.historic);
  });

  var BK={I:['Protected bike lane or path',{color:'#0a8f8f',weight:4,opacity:.95}],II:['Bike lane',{color:'#0a8f8f',weight:2.5,opacity:.95}],III:['Shared lane',{color:'#0a8f8f',weight:2.5,opacity:.95,dashArray:'6 5'}],L:['Link between routes',{color:'#0a8f8f',weight:1.5,opacity:.9,dashArray:'2 4'}]};
  function tc(s){return String(s).toLowerCase().replace(/\b[a-z]/g,function(c){return c.toUpperCase();});}
  LY.bike=L.featureGroup();
  D.bike.forEach(function(x){
    var k=BK[x[0]]||BK.II;
    var tip='<b>'+esc(tc(x[1]))+'</b><br>'+k[0];
    L.geoJSON(feat({type:'MultiLineString',coordinates:x[2]}),{style:k[1],onEachFeature:function(f,l){l.bindTooltip(tip,{sticky:true});}}).addTo(LY.bike);
  });

  /* ---- The map follows the app's Home map: the district's outline, the board's logo at its office, then topic pills.
     One topic shows at a time, so a tap swaps what the map draws and the key under it. The district pills
     (Council, Assembly, State Senate, Congress) sit under the topics and switch on and off on their own. ---- */
  /* the outline is the board's accent color, as on the app's map, unless that color is too pale to read on a map */
  function lum(h){h=String(h||'').replace('#','');if(h.length===3)h=h.replace(/./g,'$&$&');var n=parseInt(h,16);if(h.length!==6||isNaN(n))return 1;return (.2126*(n>>16&255)+.7152*(n>>8&255)+.0722*(n&255))/255;}
  var EDGE=T.accent&&lum(T.accent)<.62?T.accent:T.deep,CDN=String(D.cd||'');
  if(CDN){   /* each board's own files; a page can name others */
    D.more=D.more||'/data/boardmap/cb-'+CDN+'.json';D.trash=D.trash||'/data/boardmap/trash-'+CDN+'.json';D.crash=D.crash||'/data/boardmap/crash-'+CDN+'.json';
    D.thingsUrl=D.thingsUrl||'/data/recreation/cb-'+CDN+'.json';
  }
  /* a page laid out before the map took this shape (key over the map, one row of pills) is put in the same order:
     map, what it shows, key, topic pills and district pills in one run, things to do */
  (function(){
    var p=$('pills'),foot=p&&p.parentNode;if(!foot||$('mnote'))return;
    var key=$('key'),eb=key&&key.previousElementSibling,note=document.createElement('p');
    note.className='mnote';note.id=PRE+'mnote';foot.insertBefore(note,foot.firstChild);
    var wrap=document.createElement('div');wrap.className='pills';foot.insertBefore(wrap,p);
    if(key){if(eb&&/eyebrow/.test(eb.className)){eb.style.marginTop='';foot.insertBefore(eb,wrap);}foot.insertBefore(key,wrap);}
    p.className='pgrp';wrap.appendChild(p);
    var d=document.createElement('span');d.className='pgrp';d.id=PRE+'dpills';wrap.appendChild(d);
    var ac=document.createElement('div');ac.className='acts';ac.id=PRE+'acts';foot.appendChild(ac);
  })();
  var line=L.geoJSON(feat(D.boundary),{style:{color:EDGE,weight:5,fill:false},interactive:false}).addTo(map);
  var ctr=line.getBounds().getCenter(),lbl=null;
  /* the board's own logo marks its office, as on the app's map; until the office is known the district's name stands in */
  function officePin(o){
    if(!o||!D.logo)return;
    if(lbl){map.removeLayer(lbl);lbl=null;}
    L.marker(o,{zIndexOffset:2000,icon:L.divIcon({className:'',html:'<div class="cbpin" style="background-image:url('+D.logo+')"></div>',iconSize:[44,44],iconAnchor:[22,22]})}).bindTooltip('<b>'+esc(D.board&&D.board.name||D.label)+'</b><br>Board office'+(D.board&&D.board.office&&D.board.office.addr?'<br>'+esc(D.board.office.addr):'')).addTo(map);
  }
  if(D.office)officePin(D.office);
  else{
    lbl=L.marker([ctr.lat,ctr.lng],{interactive:false,zIndexOffset:2000,icon:L.divIcon({className:'',html:'<div class="cdlbl">'+LBL+'</div>',iconSize:[110,24],iconAnchor:[55,12]})}).addTo(map);
    if(CDN)fetch('/app/data/civic/board-offices.json').then(function(r){return r.json();}).then(function(j){officePin(j&&j.boards&&j.boards[CDN]);}).catch(function(){});
  }
  var parkLabels=L.featureGroup();
  (D.park_labels||[]).forEach(function(p){
    L.marker(p[1],{interactive:false,icon:L.divIcon({className:'',html:'<div class="pklbl">'+esc(p[0])+'</div>',iconSize:[160,14],iconAnchor:[80,7]})}).addTo(parkLabels);
  });
  var railOnly=D.subway.length&&D.subway.every(function(s){return s.r.length===1&&s.r[0]==='SIR';});

  /* the rest of a board's layers (sanitation, poll sites, buses, libraries, precincts, firehouses, districts) are one
     file, fetched the first time a topic that needs it is tapped */
  var MORE=null,GOT={},ASK={};
  function file(k){var u=k==='trash'?D.trash:k==='crash'?D.crash:D.more;if(!u)return Promise.resolve(null);return ASK[k]||(ASK[k]=fetch(u).then(function(r){return r.ok?r.json():null;}).then(function(m){GOT[k]=m||{};if(k==='more')MORE=m;return m;}).catch(function(){GOT[k]={};return null;}));}
  function more(){return file('more');}
  function mpin(ll,cls,inner,tip,size,style){size=size||28;var m=L.marker(ll,{icon:L.divIcon({className:'',html:'<div class="'+cls+'"'+(style?' style="'+style+'"':'')+'>'+(inner||'')+'</div>',iconSize:[size,size],iconAnchor:[size/2,size/2]})});if(tip)m.bindTooltip(tip);return m;}
  function word(ll,cls,text){return L.marker(ll,{interactive:false,icon:L.divIcon({className:'',html:'<div class="'+cls+'">'+text+'</div>',iconSize:[150,16],iconAnchor:[75,8]})});}
  var G='<svg viewBox="0 0 24 24" aria-hidden="true">',LU=[['#F2C94C','One and two family homes'],['#F2994A','Multifamily walk-up'],['#EB5757','Multifamily elevator'],['#BB6BD9','Mixed residential and commercial'],['#2F80ED','Commercial and office'],['#9B51E0','Industrial and manufacturing'],['#6B7280','Transportation and utility'],['#56CCF2','Public facilities and institutions'],['#27AE60','Open space and recreation'],['#A0A0A0','Parking'],['#D9D9D9','Vacant land']];
  var DAYCOL={'Mon Thu':'#1C804F','Tue Fri':'#0f7ac2','Wed Sat':'#b7791f','Mon Wed Fri':'#7340b2','Tue Thu Sat':'#d4380d'};
  var byColor=[],seenC={};
  Object.keys(RC).forEach(function(r){var c=RC[r].c;if(seenC[c]==null){seenC[c]=byColor.length;byColor.push([c,[]]);}byColor[seenC[c]][1].push(r);});
  var hasB={};D.bike.forEach(function(x){hasB[x[0]]=1;});
  var KEYS={
    zoning:'<span><i style="background:#f5a55a"></i>Residential zoning</span><span><i style="background:#2f6fe0"></i>Commercial zoning</span><span><i style="background:#9b5de5"></i>Manufacturing zoning</span>',
    parksOnly:'<span><i style="background:#3fa35a;border:1.5px solid #1d6b33"></i>Parks, playgrounds and gardens</span>',
    subway:byColor.map(function(g){return '<span><i class="rt" style="background:'+g[0]+'"></i>'+(g[1].length===1&&g[1][0]==='SIR'?'Staten Island Railway':esc(g[1].join(' ')))+'</span>';}).join(''),
    bike:(hasB.I?'<span><i class="ln" style="background:#0a8f8f"></i>Protected bike lane or path</span>':'')+(hasB.II?'<span><i class="ln" style="background:#0a8f8f;height:2.5px"></i>Bike lane</span>':'')+(hasB.III?'<span><i class="dash"></i>Shared lane</span>':'')
  };
  var TOPICS=[
    {id:'landuse',label:'Land use',c:'#8C5933',g:G+'<g fill="currentColor" stroke="none"><rect x="4" y="4" width="4.4" height="4.4" rx="1"/><rect x="9.8" y="4" width="4.4" height="4.4" rx="1"/><rect x="15.6" y="4" width="4.4" height="4.4" rx="1"/><rect x="4" y="9.8" width="4.4" height="4.4" rx="1"/><rect x="9.8" y="9.8" width="4.4" height="4.4" rx="1"/><rect x="15.6" y="9.8" width="4.4" height="4.4" rx="1"/><rect x="4" y="15.6" width="4.4" height="4.4" rx="1"/><rect x="9.8" y="15.6" width="4.4" height="4.4" rx="1"/><rect x="15.6" y="15.6" width="4.4" height="4.4" rx="1"/></g></svg>',
      note:'What each lot is used for.'+(D.historic.length?' Dashed lines are historic districts.':''),
      key:function(){return LU.map(function(x){return '<span><i style="background:'+x[0]+'"></i>'+x[1]+'</span>';}).join('')+(D.historic.length?'<span><i class="hd"></i>Historic district</span>':'');},
      build:function(){
        var g=L.featureGroup();
        /* the tiles on file stop at zoom 15. Closer in, each tile is cut from the zoom 15 tile above it, so the colors
           stay on the map down to a single lot; the tile above is fetched once and the layer drawn again when it lands */
        var U='/app/data/civic/lotstiles/landuse/',up={},again=null,lay;
        var Tiles=L.GridLayer.extend({createTile:function(c){
          if(c.z<=15){var i=document.createElement('img');i.alt='';i.src=U+c.z+'/'+c.x+'/'+c.y+'.png';return i;}
          if(c.z>20)return document.createElement('div');
          var d=c.z-15,n=1<<d,px=c.x>>d,py=c.y>>d,k=px+'/'+py,im=up[k];
          if(im&&im.ok){var cv=document.createElement('canvas');cv.width=cv.height=256;var x=cv.getContext('2d'),w=256/n;x.imageSmoothingEnabled=false;x.drawImage(im,(c.x-px*n)*w,(c.y-py*n)*w,w,w,0,0,256,256);return cv;}
          if(!im){im=up[k]=new Image();im.onload=function(){im.ok=1;clearTimeout(again);again=setTimeout(function(){if(CUR==='landuse'&&lay.redraw)lay.redraw();},180);};im.src=U+'15/'+k+'.png';}
          return document.createElement('div');
        }});
        lay=new Tiles({minZoom:8,opacity:.9});lay.addTo(g);
        /* the tiles cover the whole city: everything outside the district is washed out so only the district reads */
        var b=D.bounds,box=[[b[0][1]-.6,b[0][0]-.5],[b[1][1]+.6,b[0][0]-.5],[b[1][1]+.6,b[1][0]+.5],[b[0][1]-.6,b[1][0]+.5],[b[0][1]-.6,b[0][0]-.5]];
        var holes=(D.boundary.type==='Polygon'?[D.boundary.coordinates]:D.boundary.coordinates).map(function(p){return p[0];});
        L.geoJSON(feat({type:'Polygon',coordinates:[box].concat(holes)}),{style:{weight:0,opacity:0,fillColor:'#f3f1ea',fillOpacity:.86,fillRule:'evenodd'},interactive:false}).addTo(g);
        D.historic.forEach(function(x){
          var tip='<b>'+esc(x.n)+'</b>'+(x.y?'<br>Designated '+x.y:'');
          L.geoJSON(feat(x.g),{style:{color:'#8e4424',weight:2,dashArray:'5 4',fill:false},onEachFeature:function(f,l){l.bindTooltip(tip,{sticky:true});}}).addTo(g);
        });
        return g;
      }},
    {id:'zoning',label:'Zoning',c:'#7340B2',g:G+'<path d="M9 4 3.5 6v14L9 18l6 2 5.5-2V4L15 6z"/><path d="M9 4v14M15 6v14"/></svg>',
      note:'What can be built where. Tap an area for its zoning district.',
      key:function(){return KEYS.zoning;},build:function(){return LY.zoning;}},
    {id:'sanitation',label:'Sanitation',c:'#1C804F',file:'trash',g:G+'<path d="M4 7h16M9.5 7V4.5h5V7M6.5 7l1 13h9l1-13M10 11v6M14 11v6"/></svg>',
      /* collection days change from block to block, so each street is drawn in the color of its own trash days */
      note:function(){var t=GOT.trash;return 'Trash pickup days, block by block. Tap a street for its recycling and compost days.'+(t&&t.nodays?' '+t.nodays+' of '+t.blocks+' blocks have no days on file and are not drawn.':'');},
      key:function(){var t=GOT.trash;return ((t&&t.pat)||[]).map(function(p){return '<span><i class="ln" style="background:'+(DAYCOL[p.join(' ')]||'#6b7280')+'"></i>Trash '+esc(p.join(', '))+'</span>';}).join('');},
      build:function(){
        var g=L.featureGroup(),t=GOT.trash;
        ((t&&t.lines)||[]).forEach(function(x){
          var tip='<b>'+esc(x[1])+'</b><br>Trash: '+esc(t.pat[x[0]].join(', '))+(x[2]?'<br>Recycling: '+esc(x[2].split(' ').join(', ')):'')+(x[3]?'<br>Compost: '+esc(x[3].split(' ').join(', ')):'');
          L.polyline(x[4].map(function(c){return [c[1],c[0]];}),{color:DAYCOL[t.pat[x[0]].join(' ')]||'#6b7280',weight:4,opacity:.92}).bindTooltip(tip,{sticky:true}).addTo(g);
        });
        return g;
      }},
    {id:'voting',label:'Voting sites',c:'#06024D',file:'more',g:G+'<rect x="4" y="4" width="16" height="16" rx="3.5"/><path d="M8 12.2l2.8 2.8L16 9"/></svg>',
      note:'Where people in the district vote. Your own poll site depends on your address: confirm at vote.nyc.',
      key:function(){return '<span><i class="pv"></i>Election Day poll site</span>'+(MORE&&MORE.early&&MORE.early.length?'<span><i class="pv ev"></i>Early voting site</span>':'');},
      build:function(){
        var g=L.featureGroup(),tick=G+'<path d="M7 12.4l3.2 3.2L17 8.6"/></svg>';
        (MORE&&MORE.polls||[]).forEach(function(x){mpin([x[0],x[1]],'mpin pv',tick,'<b>'+esc(x[2])+'</b><br>'+esc(x[3])+'<br>Election Day poll site',24).addTo(g);});
        (MORE&&MORE.early||[]).forEach(function(x){mpin([x[0],x[1]],'mpin pv ev',tick,'<b>'+esc(x[2])+'</b><br>'+esc(x[3])+'<br>Early voting site',26).setZIndexOffset(500).addTo(g);});
        return g;
      }},
    {id:'around',label:'Getting around',c:'#0D5FC2',file:'more',g:G+'<rect x="6" y="3.5" width="12" height="13.5" rx="3"/><path d="M6 11h12M9.5 20.5l1-3.5M14.5 20.5l-1-3.5"/><g fill="currentColor" stroke="none"><circle cx="9.4" cy="14" r="1"/><circle cx="14.6" cy="14" r="1"/></g></svg>',
      note:(railOnly?'Staten Island Railway':'Subway')+' stations, local bus routes and bike lanes.',
      key:function(){return KEYS.subway+(MORE&&MORE.bus&&MORE.bus.length?'<span><i class="ln" style="background:#D98C1A"></i>Local bus route</span>':'')+KEYS.bike;},
      build:function(){
        var g=L.featureGroup();
        (MORE&&MORE.bus||[]).forEach(function(r){
          var tip='<b>'+esc(r[0])+'</b>'+(r[1]?'<br>'+esc(r[1]):'');
          L.geoJSON(feat({type:'MultiLineString',coordinates:r[2]}),{style:{color:'#D98C1A',weight:2.5,opacity:.85},onEachFeature:function(f,l){l.bindTooltip(tip,{sticky:true});}}).addTo(g);
        });
        LY.bike.addTo(g);LY.subway.addTo(g);
        return g;
      }},
    {id:'parks',label:'Parks and schools',c:'#2F9E57',file:'more',g:G+'<path d="M12 21v-6.5"/><path d="M12 3.8a4.6 4.6 0 0 0-4.6 4.3 3.7 3.7 0 0 0 .9 7.2h7.4a3.7 3.7 0 0 0 .9-7.2A4.6 4.6 0 0 0 12 3.8z"/></svg>',
      note:function(){return 'Parks, public schools and libraries.'+(ACTS.length?' Pick something to do below to see where.':'');},
      key:function(){return KEYS.parksOnly+(D.schools.length?'<span><img src="/assets/blocks/school-nycps.png" alt="">Public schools</span>':'')+(MORE&&MORE.libraries&&MORE.libraries.length?'<span><img src="/assets/map-icons/libraries.png" alt="">Libraries</span>':'')+actKey();},
      build:function(){
        var g=L.featureGroup();
        LY.parks.addTo(g);parkLabels.addTo(g);LY.schools.addTo(g);
        var LOGO={BPL:'/assets/agency-logos/bpl.png',NYPL:'/site-icons/agencies/nypl.png',QPL:'/site-icons/agencies/qpl.png'};
        (MORE&&MORE.libraries||[]).forEach(function(x){mpin([x[0],x[1]],'sch','','<b>'+esc(x[2])+'</b>'+(x[4]?'<br>'+esc(x[4]):''),26,'background-image:url('+(LOGO[x[3]]||'/assets/map-icons/libraries.png')+')').addTo(g);});
        return g;
      }},
    {id:'safety',label:'Safety',c:'#CC3340',file:'more',g:G+'<path d="M12 3.2l7 2.8v5.2c0 4.6-2.9 7.8-7 9.6-4.1-1.8-7-5-7-9.6V6z"/></svg>',
      note:'Police precincts and firehouses.',
      key:function(){return '<span><i style="background:rgba(204,51,64,.14);border:2px solid #CC3340"></i>Police precinct</span>'+(MORE&&MORE.firehouses&&MORE.firehouses.length?'<span><img src="/assets/map-icons/fdny-shield.png" alt="">Firehouse</span>':'');},
      build:function(){
        var g=L.featureGroup();
        (MORE&&MORE.precincts||[]).forEach(function(x){
          L.geoJSON(feat(x.g),{style:{color:'#CC3340',weight:2.5,fillColor:'#CC3340',fillOpacity:.08},onEachFeature:function(f,l){l.bindTooltip('<b>'+esc(x.l)+'</b>',{sticky:true});}}).addTo(g);
          word(x.c,'maplbl','<b style="color:#a11d2b">'+esc(x.l)+'</b>').addTo(g);
        });
        (MORE&&MORE.firehouses||[]).forEach(function(x){
          mpin([x[0],x[1]],'sch','','<b>'+esc(x[2])+'</b>'+(x[3]?'<br>'+esc(x[3]):''),26,'background-image:url(/assets/map-icons/fdny-shield.png)').addTo(g);
        });
        return g;
      }},
    /* this year's crashes with someone hurt, in squares of about 400 meters, and a red dot where someone was killed:
       the squares and colors of the apps' crash map, from the same NYPD crash reports CrashCount counts */
    {id:'crashes',label:'Crashes',c:'#B4231F',file:'crash',g:G+'<path d="M12 3.6l9 15.9H3z"/><path d="M12 10v4.2"/><path d="M12 17v.3"/></svg>',
      note:function(){var y=crashYear(GOT.crash);return y?'Crashes with someone hurt, January 1 to '+longDay(y.to)+'. Tap a square or a red dot.':'Crashes with someone hurt this year.';},
      key:function(){return CRSQ.map(function(x){return '<span><i style="background:'+x[1]+'"></i>'+x[2]+'</span>';}).join('')+'<span><i style="background:#d62828;border-radius:50%"></i>Someone was killed</span>';},
      build:function(){
        var g=L.featureGroup(),c=GOT.crash||{},y=crashYear(c),w=.0025,h=.0018;
        (c.squares||[]).forEach(function(q){
          var col=CRSQ[0][1];CRSQ.forEach(function(x){if(q[3]>=x[0])col=x[1];});
          L.geoJSON(feat({type:'Polygon',coordinates:[[[q[0]-w,q[1]-h],[q[0]+w,q[1]-h],[q[0]+w,q[1]+h],[q[0]-w,q[1]+h],[q[0]-w,q[1]-h]]]}),{style:{color:'#fff',weight:.6,fillColor:col,fillOpacity:.75},
            onEachFeature:function(f,l){l.bindTooltip('<b>'+q[2]+' crash'+(q[2]===1?'':'es')+' with someone hurt</b><br>'+q[3]+' injured'+(q[4]?' &middot; '+q[4]+' killed':'')+'<br>In a square of about 400 meters',{sticky:true});}}).addTo(g);
        });
        ((y&&c.deaths&&c.deaths[y.y])||[]).forEach(function(d){
          mpin([d[1],d[0]],'crdot','','<b>'+esc(d[4])+'</b><br>'+esc(d[2])+(d[3]?' &middot; '+clock(d[3]):'')+'<br>'+d[5]+' killed'+(d[6]?' &middot; '+d[6]+' injured':'')+(d[7]?'<br>'+esc(d[7]):''),16).addTo(g);
        });
        return g;
      }}
  ].filter(function(t){
    if(t.file==='crash')return !!D.crash;
    if(t.id==='zoning')return D.zoning.length;
    if(t.file==='trash')return !!D.trash;
    if(t.file&&!D.more)return t.id==='around'?(D.subway.length||D.bike.length):t.id==='parks'?(D.parks.length||D.schools.length):false;
    return true;
  });

  /* things to do in the parks: chips under the pills while Parks and schools is showing; nothing is on the map until one is tapped */
  var ACTS=(D.things&&D.things.acts)||[],ASEL={},actLayer=L.featureGroup(),askedActs=!!D.things;
  function actKey(){return ACTS.filter(function(a){return ASEL[a.k];}).map(function(a){return '<span><i class="ak" style="background:'+a.c+'">'+a.i+'</i>'+esc(a.l)+'</span>';}).join('');}
  function drawActs(){
    actLayer.clearLayers();
    ACTS.forEach(function(a){if(!ASEL[a.k])return;a.p.forEach(function(x){
      mpin([x[0],x[1]],'actm',a.i+(x[3]>1?'<b>'+x[3]+'</b>':''),'<b>'+esc(x[2])+'</b><br>'+esc(a.l)+(x[3]>1?' · '+x[3]:''),30,'background:'+a.c).addTo(actLayer);
    });});
  }

  /* the district pills */
  var DKIND=[
    {id:'council',label:'City Council',c:'#ED6B1A',img:'/app/data/civic/orgs/logos/nyccouncil.png',tag:function(n){return 'Council '+n;},full:function(n){return 'Council District '+n;}},
    {id:'assembly',label:'State Assembly',c:'#7D4CC2',img:'/app/data/civic/orgs/logos/agency-nys-new-york-assembly.png',tag:function(n){return 'AD '+n;},full:function(n){return 'Assembly District '+n;}},
    {id:'senate',label:'State Senate',c:'#2E8C57',img:'/app/data/civic/orgs/logos/agency-nys-new-york-state-senate.png',tag:function(n){return 'SD '+n;},full:function(n){return 'State Senate District '+n;}},
    {id:'congress',label:'Congress',c:'#2966D9',g:G+'<path d="M3.5 20.5h17M5.5 20.5V11M9.8 20.5V11M14.2 20.5V11M18.5 20.5V11M3 11h18L12 4z"/></svg>',tag:function(n){return 'NY-'+n;},full:function(n){return 'Congressional District '+n;}}
  ],DON={},DL={};
  function dbuild(k){
    var g=L.featureGroup();
    ((MORE&&MORE.districts&&MORE.districts[k.id])||[]).forEach(function(x){
      var tip='<b>'+esc(k.full(x.n))+'</b>'+(x.who?'<br>'+esc(x.who):'');
      L.geoJSON(feat(x.g),{style:{color:k.c,weight:3,dashArray:'7 4',fillColor:k.c,fillOpacity:.07},onEachFeature:function(f,l){l.bindTooltip(tip,{sticky:true});}}).addTo(g);
      word(x.c,'maplbl dl','<b style="background:'+k.c+'">'+esc(k.tag(x.n))+'</b>').addTo(g);
    });
    return g;
  }

  var CUR=(TOPICS.filter(function(t){return t.id==='zoning';})[0]||TOPICS[0]||{}).id||null,TL={};
  function topic(id){for(var i=0;i<TOPICS.length;i++)if(TOPICS[i].id===id)return TOPICS[i];return null;}
  function paint(){
    TOPICS.forEach(function(t){if(t.id!==CUR&&TL[t.id]&&map.hasLayer(TL[t.id]))map.removeLayer(TL[t.id]);});
    var t=CUR&&topic(CUR),k='<span><i class="ln" style="background:'+EDGE+'"></i>'+LBL+'</span>';
    if(t){
      if(!TL[t.id])TL[t.id]=t.build();
      if(!map.hasLayer(TL[t.id]))TL[t.id].addTo(map);
      k+=t.key();
    }
    var showActs=CUR==='parks'&&ACTS.length;
    if(showActs){if(!map.hasLayer(actLayer))actLayer.addTo(map);}else if(map.hasLayer(actLayer))map.removeLayer(actLayer);
    DKIND.forEach(function(d){
      var on=!!DON[d.id];
      if(on&&!DL[d.id]&&MORE)DL[d.id]=dbuild(d);
      if(on&&DL[d.id]&&!map.hasLayer(DL[d.id]))DL[d.id].addTo(map);
      if(!on&&DL[d.id]&&map.hasLayer(DL[d.id]))map.removeLayer(DL[d.id]);
      if(on)k+='<span><i style="background:'+d.c+'22;border:2px dashed '+d.c+'"></i>'+esc(d.label)+' district</span>';
    });
    $('key').innerHTML=k;
    if(line.bringToFront)line.bringToFront();
    if($('mnote'))$('mnote').textContent=t?(typeof t.note==='function'?t.note():t.note):'Tap a topic to see it on the map.';
    Array.prototype.forEach.call($('pills').children,function(b){var on=b.getAttribute('data-l')===CUR;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on?'true':'false');});
    if($('dpills'))Array.prototype.forEach.call($('dpills').children,function(b){var on=!!DON[b.getAttribute('data-d')];b.classList.toggle('on',on);b.setAttribute('aria-pressed',on?'true':'false');});
    if($('acts')){$('acts').classList.toggle('on',!!showActs);Array.prototype.forEach.call($('acts').children,function(b){b.classList.toggle('on',!!ASEL[b.getAttribute('data-a')]);});}
  }
  /* a topic that needs the board's second file shows what it already has at once and fills in when the file lands */
  function need(btn,k,done){if(GOT[k]||!(k==='trash'?D.trash:k==='crash'?D.crash:D.more)){done();return;}btn.classList.add('wait');file(k).then(function(){btn.classList.remove('wait');done();});}
  $('pills').innerHTML=TOPICS.map(function(t){return '<button type="button" class="pill tp" data-l="'+t.id+'" style="--c:'+t.c+'"><i>'+t.g+'</i>'+esc(t.label)+'</button>';}).join('');
  Array.prototype.forEach.call($('pills').children,function(b){b.addEventListener('click',function(){
    var id=b.getAttribute('data-l'),t=topic(id);
    CUR=CUR===id?null:id;paint();
    if(CUR==='parks')things();
    if(CUR===id&&t.file&&!GOT[t.file])need(b,t.file,function(){if(TL[id]){if(map.hasLayer(TL[id]))map.removeLayer(TL[id]);delete TL[id];}if(CUR===id)paint();});
  });});
  if($('dpills')&&D.more){
    $('dpills').innerHTML=DKIND.map(function(d){return '<button type="button" class="pill dp" data-d="'+d.id+'" style="--c:'+d.c+'">'+(d.img?'<img src="'+d.img+'" alt="">':'<i>'+d.g+'</i>')+esc(d.label)+'</button>';}).join('');
    Array.prototype.forEach.call($('dpills').children,function(b){b.addEventListener('click',function(){
      var id=b.getAttribute('data-d');DON[id]=!DON[id];
      if(DON[id])need(b,'more',paint);else paint();
    });});
  }
  function chips(){
    if(!$('acts')||!ACTS.length)return;
    $('acts').innerHTML=ACTS.map(function(a){return '<button type="button" class="act" data-a="'+a.k+'"><i style="background:'+a.c+'">'+a.i+'</i>'+esc(a.l)+'<small>'+a.n+'</small></button>';}).join('');
    Array.prototype.forEach.call($('acts').children,function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-a');ASEL[k]=!ASEL[k];drawActs();paint();});});
  }
  function things(){
    if(askedActs||!D.thingsUrl||!$('acts'))return;askedActs=true;
    fetch(D.thingsUrl).then(function(r){return r.ok?r.json():null;}).then(function(j){ACTS=(j&&j.acts)||[];chips();paint();}).catch(function(){});
  }
  chips();paint();

  /* address and corner search */
  function pip(lng,lat,g){var polys=g.type==='Polygon'?[g.coordinates]:g.type==='MultiPolygon'?g.coordinates:[];for(var p=0;p<polys.length;p++){var o=polys[p][0],ins=false;for(var i=0,j=o.length-1;i<o.length;j=i++){var xi=o[i][0],yi=o[i][1],xj=o[j][0],yj=o[j][1];if(((yi>lat)!==(yj>lat))&&(lng<(xj-xi)*(lat-yi)/(yj-yi)+xi))ins=!ins;}if(ins)return true;}return false;}
  var pin=null,BORO=D.boro.name,BRX=new RegExp(BORO,'i');
  function found(lat,lng,label){
    map.setView([lat,lng],17);
    if(pin)map.removeLayer(pin);
    pin=L.circleMarker([lat,lng],{radius:9,color:'#fff',weight:3,fillColor:T.blue,fillOpacity:1}).addTo(map);
    label=/[a-z]/.test(label)?label:tc(label);
    var inside=pip(lng,lat,D.boundary),z='',hd='';
    D.zoning.forEach(function(x){if(!z&&pip(lng,lat,x.g))z=x.z;});
    D.historic.forEach(function(x){if(!hd&&pip(lng,lat,x.g))hd=x.n;});
    var r=$('res');r.style.display='block';
    var link=' <a href="/citywide-search.html?address='+encodeURIComponent(label+', '+BORO)+'">Full address card &rsaquo;</a>';
    if(!inside){r.innerHTML='<b>'+esc(label)+'</b> is outside '+LBL+'.'+link;return;}
    var head='<b>'+esc(label)+'</b> is in '+LBL+'.'+(z&&!/PARK/i.test(z)?' Zoning: <b>'+esc(z)+'</b> ('+zLabel(z)+').':'')+(hd?' In the <b>'+esc(hd)+'</b>.':'');
    r.innerHTML=head+link;
    more().then(function(m){
      if(!m||r.innerHTML.indexOf(esc(label))<0)return;
      var bits=[];
      DKIND.forEach(function(k){((m.districts&&m.districts[k.id])||[]).some(function(x){if(pip(lng,lat,x.g)){bits.push(k.full(x.n));return true;}return false;});});
      (m.precincts||[]).some(function(x){if(pip(lng,lat,x.g)){bits.push(x.l);return true;}return false;});
      if(bits.length)r.innerHTML=head+'<span class="rbits">'+esc(bits.join(' · '))+'.</span>'+link;
    });
  }
  var B0=D.bounds,RECT='&boundary.rect.min_lon='+(B0[0][1]-.03).toFixed(3)+'&boundary.rect.max_lon='+(B0[1][1]+.03).toFixed(3)+'&boundary.rect.min_lat='+(B0[0][0]-.03).toFixed(3)+'&boundary.rect.max_lat='+(B0[1][0]+.03).toFixed(3);
  var q=$('q'),ac=$('ac'),t=null;
  q.addEventListener('input',function(){
    clearTimeout(t);var v=q.value.trim();if(v.length<3){ac.style.display='none';return;}
    t=setTimeout(function(){
      fetch('https://geosearch.planninglabs.nyc/v2/autocomplete?text='+encodeURIComponent(v)+RECT).then(function(r){return r.json();}).then(function(d){
        var fs=(d.features||[]).filter(function(f){return BRX.test(f.properties.borough||'');}).slice(0,6);
        ac.innerHTML=fs.map(function(f,i){return'<li data-i="'+i+'">'+esc(f.properties.label)+'</li>';}).join('');
        ac.style.display=fs.length?'block':'none';
        Array.prototype.forEach.call(ac.children,function(li){li.onclick=function(){var f=fs[+li.getAttribute('data-i')];ac.style.display='none';q.value=tc(f.properties.name);found(f.geometry.coordinates[1],f.geometry.coordinates[0],f.properties.name);};});
      }).catch(function(){});
    },220);
  });
  q.addEventListener('keydown',function(e){if(e.key==='Enter'){var li=ac.querySelector('li');if(li)li.click();}});
  function mode(c){$('m-addr').classList.toggle('on',!c);$('m-corner').classList.toggle('on',c);$('addr-wrap').style.display=c?'none':'block';$('corner-wrap').style.display=c?'flex':'none';}
  $('m-addr').onclick=function(){mode(false);};
  $('m-corner').onclick=function(){mode(true);};
  var ST=D.streets;
  $('st').innerHTML='<option value="">Street</option>'+ST.streets.map(function(n){return'<option>'+esc(n)+'</option>';}).join('');
  $('st').onchange=function(){var l=ST.cross[this.value]||[];$('cx').innerHTML='<option value="">Cross street</option>'+l.map(function(n){return'<option>'+esc(n)+'</option>';}).join('');};
  $('go').onclick=function(){
    var a=$('st').value,b=$('cx').value,r=$('res');
    if(!a||!b){r.style.display='block';r.textContent='Pick a street and a cross street.';return;}
    fetch('https://geosearch.planninglabs.nyc/v2/search?text='+encodeURIComponent(a+' and '+b+', '+BORO+', NY')+'&size=1').then(function(x){return x.json();}).then(function(d){
      var f=d.features&&d.features[0];if(!f)throw 0;found(f.geometry.coordinates[1],f.geometry.coordinates[0],a+' and '+b);
    }).catch(function(){r.style.display='block';r.textContent='That corner was not found. Try the other cross street.';});
  };
}
})();
