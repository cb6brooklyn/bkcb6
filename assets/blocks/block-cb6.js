// The block card for Community Board 6's own blocks (bkcb6.app/block/<slug>/): the page's body, the one-page PDF and the fridge card.
// block-render.js and block-pdf.js call it when the block is in 306; every other district keeps the older layout.
// Data: the block's own record, plus assets/blocks/extra-306.json (results by election district, nearest park, days with no
// alternate side parking or no collection), written by scripts/build_homecard.py.
window.CB6CARD=(function(){
'use strict';
var X={res:{eds:{}},eds:{},park:{},noasp:[],notrash:[]};
var ready=fetch('/assets/blocks/extra-306.json').then(function(r){return r.json();}).then(function(j){X=j;}).catch(function(){});
var ORD=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],DN=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],MO=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
var COL={D:'#1d5fd0',R:'#c62a32',O:'#8b9099',Y:'#23734f',N:'#be123c'};
var SUB={'1':'#EE352E','2':'#EE352E','3':'#EE352E','4':'#00933C','5':'#00933C','6':'#00933C','7':'#B933AD','A':'#0039A6','C':'#0039A6','E':'#0039A6','B':'#FF6319','D':'#FF6319','F':'#FF6319','M':'#FF6319','G':'#6CBE45','J':'#996633','Z':'#996633','L':'#A7A9AC','N':'#FCCC0A','Q':'#FCCC0A','R':'#FCCC0A','W':'#FCCC0A','S':'#808183'};
var PAIR={'North side':'South side','South side':'North side','East side':'West side','West side':'East side'};
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];});}
function dlist(t){return String(t||'').split(/[,\/]/).map(function(x){return x.trim();}).filter(function(x){return ORD.indexOf(x)>=0;});}
function next(t,off){var ds=dlist(t);if(!ds.length)return '';var n=new Date();for(var i=0;i<28;i++){var d=new Date(n.getFullYear(),n.getMonth(),n.getDate()+i);
  if(ds.indexOf(DN[d.getDay()].slice(0,3))<0)continue;var k=d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);if((off||[]).indexOf(k)>=0)continue;
  return i===0?'today':(i===1?'tomorrow':DN[d.getDay()].slice(0,3)+', '+MO[d.getMonth()]+' '+d.getDate());}return '';}
function days(t){var ds=dlist(t);ds=ORD.filter(function(x){return ds.indexOf(x)>=0;});if(!ds.length)return '';if(ds.length===1)return DN[(ORD.indexOf(ds[0])+1)%7];
  var run=ds.length>2&&ds.every(function(x,i){return i===0||ORD.indexOf(x)===ORD.indexOf(ds[i-1])+1;});return run?ds[0]+' to '+ds[ds.length-1]:(ds.length===2?ds.join(' & '):ds.join(', '));}
function last(n){var p=String(n).replace(/,?\s+(Jr\.?|Sr\.?|II|III|IV)$/,'').split(' ');return p[p.length-1];}
function tot(c){return c.reduce(function(s,x){return s+x[2];},0);}
function pct(v,t){return t?Math.round(100*v/t):0;}
function ranked(c){return c.slice().sort(function(a,b){return b[2]-a[2];});}
function signs(D){var a=(D.asp||[]).slice();if(a.length===1)a.push({missing:true,side:PAIR[a[0].side]||'Other side'});return a;}
function when(a){var m=(a.sched||'').match(/,\s*(\d.*)$/);return (m?m[1]:'').replace(/\s+to\s+/,' - ').replace(/:00/g,'').replace(/ (AM|PM)/g,'$1');}
function bday(t){var ds=dlist(t);ds=ORD.filter(function(x){return ds.indexOf(x)>=0;});if(ds.length===1)return DN[(ORD.indexOf(ds[0])+1)%7].toUpperCase();var d=days(t).toUpperCase();return d.replace(/ TO /,' - ');}
// A block can have two schedules. Which one a house number has: the run of numbers on its side that holds it, or the closest.
function at(D,n){var b=0,e=1e9;if(n&&D.pick)D.pick.forEach(function(r){var k=(r[0]===n%2?0:1e6)+(n<r[1]?r[1]-n:n>r[2]?n-r[2]:0);if(k<e){e=k;b=r[3];}});return b;}
function hnum(D){var n=parseInt(new URLSearchParams(location.search).get('n'),10);return n>0?n:0;}
function nodays(D){return D.nodsny==='noaddr'&&!D.hn?'No addresses on this block, so Sanitation has no pickup days for it.':'Sanitation lists no pickup days for this block. Call 311 to confirm.';}
function trash(D,i){return '<div class="g6 four">'+dsny(D,i).map(function(x){return '<div class="d6"><img src="/assets/blocks/'+x[2]+'.png" alt=""><i>'+x[0]+'</i><b>'+esc(days(x[1])||(((D.dsny||[])[i||0]||{}).refuse_d===''?'None listed':x[0]==='Compost'?'Not on this route yet':'None scheduled'))+'</b>'+(x[1]?'<em>Next: '+esc(next(x[1],X.notrash))+'</em>':'')+'</div>';}).join('')+'</div>';}
function dsny(D,i){var d=(D.dsny||[])[i||0];return d?[['Trash',d.refuse_d,'dsny-trash'],['Recycling',d.recycling_d,'dsny-recycle'],['Compost',d.organics_d,'dsny-compost'],['Bulk items',Object.prototype.hasOwnProperty.call(d,'bulk')?dtext(d.bulk):'','dsny-truck']]:[];}
function dtext(t){return ORD.filter(function(x){return String(t||'').indexOf(DN[(ORD.indexOf(x)+1)%7])>=0;}).join(', ');}
function park(D){var k=X.park[D.slug];if(!k)return null;var m=/^(.*?),\s*about\s+(\d+)\s+minutes?\s+on\s+foot$/.exec(k);return m?[m[1],m[2]+' min walk']:[k,''];}
function histo(D){var h=D.hist||[];return h.length?h.map(function(x){return x.replace(' Historic District','');}).join(' and '):'';}
function edKeys(D){return ((X.eds||{})[D.slug]||[]).filter(function(k){return X.res.eds[k]&&X.res.eds[k].length;});}
function edName(k){return 'ED '+(+k.slice(2))+', AD '+(+k.slice(0,2));}
function isP(r){return r[0].indexOf('Proposal')===0;}
function asof(){var u=(X.res.updated||'').slice(0,10);return (X.res.final?'Certified results':'Unofficial count')+', NYC Board of Elections'+(u?', as of '+MO[+u.slice(5,7)-1]+' '+(+u.slice(8)):'')+'.';}
function role(e){return e.k.replace(/^This block.s /,'').replace(/^./,function(c){return c.toUpperCase();});}

