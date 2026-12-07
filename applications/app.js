(function(){try{var a=document.getElementById("asb"),q=/[?&]app=1\b/.test(location.search);if(q)sessionStorage.setItem("bkapp","1");if(location.protocol==="bkcb:"||q||sessionStorage.getItem("bkapp")==="1"||/^bkcb:/.test(document.referrer)){a.style.display="none"}}catch(e){}})();
(function(){
if(/[?&]embed=1/.test(location.search)){document.documentElement.classList.add('embed');var bs=document.createElement('base');bs.target='_blank';document.head.appendChild(bs);}
var A=window.APP||{},LAT=A.lat,LNG=A.lng;
function e(t){return String(t||'').replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
if(!document.getElementById('map')||!window.L||LAT==null)return;
var map=L.map('map',{scrollWheelZoom:false}).setView([LAT,LNG],16);
L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png?key=cb1_2hyw_1_9cda1572a3817275ed412c0e',{attribution:'',subdomains:'abcd',maxZoom:19}).addTo(map);
var CB6L=null;
var m=L.marker([LAT,LNG],{icon:L.divIcon({className:'',html:'<div class="lgpin" style="--c:'+e(A.c)+'"><img src="'+e(A.logo)+'" alt="'+e(A.alt)+'"><div class="lb">'+e(A.addr)+(A.sub?'<small>'+e(A.sub)+'</small>':'')+'</div></div>',iconSize:[240,108],iconAnchor:[120,108],popupAnchor:[0,-104]})}).addTo(map);
m.bindPopup('<div style="font-family:DM Sans,sans-serif;font-size:.85rem;line-height:1.4"><strong>'+e(A.addr)+'</strong>'+(A.lot?'<br>'+e(A.lot):'')+(A.sub?'<br>'+e(A.sub):'')+'</div>');
fetch('/cb6_boundary.geojson').then(function(r){return r.json();}).then(function(g){
  CB6L=L.geoJSON(g,{style:function(){return{color:'#0d1b4b',weight:3,dashArray:'6 4',fillOpacity:0};},interactive:false});
  if(document.getElementById('lyr-cb6').checked)CB6L.addTo(map);
}).catch(function(){});
document.getElementById('lyr-cb6').addEventListener('change',function(){if(!CB6L)return;if(this.checked)CB6L.addTo(map);else map.removeLayer(CB6L);});
[300,1000,2500].forEach(function(t){setTimeout(function(){map.setView([LAT,LNG],16,{reset:true});},t);});
})();
(function(){var rows=[].slice.call(document.querySelectorAll(".trk .row")),now=Date.now(),cur=0;
rows.forEach(function(r,i){if(Number(r.getAttribute("data-from")||0)<=now)cur=i;});
rows.forEach(function(r,i){var s=i<cur?"done":i===cur?"now":"up",t=r.querySelector(".tag");r.className="row "+s;t.className="tag "+(s==="done"?"d":s==="now"?"n":"u");t.textContent=s==="done"?"Done":s==="now"?(r.getAttribute("data-here")||"Status"):"Upcoming";});
})();
(function(){
var trk=document.querySelector(".trk");if(!trk)return;
var rows=[].slice.call(trk.querySelectorAll(".row"));if(!rows.length)return;
var W=118,TY=156,n=rows.length,cur=0;
var wrap=document.createElement("div");wrap.className="htl-wrap";
var tl=document.createElement("div");tl.className="htl";tl.style.minWidth=(W*n)+"px";tl.style.width=(W*n)+"px";tl.style.margin="0 auto";
function el(c,css){var e=document.createElement("div");e.className=c;e.style.cssText=css;tl.appendChild(e);return e;}
var dots=[];
function pick(i,scroll){rows.forEach(function(r,k){r.classList.toggle("sel",k===i);});dots.forEach(function(d,k){d.classList.toggle("sel",k===i);});if(scroll)wrap.scrollLeft=Math.max(0,W*i+W/2-wrap.clientWidth/2);}
rows.forEach(function(r,i){
  var st=r.classList.contains("now")?"now":r.classList.contains("done")?"done":"up";if(st==="now")cur=i;
  var col=st==="now"?"#0c5e66":st==="done"?"#0d1b4b":"#d8d3c8",cx=W*i+W/2,above=i%2===0;
  el("bar","left:"+(W*i)+"px;width:"+W+"px;background:"+col+";border-radius:"+(i===0?"4px 0 0 4px":i===n-1?"0 4px 4px 0":"0"));
  el("stem","left:"+(cx-1)+"px;top:"+(above?TY-22:TY+8)+"px;background:"+col);
  var img=r.querySelector(".rail img"),d=document.createElement("button");d.type="button";d.className="dot "+st;
  d.style.left=(cx-26)+"px";d.style.top=(above?TY-74:TY+30)+"px";
  d.innerHTML='<img src="'+img.getAttribute("src")+'" alt="'+img.getAttribute("alt")+'">';
  d.setAttribute("aria-label",r.querySelector("strong").textContent);
  d.onclick=function(){pick(i,false);};tl.appendChild(d);dots.push(d);
  var lb=el("lab "+(above?"a":"b"),"left:"+(W*i+3)+"px;width:"+(W-6)+"px;top:"+(above?TY-156:TY+86)+"px");
  var sh=r.getAttribute("data-short")||"",he=r.getAttribute("data-here")||"";
  lb.innerHTML=(st==="now"&&he?'<span class="here">'+he.replace(/</g,"&lt;")+'</span>':"")+'<span>'+r.querySelector("strong").textContent+'</span>'+(sh&&sh!==he?'<small>'+sh.replace(/</g,"&lt;")+'</small>':'');
});
wrap.appendChild(tl);trk.insertBefore(wrap,trk.firstChild);
var hint=document.createElement("p");hint.className="htl-hint";hint.textContent="Tap any step for details";
trk.insertBefore(hint,wrap.nextSibling);
trk.classList.add("h");pick(cur,true);
var det=trk.closest("details");if(det)det.addEventListener("toggle",function(){if(det.open)pick(cur,true);});
window.addEventListener("load",function(){pick(cur,true);});
})();
(function(){var t=document.getElementById("timeline"),rows=document.querySelectorAll(".trk .row");[].slice.call(document.querySelectorAll(".okb .stg li")).forEach(function(li){var r=li.getAttribute("data-row");if(r===null)return;li.addEventListener("click",function(){if(t&&t.tagName==="DETAILS")t.open=true;var dots=document.querySelectorAll(".htl .dot"),j=Number(r);if(dots[j])dots[j].click();var el=document.querySelector(".htl-wrap")||rows[j]||t;if(el)el.scrollIntoView({behavior:"smooth",block:"center"});});});})();
