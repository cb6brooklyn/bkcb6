/* cbo-map.js: the map on a Council-funded organization's profile: its address, with its community district outlined, and for a park group the park it cares for.
   <div data-cbo-map data-lat data-lng data-cd="306" data-label="..." data-logo="/cbo/logos/x.png"></div> */
(function () {
  function init(el) {
    if (!window.L || el.dataset.ready) return; el.dataset.ready = '1';
    var lat = +el.getAttribute('data-lat'), lng = +el.getAttribute('data-lng'), cd = el.getAttribute('data-cd');
    var map = L.map(el, { scrollWheelZoom: false, zoomControl: true }).setView([lat, lng], 16);
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png?key=cb1_2hyw_1_9cda1572a3817275ed412c0e', {
      maxZoom: 19, maxNativeZoom: 18, attribution: '&copy; OpenStreetMap contributors &copy; CARTO' }).addTo(map);
    var icon = L.icon({ iconUrl: el.getAttribute('data-logo'), iconSize: [40, 40], iconAnchor: [20, 20], className: 'cbo-pin' });
    if (!el.getAttribute('data-nopin')) L.marker([lat, lng], { icon: icon, title: el.getAttribute('data-label') }).addTo(map);
    // a park group's park: data-parks="M010" (or several, comma separated) fills each park in the zoning maps' park green and opens on the whole park
    var parks = (el.getAttribute('data-parks') || '').split(',').filter(function (x) { return x; });
    if (parks.length) {
      var box = null, left = parks.length, drawn = 0, nopin = el.getAttribute('data-nopin');
      var walk = function (c) { if (typeof c[0] === 'number') { if (!box) box = [c[1], c[0], c[1], c[0]]; box[0] = Math.min(box[0], c[1]); box[1] = Math.min(box[1], c[0]); box[2] = Math.max(box[2], c[1]); box[3] = Math.max(box[3], c[0]); } else c.forEach(walk); };
      // The map opens on the park. The office is in the picture when it is beside the park; an office on file
      // across town is left out of the framing, so it never shrinks the park to a speck.
      var fit = function () {
        if (!drawn || !box) return;
        var b = box.slice(), h = Math.max(b[2] - b[0], 0.0009), w = Math.max(b[3] - b[1], 0.0012);
        var o = [Math.min(b[0], lat), Math.min(b[1], lng), Math.max(b[2], lat), Math.max(b[3], lng)];
        if (!nopin && o[2] - o[0] <= h * 3 && o[3] - o[1] <= w * 3) b = o;
        map.fitBounds([[b[0], b[1]], [b[2], b[3]]], { padding: [16, 16] });
      };
      parks.forEach(function (id) {
        fetch('/data/park-shapes/' + id + '.geojson').then(function (r) { return r.json(); }).then(function (g) {
          L.geoJSON(g, { style: { color: '#009E73', weight: 1, opacity: 1, fillColor: '#009E73', fillOpacity: 0.62 } }).addTo(map);
          (g.features || []).forEach(function (f) { if (f.geometry) walk(f.geometry.coordinates); }); drawn++;
        }).catch(function () {}).then(function () { if (--left === 0) { fit(); setTimeout(fit, 700); } });
      });
    }
    if (cd) fetch('/data/districts/cb-' + cd + '.geojson').then(function (r) { return r.json(); }).then(function (g) {
      L.geoJSON(g, { style: { color: '#f47920', weight: 3, fill: false } }).addTo(map);
    }).catch(function () {});
  }
  var css = document.createElement('style'); css.textContent = '.cbo-pin{border-radius:8px;border:2px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.35);background:#fff}'; document.head.appendChild(css);
  function all() { Array.prototype.forEach.call(document.querySelectorAll('[data-cbo-map]'), init); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', all); else all();
})();
