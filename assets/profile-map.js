/* Interactive district map for elected official profile pages.
   Reads data-chamber and data-district from the map element. Layers are lazy:
   nothing is fetched until the person switches it on. */
(function () {
  'use strict';

  var GEO = 'https://geosearch.planninglabs.nyc/v2';
  var ARC = 'https://services5.arcgis.com/GfwWNkhOj9bNBqoJ/arcgis/rest/services';
  var CHAMBERS = {
    council: { label: 'Council districts', folder: 'council', color: '#0d1b4b', count: 51 },
    assembly: { label: 'Assembly districts', folder: 'assembly', color: '#7c3aed', count: 65 },
    senate: { label: 'Senate districts', folder: 'senate', color: '#0f766e', count: 28 },
    congress: { label: 'Congressional districts', folder: 'congress', color: '#b45309', count: 13 },
    cb: { label: 'Community boards', folder: 'cb', color: '#be185d', count: 0, codes: ["101", "102", "103", "104", "105", "106", "107", "108", "109", "110", "111", "112", "201", "202", "203", "204", "205", "206", "207", "208", "209", "210", "211", "212", "301", "302", "303", "304", "305", "306", "307", "308", "309", "310", "311", "312", "313", "314", "315", "316", "317", "318", "401", "402", "403", "404", "405", "406", "407", "408", "409", "410", "411", "412", "413", "414", "501", "502", "503"] },
    borough: { label: 'Borough', folder: 'borough', color: '#0d1b4b', count: 1 },
    city: { label: 'New York City', folder: 'city', color: '#0d1b4b', count: 0 },
    state: { label: 'New York State', folder: 'state', color: '#0d1b4b', count: 0 },
    // a police precinct's or a school district's own profile: its boundary, no sibling toggles
    precinct: { label: 'Police precincts', folder: 'precinct', color: '#1b4c7e', count: 0, codes: [] },
    school: { label: 'School districts', folder: 'school', color: '#4242d7', count: 0, codes: [] },
    // an NYPD sector's own profile: its boundary, no sibling toggles
    sector: { label: 'NYPD sectors', folder: 'sector', color: '#1b4c7e', count: 0, codes: [] }
  };
  // the chambers offered as overlays on any district page
  var OVERLAPS = ['council', 'assembly', 'senate', 'congress', 'cb'];
  var ZONE_FILL = {
    R: '#56B4E9', C: '#E69F00', M: '#D55E00', P: '#009E73', X: '#CC79A7', O: '#999999'
  };
  // same order the lot search uses, so the two maps read the same way
  var ZONE_LEGEND = [
    ['R', 'Residential'], ['C', 'Commercial'], ['P', 'Park / open space'],
    ['M', 'Manufacturing'], ['X', 'Mixed use']
  ];
  // near-black sits outside the zoning palette entirely, so the boundary can
  // never be mistaken for a zoning category underneath it
  var BID_LINE = '#111827';

  function zoneFamily(z) {
    z = String(z || '').toUpperCase().trim();
    if (!z) return 'O';
    if (z.indexOf('PARK') >= 0 || z.indexOf('PLAYGROUND') >= 0) return 'P';
    if (z.indexOf('/') >= 0 && z.indexOf('M') >= 0 && z.indexOf('R') >= 0) return 'X';
    if (z.charAt(0) === 'R') return 'R';
    if (z.charAt(0) === 'C') return 'C';
    if (z.charAt(0) === 'M') return 'M';
    return 'O';
  }

  function getJSON(url) {
    return fetch(url).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    });
  }

  function boundsToEnvelope(b) {
    return JSON.stringify({
      xmin: b.getWest(), ymin: b.getSouth(), xmax: b.getEast(), ymax: b.getNorth(),
      spatialReference: { wkid: 4326 }
    });
  }

  // In the apps the page comes from the app's pack; a data file the pack does not carry is read from bkcb6.app instead
  function getSite(path) {
    return getJSON(path).catch(function (e) {
      if (/^https?:$/.test(location.protocol)) throw e;
      return getJSON('https://bkcb6.app' + path);
    });
  }

  function arcQuery(service, fields, bounds, max) {
    var u = ARC + '/' + service + '/FeatureServer/0/query'
      + '?f=geojson&outFields=' + encodeURIComponent(fields)
      + '&geometryType=esriGeometryEnvelope&inSR=4326&outSR=4326'
      + '&spatialRel=esriSpatialRelIntersects&where=1%3D1'
      + '&resultRecordCount=' + (max || 1200)
      + '&geometry=' + encodeURIComponent(boundsToEnvelope(bounds));
    return getJSON(u);
  }

  // the MTA's route bullet colors (app/data/civic/transit.json)
  var SUBC = { '1': ['#EE352E', '#fff'], '2': ['#EE352E', '#fff'], '3': ['#EE352E', '#fff'], '4': ['#00933C', '#fff'], '5': ['#00933C', '#fff'], '6': ['#00933C', '#fff'],
    '7': ['#B933AD', '#fff'], A: ['#0039A6', '#fff'], C: ['#0039A6', '#fff'], E: ['#0039A6', '#fff'], B: ['#FF6319', '#fff'], D: ['#FF6319', '#fff'], F: ['#FF6319', '#fff'],
    M: ['#FF6319', '#fff'], G: ['#6CBE45', '#fff'], J: ['#996633', '#fff'], Z: ['#996633', '#fff'], L: ['#A7A9AC', '#fff'], N: ['#FCCC0A', '#000'], Q: ['#FCCC0A', '#000'],
    R: ['#FCCC0A', '#000'], W: ['#FCCC0A', '#000'], S: ['#808183', '#fff'], SIR: ['#0078C6', '#fff'] };
  (function () {
    if (document.getElementById('pmap-sub-css')) return;
    var st = document.createElement('style'); st.id = 'pmap-sub-css';
    st.textContent = '.pmap-sub{display:inline-flex;gap:1px;padding:2px 3px;background:rgba(255,255,255,.95);border:1.5px solid #111;border-radius:13px;box-shadow:0 1px 5px rgba(0,0,0,.3);white-space:nowrap}'
      + '.pmap-sub span{display:inline-flex;align-items:center;justify-content:center;width:18px;height:18px;border-radius:50%;font:800 11px/18px Helvetica,Arial,sans-serif}'
      + '.pmap-bus{display:inline-flex;align-items:center;gap:2px;height:18px;padding:0 6px;border-radius:4px;color:#fff;font:800 11px/18px Helvetica,Arial,sans-serif;border:1.5px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.3);white-space:nowrap}'
      + '.pmap-bus i{font-style:normal;font-size:8px;background:#fff;color:#0039A6;border-radius:2px;padding:0 2px;line-height:11px}'
      + '.pmap-busstop{display:inline-flex;gap:2px;padding:2px;background:#0039A6;border-radius:5px;box-shadow:0 1px 4px rgba(0,0,0,.35);white-space:nowrap}';
    document.head.appendChild(st);
  })();

  var STYLE_ID = 'pmap-legend-css';
  function injectCss() {
    if (document.getElementById(STYLE_ID)) return;
    var s = document.createElement('style');
    s.id = STYLE_ID;
    s.textContent =
      '.pmap-legend{background:rgba(255,255,255,.94);border:1px solid #d6d3d1;border-radius:9px;'
      + 'padding:8px 10px;font-family:"DM Sans",sans-serif;color:#0d1b4b;'
      + 'box-shadow:0 2px 8px rgba(0,0,0,.14);line-height:1.35;max-width:170px}'
      + '.pmap-legend .lt{font-family:"DM Mono",monospace;font-size:.55rem;text-transform:uppercase;'
      + 'letter-spacing:.09em;color:#6b6760;font-weight:700;margin-bottom:5px}'
      + '.pmap-legend .li{display:flex;align-items:center;gap:6px;font-size:.7rem;font-weight:600;margin-top:3px}'
      + '.pmap-legend{cursor:pointer}.pmap-legend.pmap-fold .li{display:none}.pmap-legend .ar{display:inline-block;transition:transform .15s}.pmap-legend:not(.pmap-fold) .ar{transform:rotate(180deg)}'
      + '.pmap-legend .sw{width:13px;height:13px;border-radius:3px;flex:none;border:1px solid rgba(0,0,0,.18)}'
      + '.pmap-legend .ln{width:13px;height:0;flex:none;border-top:3px solid ' + BID_LINE + ';'
      + 'box-shadow:0 0 0 1px #fff}'
      + '.leaflet-tooltip.pmap-corridor{background:rgba(255,255,255,.92);border:1.5px solid '
      + BID_LINE + ';border-radius:5px;padding:1px 6px;font-family:"DM Sans",sans-serif;'
      + 'font-size:.6rem;font-weight:800;color:' + BID_LINE + ';white-space:nowrap;'
      + 'box-shadow:0 1px 4px rgba(0,0,0,.22)}'
      + '.leaflet-tooltip.pmap-corridor:before{display:none}'
      + '.leaflet-tooltip.pmap-place{background:#0d1b4b;border:0;border-radius:5px;'
      + 'padding:3px 8px;font-family:"DM Sans",sans-serif;font-size:.63rem;font-weight:800;'
      + 'color:#fff;white-space:nowrap;box-shadow:0 2px 7px rgba(13,27,75,.35)}'
      + '.leaflet-tooltip.pmap-place:before{border-top-color:#0d1b4b}'
      + '@media(max-width:480px){.pmap-legend{padding:6px 8px;max-width:138px}'
      + '.pmap-legend .li{font-size:.63rem}}';
    document.head.appendChild(s);
  }

  // The bounding box centre of a long diagonal ribbon is not on the ribbon, so
  // a label placed there floats a few blocks off the street it is naming. Take
  // the mean of the vertices and snap to the nearest real one.
  function corridorPoint(g) {
    var pts = [];
    function walk(c) {
      if (!c || !c.length) return;
      if (typeof c[0] === 'number') { pts.push(c); return; }
      for (var i = 0; i < c.length; i++) walk(c[i]);
    }
    ((g && g.features) || []).forEach(function (f) {
      if (f.geometry && f.geometry.coordinates) walk(f.geometry.coordinates);
    });
    if (!pts.length) return null;
    var sx = 0, sy = 0;
    pts.forEach(function (q) { sx += q[0]; sy += q[1]; });
    var mx = sx / pts.length, my = sy / pts.length;
    var best = null, bd = Infinity;
    pts.forEach(function (q) {
      var d = (q[0] - mx) * (q[0] - mx) + (q[1] - my) * (q[1] - my);
      if (d < bd) { bd = d; best = q; }
    });
    return best ? [best[1], best[0]] : null;
  }

  function withLabels(fn) {
    if (window.MapLabels) return fn(window.MapLabels);
    var s = document.querySelector('script[data-maplabels]');
    if (!s) { s = document.createElement('script'); s.src = '/assets/map-labels.js?v=20261108a'; s.setAttribute('data-maplabels', '1'); document.head.appendChild(s); }
    s.addEventListener('load', function () { if (window.MapLabels) fn(window.MapLabels); });
  }
  function init(el) {
    if (typeof L === 'undefined' || !el || el.dataset.profileMapReady === 'true') return;
    var fold = el.closest('details:not([open])');
    if (fold) {
      if (!el.dataset.profileMapWait) { el.dataset.profileMapWait = '1'; fold.addEventListener('toggle', function () { if (fold.open) init(el); }); }
      return;
    }
    el.dataset.profileMapReady = 'true';

    var chamber = el.getAttribute('data-chamber') || 'council';
    var district = String(el.getAttribute('data-district') || '');
    // a BID is not a chamber, so it names its own file and skips the sibling toggles
    var bidSlug = el.getAttribute('data-bid-slug') || '';
    // a place profile is not a BID, but it wants the same zoning-on opening view
    var startZoning = el.getAttribute('data-start-zoning') === '1';
    var self = bidSlug ? { label: 'BID', folder: 'bid', color: BID_LINE } : CHAMBERS[chamber];
    if (!self) return;
    // what actually overlaps this district (data/districts/overlaps.json, from scripts/district_overlaps.py): the map
    // offers and draws only those districts, boards, precincts, school districts, battalions, BIDs and historic districts
    var OVX = null, ownGeo = null;
    var ovxReady = getJSON('/data/districts/overlaps.json').then(function (d) {
      OVX = d[bidSlug ? 'bid-' + bidSlug : self.folder + '-' + district] || null;
    }).catch(function () { OVX = null; });
    function ovxList(kind) { return OVX && OVX[kind] ? OVX[kind] : null; }
    function ovxHas(kind, id) { var l = ovxList(kind); return !l || l.indexOf(String(id)) > -1; }
    function ringIn(x, y, r) { var c = false; for (var i = 0, j = r.length - 1; i < r.length; j = i++) { var xi = r[i][0], yi = r[i][1], xj = r[j][0], yj = r[j][1]; if (((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / (yj - yi) + xi)) c = !c; } return c; }
    function polyIn(x, y, p) { if (!ringIn(x, y, p[0])) return false; for (var i = 1; i < p.length; i++) if (ringIn(x, y, p[i])) return false; return true; }
    // a point inside this district (with no district drawn yet, everything counts)
    function inOwn(lat, lng) {
      if (!ownGeo || !ownGeo.features) return true;
      return ownGeo.features.some(function (f) {
        var gm = f.geometry; if (!gm) return false;
        if (gm.type === 'Polygon') return polyIn(lng, lat, gm.coordinates);
        if (gm.type === 'MultiPolygon') return gm.coordinates.some(function (p) { return polyIn(lng, lat, p); });
        return true;
      });
    }
    // a shape with any of its corners inside this district
    function shapeInOwn(gm) {
      if (!ownGeo) return true;
      var pts = []; (function w(c) { if (typeof c[0] === 'number') pts.push(c); else c.forEach(w); })(gm.coordinates || []);
      var step = Math.max(1, Math.floor(pts.length / 60));
      for (var i = 0; i < pts.length; i += step) if (inOwn(pts[i][1], pts[i][0])) return true;
      return false;
    }
    // a line kept only where it runs inside this district (each piece between two points is kept when its middle is inside)
    function lineInOwn(f) {
      if (!ownGeo || !f.geometry) return f;
      var gm = f.geometry, lines = gm.type === 'LineString' ? [gm.coordinates] : gm.type === 'MultiLineString' ? gm.coordinates : null;
      if (!lines) return f;
      var out = [];
      lines.forEach(function (ln) {
        var run = null;
        for (var i = 1; i < ln.length; i++) {
          var a = ln[i - 1], b = ln[i];
          if (inOwn((a[1] + b[1]) / 2, (a[0] + b[0]) / 2)) { if (!run) { run = [a]; out.push(run); } run.push(b); } else run = null;
        }
      });
      return out.length ? { type: 'Feature', properties: f.properties, geometry: { type: 'MultiLineString', coordinates: out } } : null;
    }
    // a lot or shape whose middle is inside this district
    function midInOwn(gm) {
      if (!ownGeo) return true;
      var b = bboxOf(gm); return inOwn((b[1] + b[3]) / 2, (b[0] + b[2]) / 2) || shapeAllIn(gm);
    }
    function shapeAllIn(gm) { var pts = []; (function w(c) { if (typeof c[0] === 'number') pts.push(c); else c.forEach(w); })(gm.coordinates || []); return pts.length > 0 && pts.every(function (p) { return inOwn(p[1], p[0]); }); }
    // an address profile pins its own front door and opens on it, so the map
    // reads as a place rather than as a district that happens to contain one
    var ptLat = parseFloat(el.getAttribute('data-point-lat'));
    var ptLng = parseFloat(el.getAttribute('data-point-lng'));
    var ptZoom = parseInt(el.getAttribute('data-point-zoom') || '17', 10);
    var ptLabel = el.getAttribute('data-point-label') || '';
    var ptIcon = el.getAttribute('data-point-icon') || '';
    var ptIconW = parseInt(el.getAttribute('data-point-icon-w') || '200', 10);
    var ptIconH = parseInt(el.getAttribute('data-point-icon-h') || '200', 10);
    // optional: a pin that is its own sign (a park's NYC Parks sign) at its own width, no plate
    var ptIconPx = parseInt(el.getAttribute('data-point-icon-px') || '58', 10);
    var ptIconPlain = el.getAttribute('data-point-icon-plain') || '';
    var hasPoint = isFinite(ptLat) && isFinite(ptLng);
    // data-fit-own="1": open on the whole boundary (a precinct, a school district) with the office pinned in it
    var fitOwn = el.getAttribute('data-fit-own') === '1';
    injectCss();

    var map = L.map(el, { scrollWheelZoom: false, zoomControl: true });
    // CARTO now watermarks unkeyed tiles, so use Esri's keyless light canvas
    // The light grey canvas has no cached tiles past z16, and past it Esri
    // serves a "Map data not yet available" placeholder rather than nothing.
    // maxNativeZoom stops at the last real tile and scales it up instead.
    L.tileLayer('https://{s}.basemaps.cartocdn.com/light_nolabels/{z}/{x}/{y}{r}.png?key=cb1_2hyw_1_9cda1572a3817275ed412c0e', {
      maxZoom: 19, maxNativeZoom: 16,
      attribution: '&copy; OpenStreetMap contributors &copy; CARTO'
    }).addTo(map);

    // A flat grey basemap under a single shape reads as nothing. Zoning and land
    // use go in their own pane below the street labels, so the colour tells you
    // what the blocks are while the street names stay readable on top of it.
    function pane(name, z, noClick) {
      if (!map.createPane) return null;
      map.createPane(name);
      var p = map.getPane(name);
      if (p && p.style) {
        p.style.zIndex = z;
        if (noClick) p.style.pointerEvents = 'none';
      }
      return name;
    }
    var FILL_PANE = pane('pmapFills', 410);
    // the boundary goes above the fills but below the street names, so the name
    // of the street the district runs along is not hidden by the district
    var LINE_PANE = pane('pmapLine', 440);
    var LABEL_PANE = pane('pmapLabels', 450, true);

    // Esri's light grey reference carries almost no street names at the zoom a
    // long thin corridor fits at, which left people no way to place the shape.
    // World_Transportation labels the grid at that zoom, so BID pages use it.
    // Chamber districts are borough-scale, where those labels are just noise.
    var refTiles = bidSlug
      ? 'https://{s}.basemaps.cartocdn.com/light_only_labels/{z}/{x}/{y}{r}.png?key=cb1_2hyw_1_9cda1572a3817275ed412c0e'
      : 'https://{s}.basemaps.cartocdn.com/light_only_labels/{z}/{x}/{y}{r}.png?key=cb1_2hyw_1_9cda1572a3817275ed412c0e';
    L.tileLayer(refTiles, {
      maxZoom: 19, opacity: bidSlug ? 0.6 : 0.9, pane: LABEL_PANE || undefined
    }).addTo(map);

    if (hasPoint) {
      var place;
      if (ptIcon && L.divIcon) {
        // the logo in a white plate on a navy tail, the same pin the lot card
        // drops, so a place reads as itself rather than as a generic dot
        var iw = ptIconPx, ih = Math.round(iw * (ptIconH / ptIconW)) || ptIconPx;
        var tail = ptIconPlain || '#0d1b4b';
        place = L.marker([ptLat, ptLng], {
          pane: LINE_PANE || undefined,
          icon: L.divIcon({
            className: '', iconSize: [iw, ih + 10], iconAnchor: [iw / 2, ih + 10],
            html: '<div style="text-align:center">'
              + '<img src="' + ptIcon + '" alt="" style="width:' + iw + 'px;height:' + ih
              + 'px;display:block;' + (ptIconPlain ? 'border-radius:4px;' : 'background:#fff;border:2px solid #0d1b4b;border-radius:7px;')
              + 'box-shadow:0 2px 6px rgba(0,0,0,.28)">'
              + '<div style="width:0;height:0;margin:0 auto;border-left:6px solid transparent;'
              + 'border-right:6px solid transparent;border-top:9px solid ' + tail + '"></div></div>'
          })
        }).addTo(map);
      } else {
        place = L.circleMarker([ptLat, ptLng], {
          pane: LINE_PANE || undefined,
          radius: 9, color: '#ffffff', weight: 3, opacity: 1,
          fillColor: '#f47920', fillOpacity: 1
        }).addTo(map);
      }
      if (ptLabel && place.bindTooltip) {
        place.bindTooltip(ptLabel, {
          permanent: true, direction: ptIcon ? 'bottom' : 'top',   // a logo pin keeps its label under the tip, clear of the logo
          offset: ptIcon ? [0, 4] : [0, -8], className: 'pmap-place'
        });
      }
    }

    // a park's profile draws the park itself, its NYC Parks property outline (data/parks-citywide.geojson), and opens on
    // the whole park: data-park="B431", or a park page's map id "map-B210F"
    var parkId = el.getAttribute('data-park') || ((/^map-([A-Z][0-9][0-9A-Z-]*)$/.exec(el.id || '') || [])[1] || '');
    if (parkId) {
      // each park's NYC Parks Properties outline at full detail, data/park-shapes/<id>.geojson (Brooklyn Bridge Park's merged
      // with the park's own lots, since NYC Parks maps only its share)
      getSite(el.getAttribute('data-park-file') || '/data/park-shapes/' + parkId + '.geojson')
        .catch(function () { return getJSON('/data/parks-citywide.geojson'); }).then(function (d) {
        var fs = (d.features || []).filter(function (f) { return f.properties && f.properties.g === parkId; });
        if (!fs.length) return;
        var pl = L.geoJSON({ type: 'FeatureCollection', features: fs }, {
          pane: LINE_PANE || undefined,
          style: { color: '#14532d', weight: 3.5, opacity: 1, fillColor: '#16a34a', fillOpacity: 0.5 },
          onEachFeature: function (f, l) { l.bindTooltip('<b>' + String(f.properties.n || 'Park').replace(/[<>&]/g, '') + '</b>' + (f.properties.ac ? '<br>' + f.properties.ac + ' acres' : ''), { sticky: true }); }
        }).addTo(map);
        try { parkBounds = pl.getBounds(); pointView(); setTimeout(pointView, 700); } catch (e) {}   // again once the map has settled, so an earlier view cannot win
      }).catch(function () {});
    }

    // an event on the map: its flyer as the marker, linked to the calendar entry, until the day is over
    var evLat = parseFloat(el.getAttribute('data-event-lat')), evLng = parseFloat(el.getAttribute('data-event-lng'));
    var evImg = el.getAttribute('data-event-img') || '', evHref = el.getAttribute('data-event-href') || '#', evLabel = el.getAttribute('data-event-label') || '', evUntil = el.getAttribute('data-event-until') || '';
    var evOn = !isNaN(evLat) && !isNaN(evLng) && evImg;
    if (evOn && evUntil) { var u = evUntil.split('-'); evOn = new Date() <= new Date(+u[0], +u[1] - 1, +u[2], 23, 59, 59); }
    if (evOn && L.divIcon) {
      var ew = 72, eh = 72;
      map.createPane('evpin'); map.getPane('evpin').style.zIndex = 700;
      var evm = L.marker([evLat, evLng], { pane: 'evpin', zIndexOffset: 1000,
        icon: L.divIcon({ className: '', iconSize: [ew, eh], iconAnchor: [-6, eh / 2],
          html: '<a href="' + evHref + '" style="display:block;text-align:center;text-decoration:none">'
            + '<img src="' + evImg + '" alt="' + evLabel.replace(/"/g, '&quot;') + '" style="width:' + ew + 'px;height:' + eh + 'px;object-fit:cover;object-position:top;display:block;background:#fff;border:3px solid #f47920;border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,.3)">'
            + '</a>' })
      }).addTo(map);
      if (evLabel && evm.bindTooltip) evm.bindTooltip(evLabel, { permanent: true, direction: 'right', offset: [4, eh / 2 + 16], className: 'pmap-place', pane: 'evpin' });
      L.circleMarker([evLat, evLng], { pane: 'evpin', radius: 5, color: '#fff', weight: 2, fillColor: '#f47920', fillOpacity: 1 }).addTo(map);
    }
    var homeBounds = null;
    var pin = null;
    // data-cb6="1": draw Brooklyn Community Board 6 in its own navy and orange,
    // with the CB6 logo as its label, and open on the district with the place in it
    var withCb6 = el.getAttribute('data-cb6') === '1';
    var cb6Bounds = null;
    // the signs NYC Parks has posted in the park (data/park-signs/<id>.json, scripts/park_signs.py), each as a small
    // Parks sign in its category's color, shown once the map is zoomed in far enough to tell them apart
    if (parkId) {
      var SIGNC = { dogs: ['#795548', 'Dogs'], play: ['#e65100', 'Playground'], fields: ['#c62828', 'Fields and courts'], restrooms: ['#0d47a1', 'Restroom'],
        gardens: ['#c2185b', 'Garden'], pools: ['#1565c0', 'Pool'], skate: ['#6a1b9a', 'Skate park'], name: ['#2e7d32', 'Park name sign'], other: ['#546e7a', 'Sign'] };
      var signUrl = {};
      var signIco = function (c) {
        if (!signUrl[c]) signUrl[c] = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="30" height="38" viewBox="0 0 30 38"><rect x="1" y="1" width="28" height="30" rx="3" fill="#1D3425" stroke="#fff" stroke-width="1.5"/><g transform="translate(5.5 4.5) scale(.19)"><circle cx="50" cy="50" r="47.1" fill="none" stroke="#fff" stroke-width="6.5"/><path fill="#fff" d="M49.6,15.5 L48.9,15.8 L47.6,17.5 L46.4,20.6 L44.2,24.6 L43.4,25.2 L42.0,25.1 L41.0,26.6 L40.0,29.8 L39.1,30.7 L37.3,31.2 L38.0,38.8 L37.8,39.3 L36.0,40.9 L31.5,39.9 L28.2,39.7 L26.5,38.9 L24.4,39.6 L22.5,39.6 L19.1,38.3 L17.4,37.2 L16.7,37.2 L17.0,39.3 L19.9,45.5 L19.8,47.4 L19.1,49.8 L19.2,51.3 L22.1,54.5 L22.6,56.6 L20.9,57.9 L13.8,60.7 L11.9,62.2 L12.1,62.7 L13.1,62.9 L14.7,63.8 L18.4,66.8 L20.5,67.9 L22.7,68.2 L23.8,69.4 L24.5,71.0 L24.0,74.2 L25.0,74.8 L26.4,75.1 L28.8,75.0 L35.0,72.4 L38.0,71.4 L39.1,71.4 L41.8,68.8 L44.4,67.2 L47.1,67.7 L48.3,69.3 L49.6,74.8 L49.0,82.9 L49.2,85.1 L51.2,83.2 L51.9,80.8 L51.0,73.1 L51.4,70.5 L53.1,68.4 L53.9,68.2 L56.6,69.0 L62.4,71.9 L65.7,73.1 L68.2,73.6 L71.1,74.8 L76.7,74.9 L77.1,74.7 L77.1,74.2 L75.8,71.9 L75.3,70.2 L76.1,68.8 L77.1,68.0 L80.0,66.9 L84.6,62.9 L86.9,61.9 L88.1,61.9 L88.3,61.7 L88.0,61.2 L87.0,60.5 L85.7,60.3 L84.6,59.6 L83.3,58.3 L80.3,58.3 L78.7,57.7 L77.5,56.2 L77.9,53.4 L80.8,49.0 L81.0,47.6 L80.8,46.9 L80.0,45.9 L80.0,45.2 L81.0,42.1 L83.0,38.0 L83.5,36.5 L82.8,36.3 L80.1,37.9 L78.6,38.4 L77.5,38.4 L76.3,37.7 L75.3,37.7 L71.0,39.6 L68.4,39.6 L66.9,39.0 L66.1,39.0 L64.2,41.1 L63.0,41.6 L60.9,39.0 L61.0,37.9 L62.4,33.8 L62.2,31.4 L61.7,30.2 L59.6,30.2 L59.1,29.8 L58.1,26.9 L58.0,25.6 L57.7,25.1 L55.1,24.9 L52.5,23.1Z"/></g><rect x="4" y="25" width="22" height="3" rx="1.5" fill="' + c + '"/><path d="M15 31v6" stroke="#1D3425" stroke-width="2.4"/></svg>');
        return signUrl[c];
      };
      var signs = L.layerGroup(), signsOn = false, signData = null;
      var escS = function (x) { return String(x || '').replace(/[&<>"]/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]; }); };
      var drawSigns = function () {
        var want = map.getZoom() >= 16 && signData;
        if (want && !signsOn) {
          signs.clearLayers();
          signData.signs.forEach(function (x) {
            var k = SIGNC[x[2]] ? x[2] : 'other';
            L.marker([x[0], x[1]], { pane: LINE_PANE || undefined, icon: L.icon({ iconUrl: signIco(SIGNC[k][0]), iconSize: [24, 30], iconAnchor: [12, 30], className: 'pmap-ico' }) })
              .bindTooltip('<b>' + escS(x[3]) + '</b><br>' + escS(SIGNC[k][1]) + (x[4] ? '<br>' + escS(x[4]) : ''), { direction: 'top', offset: [0, -26] })
              .addTo(signs);
          });
          signs.addTo(map); signsOn = true;
        } else if (!want && signsOn) { map.removeLayer(signs); signsOn = false; }
      };
      getSite('/data/park-signs/' + parkId + '.json').then(function (d) { signData = d; drawSigns(); map.on('zoomend', drawSigns); }).catch(function () {});
    }

    // a place opens on itself; a park opens on the whole park once its outline is in
    var parkBounds = null;
    function pointView() {
      if (parkBounds) map.fitBounds(parkBounds, { padding: [24, 24], maxZoom: 17 });
      else map.setView([ptLat, ptLng], ptZoom);
    }
    function viewHome() {
      if (parkBounds) { pointView(); return; }
      if (withCb6 && cb6Bounds) {
        var b = L.latLngBounds(cb6Bounds.getSouthWest(), cb6Bounds.getNorthEast());
        if (hasPoint) b.extend([ptLat, ptLng]);
        map.fitBounds(b, { padding: [16, 16] });
      } else if (fitOwn && homeBounds) { var fb = L.latLngBounds(homeBounds.getSouthWest(), homeBounds.getNorthEast()); if (hasPoint) fb.extend([ptLat, ptLng]); map.fitBounds(fb, { padding: [14, 14] }); }
      else if (hasPoint) pointView();
      else if (homeBounds) map.fitBounds(homeBounds, { padding: [14, 14] });
    }
    if (withCb6) {
      getJSON('/data/districts/cb-306.geojson').then(function (g) {
        L.geoJSON(g, { pane: FILL_PANE || undefined, interactive: false,
          style: { stroke: false, fillColor: '#0d1b4b', fillOpacity: 0.05 } }).addTo(map);
        L.geoJSON(g, { pane: LINE_PANE || undefined, interactive: false,
          style: { color: '#ffffff', weight: 6, opacity: 0.9, fill: false } }).addTo(map);
        var cb = L.geoJSON(g, { pane: LINE_PANE || undefined, interactive: false,
          style: { color: '#0d1b4b', weight: 3.5, opacity: 1, fill: false } }).addTo(map);
        L.geoJSON(g, { pane: LINE_PANE || undefined, interactive: false,
          style: { color: '#f47920', weight: 1.4, opacity: 1, fill: false, dashArray: '6 5' } }).addTo(map);
        cb6Bounds = cb.getBounds();
        // the logo sits in whichever part of the district is farthest from the place,
        // so it never covers the place's own pin
        var spots = [[40.6760, -74.0085], [40.6690, -73.9800], [40.6765, -73.9885], [40.6810, -73.9990]];
        var at = spots[0];
        if (hasPoint) { var best = -1; spots.forEach(function (sp) { var d = Math.pow(sp[0] - ptLat, 2) + Math.pow((sp[1] - ptLng) * 0.76, 2); if (d > best) { best = d; at = sp; } }); }
        var logo = L.marker(at, { pane: LINE_PANE || undefined, interactive: false,
          icon: L.divIcon({ className: '', iconSize: [46, 46], iconAnchor: [23, 23],
            html: '<img src="/cb6-logo-square.png" alt="Brooklyn Community Board 6" style="width:46px;height:46px;display:block;border-radius:8px;box-shadow:0 2px 6px rgba(0,0,0,.3)">' }) });
        function logoShow() { if (map.getZoom() <= 15) { if (!map.hasLayer(logo)) logo.addTo(map); } else if (map.hasLayer(logo)) map.removeLayer(logo); }
        map.on('zoomend', logoShow);
        viewHome(); logoShow();
      }).catch(function () {});
    }
    var layers = {};
    var status = el.parentNode.querySelector('[data-map-status]');

    function say(msg) { if (status) status.textContent = msg || ''; }

    // ---- the member's own district ----
    var ownFile = bidSlug ? ('/data/districts/bid-' + bidSlug + '.geojson')
                          : ('/data/districts/' + self.folder + '-' + district + '.geojson');
    // the official's district office, as a small round pin with their logo, so the map orients at a glance
    var officeSlug = (location.pathname.split('/')[1] || '');
    var officeAt = null, officeReady = Promise.resolve();
    if (!bidSlug && officeSlug && ['council', 'assembly', 'senate', 'congress', 'borough', 'city', 'state'].indexOf(chamber) > -1) {
      officeReady = getJSON('/data/official-offices.json').then(function (d) {
        var o = d[officeSlug]; if (!o) return;
        officeAt = [o.lat, o.lng];
        if (!document.getElementById('pmap-office-css')) {
          var st = document.createElement('style'); st.id = 'pmap-office-css';
          st.textContent = '.pmap-office{display:flex;flex-direction:column;align-items:center;pointer-events:auto}'
            + '.pmap-office .dot{width:34px;height:34px;border-radius:50%;background:#fff;border:3px solid #f47920;box-shadow:0 2px 6px rgba(0,0,0,.35);overflow:hidden;display:flex;align-items:center;justify-content:center}'
            + '.pmap-office .dot img{width:100%;height:100%;object-fit:contain;display:block}'
            + '.pmap-office .tag{margin-top:3px;background:#0d1b4b;color:#fff;font:700 .62rem/1.2 "DM Sans",sans-serif;padding:2px 6px;border-radius:999px;white-space:nowrap;box-shadow:0 1px 3px rgba(0,0,0,.3)}';
          document.head.appendChild(st);
        }
        var esc2 = function (t) { return String(t || '').replace(/[&<>"]/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]; }); };
        L.marker([o.lat, o.lng], {
          zIndexOffset: 1000,
          icon: L.divIcon({ className: '', iconSize: [120, 56], iconAnchor: [60, 17],
            html: '<div class="pmap-office"><span class="dot">' + (o.icon ? '<img src="' + esc2(o.icon) + '" alt="">' : '') + '</span><span class="tag">District office</span></div>' })
        }).bindTooltip('<b>District office</b><br>' + esc2(o.a1) + '<br>' + esc2(o.a2), { direction: 'top', offset: [0, -14] })
          .bindPopup('<b>' + esc2(o.name) + ' \u00b7 District office</b><br>' + esc2(o.a1) + '<br>' + esc2(o.a2)
            + '<br><a href="https://maps.apple.com/?q=' + encodeURIComponent(o.a1 + ', ' + o.a2) + '" target="_blank" rel="noopener">Directions &#8599;</a>')
          .addTo(map);
      }).catch(function () {});
    }
    getJSON(ownFile).then(function (g) {
      ownGeo = g;
      // The BID is a thin ribbon of frontage. A fill would hide the zoning
      // underneath it, so it gets a white casing and a dark line instead.
      if (bidSlug) {
        L.geoJSON(g, {
          pane: LINE_PANE || undefined,
          style: { color: '#ffffff', weight: 4, opacity: 1, fill: false }
        }).addTo(map);
      }
      var own = L.geoJSON(g, {
        pane: bidSlug ? (LINE_PANE || undefined) : undefined,
        style: bidSlug
          ? { color: BID_LINE, weight: 1.3, opacity: 1, fill: false }
          : { color: self.color, weight: 2.5, fillColor: '#f47920', fillOpacity: 0.14 }
      }).addTo(map);
      homeBounds = own.getBounds();
      // neighborhoods, the district and the borough, so the map reads at a glance
      var dl = bidSlug ? '' : chamber === 'council' ? 'Council District ' + district : chamber === 'assembly' ? 'Assembly District ' + district
        : chamber === 'senate' ? 'Senate District ' + district : chamber === 'congress' ? 'NY-' + district : chamber === 'cb' ? (district.length === 3 ? ({ '1': 'Manhattan', '2': 'Bronx', '3': 'Brooklyn', '4': 'Queens', '5': 'Staten Island' })[district.charAt(0)] + ' CB' + parseInt(district.slice(1), 10) : 'Brooklyn CB' + district) : chamber === 'precinct' ? (function (n) { n = parseInt(n, 10); var s = (n % 100 >= 11 && n % 100 <= 13) ? 'th' : ({ 1: 'st', 2: 'nd', 3: 'rd' })[n % 10] || 'th'; return n + s + ' Precinct'; })(district) : chamber === 'school' ? 'School District ' + district : chamber === 'sector' ? 'Sector ' + district : chamber === 'borough' ? '' : '';
      // the district's name goes where it does not cover the office pin: the middle, or higher or lower in the district
      var labelAt = null;
      officeReady.then(function () {
        if (officeAt && homeBounds) {
          var c = homeBounds.getCenter(), h = homeBounds.getNorth() - homeBounds.getSouth();
          var cands = [[c.lat, c.lng], [c.lat + h * 0.28, c.lng], [c.lat - h * 0.28, c.lng]];
          labelAt = cands.sort(function (a, b) { return Math.abs(b[0] - officeAt[0]) - Math.abs(a[0] - officeAt[0]); })[0];
        }
      withLabels(function (ML) { ML.add(map, { bounds: homeBounds, districtLatLng: labelAt, district: dl, boroughs: chamber === 'borough' ? [({ '1': 'Manhattan', '2': 'Bronx', '3': 'Brooklyn', '4': 'Queens', '5': 'Staten Island', 'brooklyn': 'Brooklyn' })[district] || 'Brooklyn'] : chamber === 'city' ? ['Manhattan', 'Bronx', 'Brooklyn', 'Queens', 'Staten Island'] : undefined }); });
      });
      // a BID is a small shape in a small frame, so it can sit tighter
      if (withCb6) viewHome();
      else if (fitOwn) { var fb = L.latLngBounds(homeBounds.getSouthWest(), homeBounds.getNorthEast()); if (hasPoint) fb.extend([ptLat, ptLng]); map.fitBounds(fb, { padding: [14, 14] }); }
      else if (hasPoint) pointView();
      else map.fitBounds(homeBounds, { padding: bidSlug ? [8, 8] : [14, 14] });
      if (!bidSlug) own.bringToBack();
      if (bidSlug) {
        var nm = (g.features && g.features[0] && g.features[0].properties
          && g.features[0].properties.name) || '';
        var mid = corridorPoint(g);
        if (nm && mid) {
          own.bindTooltip(nm + ' BID', {
            permanent: true, direction: 'center', className: 'pmap-corridor'
          });
          var tt = own.getTooltip && own.getTooltip();
          if (tt && tt.setLatLng) tt.setLatLng(mid);
        }
      }
      startDefaults();
    }).catch(function () {
      if (parkBounds) pointView();   // a park already drawn keeps its whole-park view
      else map.setView(hasPoint ? [ptLat, ptLng] : [40.70, -73.95], hasPoint ? ptZoom : 11);
      startDefaults();
    });

    // ---- overlapping districts from the other two chambers, faint ----
    function overlapLayer(kind, listKey) {
      var c = CHAMBERS[kind];
      var group = L.layerGroup();
      var loaded = false;
      return {
        group: group,
        load: function () {
          if (loaded) return Promise.resolve();
          loaded = true;
          return ovxReady.then(function () {
          if (!homeBounds) return Promise.resolve();
          var jobs = [];
          (ovxList(listKey || kind) || (listKey ? [] : null) || c.codes || (function () { var r = []; for (var i = 1; i <= c.count; i++) r.push(i); return r; })()).forEach(function (i) {
            jobs.push(getJSON('/data/districts/' + c.folder + '-' + i + '.geojson')
              .catch(function () { return null; }));
          });
          say('Loading ' + c.label.toLowerCase() + '\u2026');
          return Promise.all(jobs).then(function (all) {
            all.forEach(function (g) {
              if (!g || !g.features || !g.features[0]) return;
              var lyr = L.geoJSON(g, {
                style: listKey ? { color: c.color, weight: 1.6, opacity: 0.8, dashArray: '4 4', fillColor: c.color, fillOpacity: 0.12 }
                               : { color: c.color, weight: 1, opacity: 0.55, fillColor: c.color, fillOpacity: 0.05 }
              });
              // only draw the ones that actually overlap this member's district
              try {
                if (!ovxList(listKey || kind) && homeBounds && !homeBounds.intersects(lyr.getBounds())) return;
              } catch (e) { return; }
              var num = g.features[0].properties.district;
              var BN = { '1': 'Manhattan', '2': 'Bronx', '3': 'Brooklyn', '4': 'Queens', '5': 'Staten Island' };
              lyr.bindTooltip(kind === 'cb' ? (String(num).length === 3 ? BN[String(num).charAt(0)] + ' CB' + parseInt(String(num).slice(1), 10) : 'Brooklyn CB' + num) : kind === 'congress' ? 'NY-' + num : c.label.replace(' districts', '') + ' District ' + num, { sticky: true });
              group.addLayer(lyr);
            });
            say('');
          });
          });
        }
      };
    }

    OVERLAPS.forEach(function (k) {
      if (!bidSlug && k === chamber) return;
      layers['overlap-' + k] = overlapLayer(k);
    });

    // ---- zoning, live from City Planning ----
    // It queries whatever is in view, so once it is on it has to redraw as the
    // map moves or it silently goes stale the first time somebody pans.
    // a district profile shows zoning only inside its own boundary, cut ahead of time
    // (scripts/district_zoning_clip.py), the way the CB6 home map does
    var clipOwn = !bidSlug && !hasPoint && chamber !== 'city' && chamber !== 'state';
    layers.zoning = (function () {
      var group = L.layerGroup();
      var busy = false, clipped = false;
      function drawZ(g) {
        L.geoJSON(g, {
          pane: FILL_PANE || undefined,
          style: function (f) { var fam = zoneFamily(f.properties.ZONEDIST); return { color: ZONE_FILL[fam], weight: 0.6, opacity: 1, fillColor: ZONE_FILL[fam], fillOpacity: 0.42 }; },
          onEachFeature: function (f, l) { l.bindTooltip(f.properties.ZONEDIST || 'Zoning', { sticky: true }); }
        }).addTo(group);
      }
      function draw() {
        if (clipOwn) {
          if (clipped || busy) return Promise.resolve();
          busy = true; say('Loading zoning\u2026');
          return getSite('/data/districts/zoning/' + self.folder + '-' + district + '.geojson').then(function (g) {
            group.clearLayers(); drawZ(g); clipped = true; say('');
          }).catch(function () { clipOwn = false; busy = false; return draw(); }).then(function () { busy = false; });
        }
        if (busy) return Promise.resolve();
        if (map.getZoom() < 13) {
          group.clearLayers();
          say('Zoom in to see zoning.');
          return Promise.resolve();
        }
        busy = true;
        say('Loading zoning\u2026');
        return arcQuery('nyzd', 'ZONEDIST', map.getBounds(), 2000).then(function (g) {
          group.clearLayers();
          L.geoJSON(g, {
            pane: FILL_PANE || undefined,
            style: function (f) {
              var fam = zoneFamily(f.properties.ZONEDIST);
              return {
                color: ZONE_FILL[fam],
                weight: bidSlug ? 0.4 : 0.6,
                opacity: bidSlug ? 0.5 : 1,
                fillColor: ZONE_FILL[fam],
                fillOpacity: bidSlug ? 0.26 : 0.42
              };
            },
            onEachFeature: function (f, l) { l.bindTooltip(f.properties.ZONEDIST || 'Zoning', { sticky: true }); }
          }).addTo(group);
          say('');
        }).catch(function () {
          say('Zoning did not load at this zoom.');
        }).then(function () { busy = false; });
      }
      return { group: group, load: draw, refresh: draw, legend: true };
    })();

    // ---- land use, live from MapPLUTO ----
    var LU_HEX = {
      '01': '#FEFFA8', '02': '#FCB842', '03': '#B16E00', '04': '#ff8341', '05': '#fc2929',
      '06': '#E362FB', '07': '#E0BEEB', '08': '#44A3D5', '09': '#78D271', '10': '#BAB8B6', '11': '#555555'
    };
    var LU_LABEL = {
      '01': 'One & two family', '02': 'Multi-family walk-up', '03': 'Multi-family elevator',
      '04': 'Mixed residential & commercial', '05': 'Commercial & office', '06': 'Industrial & manufacturing',
      '07': 'Transportation & utility', '08': 'Public facilities & institutions',
      '09': 'Open space & recreation', '10': 'Parking', '11': 'Vacant land'
    };
    layers.landuse = (function () {
      var group = L.layerGroup();
      var done = false;
      return {
        group: group,
        load: function () {
          if (done) return Promise.resolve();
          done = true;
          if (map.getZoom() < 15) { say('Zoom in to see land use lot by lot.'); done = false; return Promise.resolve(); }
          say('Loading land use\u2026');
          return arcQuery('MAPPLUTO', 'LandUse,Address,ZoneDist1', map.getBounds(), 1500).then(function (g) {
            if (clipOwn && g && g.features) g = { type: 'FeatureCollection', features: g.features.filter(function (f) { return f.geometry && midInOwn(f.geometry); }) };
            L.geoJSON(g, {
              pane: FILL_PANE || undefined,
              style: function (f) {
                var k = String(f.properties.LandUse || '').padStart(2, '0');
                var c = LU_HEX[k] || '#d9d6cf';
                return { color: c, weight: 0.4, fillColor: c, fillOpacity: 0.6 };
              },
              onEachFeature: function (f, l) {
                var k = String(f.properties.LandUse || '').padStart(2, '0');
                l.bindTooltip((f.properties.Address || 'Lot') + '<br>' + (LU_LABEL[k] || 'Land use ' + k), { sticky: true });
              }
            }).addTo(group);
            say('');
          }).catch(function () { say('Land use did not load. Try zooming in.'); });
        }
      };
    })();

    // ---- landmarks: historic districts ----
    layers.landmarks = (function () {
      var group = L.layerGroup();
      var done = false;
      return {
        group: group,
        load: function () {
          if (done) return Promise.resolve();
          done = true;
          say('Loading historic districts\u2026');
          return ovxReady.then(function () { return getJSON('/data/historic-districts.geojson'); }).then(function (g) {
            var hl = ovxList('historic');
            if (hl) g = { type: 'FeatureCollection', features: (g.features || []).filter(function (f, i) { return hl.indexOf(String(i)) > -1; }) };
            L.geoJSON(g, {
              style: { color: '#7a5c2e', weight: 1.2, fillColor: '#c8a24a', fillOpacity: 0.3 },
              onEachFeature: function (f, l) {
                l.bindTooltip((f.properties.area_name || 'Historic district')
                  + (f.properties.desdate ? '<br>Designated ' + String(f.properties.desdate).slice(0, 10) : ''), { sticky: true });
              }
            }).addTo(group);
            say('');
          }).catch(function () { say('Historic districts did not load.'); });
        }
      };
    })();

    // ---- business improvement districts ----
    layers.bids = (function () {
      var group = L.layerGroup();
      var done = false;
      var districtNum = parseInt(district, 10);
      function isOwn(p) {
        return chamber === 'council' && p && p.councils && p.councils.indexOf(districtNum) > -1;
      }
      function popup(p) {
        var html = '<b>' + p.name + '</b><br>' + p.borough
          + (p.year ? ' &middot; established ' + p.year : '');
        if (p.councils && p.councils.length) {
          html += '<br>Council district' + (p.councils.length > 1 ? 's ' : ' ') + p.councils.join(', ');
        }
        if (p.url) html += '<br><a href="' + p.url + '" target="_blank" rel="noopener">Visit the BID &#8599;</a>';
        html += '<br><a href="/bids">All 76 BIDs &rarr;</a>';
        return html;
      }
      return {
        group: group,
        load: function () {
          if (done) return Promise.resolve();
          done = true;
          say('Loading business improvement districts\u2026');
          return ovxReady.then(function () { return getJSON('/data/bids.geojson'); }).then(function (g) {
            var drawn = 0;
            (g.features || []).forEach(function (f) {
              var p = f.properties || {};
              if (!ovxHas('bid', p.slug)) return;
              var own = isOwn(p);
              var lyr = L.geoJSON(f, {
                style: own
                  ? { color: '#ea580c', weight: 2.2, fillColor: '#ea580c', fillOpacity: 0.4 }
                  : { color: '#0d1b4b', weight: 1, opacity: 0.5, fillColor: '#0d1b4b', fillOpacity: 0.12 }
              });
              try {
                if (!ovxList('bid') && homeBounds && !homeBounds.intersects(lyr.getBounds())) return;
              } catch (e) { return; }
              lyr.bindTooltip(p.name + (own ? ' \u00b7 in this district' : ''), { sticky: true });
              lyr.bindPopup(popup(p));
              group.addLayer(lyr);
              drawn++;
            });
            say(drawn ? '' : 'No business improvement districts fall in this district.');
          }).catch(function () { say('Business improvement districts did not load.'); });
        }
      };
    })();

    // ---- transportation: subway, bus stops, bike routes for the boroughs in view ----
    layers.transport = (function () {
      var group = L.layerGroup();
      var done = false;
      return {
        group: group,
        load: function () {
          if (done) return Promise.resolve();
          done = true;
          say('Loading transportation\u2026');
          var boros = ['brooklyn', 'manhattan', 'queens', 'bronx', 'statenisland'];
          return Promise.all(boros.map(function (b) {
            return getJSON('/transport-data/' + b + '.json').catch(function () { return null; });
          })).then(function (all) {
            var b = map.getBounds();
            // subway stations as the MTA's own route bullets, one marker per station complex with every line that stops there
            var cx = {};
            all.forEach(function (t) {
              (t && t.subway && t.subway.features ? t.subway.features : []).forEach(function (f) {
                if (!f.geometry || f.geometry.type !== 'Point') return;
                var c = f.geometry.coordinates, p = f.properties || {};
                if (clipOwn ? !inOwn(c[1], c[0]) : !b.pad(0.2).contains([c[1], c[0]])) return;
                var k = p.complex_id || p.station_id || (c[0] + ',' + c[1]);
                var o = cx[k] || (cx[k] = { c: c, name: p.stop_name || p.name || 'Subway', r: [] });
                String(p.daytime_routes || p.routes || '').split(/\s+/).forEach(function (r) { if (r && o.r.indexOf(r) < 0) o.r.push(r); });
              });
            });
            var ORDER = '1234567ACEBDFMGJZLNQRWS';
            Object.keys(cx).forEach(function (k) {
              var o = cx[k], rs = o.r.sort(function (a, z) { return ORDER.indexOf(a) - ORDER.indexOf(z); });
              var html = '<div class="pmap-sub">' + rs.map(function (r) { var st = SUBC[r] || ['#111', '#fff']; return '<span style="background:' + st[0] + ';color:' + st[1] + '">' + r + '</span>'; }).join('') + '</div>';
              var w = 8 + Math.max(1, rs.length) * 19;
              L.marker([o.c[1], o.c[0]], { zIndexOffset: 500,
                icon: L.divIcon({ className: '', iconSize: [w, 24], iconAnchor: [w / 2, 12], html: html }) })
                .bindTooltip('<b>' + String(o.name).replace(/[<>&]/g, '') + '</b><br>' + rs.join(' \u00b7 '), { direction: 'top', offset: [0, -12] })
                .addTo(group);
            });
            // the subway lines themselves, in each line's color
            getSite('/data/nyc-subway-routes.geojson').then(function (rt) {
              (rt.features || []).forEach(function (f) {
                if (clipOwn) { f = lineInOwn(f); if (!f) return; }
                var lyr = L.geoJSON(f, { pane: FILL_PANE || undefined, style: { color: (f.properties || {}).color || '#555', weight: 4, opacity: 0.9 } });
                if (!clipOwn) { try { if (!b.pad(0.2).intersects(lyr.getBounds())) return; } catch (e) { return; } }
                lyr.bindTooltip(String((f.properties || {}).name || 'Subway line').replace(/[<>&]/g, ''), { sticky: true }).addTo(group);
              });
            }).catch(function () {});
            all.forEach(function (t) {
              if (!t) return;
              (t.bike && t.bike.features ? t.bike.features : []).forEach(function (f) {
                if (!f.geometry) return;
                if (clipOwn) { f = lineInOwn(f); if (!f) return; }
                var lyr = L.geoJSON(f, { style: { color: '#009E73', weight: 2, opacity: 0.75 } });
                try { if (!b.intersects(lyr.getBounds())) return; } catch (e) { return; }
                lyr.addTo(group);
              });
            });
            say('');
          }).catch(function () { say('Transportation did not load.'); });
        }
      };
    })();

    // ---- the rest of the BKCB6 map's layers, citywide, drawn for what is in view ----
    function bboxOf(g) { var b = [180, 90, -180, -90]; (function w(c) { if (typeof c[0] === 'number') { if (c[0] < b[0]) b[0] = c[0]; if (c[1] < b[1]) b[1] = c[1]; if (c[0] > b[2]) b[2] = c[0]; if (c[1] > b[3]) b[3] = c[1]; } else c.forEach(w); })(g.coordinates || []); return b; }
    function featsIn(fs, b) { return (fs || []).filter(function (f) { if (!f || !f.geometry) return false; if (!f._bb) f._bb = bboxOf(f.geometry); return !(f._bb[2] < b.getWest() || f._bb[0] > b.getEast() || f._bb[3] < b.getSouth() || f._bb[1] > b.getNorth()); }); }
    function ico(url, w, h) { return L.icon({ iconUrl: url, iconSize: [w, h || w], iconAnchor: [w / 2, (h || w) / 2], className: 'pmap-ico' }); }
    function escT(t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]; }); }
    var TRANSPORT = null;
    function transportData() {
      if (!TRANSPORT) TRANSPORT = Promise.all(['brooklyn', 'manhattan', 'queens', 'bronx', 'statenisland'].map(function (b) {
        return getJSON('/transport-data/' + b + '.json').catch(function () { return null; });
      }));
      return TRANSPORT;
    }
    function viewLayer(o) {
      var group = L.layerGroup(), data = null;
      function draw() {
        group.clearLayers();
        if (o.minZoom && map.getZoom() < o.minZoom) { say('Zoom in to see ' + o.label + '.'); return; }
        o.draw(group, data, map.getBounds().pad(0.2));
      }
      return {
        group: group,
        load: function () {
          if (data) { draw(); return Promise.resolve(); }
          say('Loading ' + o.label + '…');
          return ovxReady.then(function () { return o.fetch(); }).then(function (d) { data = d; say(''); draw(); })
            .catch(function () { say(o.label.charAt(0).toUpperCase() + o.label.slice(1) + ' did not load.'); });
        },
        refresh: function () { if (data) draw(); }
      };
    }
    function speedColor(v) {
      v = String(v || '').replace(/[^0-9]/g, '');
      return { '10': '#166534', '15': '#dc2626', '20': '#2ecc71', '25': '#3498db', '30': '#f1c40f', '35': '#f97316', '40': '#e67e22', '45': '#e74c3c', '50': '#8e44ad' }[v] || '#9ca3af';
    }
    // a bus route's name as the MTA writes it on the bus, in the route's own color
    function busPill(r, c) { return '<span class="pmap-bus" style="background:' + (c || '#0039A6') + '">' + escT(String(r).replace(/-SBS$/, '').replace(/\+$/, '')) + (/-SBS$|\+$/.test(r) ? '<i>SBS</i>' : '') + '</span>'; }
    layers.busroutes = viewLayer({ label: 'bus routes', fetch: transportData, draw: function (g, all, b) {
      var named = {};
      all.forEach(function (t) { if (!t || !t.bus) return; featsIn(t.bus.features, b).forEach(function (f) {
        if (clipOwn) { f = lineInOwn(f); if (!f) return; }
        var p = f.properties || {}, r = p.route_short_name || p.route_id || 'Bus', c = p.display_color || '#2563eb';
        L.geoJSON(f, { style: { color: c, weight: 3, opacity: 0.85 } })
          .bindTooltip(busPill(r, c) + ' ' + escT(p.route_long_name || ''), { sticky: true }).addTo(g);
        // one label per route, at the middle of its longest run in view
        var runs = f.geometry.type === 'LineString' ? [f.geometry.coordinates] : f.geometry.type === 'MultiLineString' ? f.geometry.coordinates : [];
        runs.forEach(function (ln) {
          var mid = ln[Math.floor(ln.length / 2)];
          if (!mid || !b.contains([mid[1], mid[0]])) return;
          if (!named[r] || ln.length > named[r].n) named[r] = { n: ln.length, at: mid, c: c, name: p.route_long_name || '' };
        });
      }); });
      Object.keys(named).forEach(function (r) {
        var o = named[r];
        L.marker([o.at[1], o.at[0]], { zIndexOffset: 400, icon: L.divIcon({ className: '', iconSize: [46, 22], iconAnchor: [23, 11], html: busPill(r, o.c) }) })
          .bindTooltip(busPill(r, o.c) + ' ' + escT(o.name), { direction: 'top', offset: [0, -10] }).addTo(g);
      });
    } });
    layers.busstops = viewLayer({ label: 'bus stops', minZoom: 15, fetch: transportData, draw: function (g, all, b) {
      all.forEach(function (t) { if (!t || !t.busstops) return; featsIn(t.busstops.features, b).forEach(function (f) {
        var p = f.properties || {}, c = f.geometry.coordinates;
        if (!inOwn(c[1], c[0])) return;
        // a stop as its sign: the routes that stop there, each in its own color
        var rs = (p.routes || []).filter(function (r, i, a) { return a.indexOf(r) === i; }), rc = p.route_colors || {};
        var html = '<div class="pmap-busstop">' + rs.map(function (r) { return busPill(r, rc[r]); }).join('') + '</div>';
        var w = 8 + rs.length * 40;
        L.marker([c[1], c[0]], { icon: L.divIcon({ className: '', iconSize: [w, 24], iconAnchor: [w / 2, 12], html: html }) })
          .bindTooltip('<b>' + escT(p.stop_name || 'Bus stop') + '</b><br>' + rs.map(function (r) { return busPill(r, rc[r]); }).join(' '), { direction: 'top', offset: [0, -12] }).addTo(g);
      }); });
    } });
    layers.citibike = viewLayer({ label: 'Citi Bike stations', minZoom: 14, fetch: function () { return getJSON('/data/citibike_station_information.json'); }, draw: function (g, d, b) {
      (((d || {}).data || {}).stations || []).forEach(function (s) {
        if (!b.contains([s.lat, s.lon]) || !inOwn(s.lat, s.lon)) return;
        L.marker([s.lat, s.lon], { icon: ico('/assets/map-icons/citibike.png', 18) }).bindTooltip(escT(s.name) + (s.capacity ? ' &middot; ' + s.capacity + ' docks' : ''), { sticky: true }).addTo(g);
      });
    } });
    layers.speed = viewLayer({ label: 'speed limits', minZoom: 14, fetch: transportData, draw: function (g, all, b) {
      all.forEach(function (t) { if (!t || !t.speed) return; featsIn(t.speed.features, b).forEach(function (f) {
        if (clipOwn) { f = lineInOwn(f); if (!f) return; }
        var p = f.properties || {}, v = p.postvz_sl || p.sl;
        L.geoJSON(f, { style: { color: speedColor(v), weight: 3, opacity: 0.9 } })
          .bindTooltip(escT(p.street || '') + ' &middot; ' + (v ? escT(v) + ' MPH' : 'No posted limit in DOT data'), { sticky: true }).addTo(g);
      }); });
    } });
    layers.parks = viewLayer({ label: 'parks', fetch: function () {
      // a district profile reads parks already cut to its boundary (scripts/district_zoning_clip.py)
      if (clipOwn) return getSite('/data/districts/parks/' + self.folder + '-' + district + '.geojson').catch(function () { clipOwn = false; return getJSON('/data/parks-citywide.geojson'); });
      return getJSON('/data/parks-citywide.geojson');
    }, draw: function (g, d, b) {
      featsIn(d.features, b).forEach(function (f) {
        var p = f.properties || {};
        if (!clipOwn && !shapeInOwn(f.geometry)) return;
        L.geoJSON(f, { style: { color: '#15803d', weight: 1, fillColor: '#22c55e', fillOpacity: 0.32 } })
          .bindTooltip('<b>' + escT(p.n || 'Park') + '</b>' + (p.t ? '<br>' + escT(p.t) : '') + (p.ac ? ' &middot; ' + escT(p.ac) + ' acres' : ''), { sticky: true }).addTo(g);
      });
    } });
    var SCHOOLLOGOS = null;
    function schoolIcon(name, type) {
      var L0 = SCHOOLLOGOS || { exact: {}, patterns: [] }, n = String(name || ''), k = n.toLowerCase();
      if (L0.exact[k]) return L0.exact[k];
      for (var i = 0; i < L0.patterns.length; i++) if (new RegExp(L0.patterns[i][0], 'i').test(n)) return L0.patterns[i][1];
      if (/- PUBLIC|SPECIAL EDUCATION|DISABILITIES/.test(type || '')) return L0.public;
      return null;
    }
    layers.schools = viewLayer({ label: 'schools', minZoom: 13, fetch: function () {
      return Promise.all([getJSON('/data/nyc-facdb-schools.json'), getJSON('/assets/profile-school-logos.json').catch(function () { return null; })])
        .then(function (r) { SCHOOLLOGOS = r[1]; return r[0]; });
    }, draw: function (g, d, b) {
      d.rows.forEach(function (r) {
        if (!b.contains([r[3], r[4]]) || !inOwn(r[3], r[4])) return;
        var u = schoolIcon(r[0], r[1]);
        var m = u ? L.marker([r[3], r[4]], { icon: ico(u, 26) }) : L.circleMarker([r[3], r[4]], { radius: 5, color: '#fff', weight: 1.5, fillColor: '#7c3aed', fillOpacity: 1 });
        m.bindTooltip('<b>' + escT(r[0]) + '</b><br>' + escT(r[1].toLowerCase()) + (r[2] ? '<br>' + escT(r[2]) : ''), { sticky: true }).addTo(g);
      });
    } });
    layers.childcare = viewLayer({ label: 'child care and pre-K', minZoom: 14, fetch: function () { return getJSON('/data/nyc-facdb-childcare.json'); }, draw: function (g, d, b) {
      d.rows.forEach(function (r) {
        if (!b.contains([r[3], r[4]]) || !inOwn(r[3], r[4])) return;
        L.marker([r[3], r[4]], { icon: ico('/assets/map-icons/childcare-nyc.png', 20) })
          .bindTooltip('<b>' + escT(r[0]) + '</b><br>' + escT(r[1].toLowerCase()) + (r[2] ? '<br>' + escT(r[2]) : ''), { sticky: true }).addTo(g);
      });
    } });
    layers.libraries = viewLayer({ label: 'libraries', fetch: function () { return getJSON('/data/nyc_libraries.geojson'); }, draw: function (g, d, b) {
      (d.features || []).forEach(function (f) {
        var p = f.properties || {}, lat = p.latitude, lng = p.longitude;
        if (!isFinite(lat) || !isFinite(lng) || !b.contains([lat, lng]) || !inOwn(lat, lng)) return;
        L.marker([lat, lng], { icon: ico(p.system === 'BPL' ? '/assets/map-icons/library-bpl.png' : '/assets/map-icons/libraries.png', 24) })
          .bindTooltip('<b>' + escT(p.name) + '</b><br>' + escT(p.system_name || '') + (p.address ? '<br>' + escT(p.address) : ''), { sticky: true }).addTo(g);
      });
    } });
    // the NYC Health Map's vaccine sites; a place with a bkcb6.app profile shows its logo and opens its profile
    layers.vaccines = viewLayer({ label: 'vaccine sites', minZoom: 13, fetch: function () { return getJSON('/data/vaccine-sites.json'); }, draw: function (g, d, b) {
      (d.sites || []).forEach(function (v) {
        if (!b.contains([v.lat, v.lng]) || !inOwn(v.lat, v.lng)) return;
        var m = v.i ? L.marker([v.lat, v.lng], { icon: ico(v.i, 24) })
                    : L.circleMarker([v.lat, v.lng], { radius: 5, color: '#fff', weight: 1.5, fillColor: '#0f7b6c', fillOpacity: 1 });
        m.bindTooltip('<b>' + escT(v.name) + '</b><br>' + escT((v.vaccines || []).join(', ')) + '<br>' + escT(v.address), { sticky: true });
        if (v.u) m.on('click', function () { location.href = v.u; });
        m.addTo(g);
      });
    } });
    layers.schooldistricts = viewLayer({ label: 'school districts', fetch: function () {
      return Promise.all(['manhattan', 'bronx', 'brooklyn', 'queens', 'statenisland'].map(function (b) { return getJSON('/data/school-districts-' + b + '.geojson').catch(function () { return null; }); }));
    }, draw: function (g, all, b) {
      all.forEach(function (d) { if (!d) return; (ovxList('school') ? (d.features || []).filter(function (f) { return ovxHas('school', parseInt((f.properties || {}).schooldist, 10)); }) : featsIn(d.features, b)).forEach(function (f) {
        var n = (f.properties || {}).schooldist;
        L.geoJSON(f, { style: { color: '#7c3aed', weight: 2.2, dashArray: '6 4', fillColor: '#7c3aed', fillOpacity: 0.05 } })
          .bindTooltip('Community School District ' + escT(n), { sticky: true }).addTo(g);
      }); });
    } });
    layers.nypd = viewLayer({ label: 'NYPD precincts', fetch: function () { return getJSON('/data/police-precincts-lite.geojson'); }, draw: function (g, d, b) {
      (ovxList('precinct') ? (d.features || []).filter(function (f) { return ovxHas('precinct', (f.properties || {}).precinct); }) : featsIn(d.features, b)).forEach(function (f) {
        var n = (f.properties || {}).precinct;
        var lyr = L.geoJSON(f, { style: { color: '#1e3a8a', weight: 2, fillColor: '#1e3a8a', fillOpacity: 0.05 } })
          .bindTooltip('NYPD ' + escT(n) + ' Precinct', { sticky: true }).addTo(g);
        if (map.getZoom() >= 12) {
          try { L.marker(lyr.getBounds().getCenter(), { icon: ico('/assets/precinct-logos/' + n + '.jpg', 30), interactive: false }).addTo(g); } catch (e) {}
        }
      });
    } });
    layers.fire = viewLayer({ label: 'fire battalions', fetch: function () { return getJSON('/data/fire_battalions.geojson'); }, draw: function (g, d, b) {
      (ovxList('fire') ? (d.features || []).filter(function (f) { return ovxHas('fire', (f.properties || {}).fire_bn); }) : featsIn(d.features, b)).forEach(function (f) {
        L.geoJSON(f, { style: { color: '#b91c1c', weight: 2, fillColor: '#b91c1c', fillOpacity: 0.05 } })
          .bindTooltip('FDNY Battalion ' + escT((f.properties || {}).fire_bn), { sticky: true }).addTo(g);
      });
    } });
    layers.rents = viewLayer({ label: 'rents', fetch: function () { return getJSON('/data/citywide-rents.geojson'); }, draw: function (g, d, b) {
      featsIn(d.features, b).forEach(function (f) {
        var p = f.properties || {};
        L.geoJSON(f, { style: { color: '#ffffff', weight: 1, fillColor: p.city_fill_all || p.fill_color || '#999', fillOpacity: 0.55 } })
          .bindTooltip('<b>' + escT(p.cb_code) + '</b><br>' + escT(p['All Units'] || '') + (p.neighborhoods ? '<br>' + escT(p.neighborhoods) : ''), { sticky: true }).addTo(g);
      });
    } });

    // ---- legend, shown only while a layer that needs one is on ----
    var legend = null;
    function legendHtml() {
      var h = '<div class="lt">Zoning</div>';
      ZONE_LEGEND.forEach(function (z) {
        h += '<div class="li"><span class="sw" style="background:' + ZONE_FILL[z[0]] + '"></span>' + z[1] + '</div>';
      });
      if (bidSlug) h += '<div class="li"><span class="ln"></span>BID boundary</div>';
      return h;
    }
    function showLegend(on) {
      if (!L.control || !L.DomUtil) return;
      if (on && !legend) {
        legend = L.control({ position: 'topright' });
        legend.onAdd = function () {
          // starts folded to its title, so it does not cover the map; a tap opens it
          var d = L.DomUtil.create('div', 'pmap-legend pmap-fold');
          d.innerHTML = legendHtml().replace('<div class="lt">Zoning</div>', '<div class="lt">Zoning key <span class="ar">\u25be</span></div>');
          d.addEventListener('click', function (e) { e.stopPropagation(); d.classList.toggle('pmap-fold'); });
          return d;
        };
        legend.addTo(map);
      } else if (!on && legend) {
        try { map.removeControl(legend); } catch (e) {}
        legend = null;
      }
    }

    // ---- toggles ----
    var toggleWrap = el.parentNode.querySelector('[data-map-toggles]');
    var toggleBtn = {};
    function setLayer(key, on) {
      var b = toggleBtn[key];
      if (b) { b.classList.toggle('on', on); if (b._paint) b._paint(on); }
      if (on) {
        return Promise.resolve(layers[key].load()).then(function () {
          if (!b || b.classList.contains('on')) {
            layers[key].group.addTo(map);
            if (layers[key].legend) showLegend(true);
          }
        });
      }
      map.removeLayer(layers[key].group);
      if (layers[key].legend) showLegend(false);
      return Promise.resolve();
    }
    // the toggles look like the chips on the apps' Home map: an icon tile in the layer's color (or the body's seal)
    // and a plain name; a chip that is on fills with its color
    var G = {
      grid: '<path d="M4 4h4v4H4zM10 4h4v4h-4zM16 4h4v4h-4zM4 10h4v4H4zM10 10h4v4h-4zM16 10h4v4h-4zM4 16h4v4H4zM10 16h4v4h-4zM16 16h4v4h-4z"/>',
      map: '<path d="M3 5.5 8.5 3.5l7 2.5 5.5-2v14.5l-5.5 2-7-2.5L3 20z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M8.5 3.5v14.5M15.5 6v14.5" stroke="currentColor" stroke-width="1.8"/>',
      train: '<path d="M7 3h10a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3zm0 3v4h10V6zm1 7.2a1.3 1.3 0 1 0 0 2.6 1.3 1.3 0 0 0 0-2.6zm8 0a1.3 1.3 0 1 0 0 2.6 1.3 1.3 0 0 0 0-2.6zM7 19h2l-1.5 2.5h-2zm8 0h2l1.5 2.5h-2z"/>',
      bus: '<path d="M6 3h12a2 2 0 0 1 2 2v12a2 2 0 0 1-1 1.7V21h-3v-2H8v2H5v-2.3A2 2 0 0 1 4 17V5a2 2 0 0 1 2-2zm0 3v6h12V6zm1.5 8.5a1.3 1.3 0 1 0 0 2.6 1.3 1.3 0 0 0 0-2.6zm9 0a1.3 1.3 0 1 0 0 2.6 1.3 1.3 0 0 0 0-2.6z"/>',
      stop: '<circle cx="12" cy="9" r="5"/><path d="M11 13h2v8h-2z"/>',
      bike: '<circle cx="6" cy="16" r="3.6" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="18" cy="16" r="3.6" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M6 16l4-7h5l3 7M10 9l2 7h-6M13 6h3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
      gauge: '<path d="M12 4a9 9 0 0 0-9 9 9 9 0 0 0 1.4 4.8h15.2A9 9 0 0 0 21 13a9 9 0 0 0-9-9zm4.6 4.2-3.3 5.3a1.6 1.6 0 1 1-2.2-1.6z"/>',
      tree: '<path d="M12 2a5 5 0 0 0-4.6 3A4.5 4.5 0 0 0 4 9.5 4.5 4.5 0 0 0 8.5 14H11v4.5H8.5V21h7v-2.5H13V14h2.5A4.5 4.5 0 0 0 20 9.5 4.5 4.5 0 0 0 16.6 5 5 5 0 0 0 12 2z"/>',
      school: '<path d="M12 3 1 9l11 6 9-4.9V17h2V9zM5 13.2V17c0 1.7 3.1 3.5 7 3.5s7-1.8 7-3.5v-3.8l-7 3.8z"/>',
      child: '<circle cx="12" cy="5" r="2.6"/><path d="M8.5 9h7l1.5 6h-2.2l-.8 6h-4l-.8-6H7z"/>',
      book: '<path d="M4 4.5C6.5 3.5 9.5 3.5 11.2 5v15c-1.7-1.5-4.7-1.5-7.2-.5zM12.8 5c1.7-1.5 4.7-1.5 7.2-.5v15c-2.5-1-5.5-1-7.2.5z"/>',
      shot: '<path d="M10 3h4v2h-1v2h3v2h-1v9l-3 3-3-3V9H8V7h3V5h-1z"/>',
      shield: '<path d="M12 2 4 5v6c0 5 3.4 9.4 8 11 4.6-1.6 8-6 8-11V5z"/>',
      people: '<circle cx="8" cy="8" r="3"/><circle cx="16.5" cy="8" r="3"/><path d="M2 19c0-3.3 2.7-6 6-6s6 2.7 6 6zM13.5 19c0-1.7-.6-3.3-1.6-4.6.9-.9 2.2-1.4 4.6-1.4 3.3 0 5.5 2.7 5.5 6z"/>',
      store: '<path d="M3 4h18l1 5a3 3 0 0 1-5 2.2A3 3 0 0 1 12 11a3 3 0 0 1-5 .2A3 3 0 0 1 2 9zM4 13h16v8H4zm4 2v4h4v-4z"/>',
      home: '<path d="M12 3 2 11h3v10h5v-6h4v6h5V11h3z"/>',
      columns: '<path d="M12 2 2 7h20zM4 9h3v9H4zm6.5 0h3v9h-3zM17 9h3v9h-3zM2 20h20v2H2z"/>'
    };
    var CHIP = {
      landuse: ['#8a5a2b', 'grid'], zoning: ['#7c3aed', 'map'], transport: ['#0039a6', 'train'], busroutes: ['#2563eb', 'bus'],
      busstops: ['#3b82f6', 'stop'], citibike: ['#0f7cc4', 'bike'], speed: ['#dc2626', 'gauge'], parks: ['#15803d', 'tree'],
      schools: ['#4242d7', 'school'], childcare: ['#db2777', 'child'], libraries: ['#3d5aad', 'book'], vaccines: ['#0f7b6c', 'shot'],
      schooldistricts: ['#4242d7', 'school'], landmarks: ['#7a5c2e', null, '/assets/map-chips/lpc.png'], nypd: ['#1e3a8a', 'shield'],
      fire: ['#b91c1c', null, '/assets/map-chips/fdny.png'], bids: ['#ea580c', 'store'], rents: ['#0f766e', 'home'],
      'overlap-council': ['#0d1b4b', null, '/assets/map-chips/council.png'], 'overlap-assembly': ['#1a7a4a', null, '/assets/map-chips/assembly.png'],
      'overlap-senate': ['#0f766e', null, '/assets/map-chips/senate.png'], 'overlap-congress': ['#b45309', null, '/assets/map-chips/congress.png'],
      'overlap-cb': ['#be185d', 'people']
    };
    (function () {
      if (document.getElementById('pmap-chip-css')) return;
      var st = document.createElement('style'); st.id = 'pmap-chip-css';
      st.textContent = '.mtools{gap:8px !important}'
        + '.mtools .mtog{display:inline-flex;align-items:center;gap:9px;font-family:"DM Sans",sans-serif !important;font-size:.92rem !important;font-weight:600 !important;letter-spacing:0 !important;text-transform:none !important;color:#0d1b4b !important;background:#fff !important;border:1.5px solid #e5e2db !important;border-radius:999px !important;padding:5px 14px 5px 5px !important;cursor:pointer;line-height:1.2;text-align:left}'
        + '.mtools .mtog .ic{flex:0 0 auto;width:30px;height:30px;border-radius:8px;display:flex;align-items:center;justify-content:center;color:#fff}'
        + '.mtools .mtog .ic svg{width:19px;height:19px;fill:currentColor}'
        + '.mtools .mtog .ic.seal{border-radius:50%;background:#fff;overflow:hidden}'
        + '.mtools .mtog .ic.seal img{width:100%;height:100%;object-fit:contain;display:block}'
        + '.mtools .mtog.on{color:#fff !important}'
        + '.mtools .mtog.on .ic:not(.seal){background:#fff !important}'
        + '.mtools .mtog .tx small{display:block;font-size:.72rem;font-weight:500;opacity:.75}'
        + '.mtools .mtsec{flex:0 0 100%;font-family:"DM Mono",monospace;font-size:.68rem;letter-spacing:.1em;text-transform:uppercase;color:#6b6760;font-weight:700;margin:10px 0 0}';
      document.head.appendChild(st);
    })();
    function chipFor(key) {
      var k = key.replace(/^minor-/, 'overlap-');
      return CHIP[k] || ['#0d1b4b', 'map'];
    }
    function makeChip(key, label) {
      var c = chipFor(key);
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'mtog';
      var ic = document.createElement('span');
      if (c[2]) { ic.className = 'ic seal'; ic.innerHTML = '<img src="' + c[2] + '" alt="">'; }
      else { ic.className = 'ic'; ic.style.background = c[0]; ic.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + G[c[1]] + '</svg>'; }
      var tx = document.createElement('span'); tx.className = 'tx'; tx.textContent = label;
      b.appendChild(ic); b.appendChild(tx);
      b.addEventListener('click', function () {
        var on = !b.classList.contains('on');
        setLayer(key, on);
      });
      b._paint = function (on) {
        b.style.setProperty('background', on ? c[0] : '#fff', 'important');
        b.style.setProperty('border-color', on ? c[0] : '#e5e2db', 'important');
        if (!c[2]) ic.style.color = on ? c[0] : '#fff';
      };
      return b;
    }
    function setChipText(b, label, sub) {
      var tx = b && b.querySelector('.tx'); if (!tx) return;
      tx.textContent = label;
      if (sub) { var sm = document.createElement('small'); sm.textContent = sub; tx.appendChild(sm); }
    }
    function addToggle(key, label) {
      if (!toggleWrap || !layers[key]) return;
      var b = makeChip(key, label);
      toggleBtn[key] = b;
      toggleWrap.appendChild(b);
    }
    function addSection(text) {
      if (!toggleWrap) return;
      var d = document.createElement('div'); d.className = 'mtsec'; d.textContent = text; toggleWrap.appendChild(d);
    }

    // a view-scoped layer goes stale the moment the map moves
    var moveTimer = null;
    map.on('moveend', function () {
      clearTimeout(moveTimer);
      moveTimer = setTimeout(function () {
        Object.keys(layers).forEach(function (k) {
          if (layers[k].refresh && map.hasLayer(layers[k].group)) layers[k].refresh();
        });
      }, 400);
    });

    // On a BID page the boundary is a thin ribbon of frontage. Alone on a grey
    // basemap it says nothing, so the zoning underneath it starts switched on.
    function startDefaults() {
      if ((!bidSlug && !startZoning) || parkId || startDefaults.done) return;  // a park opens on the park itself
      startDefaults.done = true;
      setLayer('zoning', true);
    }
    // once the overlap index is in: drop toggles with nothing in this district, and say which ones each shows
    ovxReady.then(function () {
      if (!OVX) return;
      var NAME = { council: 'City Council', assembly: 'State Assembly', senate: 'State Senate', congress: 'Congress', cb: 'Community boards' };
      var BN = { '1': 'MN', '2': 'BX', '3': 'BK', '4': 'QN', '5': 'SI' };
      var FMT = { cb: function (c) { return BN[c.charAt(0)] + parseInt(c.slice(1), 10); }, congress: function (n) { return 'NY-' + n; } };
      var WORD = { council: 'District', assembly: 'District', senate: 'District', congress: '', cb: '' };
      function ids(k, l) { var f = FMT[k] || String; var w = l.map(f).join(', '); return (WORD[k] ? (l.length > 1 ? 'Districts ' : 'District ') : '') + w; }
      function setT(key, kind, label, sub) {
        var b = toggleBtn[key]; if (!b) return;
        var l = ovxList(kind);
        if (!l) return;
        if (!l.length) { b.remove(); delete toggleBtn[key]; return; }
        setChipText(b, label, sub(l));
      }
      // the small but real overlaps (a few blocks, from the election districts) get a chip of their own
      OVERLAPS.forEach(function (k) {
        var l = ovxList(k + '_minor'); if (!l || !l.length || (!bidSlug && k === chamber)) return;
        var key = 'minor-' + k; layers[key] = overlapLayer(k, k + '_minor');
        var b = makeChip(key, NAME[k]); setChipText(b, NAME[k] + ', a few blocks', ids(k, l));
        toggleBtn[key] = b;
        var after = toggleBtn['overlap-' + k];
        if (after && after.parentNode) after.parentNode.insertBefore(b, after.nextSibling);
        else if (toggleWrap) toggleWrap.appendChild(b);
      });
      OVERLAPS.forEach(function (k) { setT('overlap-' + k, k, NAME[k], function (l) { return ids(k, l); }); });
      setT('schooldistricts', 'school', 'School districts', function (l) { return (l.length > 1 ? 'Districts ' : 'District ') + l.join(', '); });
      setT('nypd', 'precinct', 'NYPD precincts', function (l) { return l.map(function (n) { return n + ({ 1: 'st', 2: 'nd', 3: 'rd' }[n % 10] && !(n % 100 >= 11 && n % 100 <= 13) ? { 1: 'st', 2: 'nd', 3: 'rd' }[n % 10] : 'th'); }).join(', '); });
      setT('fire', 'fire', 'Fire battalions', function (l) { return (l.length > 1 ? 'Battalions ' : 'Battalion ') + l.join(', '); });
      setT('bids', 'bid', 'Business improvement districts', function (l) { return l.length + ' in the district'; });
      setT('landmarks', 'historic', 'Historic districts', function (l) { return l.length + ' in the district'; });
    });

    // the toggle strip starts closed so it does not swallow the page
    var togBtn = el.parentNode.querySelector('[data-map-toggle-btn]');
    // as on the apps' Home map, the chips are always out: no button to open them
    if (togBtn && toggleWrap) { toggleWrap.hidden = false; togBtn.style.display = 'none'; }
    if (togBtn && toggleWrap) {
      togBtn.addEventListener('click', function () {
        var on = toggleWrap.hidden;
        toggleWrap.hidden = !on;
        togBtn.setAttribute('aria-expanded', on ? 'true' : 'false');
      });
    }
    addSection('On the map');
    addToggle('landuse', 'Land use');
    addToggle('zoning', 'Zoning');
    addToggle('transport', 'Subway and bike lanes');
    addToggle('busroutes', 'Bus routes');
    addToggle('busstops', 'Bus stops');
    addToggle('citibike', 'Citi Bike');
    addToggle('speed', 'Speed limits');
    addToggle('parks', 'Parks');
    addToggle('schools', 'Schools');
    addToggle('childcare', 'Child care and pre-K');
    addToggle('libraries', 'Libraries');
    addToggle('vaccines', 'Vaccine sites');
    addToggle('landmarks', 'Historic districts');
    addToggle('bids', 'Business improvement districts');
    addToggle('rents', 'Rents');
    addSection('What overlaps it');
    var OVNAME = { council: 'City Council', assembly: 'State Assembly', senate: 'State Senate', congress: 'Congress', cb: 'Community boards' };
    OVERLAPS.forEach(function (k) {
      if (!bidSlug && k === chamber) return;
      addToggle('overlap-' + k, OVNAME[k]);
    });
    // which school district a shop or restaurant sits in means nothing to anyone looking at it: businesses leave it out
    if (!/^\/(biz|pharmacy|supermarket|liquor)\//.test(location.pathname)) addToggle('schooldistricts', 'School districts');
    addToggle('nypd', 'NYPD precincts');
    addToggle('fire', 'Fire battalions');

    // ---- address search and pin drop ----
    var form = el.parentNode.querySelector('[data-map-search]') || el.parentNode.querySelector('.msearch');
    if (form) {
      var input = form.querySelector('input');
      var btn = form.querySelector('button:not([data-map-reset])');
      function drop(lat, lng, label) {
        if (pin) map.removeLayer(pin);
        pin = L.marker([lat, lng]).addTo(map);
        pin.bindPopup('<b>' + label + '</b><br>'
          + '<a href="/citywide-search.html?address=' + encodeURIComponent(label) + '">Open the full lot record &rarr;</a>').openPopup();
        map.setView([lat, lng], Math.max(map.getZoom(), 16));
      }
      function run() {
        var q = (input.value || '').trim();
        if (!q) return;
        say('Searching\u2026');
        getJSON(GEO + '/search?size=1&text=' + encodeURIComponent(q)).then(function (d) {
          var f = d.features && d.features[0];
          if (!f) { say('No match for that address.'); return; }
          say('');
          drop(f.geometry.coordinates[1], f.geometry.coordinates[0], f.properties.label.replace(', USA', ''));
        }).catch(function () { say('Address search did not respond.'); });
      }
      if (btn) btn.addEventListener('click', function (e) { e.preventDefault(); run(); });
      if (input) input.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); run(); } });
    }

    // click anywhere to drop a pin
    map.on('click', function (ev) {
      say('Looking up that spot\u2026');
      getJSON(GEO + '/reverse?point.lat=' + ev.latlng.lat + '&point.lon=' + ev.latlng.lng + '&size=1')
        .then(function (d) {
          var f = d.features && d.features[0];
          var label = f ? f.properties.label.replace(', USA', '') : 'This spot';
          say('');
          if (pin) map.removeLayer(pin);
          pin = L.marker(ev.latlng).addTo(map);
          pin.bindPopup('<b>' + label + '</b><br>'
            + '<a href="/citywide-search.html?address=' + encodeURIComponent(label) + '">Open the full lot record &rarr;</a>').openPopup();
        }).catch(function () { say(''); });
    });

    var reset = el.parentNode.querySelector('[data-map-reset]');
    if (reset) reset.addEventListener('click', function () {
      if (pin) { map.removeLayer(pin); pin = null; }
      if (withCb6) viewHome();
      else if (homeBounds) map.fitBounds(homeBounds, { padding: [14, 14] });
    });

    // Hand the page a handle on the map so a directory alongside it can put its
    // own pins up. Read only as far as this file is concerned.
    el._pmap = {
      map: map,
      homeBounds: function () { return homeBounds; },
      pane: LINE_PANE
    };
    try {
      el.dispatchEvent(new CustomEvent('profile-map-ready', { bubbles: true }));
    } catch (e) {}

    setTimeout(function () { map.invalidateSize(); }, 300);

    // inside a collapsed <details> the map has no size until it is opened
    var fold = el.closest ? el.closest('details') : null;
    if (fold) {
      fold.addEventListener('toggle', function () {
        if (!fold.open) return;
        setTimeout(function () {
          map.invalidateSize();
          if (withCb6) viewHome();
          else if (hasPoint) pointView();
          else if (homeBounds) map.fitBounds(homeBounds, { padding: [14, 14] });
        }, 60);
      });
    }
  }

  function boot() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-profile-map]'), init);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