/* ---------- street signs ----------
   Same signs as bkcb6.app/historicdistricts/: green, or brown with the district's name on the black strip when the block is in a
   historic district. Both corner signs follow the block: on a boundary street the sign on the district's side is the brown one. */
var SUF={Street:'ST',Avenue:'AVE',Place:'PL',Plaza:'PLZ',Drive:'DR',Court:'CT',Road:'RD',Terrace:'TER',Lane:'LN',Parkway:'PKWY',Boulevard:'BLVD'},GREEN='#407060',BROWN='#a7493e',STRIP='#2a2a2a';
function nm(t){if(/end of the street|overpass|bridge|tunnel|expressway/i.test(t))return null;var m=/^(.+) (\w+)$/.exec(t);return m&&SUF[m[2]]?[m[1],SUF[m[2]]]:[t,''];}
function cap1(t){return t.charAt(0).toUpperCase()+t.slice(1);}
function strip(D){var h=D.hist||[];if(!h.length)return '';var s=(D.hist_side||[])[0]||'';
  return ((h.length>1?h.map(function(x){return x.replace(' Historic District','');}).join(' and ')+' Historic Districts':h[0])+(/only/.test(s)?', '+s.replace(' only',''):'')).toUpperCase();}
function sgn(t,D,top){var n=nm(t);if(!n)return '<span class="pl6">'+esc(cap1(t))+'</span>';var k=strip(D);
  return '<span class="st6'+(k?' hd':'')+(top?' big':'')+'">'+(top&&k?'<small>'+esc(k)+'</small>':'')+'<span>'+esc(n[0])+(n[1]?'<sup>'+n[1]+'</sup>':'')+'</span></span>';}
function title(D){var j=function(t){return t.split(' & ').map(function(x){return sgn(x,D);}).join(' ');};return sgn(D.st,D,true)+'<span class="bt6">between '+j(D.from)+' and '+j(D.to)+'</span>';}
function label(t,main){return sgn(t.split(' & ')[0],window.BLOCK,false).replace('st6','st6 map'+(main?' mn':''));}
function sgFont(d,sz){try{d.doc.setFont('Overpass','normal');}catch(e){}d.doc.setFontSize(sz);d.doc.setTextColor('#ffffff');}
function signW(d,t,h){var n=nm(t);if(!n){d.sans(h*.5,'#0d224f');return d.w(cap1(t))+h*.6;}var z=h*.8;sgFont(d,z);var w=d.w(n[0])+z*.045*n[0].length;if(n[1]){sgFont(d,z*.5);w+=z*.16+d.w(n[1])+z*.03*n[1].length;}return w+h*.5;}
function signPdf(d,t,D,x,y,h,topper){var n=nm(t),w=signW(d,t,h);
  if(!n){d.rect(x,y,w,h,'#ffffff','#0d224f',.8,h*.12);d.sans(h*.5,'#0d224f');d.text(cap1(t),x+w/2,y+h*.67,'center');return w;}
  var k=strip(D),c=k?BROWN:GREEN,r=h*.08;
  if(topper&&k){var q=topper*.62;sgFont(d,q);while(d.w(k)>w-h*.3&&q>4.6){q-=.2;sgFont(d,q);}var sw=Math.max(w,d.w(k)+h*.3);w=sw;
    d.rect(x,y-topper,w,topper+r*2,STRIP,null,0,r);sgFont(d,q);d.text(k,x+w/2,y-topper/2+q*.34,'center');}
  d.rect(x,y,w,h,c,null,0,r);if(topper&&k)d.rect(x,y,w,r*1.5,c);
  if(!topper)d.rect(x,y,w,h,null,'#ffffff',.7,r);
  var z=h*.8,tw=signW(d,t,h),px=x+(w-tw)/2+h*.25;sgFont(d,z);d.doc.text(n[0],px,y+h*.78,{charSpace:z*.045});px+=d.w(n[0])+z*.045*n[0].length+z*.16;
  if(n[1]){sgFont(d,z*.5);d.doc.text(n[1],px,y+h*.5,{charSpace:z*.03});}return w;}

