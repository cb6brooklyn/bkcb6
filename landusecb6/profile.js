(function(){
var S=window.SITE,el=document.getElementById('pmap');if(!S||!el||!window.L)return;
var ZC={R:'#fff153',C:'#f76e67',M:'#f3b3ff',MR:'#f3b3ff',P:'#78D271',O:'#dddddd'},ZN={R:'Residence district',C:'Commercial district',M:'Manufacturing district',MR:'Mixed use district',P:'Parkland',O:''};
function zfam(z){z=String(z||'').toUpperCase();if(z.indexOf('/')>0)return 'MR';if(z.indexOf('PARK')===0)return 'P';var c=z.charAt(0);return(c==='R'||c==='C'||c==='M')?c:'O'}
function ll(r){var o=new Array(r.length);for(var i=0;i<r.length;i++)o[i]=[r[i][1],r[i][0]];return o}
function rings(g){return g.type==='Polygon'?[g.coordinates]:g.coordinates}
function inRing(x,y,r){var c=false;for(var i=0,j=r.length-1;i<r.length;j=i++){var xi=r[i][0],yi=r[i][1],xj=r[j][0],yj=r[j][1];if(((yi>y)!==(yj>y))&&(x<(xj-xi)*(y-yi)/(yj-yi)+xi))c=!c}return c}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var map=L.map('pmap',{zoomControl:false,scrollWheelZoom:false,attributionControl:true}).setView(S.c,16);
L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png?key=cb1_2hyw_1_9cda1572a3817275ed412c0e',{subdomains:'abcd',maxZoom:20,attribution:'&copy; OpenStreetMap &copy; CARTO'}).addTo(map);
L.control.zoom({position:'topright'}).addTo(map);
if(S.b){var dx=Math.max(S.b[2]-S.b[0],.0016),dy=Math.max(S.b[3]-S.b[1],.0012),cx=(S.b[0]+S.b[2])/2,cy=(S.b[1]+S.b[3])/2;map.fitBounds([[cy-dy*.66,cx-dx*.66],[cy+dy*.66,cx+dx*.66]])}
var ZL=[],ZS=[],LB=[],SL=[],info=document.getElementById('pinfo');
function lab(lat,lon,html,cls){var W=Math.max(26,html.length*8.5+10);return L.marker([lat,lon],{interactive:false,icon:L.divIcon({className:'ulbl',html:'<div class="lbl '+(cls||'')+'" style="width:'+W+'px;line-height:16px">'+html+'</div>',iconSize:[W,16],iconAnchor:[W/2,8]})}).addTo(map)}
function site(){SL.forEach(function(l){map.removeLayer(l)});SL=[];
  if(S.p)S.p.forEach(function(poly){SL.push(L.polygon(poly.map(ll),{interactive:false,color:'#000',weight:(S.b&&(S.b[2]-S.b[0])>.006)?2:3,fillColor:'#f47920',fillOpacity:.45}).addTo(map))});
  else SL.push(L.circleMarker(S.c,{radius:9,color:'#000',weight:3,fillColor:'#f47920',fillOpacity:1,interactive:false}).addTo(map));
  var top=S.b?S.b[3]+(Math.max(S.b[3]-S.b[1],.0012))*.16:S.c[0]+.0004;SL.push(lab(top,S.b?(S.b[0]+S.b[2])/2:S.c[1],esc(S.n),'site'))}
function labels(){LB.forEach(function(l){map.removeLayer(l)});LB=[];if(!ZS.length||!document.getElementById('ptz').checked||map.getZoom()<15)return;
  var b=map.getBounds(),w=b.getWest(),e=b.getEast(),s=b.getSouth(),n=b.getNorth(),seen={},k=0;
  ZS.forEach(function(o){if(k>28)return;var r=o.p[0],x=0,y=0;for(var i=0;i<r.length;i++){x+=r[i][0];y+=r[i][1]}x/=r.length;y/=r.length;
    if(x<w||x>e||y<s||y>n||!inRing(x,y,r))return;var key=o.z+'|'+Math.round(x*400)+'|'+Math.round(y*400);if(seen[key])return;seen[key]=1;k++;LB.push(lab(y,x,esc(o.z),'zd'))})}
function zones(on){ZL.forEach(function(l){if(on)l.addTo(map);else map.removeLayer(l)});site();labels()}
fetch('/data/districts/zoning/cb-306.geojson').then(function(r){return r.json()}).then(function(g){var by={};
  g.features.forEach(function(f){var z=f.properties.ZONEDIST||'',fm=zfam(z);rings(f.geometry).forEach(function(p){ZS.push({z:z,f:fm,p:p});var a=by[fm]||(by[fm]=[]);for(var i=0;i<p.length;i++)a.push(ll(p[i]))})});
  ['R','C','M','P','O','MR'].forEach(function(f){if(!by[f])return;var mr=f==='MR';ZL.push(L.polygon(by[f],{interactive:false,stroke:true,color:mr?'#d6b900':'#ffffff',weight:mr?2:.8,opacity:1,fill:true,fillColor:ZC[f],fillOpacity:.6}).addTo(map))});
  site();labels()}).catch(function(){});
fetch('/landusecb6/cds.geojson').then(function(r){return r.json()}).then(function(g){var f=g.features.filter(function(x){return x.properties.cd==='306'})[0];if(!f)return;
  L.geoJSON(f,{interactive:false,style:{fill:false,color:'#06024d',weight:3}}).addTo(map);lab(f.properties.ly,f.properties.lx,'BKCB6','cb6');site()}).catch(function(){});
site();
map.on('click',function(e){if(map.scrollWheelZoom&&map.scrollWheelZoom.enable)map.scrollWheelZoom.enable();if(!e||!e.latlng||!info)return;var x=e.latlng.lng,y=e.latlng.lat,hit=null;
  for(var i=0;i<ZS.length&&!hit;i++){var p=ZS[i].p;if(inRing(x,y,p[0])){var hole=false;for(var h=1;h<p.length;h++)if(inRing(x,y,p[h]))hole=true;if(!hole)hit=ZS[i]}}
  info.innerHTML=hit?'<b>'+esc(hit.z)+'</b> '+ZN[hit.f]:'Outside BKCB6.'});
map.on('moveend zoomend',function(){clearTimeout(map._lt);map._lt=setTimeout(labels,200)});
var tz=document.getElementById('ptz');if(tz)tz.addEventListener('change',function(){zones(tz.checked)});
})();
