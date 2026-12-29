/* the courts, fields, pools, tracks, dog runs and skate parks in a park, on its profile map (park/<slug>.html) */
(function(){var el=document.getElementById("pk-acts");if(!el)return;var d;try{d=JSON.parse(el.textContent)}catch(e){return}
function go(m){if(!m||!window.L||m._pkacts)return;m._pkacts=1;if(!m.getPane("acts")){m.createPane("acts");m.getPane("acts").style.zIndex=430}
d.p.forEach(function(p){var mk=L.marker([p[0],p[1]],{pane:"acts",icon:L.icon({iconUrl:"/park/ic/a-"+p[2]+".svg",iconSize:[22,22],iconAnchor:[11,11],className:"pk-act"}),title:d.n[p[2]],zIndexOffset:-1100});
mk.bindTooltip(d.n[p[2]]+(p[3]>1?" ("+p[3]+")":""),{direction:"top",offset:[0,-9]});mk.addTo(m)})}
var t=document.getElementById(d.map);if(t&&t._pmap)go(t._pmap.map);
document.addEventListener("profile-map-ready",function(e){if(e.target&&e.target.id===d.map)go(e.target._pmap.map)});})();