/* ---------- page ---------- */
function bar(c){var t=tot(c);return '<div class="b6">'+c.map(function(x){return '<i style="width:'+(100*x[2]/t)+'%;background:'+COL[x[1]]+'"></i>';}).join('')+'</div>';}
function votes(k){
  var rows=X.res.eds[k],h='<div class="v6g"><div>';
  rows.filter(function(r){return !isP(r);}).forEach(function(r){var t=tot(r[1]),c=ranked(r[1]);
    h+='<div class="r6"><div><b>'+esc(r[0])+'</b><span>'+(c.length===1?'<em style="color:'+COL[c[0][1]]+'">'+esc(last(c[0][0]))+', unopposed</em>':c.slice(0,2).map(function(x){return '<em style="color:'+COL[x[1]]+'">'+esc(last(x[0]))+' '+pct(x[2],t)+'%</em>';}).join(' '))+'</span></div>'+bar(r[1])+'</div>';});
  h+='</div><div>';
  rows.filter(isP).forEach(function(r){var w=ranked(r[1])[0];h+='<div class="r6 p6"><div><b>'+esc(r[0].replace('Proposal','Prop'))+'</b><span><em style="color:'+COL[w[1]]+'">'+pct(w[2],tot(r[1]))+'% '+esc(w[0].toLowerCase())+'</em></span></div>'+bar(r[1])+'<small>'+esc(r[2]||'')+'</small></div>';});
  return h+'</div></div>';
}
function lines(ls){return (ls||[]).filter(Boolean).map(function(l){return esc(l).replace(/\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b/g,function(p){return '<a href="tel:+1'+p.replace(/\D/g,'')+'">'+p+'</a>';}).replace(/[\w.+-]+@[\w.-]+\.\w+/g,function(m){return '<a href="mailto:'+m+'">'+m.replace('@','@<wbr>')+'</a>';});}).join('<br>');}
function tile(img,k,v,s,href){var ext=/^http/.test(href||'');return (href?'<a class="t6" href="'+esc(href)+'"'+(ext?' target="_blank" rel="noopener"':'')+'>':'<div class="t6">')+'<img src="'+esc(img)+'" alt=""><span><i>'+esc(k)+'</i><b>'+v+'</b>'+(s?'<em>'+s+'</em>':'')+'</span>'+(href?'</a>':'</div>');}
function body(D){
  var h='<div class="n6">',t=dsny(D);
  h+='<section class="s6"><h2>Trash and recycling</h2>';
  if(t.length){var n=hnum(D),i0=at(D,n);if(D.dsny.length>1)h+='<p class="two6">This block has '+(D.dsny.length===2?'two':D.dsny.length)+' pickup schedules. '+(n?'These are the days for number '+n+'.':'Pick your house number.')+'</p><div class="k6 t6k">'+D.dsny.map(function(d,i){return '<button type="button" data-i="'+i+'"'+(i===i0?' class="on"':'')+'>'+esc(d.l)+'</button>';}).join('')+'</div>';
    h+='<div id="trash6">'+trash(D,i0)+'</div><p>Set out after 6 PM the evening before, or 8 PM in a bin. Bins are required for trash. Days from the Department of Sanitation, by address.</p>';}
  else h+='<p>'+nodays(D)+'</p>'+(hnum(D)?'<div id="trash6"></div>':'');
  h+='</section><section class="s6"><h2>Alternate side parking</h2>';
  var a=signs(D);
  if(a.length)h+='<div class="g6 sg6">'+a.map(function(s){
    if(s.missing)return '<div class="sw6"><div class="sn6 no"><b>'+esc(s.side)+'</b><span>No rule on file.<br>Check the posted signs.</span></div></div>';
    return '<div class="sw6"><div class="sn6"><u>'+esc(s.side.toUpperCase())+'</u><div><img src="/assets/blocks/asp-symbol.png" alt="No parking, street cleaning"><span><small>'+esc(when(s))+'</small><b'+(bday(s.days).length>9?' class="l"':'')+'>'+esc(bday(s.days))+'</b></span></div></div><em>Next: '+esc(next(s.days,X.noasp)||'see signs')+'</em></div>';}).join('')+'</div>';
  else h+='<div class="g6">'+tile('/assets/blocks/asp-symbol.png','Alternate side parking','No rule on file','Check the posted signs on this block.')+'</div>';
  h+='</section><section class="s6"><h2>On and near this block</h2><div class="g6">';
  if((D.subway||[]).length){h+='<div class="t6 w6"><img src="/site-icons/mta.png" alt=""><span><i>Nearest subway</i>';D.subway.forEach(function(s){h+='<b class="sr6"><span>'+(s.routes||[]).map(function(r){var c=SUB[r]||'#555';return '<s style="background:'+c+(c==='#FCCC0A'||c==='#A7A9AC'?';color:#111':'')+'">'+esc(r)+'</s>';}).join('')+' '+esc(s.name)+'</span><em>'+esc(s.min)+' min walk'+(s.ada?', accessible':'')+'</em></b>';});h+='</span></div>';}
  var p=park(D),m=D.mail,l=D.lib,hh=histo(D);
  if(p)h+=tile('/site-icons/agencies/dpr.png','Nearest park',esc(p[0]),p[1]);
  if(l)h+=tile('/site-icons/agencies/'+({NYPL:'nypl',QPL:'qpl'}[l.sys]||'bpl')+'.png','Closest library',esc(l.name),esc(l.addr.split(/,| Brooklyn/)[0])+(l.phone?'<br>'+esc(l.phone):''));
  if(m)h+=tile('/assets/blocks/mailbox.png','Closest mail box',esc(m.addr),(m.m<=40?'On this block':m.m+' m away')+(m.times?'<br>Pickup '+esc(m.times):''));
  (D.zones||[]).forEach(function(z){h+=tile('/site-icons/agencies/dcp.png','Zoning',esc(z),'','/landuse-zoning.html#'+z);});
  if(hh)h+=tile('/assets/blocks/lpc-seal.png','Historic district'+((D.hist_side||[])[0]?', '+D.hist_side[0]:''),esc(hh),'Exterior work needs a Landmarks permit','/landmarks-cb6.html');
  h+=tile('/site-icons/agencies/311.png','Report a problem','Call 311','Noise, sanitation, streets, heat','https://portal.311.nyc.gov');
  h+='</div></section><section class="s6"><h2>Who represents you</h2><div class="g6">';
  (D.ents||[]).forEach(function(e){var x=/^http/.test(e.url)?' target="_blank" rel="noopener"':'';h+='<div class="e6"><a href="'+esc(e.url)+'"'+x+'><img src="'+esc(e.logo)+'" alt=""></a><span><i>'+esc(role(e))+'</i><a class="nm" href="'+esc(e.url)+'"'+x+'>'+esc(e.name)+'</a><em>'+lines(e.lines)+'</em></span></div>';});
  h+='</div></section>';
  var ek=edKeys(D);
  if(ek.length)h+='<section class="s6"><h2>How '+(ek.length>1?'these election districts':'this election district')+' voted, November 3, 2026</h2><div class="k6 e6k">'+ek.map(function(k,i){return '<button type="button" data-k="'+k+'"'+(i?'':' class="on"')+'>'+edName(k)+'</button>';}).join('')+'</div><div id="v6">'+votes(ek[0])+'</div><p><s style="background:'+COL.D+'"></s>Democratic <s style="background:'+COL.R+'"></s>Republican <s style="background:'+COL.Y+'"></s>Yes <s style="background:'+COL.N+'"></s>No<br>'+esc(asof())+(ek.length>1?' This block is split between '+ek.length+' election districts. Tap one to see it.':'')+'</p></section>';
  else h+='<section class="s6"><h2>How this election district voted, November 3, 2026</h2><p>The Board of Elections has not reported results for this block&rsquo;s election district.</p></section>';
  return h+'</div>';
}
// With a house number in the address, Sanitation is asked about that very address and its answer is what shows.
function live(D){var n=hnum(D),box=document.getElementById('trash6');if(!n||!box)return;
  fetch('https://dsnypublic.nyc.gov/dsny/api/geocoder/DSNYCollection?address='+encodeURIComponent(n+' '+D.st+', Brooklyn, NY')).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(j){
    if(!j||!j.RegularCollectionSchedule||!/BROOKLYN/i.test(j.FormattedAddress||''))return;
    var d=function(t){return ORD.filter(function(x){return String(t||'').indexOf(DN[(ORD.indexOf(x)+1)%7])>=0;}).join(', ');};
    var L={dsny:[{refuse_d:d(j.RegularCollectionSchedule),recycling_d:d(j.RecyclingCollectionSchedule),organics_d:d(j.OrganicsCollectionSchedule),bulk:j.BulkPickupCollectionSchedule||''}]};
    box.innerHTML='<p class="two6">Sanitation&rsquo;s days for '+n+' '+esc(D.st)+'</p>'+trash(L,0);
    Array.prototype.forEach.call(document.querySelectorAll('.t6k,.s6>.two6'),function(e){e.style.display='none';});}).catch(function(){});}
function wire(D){live(D);Array.prototype.forEach.call(document.querySelectorAll('.t6k button'),function(b){b.onclick=function(){Array.prototype.forEach.call(document.querySelectorAll('.t6k button'),function(o){o.className=o===b?'on':'';});document.getElementById('trash6').innerHTML=trash(D,+b.getAttribute('data-i'));};});
  Array.prototype.forEach.call(document.querySelectorAll('.e6k button'),function(b){b.onclick=function(){Array.prototype.forEach.call(document.querySelectorAll('.e6k button'),function(o){o.className=o===b?'on':'';});document.getElementById('v6').innerHTML=votes(b.getAttribute('data-k'));};});}

/* ---------- PDF ---------- */
function tools(K,d){
  var T={};
  // one line, sized down until it fits; f is 'sans' | 'body' | 'mono'
  T.fit=function(t,x,y,w,sz,f,col,al){d[f](sz,col);while(d.w(t)>w&&sz>3){sz-=.2;d[f](sz,col);}d.text(t,al==='right'?x+w:(al==='center'?x+w/2:x),y,al);return d.w(t);};
  // up to n lines, sized down until all of it fits
  T.para=function(t,x,y,w,sz,n,f,col,lead){d[f](sz,col);var l=d.wrap(t,w);while(l.length>n&&sz>3.5){sz-=.2;d[f](sz,col);l=d.wrap(t,w);}l.forEach(function(s,i){d.text(s,x,y+i*sz*(lead||1.15));});return l.length*sz*(lead||1.15);};
  T.bar=function(c,x,y,w,h){var t=tot(c),px=x;c.forEach(function(v){var ww=w*v[2]/t;if(ww>0)d.rect(px,y,ww,h,COL[v[1]]);px+=ww;});};
  T.bullets=function(rs,x,y,r){rs.forEach(function(s){var c=SUB[s]||'#555555';d.doc.setFillColor(c);d.doc.circle(x+r,y,r,'F');d.sans(r*1.35,c==='#FCCC0A'||c==='#A7A9AC'?'#111111':'#ffffff');d.text(s,x+r,y+r*.48,'center');x+=2*r+1.5;});return x;};
  T.signs=function(x,y,w,h,sym,sz){
    var a=signs(K.D),g=5,cap=0;   // no "next" date: these sheets are made ahead of time

    if(!a.length){d.rect(x,y,w,h,'#ffffff','#95262e',1.4,5);var s=h-14;d.fit(sym,x+8,y+7,s,s);T.fit('ALTERNATE SIDE PARKING',x+s+16,y+h*.36,w-s-22,sz,'mono',K.MUTED);T.fit('No rule on file',x+s+16,y+h*.36+sz*2.3,w-s-22,sz*2,'sans','#95262e');T.fit('Check the posted signs on this block.',x+s+16,y+h*.36+sz*4,w-s-22,sz*1.1,'body','#444444');return;}
    var sw=Math.min((w-(a.length-1)*g)/a.length,(h-cap)*573/376),sh=sw*376/573;y+=Math.max(0,(h-cap-sh)/2);g=a.length>1?(w-sw*a.length)/(a.length-1):0;
    a.forEach(function(s,i){var sx=x+i*(sw+g),sy=y;
      if(s.missing){d.rect(sx,sy,sw,sh,'#ffffff','#c9c5bc',1.2,3);T.fit(s.side,sx+4,sy+sh*.42,sw-8,sz*1.5,'sans',K.MUTED,'center');T.fit('No rule on file. Check signs.',sx+4,sy+sh*.64,sw-8,sz,'body','#444444','center');return;}
      K.sign(d,sx,sy,sw,s,sym);});
  };
  T.trash=function(x,y,w,h,ic,cols,g){var t=dsny(K.D);if(!t.length){d.rect(x,y,w,h,'#ffffff','#d6d3d1',.8,5);d.fit(ic[3],x+6,y+5,h-10,h-10);T.fit(nodays(K.D),x+h+6,y+h/2+4,w-h-12,11,'sans',K.NAVY);return;}
    var tw=(w-(cols-1)*g)/cols,rows=Math.ceil(4/cols),th=(h-(rows-1)*g)/rows;
    t.forEach(function(v,i){var tx=x+(i%cols)*(tw+g),ty=y+Math.floor(i/cols)*(th+g),s=th-10;if((K.D.dsny||[]).length>1)s=Math.min(s,tw*.34);d.rect(tx,ty,tw,th,'#ffffff','#d6d3d1',.8,5);d.fit(ic[i],tx+4,ty+(th-s)/2,s,s);
      var two=(K.D.dsny||[]).length>1&&K.D.dsny.some(function(q,k){return dsny(K.D,k)[i][1]!==v[1];});if(two)s=Math.min(s,tw*.34);T.fit(v[0].toUpperCase(),tx+s+9,ty+th*(two?.2:.38),tw-s-13,Math.min(7,th*.16),'mono',K.MUTED);var ds=K.D.dsny,say=function(x){return days(x)||(v[0]==='Compost'?'Not on route yet':'None');};
      if(ds.length>1&&ds.some(function(q,k){return dsny(K.D,k)[i][1]!==v[1];}))ds.forEach(function(q,k){var lh=th*.7/ds.length,y0=ty+th*.25+k*lh;T.fit(say(dsny(K.D,k)[i][1]),tx+s+9,y0+lh*.44,tw-s-13,lh*.48,'sans',K.NAVY);T.fit(q.l,tx+s+9,y0+lh*.8,tw-s-13,lh*.34,'body','#333333');});
      else T.fit(say(v[1]),tx+s+9,ty+th*.72,tw-s-13,Math.min(15,th*.31),'sans',K.NAVY);});};
  T.fact=function(f,x,y,w,h){d.rect(x,y,w,h,'#ffffff',f.col||K.C0,1,5);var s=h-9;d.fit(f.im,x+4.5,y+4.5,s,s);var tx=x+s+10,tw=w-s-14;
    T.fit(f.k.toUpperCase(),tx,y+h*.26,tw,h*.135,'mono',K.MUTED);var bx=tx;if(f.r&&f.r.length<5)bx=T.bullets(f.r,tx,y+h*.49,Math.min(h*.14,(tw*.45/f.r.length-1.5)/2))+2;
    T.fit(f.v,bx,y+h*.565,tw-(bx-tx),h*.265,'sans',f.col||K.C0);if(f.r&&f.r.length>4){var ex=T.bullets(f.r,tx,y+h*.79,Math.min(h*.1,(tw*.7/f.r.length-1.5)/2));T.fit(f.s.replace(' walk',''),ex+2,y+h*.83,tx+tw-ex-2,h*.15,'body','#333333');}else if(f.s)T.fit(f.s,tx,y+h*.83,tw,h*.175,'body','#333333');};
  return T;
}
function facts(K,ic,ag,mta,dpr){var D=K.D,f=[],s=(D.subway||[])[0],p=park(D),m=D.mail,l=D.lib,h=histo(D);
  if(s)f.push({im:mta,k:'Nearest subway',r:s.routes||[],v:s.name,s:s.min+' min walk'});
  if(p)f.push({im:dpr,k:'Nearest park',v:p[0],s:p[1]});
  if(l)f.push({im:K.libIcon(ag,l),k:'Closest library',v:l.name,s:l.addr.split(/,| Brooklyn/)[0]+(l.phone?', '+l.phone:'')});
  if(m)f.push({im:ic[5],k:'Closest mail box',v:m.addr,s:m.times?'Pickup '+m.times.replace(/ to /g,'-').replace(/:00/g,'').replace(/ a\.m\./g,' AM').replace(/ p\.m\./g,' PM'):(m.m<=40?'On this block':m.m+' m away')});
  if((D.zones||[]).length)f.push({im:ag[0],k:'Zoning',v:D.zones.join(', '),s:'Department of City Planning'});
  if(h)f.push({im:ic[4],k:'Historic district'+((D.hist_side||[])[0]?', '+D.hist_side[0]:''),v:h,s:'Exterior work needs a Landmarks permit',col:'#8b1a1a'});
  f.push({im:ag[5],k:'Report a problem',v:'Call 311',s:'Noise, sanitation, streets, heat'});return f;}
function grid(n,max){var r=Math.ceil(n/max),o=[],left=n;for(var i=0;i<r;i++){var c=Math.ceil(left/(r-i));o.push(c);left-=c;}return o;}
function head(K,d,T,r,W,HB,M,sz,a,b,c,q){
  d.rect(0,0,W,HB,K.C0);d.rect(0,HB,W,3,K.C1);
  sz=-7;   // no borough seal (Mike, Jan 1, 2027)
  d.sans(c+4,'#ffffff');var wd=0;['MY','BROOKLYN','BLOCK'].forEach(function(t,i){wd=Math.max(wd,d.w(t));d.text(t,W-M-sz-7,HB/2+(i-.66)*(c+6),'right');});
  var w=W-2*M-sz-wd-20,D=K.D,lw=w;
  // the one-page sheet: a code that downloads the app, both stores' buttons, and the credit on the bottom line
  if(q){var R=W-M-sz-7,Q=51,bw=49,gx=R-wd-14-Q-6-bw,gy=7;w=gx-14-M;
    d.rect(gx,gy,Q,Q,'#ffffff',null,0,3);d.img(q[3],gx+1,gy+1,Q-2,Q-2);
    d.sans(6.6,'#ffffff');d.text('Download the',gx+Q+6,gy+6.5);d.text('BKCB6 app',gx+Q+6,gy+14);
    [q[4],q[5]].forEach(function(m,i){if(m)d.img(m,gx+Q+6,gy+17.5+i*17,15*m.w/m.h,15);});
    d.doc.link(gx,gy,Q+6+bw,Q,{url:APP});
    d.mono(5.8,'#c9cfe0');d.text(CREDIT,R,HB-7,'right');lw=Math.min(lw+wd,R-M-d.w(CREDIT)-10);}
  // strip, sign, gap and the cross streets share the height above the board's line
  var k=strip(D),y=HB*.085,S=(HB-y-c-10)/(k?2.06:1.76),tp=k?S*.3:0,sh=S;while(signW(d,D.st,sh)>w&&sh>8)sh-=.5;
  signPdf(d,D.st,D,M,y+tp,sh,tp);y+=tp+S+S*.17;
  // "between [sign] and [sign]", sized down together until it fits
  var bits=['between'].concat(D.from.split(' & ').map(function(t){return [t];}),['and'],D.to.split(' & ').map(function(t){return [t];})),z=S*.56;
  var run=function(draw){var x=M;bits.forEach(function(q){if(typeof q==='string'){d.sans(z*.66,K.C1);if(draw)d.text(q,x,y+z*.72);x+=d.w(q)+z*.28;}else x+=(draw?signPdf(d,q[0],D,x,y,z):signW(d,q[0],z))+z*.28;});return x-M;};
  while(run(false)>w&&z>4)z-=.3;run(true);
  T.fit('BROOKLYN COMMUNITY BOARD 6'+(D.hn?'  ·  '+D.hn.toUpperCase():''),M,HB-7,lw,c,'mono','#c9cfe0');
}
function load(K){return K.assets().then(function(a){return Promise.all([a,K.img('/site-icons/mta.png'),K.img('/site-icons/agencies/dpr.png'),K.appCode(),K.img('/appstore-badge.png'),K.img('/google-play-badge.png')]);});}
var APP='https://bkcb6.app/download/',CREDIT='DESIGNED AND DEVELOPED BY MIKE RACIOPPO';
function results(K,d,T,x,y,w,h){
  var ks=edKeys(K.D),n=ks.length,g=14,cw=(w-g)/2;
  T.fit('HOW '+(n>1?'THIS BLOCK’S ELECTION DISTRICTS':'THIS BLOCK’S ELECTION DISTRICT')+' VOTED, NOVEMBER 3, 2026',x,y+7,w*.64,7.5,'mono',K.C0);
  var lx=x+w;[['No','N'],['Yes','Y'],['Republican','R'],['Democratic','D']].forEach(function(q){d.body(6.5,'#333333');lx-=d.w(q[0]);d.text(q[0],lx,y+7);lx-=8;d.rect(lx,y+1.8,5.5,5.5,COL[q[1]]);lx-=7;});
  var type=function(l){return l.replace(/,? (NY-)?\d+$/,'');},races=[],props=[];
  ks.forEach(function(k){X.res.eds[k].forEach(function(r){var L=isP(r)?props:races,key=isP(r)?r[0]:type(r[0]);if(!L.some(function(o){return o.key===key;}))L.push({key:key,label:n>1?key:r[0],r:{},t:r[2]});L.filter(function(o){return o.key===key;})[0].r[k]=r;});});
  var hh=n>1?11:3,y0=y+11+hh,lw=n>1?74:0,cellw=(cw-lw-(n-1)*6)/n;
  if(n>1)[x+lw,x+cw+g].forEach(function(cx,s){var q=s?(cw-(n-1)*6)/n:cellw;ks.forEach(function(k,i){T.fit(edName(k),cx+i*(q+6),y0-2,q,6.4,'sans',K.NAVY);});});
  else T.fit(edName(ks[0]).replace('ED','Election District').replace('AD','Assembly District'),x,y0+4.5,cw,6.6,'body','#555555');
  if(n===1)y0+=6;
  var rh=(y+h-y0)/Math.max(races.length,1),ph=(y+h-y0+(n===1?6:0))/Math.max(props.length,1),py=n===1?y0-6:y0;
  races.forEach(function(o,i){var yy=y0+i*rh,bh=Math.min(5.5,rh*.34);
    if(n>1)T.fit(o.label,x,yy+rh*.62,lw-5,8,'sans',K.NAVY);
    ks.forEach(function(k,j){var r=o.r[k];if(!r)return;var cx=x+lw+j*(cellw+6),c=ranked(r[1]),t=tot(r[1]),ty=yy+rh*.5-1.2,fs=Math.min(8,rh*.48);
      if(n===1)T.fit(o.label,x,ty,cw*.4,fs,'sans',K.NAVY);
      var two=c.length>1&&n<3?c[1]:null,t1=last(c[0][0])+' '+(c.length===1?'(unopposed)':pct(c[0][2],t)+'%'),t2=two?last(two[0])+' '+pct(two[2],t)+'%':'';
      if(n===1){var w2=two?T.fit(t2,x+cw*.72,ty,cw*.28,fs,'sans',COL[two[1]],'right'):0;T.fit(t1,x+cw*.42,ty,cw*.58-w2-(two?7:0),fs,'sans',COL[c[0][1]],'right');}
      else{T.fit(t1,cx,ty,two?cellw*.52:cellw,Math.min(6.6,fs),'sans',COL[c[0][1]]);if(two)T.fit(t2,cx+cellw*.54,ty,cellw*.46,Math.min(6.6,fs),'sans',COL[two[1]],'right');}
      T.bar(r[1],cx,yy+rh*.5+1.2,cellw,bh);});});
  var pcw=(cw-(n-1)*6)/n;
  props.forEach(function(o,i){var px=x+cw+g,yy=py+i*ph,fs=Math.min(7,ph*.38);T.fit(o.key.replace('Proposal ','')+'. '+(o.t||''),px,yy+ph*.5-1.6,cw,fs,'sans',K.NAVY);
    ks.forEach(function(k,j){var r=o.r[k];if(!r)return;var cx=px+j*(pcw+6),v=ranked(r[1])[0],tx=n>2?24:34;T.bar(r[1],cx,yy+ph*.5+1.2,pcw-tx,Math.min(5.5,ph*.3));T.fit(pct(v[2],tot(r[1]))+'% '+v[0].toLowerCase(),cx+pcw-tx+3,yy+ph*.5+6,tx-3,7,'sans',COL[v[1]]);});});
}
function full(K){return load(K).then(function(q){
  var r=q[0],ic=r[4],ag=r[5],D=K.D,W=612,H=792,M=24,G=8,CW=W-2*M,d=K.makeDoc(window.jspdf.jsPDF,r[1],W,H),T=tools(K,d);
  head(K,d,T,r,W,84,M,68,30,13,7.2,q);
  var y=84+3+G;var TH=(D.dsny||[]).length>1?70:52;T.trash(M,y,CW,TH,ic,4,G);y+=TH+G;
  var half=(CW-G)/2;K.drawMap(d,M,y,half,106,false);T.signs(M+half+G,y,half,106,r[3],7);y+=106+G;
  var f=facts(K,ic,ag,q[1],q[2]),i=0;grid(f.length,f.length>6?4:3).forEach(function(c){var w=(CW-(c-1)*6)/c;for(var j=0;j<c;j++)T.fact(f[i++],M+j*(w+6),y,w,42);y+=48;});y+=3;
  var FH=60,fy=H-FH,has=edKeys(D).length,rh=has?120:0,ry=fy-G-rh;
  d.mono(7.5,K.C0);d.text('WHO REPRESENTS YOU',M,y+7);y+=12;
  var en=D.ents||[],rows=Math.ceil(en.length/2),eh=((has?ry-7:fy-G)-y-(rows-1)*6)/rows;
  en.forEach(function(e,n){var odd=en.length%2&&n===en.length-1,w=odd?CW:half,x=M+(n%2)*(half+G),yy=y+Math.floor(n/2)*(eh+6),s=eh-7;
    d.rect(x,yy,w,eh,'#ffffff','#d6d3d1',.8,6);d.fit(r[6][n],x+3.5,yy+3.5,s,s);var tx=x+s+11,tw=w-s-16;
    var ls=(e.lines||[]).filter(Boolean),tight=rows>4&&ls.length>1,rl=role(e).toUpperCase();if(tight)rl+=' · '+ls.shift().toUpperCase();
    T.fit(rl,tx,yy+eh*.19,tw,Math.min(6.4,eh*.13),'mono',K.ORANGE);T.fit(e.name,tx,yy+eh*.4,tw,Math.min(11.5,eh*.21),'sans',K.NAVY);
    var st=eh*.54/Math.max(tight?2:3,ls.length);ls.forEach(function(l,j){T.fit(l,tx,yy+eh*.4+st*(j+1)-st*.04,tw,Math.min(8,st*.84),'body','#333333');});});
  if(has)results(K,d,T,M,ry,CW,rh);
  d.rect(0,fy,W,FH,K.CREAM);d.rect(0,fy,W,2,K.C1);d.img(r[7],M,fy+6,50,50);d.doc.link(M,fy+6,CW,24,{url:'https://bkcb6.app/block/'+D.slug+'/'});
  var tx=M+58,tw=CW-58;T.fit('Scan for the live version of this card',tx,fy+16,tw*.5,10.5,'sans',K.C0);T.fit('bkcb6.app/block/'+D.slug+'/',tx,fy+26,tw,7.4,'mono',K.C0);
  T.fit((has?asof()+' ':'')+'Parking, collection, zoning and boundaries from NYC DOT, DSNY, City Planning and USPS records. Check 311 for suspensions.',tx,fy+36.5,tw,6.6,'body','#444444');
  T.fit('BROOKLYN COMMUNITY BOARD 6  ·  250 BALTIC STREET  ·  (718) 643-3027  ·  INFO@BKCB6.ORG  ·  '+new Date().toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric'}).toUpperCase(),tx,fy+49,tw,6.6,'mono',K.MUTED);
  return K.out(d.doc);
});}
function fridge(K){return load(K).then(function(q){
  var r=q[0],ic=r[4],ag=r[5],D=K.D,W=288,H=432,M=10,G=5,CW=W-2*M,d=K.makeDoc(window.jspdf.jsPDF,r[1],W,H),T=tools(K,d);
  head(K,d,T,r,W,56,M,44,20,8.6,4.8);
  var y=56+3+G;var TH=(D.dsny||[]).length>1?104:78;T.trash(M,y,CW,TH,ic,2,4);y+=TH+G;
  T.signs(M,y,CW,(D.asp||[]).length?(TH>78?68:92):46,r[3],6.5);y+=((D.asp||[]).length?(TH>78?68:92):46)+G;
  var f=facts(K,ic,ag,q[1],q[2]).slice(0,4),w=(CW-4)/2;f.forEach(function(v,i){T.fact(v,M+(i%2)*(w+4),y+Math.floor(i/2)*35,w,31);});y+=Math.ceil(f.length/2)*35+1;
  var QH=52,qy=H-QH,en=D.ents||[],rows=en.length>8?grid(en.length,6):grid(en.length,4);d.mono(5.4,K.C0);d.text('WHO REPRESENTS YOU',M,y+5);y+=8;
  var eh=(qy-4-y)/rows.length,i=0;rows.forEach(function(c,n){var tw=(CW-(c-1)*4)/c,s=Math.min(tw,eh-9);for(var j=0;j<c;j++){var e=en[i],x=M+j*(tw+4),yy=y+n*eh;d.fit(r[6][i],x+(tw-s)/2,yy,s,s);T.fit(e.name.replace('Community School District','School District').replace('Brooklyn Community Board','Community Board'),x,yy+s+6.4,tw,5.6,'sans',K.NAVY,'center');i++;}});
  d.rect(0,qy,W,QH,K.CREAM);d.rect(0,qy,W,1.5,K.C1);var Y=qy+4,half=(CW-8)/2,x2=M+half+8,url='https://bkcb6.app/block/'+D.slug+'/';
  d.img(r[7],M,Y,36,36);d.doc.link(M,Y,half,36,{url:url});d.img(q[3],x2,Y,36,36);d.doc.link(x2,Y,half,36,{url:APP});
  T.fit('Scan for the live card',M+39,Y+8,half-39,8,'sans',K.C0);T.fit('Next dates, contacts, results',M+39,Y+15.5,half-39,6,'body','#333333');
  d.mono(4,K.C0);url.slice(8).match(/[^-]+-*/g).reduce(function(a,t){if(d.w(a[a.length-1]+t)>half-39)a.push('');a[a.length-1]+=t;return a;},['']).forEach(function(t,i){d.text(t,M+39,Y+21.5+i*4.7);});
  T.fit('Download the BKCB6 app',x2+39,Y+8,half-39,8,'sans',K.C0);
  var bx=x2+39;[q[4],q[5]].forEach(function(m){if(m){d.img(m,bx,Y+13,13*m.w/m.h,13);bx+=13*m.w/m.h+4;}});
  T.fit('bkcb6.app/download',x2+39,Y+34,half-39,6,'mono',K.C0);
  T.fit('COMMUNITY BOARD 6 · (718) 643-3027 · INFO@BKCB6.ORG · '+CREDIT,M,H-4.5,CW,5.2,'mono',K.MUTED);
  return K.out(d.doc);
});}
return {title:title,label:label,signW:signW,signPdf:signPdf,ready:ready,body:body,wire:wire,full:full,fridge:fridge};
})();
