/* The district in numbers: on each Council, Assembly, State Senate and Congress profile.
   <div data-district-dash="council-39"></div> reads /data/dashboards/council-39.json (scripts/district_dashboards.py).
   Every figure is as published for the district itself: population from the body that drew the lines, 311 requests
   counted by district. Figures that only exist by community district are left to each community board's page. */
(function () {
  'use strict';
  var CAT = { parking: ['Parking and vehicles', '#c1121f'], housing: ['Housing and buildings', '#2f5fa8'], noise: ['Noise', '#e8a33d'],
    streets: ['Streets and sidewalks', '#1f8a80'], sanitation: ['Sanitation', '#5c9a3a'], social: ['Social services and police', '#5f6b7a'],
    snow: ['Snow and ice', '#7fd4e8'], food: ['Food and business', '#8e4ec6'], graffiti: ['Graffiti', '#d9558f'], trees: ['Trees', '#2f6b3f'],
    other: ['Other', '#a8a49c'] };
  var RACE = ['#0d1b4b', '#f47920', '#0f766e', '#7c3aed', '#a8a49c'];
  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[m]; }); }
  function fmt(n) { return Number(n).toLocaleString('en-US'); }
  function pct(a, b) { return b ? Math.round(a / b * 1000) / 10 : 0; }
  function css() {
    if (document.getElementById('ddash-css')) return;
    var s = document.createElement('style'); s.id = 'ddash-css';
    s.textContent = '.dd{font-family:"DM Sans",sans-serif;color:#0d1b4b}'
      + '.dd-tiles{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin:4px 0 16px}'
      + '@media(min-width:640px){.dd-tiles{grid-template-columns:repeat(4,1fr)}}'
      + '.dd-tile{background:#fff;border:1.5px solid #e5e2db;border-radius:14px;padding:12px 14px}'
      + '.dd-tile .v{font-size:1.55rem;font-weight:800;line-height:1.1;letter-spacing:-.01em}'
      + '.dd-tile .v.sm{font-size:1rem;line-height:1.25}'
      + '.dd-tile .k{font-family:"DM Mono",monospace;font-size:.62rem;letter-spacing:.08em;text-transform:uppercase;color:#6b6760;margin-top:6px;line-height:1.35}'
      + '.dd-card{background:#fff;border:1.5px solid #e5e2db;border-radius:14px;padding:14px 16px;margin:0 0 14px}'
      + '.dd-card h3{margin:0 0 2px;font-size:1.02rem;font-weight:800}'
      + '.dd-card .sub{font-size:.8rem;color:#6b6760;margin:0 0 12px}'
      + '.dd-pie{display:grid;grid-template-columns:140px minmax(0,1fr);gap:18px;align-items:center;margin-top:6px}@media(max-width:480px){.dd-pie{grid-template-columns:112px minmax(0,1fr);gap:12px}}'
      + '.dd-ring{display:block;width:100%;height:auto}.dd-ring .m{font:800 18px "DM Sans",sans-serif;fill:#0d1b4b}.dd-ring .u{font:500 10.5px "DM Sans",sans-serif;fill:#6b7280}'
      + '.dd-lg{list-style:none;margin:0;padding:0}.dd-lg li{display:flex;align-items:center;gap:7px;font-size:.84rem;line-height:1.25;padding:3px 0}.dd-lg i{flex:none;width:10px;height:10px;border-radius:3px}'
      + '.dd-lg span{flex:1;min-width:0}.dd-lg b{flex:none;font-weight:700}.dd-lg small{flex:none;width:46px;text-align:right;font:500 .74rem "DM Mono",monospace;color:#6b7280}'
      + '.dd-row{display:grid;grid-template-columns:minmax(110px,40%) 1fr auto;align-items:center;gap:10px;margin:7px 0;font-size:.86rem}'
      + '.dd-bar{height:14px;border-radius:7px;background:#f1efe9;overflow:hidden}'
      + '.dd-bar span{display:block;height:100%;border-radius:7px}'
      + '.dd-row .n{font-family:"DM Mono",monospace;font-size:.75rem;color:#374151;white-space:nowrap;text-align:right}'
      + '.dd-cols{display:flex;align-items:flex-end;gap:8px;height:150px;margin:8px 0 4px;padding-top:18px}'
      + '.dd-col{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;min-width:0}'
      + '.dd-col .b{width:100%;max-width:46px;border-radius:7px 7px 0 0;background:#0d1b4b;position:relative}'
      + '.dd-col .b.ytd{background:repeating-linear-gradient(45deg,#f47920,#f47920 5px,#f9a466 5px,#f9a466 10px)}'
      + '.dd-col .t{font-family:"DM Mono",monospace;font-size:.6rem;color:#374151;margin-bottom:3px;white-space:nowrap}'
      + '.dd-col .y{font-family:"DM Mono",monospace;font-size:.68rem;color:#6b6760;margin-top:5px}'
      + '.dd-chips{display:flex;flex-wrap:wrap;gap:8px}'
      + '.dd-chip{display:inline-flex;align-items:center;gap:8px;border:1.5px solid #e5e2db;border-radius:999px;padding:4px 12px 4px 4px;text-decoration:none;color:#0d1b4b;font-weight:600;font-size:.88rem;background:#fff}'
      + '.dd-chip img{width:28px;height:28px;border-radius:50%;object-fit:contain;background:#fff}'
      + '.dd-chip small{display:block;font-weight:500;font-size:.7rem;color:#6b6760}'
      + '.dd-tbl{overflow-x:auto;-webkit-overflow-scrolling:touch}'
      + '.dd-tbl table{border-collapse:collapse;width:100%;min-width:640px;font-size:.84rem}'
      + '.dd-tbl th{font-family:"DM Mono",monospace;font-size:.6rem;letter-spacing:.06em;text-transform:uppercase;color:#6b6760;text-align:right;padding:6px 8px;border-bottom:1.5px solid #e5e2db;vertical-align:bottom}'
      + '.dd-tbl th:first-child,.dd-tbl td:first-child{text-align:left}'
      + '.dd-tbl th small,.dd-tbl td small{display:block;text-transform:none;letter-spacing:0;font-size:.62rem;color:#9ca3af;font-weight:400}'
      + '.dd-tbl td{text-align:right;padding:7px 8px;border-bottom:1px solid #f1efe9;font-weight:600}'
      + '.dd-tbl td a{color:#0d1b4b}' + '.dd-tbl td:first-child,.dd-tbl th:first-child{white-space:nowrap;min-width:120px}' + '.dd-tbl td{white-space:nowrap}' + '.dd-tbl th{min-width:96px}'
      + '.dd-tbl tr.city td{color:#6b6760;font-weight:500}'
      + '.dd-src{font-family:"DM Mono",monospace;font-size:.62rem;color:#6b6760;line-height:1.5;margin-top:4px}';
    document.head.appendChild(s);
  }
  // a circle graph with its legend: each part's share of the total, the count and the percent beside it
  var RING = ['#2f5fa8', '#e8a33d', '#1f8a80', '#8e4ec6', '#c1121f', '#5c9a3a', '#7fd4e8', '#d9558f', '#5f6b7a', '#2f6b3f', '#a8a49c'];
  function circle(rows, total, color, mid, under) {
    var sum = rows.reduce(function (a, r) { return a + r[1]; }, 0), tot = Math.max(total || 0, sum) || 1, R = 44, C = 2 * Math.PI * R, off = 0;
    var col = function (r, i) { return typeof color === 'function' ? color(r, i) : (color || RING[i % RING.length]); };
    var s = '<svg class="dd-ring" viewBox="0 0 120 120" role="img" aria-label="' + esc(rows.map(function (r) { return r[0] + ' ' + pct(r[1], tot) + '%'; }).join(', ')) + '"><circle cx="60" cy="60" r="' + R + '" fill="none" stroke="#eef1f5" stroke-width="17"/>';
    rows.forEach(function (r, i) {
      var len = r[1] / tot * C; if (len <= 0) return; var gap = len > 3 ? 1.2 : 0;
      s += '<circle cx="60" cy="60" r="' + R + '" fill="none" stroke="' + col(r, i) + '" stroke-width="17" stroke-dasharray="' + (len - gap).toFixed(2) + ' ' + (C - len + gap).toFixed(2) + '" stroke-dashoffset="' + (-off).toFixed(2) + '" transform="rotate(-90 60 60)"><title>' + esc(r[0]) + ': ' + fmt(r[1]) + '</title></circle>';
      off += len;
    });
    s += (mid ? '<text x="60" y="' + (under ? 59 : 65) + '" text-anchor="middle" class="m">' + esc(mid) + '</text>' : '') + (under ? '<text x="60" y="74" text-anchor="middle" class="u">' + esc(under) + '</text>' : '') + '</svg>';
    return '<div class="dd-pie">' + s + '<ul class="dd-lg">' + rows.map(function (r, i) { return '<li><i style="background:' + col(r, i) + '"></i><span>' + esc(r[0]) + '</span><b>' + fmt(r[1]) + '</b><small>' + pct(r[1], tot) + '%</small></li>'; }).join('') + '</ul></div>';
  }
  function short(n) { return n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 0 : 1) + 'M' : n >= 1e4 ? Math.round(n / 1e3) + 'K' : fmt(n); }
  function bars(rows, total, color) {
    var max = Math.max.apply(null, rows.map(function (r) { return r[1]; }).concat([1]));
    return rows.map(function (r, i) {
      var c = typeof color === 'function' ? color(r, i) : color;
      return '<div class="dd-row"><span>' + esc(r[0]) + '</span><span class="dd-bar"><span style="width:' + (r[1] / max * 100).toFixed(1) + '%;background:' + c + '"></span></span>'
        + '<span class="n">' + fmt(r[1]) + (total ? ' · ' + pct(r[1], total) + '%' : '') + '</span></div>';
    }).join('');
  }
  function housing(key) {
    var H = X.h, e = H && H.d && H.d[key];
    if (!e) return '';
    var yrs = H.years || [], B = 0, L = 0, mx = 1;
    yrs.forEach(function (y) { B += e.built[y] || 0; L += e.lost[y] || 0; mx = Math.max(mx, e.built[y] || 0, e.lost[y] || 0); });
    var h = '<div class="dd-card"><h3>Homes</h3><p class="sub">Homes in the district today, and what has been built, lost and started since ' + esc(yrs[0]) + '</p><div class="dd-tiles" style="margin-bottom:0">';
    var t = [];
    if (e.homes != null) t.push([fmt(e.homes), 'Homes today']);
    t.push([fmt(B), 'Homes built since ' + yrs[0]]);
    t.push([fmt(L), 'Homes lost since ' + yrs[0]]);
    t.push([fmt(e.under), 'Homes under construction']);
    h += t.map(function (x) { return '<div class="dd-tile"><div class="v">' + x[0] + '</div><div class="k">' + esc(x[1]) + '</div></div>'; }).join('') + '</div></div>';
    // built and lost, by year
    var W = 340, top = 14, up = 104, down = 46, base = top + up, n = yrs.length, cw = (W - 8) / n, bw = Math.max(4, cw * 0.62);
    var lmx = Math.max.apply(null, yrs.map(function (y) { return e.lost[y] || 0; }).concat([1]));
    var bmx = Math.max.apply(null, yrs.map(function (y) { return e.built[y] || 0; }).concat([1]));
    var sc = Math.max(bmx / up, lmx / down);
    var g = '';
    yrs.forEach(function (y, i) {
      var x = 4 + i * cw + (cw - bw) / 2, b = e.built[y] || 0, l = e.lost[y] || 0, bh = b / sc, lh = l / sc;
      g += '<rect x="' + x.toFixed(1) + '" y="' + (base - bh).toFixed(1) + '" width="' + bw.toFixed(1) + '" height="' + bh.toFixed(1) + '" rx="2" fill="#0d1b4b"><title>' + y + ': ' + fmt(b) + ' built</title></rect>'
        + '<rect x="' + x.toFixed(1) + '" y="' + base + '" width="' + bw.toFixed(1) + '" height="' + lh.toFixed(1) + '" rx="2" fill="#f47920"><title>' + y + ': ' + fmt(l) + ' lost</title></rect>';
      if (i % 2 === 0 || i === n - 1) g += '<text x="' + (x + bw / 2).toFixed(1) + '" y="' + (base + down + 14) + '" text-anchor="middle" font-size="9" font-family="DM Mono,monospace" fill="#6b6760">’' + y.slice(2) + (y === H.partial_year ? '*' : '') + '</text>';
    });
    var peak = yrs.reduce(function (a, y) { return (e.built[y] || 0) > (e.built[a] || 0) ? y : a; }, yrs[0]);
    h += '<div class="dd-card"><h3>Homes built and lost, by year</h3><p class="sub">Blue is homes built (new buildings and alterations that add homes). Orange is homes lost (demolitions and alterations that remove homes).</p>'
      + '<svg viewBox="0 0 ' + W + ' ' + (base + down + 20) + '" role="img" aria-label="Homes built and lost each year" style="width:100%;height:auto;display:block">'
      + '<line x1="0" x2="' + W + '" y1="' + base + '" y2="' + base + '" stroke="#a8a49c" stroke-width="1"/>' + g
      + '<text x="4" y="10" font-size="9" font-family="DM Mono,monospace" fill="#6b6760">Most built: ' + fmt(e.built[peak] || 0) + ' in ' + peak + '</text></svg>'
      + '<details style="margin-top:8px"><summary style="font-size:.84rem;font-weight:700;cursor:pointer">See the numbers for each year</summary><div style="overflow-x:auto"><table style="border-collapse:collapse;font-size:.82rem;width:100%;margin-top:6px"><thead><tr><th style="text-align:left;padding:4px 6px">Year</th><th style="text-align:right;padding:4px 6px">Built</th><th style="text-align:right;padding:4px 6px">Lost</th><th style="text-align:right;padding:4px 6px">Net</th></tr></thead><tbody>'
      + yrs.map(function (y) { var b = e.built[y] || 0, l = e.lost[y] || 0; return '<tr style="border-top:1px solid #e5e2db"><td style="padding:4px 6px">' + y + (y === H.partial_year ? '*' : '') + '</td><td style="text-align:right;padding:4px 6px">' + fmt(b) + '</td><td style="text-align:right;padding:4px 6px">' + fmt(l) + '</td><td style="text-align:right;padding:4px 6px">' + (b - l > 0 ? '+' : '') + fmt(b - l) + '</td></tr>'; }).join('')
      + '</tbody></table></div></details>'
      + '<div class="dd-src">* ' + esc(H.partial_year) + ' is not a full year: it counts jobs completed so far in the City’s latest file. Under construction: ' + fmt(e.under) + ' homes in ' + fmt(e.under_jobs) + ' permitted jobs not yet completed.</div></div>';
    if (e.lu && e.lu.length) {
      var res = e.lu.filter(function (r) { return r[1] > 0; }).map(function (r) { return [r[0], r[1]]; }).sort(function (a, b) { return b[1] - a[1]; });
      if (res.length) h += '<div class="dd-card"><h3>What kind of buildings the homes are in</h3><p class="sub">Homes by the kind of lot they sit on</p>' + circle(res, e.homes, null, short(e.homes), 'homes') + '</div>';
      var area = e.lu.reduce(function (a, r) { return a + r[2]; }, 0), amx = Math.max.apply(null, e.lu.map(function (r) { return r[2]; }).concat([1]));
      h += '<div class="dd-card"><h3>What the land is used for</h3><p class="sub">Share of the district’s lot area, across ' + fmt(e.lots) + ' tax lots. Streets and water are not lots.</p>'
        + e.lu.map(function (r) { return '<div class="dd-row"><span>' + esc(r[0]) + '</span><span class="dd-bar"><span style="width:' + (r[2] / amx * 100).toFixed(1) + '%;background:#0f766e"></span></span><span class="n">' + pct(r[2], area) + '%</span></div>'; }).join('') + '</div>';
    }
    h += '<div class="dd-card"><h3>Historic districts</h3>';
    if (e.hd && e.hd.length) {
      h += '<p class="sub">' + e.hd.length + ' historic district' + (e.hd.length === 1 ? '' : 's') + ' designated by the Landmarks Preservation Commission, in whole or in part</p><div style="font-size:.88rem;line-height:1.5">'
        + e.hd.map(function (x) { return '<div style="padding:6px 0;border-top:1px solid #e5e2db"><b>' + esc(x.n) + '</b><br><span style="color:#6b6760;font-size:.8rem">Designated ' + esc(x.y) + (x['in'] < 100 ? ' · ' + x['in'] + '% of it is in this district' : '') + '</span></div>'; }).join('') + '</div>';
    } else h += '<p class="sub" style="margin:0">No historic district in this district.</p>';
    h += '</div><div class="dd-src">Homes and land use: ' + esc(H.src_homes) + '. Built, lost and under construction: ' + esc(H.src_jobs) + '. Historic districts: ' + esc(H.src_hd) + '.</div>';
    return h;
  }
  function render(el, d) {
    css();
    var h = '<div class="dd">', p = d.population, s = d['311'] || {}, yrs = Object.keys(s.years || {}).sort();
    var now = new Date().getFullYear(), full = yrs.filter(function (y) { return +y < now; }), last = full[full.length - 1], cur = String(now);
    var cats = (s.cats || {})[last] || {};
    var tiles = [];
    if (p) tiles.push(['<div class="v">' + fmt(p.pop) + '</div>', 'Residents · ' + esc(p.pop_label)]);
    if (last) tiles.push(['<div class="v">' + fmt(s.years[last]) + '</div>', '311 requests in ' + last]);
    if (s.years && s.years[cur] != null) tiles.push(['<div class="v">' + fmt(s.years[cur]) + '</div>', '311 requests in ' + cur + ' so far' + (d['311_built'] ? ', through ' + esc(d['311_built']) : '')]);
    if (cats._t) tiles.push(['<div class="v sm">' + esc(cats._t) + '</div>', 'Most common 311 request in ' + last + ' · ' + fmt(cats._tn)]);
    h += '<div class="dd-tiles">' + tiles.map(function (t) { return '<div class="dd-tile">' + t[0] + '<div class="k">' + t[1] + '</div></div>'; }).join('') + '</div>';
    if (p && p.race) {
      var rr = Object.keys(p.race).map(function (k) { return [k, p.race[k]]; });
      var tot = p.race_of === 'all residents' ? p.pop : p.vap;
      h += '<div class="dd-card"><h3>Who lives here</h3><p class="sub">Race and ethnicity of ' + esc(p.race_of) + ', 2020 Census' + (p.race_of !== 'all residents' ? ' (' + fmt(p.vap) + ' people), as the Districting Commission published it' : '') + '</p>'
        + circle(rr, tot, function (r, i) { return RACE[i % RACE.length]; }, short(tot), 'people') + '</div>';
    }
    if (yrs.length) {
      var mx = Math.max.apply(null, yrs.map(function (y) { return s.years[y]; }));
      h += '<div class="dd-card"><h3>311 requests each year</h3><p class="sub">Every request to 311 ' + (d.district.indexOf('council') === 0 ? 'the City recorded in this council district' : 'made from a location inside the district') + (s.years[cur] != null ? '. ' + cur + ' is the year so far.' : '') + '</p><div class="dd-cols">'
        + yrs.map(function (y) { var v = s.years[y]; return '<div class="dd-col"><div class="t">' + fmt(v) + '</div><div class="b' + (y === cur ? ' ytd' : '') + '" style="height:' + Math.max(2, v / mx * 100).toFixed(1) + '%"></div><div class="y">' + y + '</div></div>'; }).join('')
        + '</div></div>';
    }
    if (last && Object.keys(cats).length) {
      var cr = Object.keys(CAT).filter(function (k) { return cats[k]; }).map(function (k) { return [CAT[k][0], cats[k], k]; }).sort(function (a, b) { return b[1] - a[1]; });
      var ct = cr.reduce(function (a, r) { return a + r[1]; }, 0);
      h += '<div class="dd-card"><h3>What people called 311 about in ' + last + '</h3><p class="sub">' + fmt(ct) + ' requests, grouped by kind</p>'
        + circle(cr, ct, function (r) { return CAT[r[2]][1]; }, short(ct), 'requests') + '</div>';
    }
    if (d.boards && d.boards.length && (X.wk || X.resp)) {
      var BN = { '1': 'Manhattan', '2': 'Bronx', '3': 'Brooklyn', '4': 'Queens', '5': 'Staten Island' };
      var boros = []; d.boards.forEach(function (b) { var n = BN[b.cd.charAt(0)]; if (n && boros.indexOf(n) < 0) boros.push(n); });
      var W = X.wk || {}, Wd = (W.d || {})[d.district], wkE = W.week || '';
      var spark = function (arr, color, unit) { arr = arr || []; var mx = Math.max.apply(null, arr.filter(function (v) { return v != null; }).concat([0.0001])); return '<div class="dd-cols" style="height:90px">' + arr.map(function (v, i) { return '<div class="dd-col"><div class="t">' + (i === arr.length - 1 && v != null ? (unit === '%' ? v + '%' : fmt(v)) : '') + '</div><div class="b" style="background:' + color + ';height:' + (v == null ? 0 : Math.max(2, v / mx * 100)).toFixed(1) + '%"></div></div>'; }).join('') + '</div>'; };
      var lab = function (t) { return '<div style="font-family:DM Mono,monospace;font-size:.62rem;letter-spacing:.08em;text-transform:uppercase;color:#6b6760">' + t + '</div>'; };
      var chg = function (arr) { if (!arr || arr.length < 2) return ''; var a2 = arr[arr.length - 2], b2 = arr[arr.length - 1]; if (a2 == null || b2 == null) return ''; return b2 > a2 ? '<b style="color:#b91c1c">up</b> from ' + a2 + '%' : b2 < a2 ? '<b style="color:#15803d">down</b> from ' + a2 + '%' : 'same as the week before'; };
      h += '<div class="dd-card"><h3>COVID-19 and flu this week</h3><p class="sub">Week ending ' + esc(wkE) + ', from the Health Department\u2019s weekly respiratory illness data.</p>';
      if (Wd) {
        h += '<div class="dd-tiles" style="margin:0 0 10px">'
          + '<div class="dd-tile"><div class="v">' + (Wd.covid == null ? '\u2013' : Wd.covid) + '</div><div class="k">COVID-19 cases per 100,000 residents this week*</div></div>'
          + '<div class="dd-tile"><div class="v">' + (Wd.flu == null ? '\u2013' : Wd.flu) + '</div><div class="k">Flu cases per 100,000 residents this week*</div></div>'
          + '<div class="dd-tile"><div class="v">' + (Wd.ed == null ? '\u2013' : Wd.ed + '%') + '</div><div class="k">Emergency room visits for respiratory illness*</div></div></div>';
      }
      boros.forEach(function (bn) {
        var ce = W.covid_ed && W.covid_ed[bn], fe = W.flu_ed && W.flu_ed[bn];
        h += '<div style="margin:12px 0 4px;font-weight:800">' + esc(bn) + '</div>';
        if (ce) h += '<p class="sub" style="margin:0 0 6px">Emergency room visits with a COVID-19 diagnosis: <b>' + ce[ce.length - 1] + '%</b>, ' + chg(ce) + '. With a flu diagnosis: <b>' + fe[fe.length - 1] + '%</b>, ' + chg(fe) + '.</p>';
        h += '<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px"><div>' + lab('COVID-19 ER visits, % of all') + spark(ce, '#6d28d9', '%') + '</div><div>' + lab('Flu ER visits, % of all') + spark(fe, '#0f766e', '%') + '</div>'
          + (X.resp ? '<div>' + lab('COVID-19 cases') + spark(X.resp.covid[bn], '#6d28d9') + '</div><div>' + lab('Flu cases') + spark(X.resp.flu[bn], '#0f766e') + '</div>' : '') + '</div>';
      });
      var Z = X.zip && X.zip.d && X.zip.d[d.district];
    if (Z) {
      var zc = X.zip.city || {};
      var zt = [[fmt(Z.cases), 'COVID-19 cases since 2020*', fmt(Z.case_rate) + ' per 100,000 \u00b7 city ' + fmt(zc.case_rate)],
                [fmt(Z.deaths), 'COVID-19 deaths since 2020*', fmt(Z.death_rate) + ' per 100,000 \u00b7 city ' + fmt(zc.death_rate)],
                [Z.vax_pct + '%', 'Residents with at least one COVID-19 vaccine dose*', 'city ' + zc.vax_pct + '%']];
      h += '<div class="dd-card"><h3>COVID-19 since 2020*</h3><p class="sub">Cases and deaths through ' + esc(X.zip.cases_asof) + '; vaccination as of ' + esc(X.zip.vax_asof) + ', when the Health Department stopped updating it.</p>'
        + '<div class="dd-tiles" style="margin:0 0 8px">' + zt.map(function (t) { return '<div class="dd-tile"><div class="v">' + t[0] + '</div><div class="k">' + t[1] + '</div><div class="k" style="margin-top:3px">' + t[2] + '</div></div>'; }).join('') + '</div>'
        + '<div class="dd-src">* Estimated. The Health Department publishes these only by ZIP code. Each ZIP code\u2019s counts are split by the share of its land inside the district, which assumes people and cases are spread evenly across the ZIP code, so the figures point the right way but are not exact. ZIP codes counted, with the share of each inside the district: '
        + Z.zips.filter(function (z) { return z[0] !== '99999'; }).map(function (z) { return esc(z[0]) + ' ' + z[1] + '%'; }).join(', ') + '. City figures count only cases with a known ZIP code. Vaccination can read above 100% in some ZIP codes, as the Health Department notes, because its population figures are estimates. Source: ' + esc(X.zip.sources) + '.</div></div>';
    }
    if (Z && Z.kids && X.zip.kids_labels) {
      var KL = X.zip.kids_labels, KC = (X.zip.city || {}).kids || {};
      h += '<div class="dd-card"><h3>Childhood vaccination*</h3><p class="sub">As of ' + esc(X.zip.kids_asof) + ', from the Health Department\u2019s Childhood Vaccination Data, published by ZIP code.</p><div class="dd-tiles" style="margin:0 0 8px">'
        + ['series', 'mmr', 'hpv', 'flu'].filter(function (k) { return Z.kids[k] != null; }).map(function (k) { return '<div class="dd-tile"><div class="v">' + Z.kids[k] + '%</div><div class="k">' + esc(KL[k]) + '*</div><div class="k" style="margin-top:3px">city ' + (KC[k] != null ? KC[k] + '%' : '\u2013') + '</div></div>'; }).join('')
        + '</div><div class="dd-src">* Estimated from ZIP codes the same way as the COVID-19 figures above: each ZIP code\u2019s vaccinated children and child population are split by the share of its land inside the district. It can read above 100% where the Health Department\u2019s child population estimate is lower than the number vaccinated. City figures are as the Health Department publishes them. Source: github.com/nychealth/immunization-data; www.nyc.gov/site/doh/data/data-sets/childhood-vaccination-data.page.</div></div>';
    }
    if (d.boards && d.boards.length) {
      var CD = X.cd || {}, M = (X.cd && X.cd.chp) || {}, C = (X.cd && X.cd.cd) || {};
      var f1 = function (v, u) { return v == null ? '\u2013' : (u === 'percent' ? (Math.round(v * 10) / 10) + '%' : u === 'people' ? fmt(Math.round(v)) : (Math.round(v * 10) / 10)); };
      var cols = ['Overall_Pop', 'Life_Expectancy', 'Flu_Vaccination', 'Poverty', 'Rent_Burden'].filter(function (k) { return M[k]; });
      h += '<div class="dd-card"><h3>By community district</h3><p class="sub">Some figures are only published by community district, so they are shown for each community district this district covers, with how many of its ' + fmt(d.eds) + ' election districts fall in each. They are not added together.</p>'
        + '<div class="dd-chips" style="margin-bottom:12px">' + d.boards.map(function (b) { return '<a class="dd-chip" href="' + esc(b.url) + '"><img src="/app/data/Logos/cb' + esc(b.cd) + '.png" alt="" onerror="this.style.display=\'none\'"><span>' + esc(b.name) + '<small>' + fmt(b.eds) + ' election district' + (b.eds === 1 ? '' : 's') + '</small></span></a>'; }).join('') + '</div>';
      if (cols.length) {
        h += '<div class="dd-tbl"><table><thead><tr><th>Community district</th>' + cols.map(function (k) { return '<th>' + esc(M[k].label) + '<small>' + esc(M[k].years) + '</small></th>'; }).join('')
          + '<th>COVID-19 vaccine, 1+ dose*<small>as of ' + esc((X.zip || {}).vax_asof || '') + '</small></th><th>Trash and recycling<small>' + esc((X.cd.dsny_months || []).join(' to ')) + '</small></th></tr></thead><tbody>'
          + d.boards.map(function (b) { var v = C[b.cd] || {}, t = v.dsny; return '<tr><td><a href="' + esc(b.url) + '">' + esc(b.name.replace(' Community Board ', ' CB')) + '</a></td>' + cols.map(function (k) { return '<td>' + f1(v[k], M[k].unit) + '</td>'; }).join('')
            + '<td>' + (X.zip && X.zip.d['cb-' + b.cd] ? X.zip.d['cb-' + b.cd].vax_pct + '%' : '\u2013') + '</td>'
            + '<td>' + (t ? fmt(t.refuse + t.paper + t.mgp + t.organics) + ' tons<small>' + t.diversion + '% recycled or composted</small>' : '\u2013') + '</td></tr>'; }).join('')
          + '<tr class="city"><td>New York City</td>' + cols.map(function (k) { return '<td>' + f1((X.cd.city || {})[k], M[k].unit) + '</td>'; }).join('') + '<td>' + (X.zip && X.zip.city ? X.zip.city.vax_pct + '%' : '') + '</td><td></td></tr>'
          + '</tbody></table></div><div class="dd-src">' + esc(X.cd.chp_source) + '. ' + cols.map(function (k) { return esc(M[k].label) + ': ' + esc(M[k].def) + ' (' + esc(M[k].src.replace(/\s+/g, ' ')) + ')'; }).join('. ') + '. Trash and recycling: ' + esc(X.cd.dsny_source) + ', tons collected over the 12 months. * COVID-19 vaccine: estimated from ZIP codes, as above.</div>';
      }
      h += '</div>';
      if ((X.cd && X.cd.chp) || X.ehdp) {
        var opts = '', first = '';
        if (X.cd && X.cd.chp) { opts += '<optgroup label="Community Health Profiles 2026">' + Object.keys(X.cd.chp).filter(function (k) { return k !== 'Overall_Pop'; }).map(function (k) { if (!first) first = 'c:' + k; return '<option value="c:' + k + '">' + esc(X.cd.chp[k].label) + ' (' + esc(X.cd.chp[k].years) + ')</option>'; }).join('') + '</optgroup>'; }
        if (X.ehdp) {
          var tp = {}; Object.keys(X.ehdp.m).forEach(function (k) { var m = X.ehdp.m[k]; (tp[m.topic] = tp[m.topic] || []).push(k); });
          Object.keys(tp).sort().forEach(function (t) { opts += '<optgroup label="' + esc(t) + '">' + tp[t].sort(function (a, b) { return X.ehdp.m[a].name < X.ehdp.m[b].name ? -1 : 1; }).map(function (k) { return '<option value="e:' + k + '">' + esc(X.ehdp.m[k].name) + ' (' + esc(X.ehdp.m[k].period) + ')</option>'; }).join('') + '</optgroup>'; });
        }
        h += '<div class="dd-card"><h3>Health and environment by community district</h3><p class="sub">Pick any measure the Health Department publishes by community district. Each is shown as published for each community district this district covers, next to the city.</p>'
          + '<select data-dd-pick style="width:100%;max-width:100%;font:inherit;font-size:.9rem;padding:8px 10px;border:1.5px solid #e5e2db;border-radius:10px;background:#fff;color:#0d1b4b;margin-bottom:10px">' + opts + '</select><div data-dd-out></div></div>';
        el.__ddPick = first;
      }
    }
    h += '<div class="dd-src">Borough figures are as published, one bar per week from ' + esc((W.covid_ed || {}).weeks ? W.covid_ed.weeks[0] : '') + '. '
        + (Wd ? '* Estimated. The Health Department publishes case rates and emergency room visits by United Hospital Fund neighborhood; these are the average of the neighborhoods this district covers, weighted by the share of its land in each: ' + Wd.uhf.map(function (u) { return esc(u[0]) + ' ' + u[1] + '%'; }).join(', ') + '. ' : '')
        + 'Source: ' + esc(W.source || (X.resp || {}).source || '') + '; www.nyc.gov/assets/doh/respiratory-illness-data.</div></div>';
    }
    h += '<div data-dd-crash></div>';
    h += housing(d.district || el.getAttribute('data-district-dash'));
    h += '<div class="dd-src">Population: ' + esc(d.population_source) + '. 311: ' + esc(d['311_source']) + '.</div></div>';
    el.innerHTML = h;
    crashCard(el, d.district || el.getAttribute('data-district-dash'));
    var sel = el.querySelector('[data-dd-pick]');
    if (sel) {
      var out = el.querySelector('[data-dd-out]');
      var show = function () {
        var v = sel.value, rows = [], city = null, unit = '', src = '', per = '';
        if (v.charAt(0) === 'c') { var k = v.slice(2), M = X.cd.chp[k]; unit = M.unit; src = M.def + ' ' + M.src + '. ' + X.cd.chp_source; per = M.years; city = (X.cd.city || {})[k];
          d.boards.forEach(function (b) { var x = (X.cd.cd[b.cd] || {})[k]; rows.push([b.name.replace(' Community Board ', ' CB'), x]); }); }
        else { var m = X.ehdp.m[v.slice(2)]; unit = m.type; src = m.src + '. ' + X.ehdp.source; per = m.period; city = m.city;
          d.boards.forEach(function (b) { rows.push([b.name.replace(' Community Board ', ' CB'), m.v[String(+b.cd)] != null ? m.v[String(+b.cd)] : m.v[b.cd]]); }); }
        rows.push(['New York City', city]);
        var vals = rows.map(function (r) { return r[1]; }).filter(function (x) { return x != null; });
        var mx = Math.max.apply(null, vals.concat([0.0001]));
        var nf = function (x) { return x == null ? 'not published' : (Math.round(x * 10) / 10).toLocaleString('en-US') + (/percent/i.test(unit) ? '%' : ''); };
        out.innerHTML = rows.map(function (r, i) { var c = i === rows.length - 1; return '<div class="dd-row"><span' + (c ? ' style="color:#6b6760"' : '') + '>' + esc(r[0]) + '</span><span class="dd-bar"><span style="width:' + (r[1] == null ? 0 : Math.max(1, r[1] / mx * 100)).toFixed(1) + '%;background:' + (c ? '#a8a49c' : '#0f766e') + '"></span></span><span class="n">' + nf(r[1]) + '</span></div>'; }).join('')
          + '<div class="dd-src">' + esc(per) + (unit && !/percent/i.test(unit) ? ' \u00b7 ' + esc(unit) : '') + '. ' + esc(String(src).replace(/<[^>]+>/g, '').replace(/\s+/g, ' ')) + '</div>';
      };
      if (el.__ddPick) sel.value = el.__ddPick;
      sel.addEventListener('change', show); show();
    }
  }
  // Crashes in the district: this year so far, from the district's crash file (scripts/board_crashes.py, NYPD crash
  // reports on NYC Open Data, rebuilt daily). The same count the board profiles show, by this district's own lines.
  function crashCard(el, key) {
    var box = el.querySelector('[data-dd-crash]'); if (!box || !key) return;
    fetch('/data/districtcrash/' + key + '.json?_=' + Math.floor(Date.now() / 3600000)).then(function (r) { return r.ok ? r.json() : null; }).then(function (c) {
      if (!c || !c.years) return;
      var ys = Object.keys(c.years).sort().reverse(), Y = ys[0], y = c.years[Y], P = ys[1], prev = P && c.years[P];
      var day = function (iso, yr) { return new Date(iso + 'T12:00:00').toLocaleDateString('en-US', yr ? { month: 'long', day: 'numeric', year: 'numeric' } : { month: 'long', day: 'numeric' }); };
      var ord = function (n) { var v = n % 100; return n + ((v > 10 && v < 14) ? 'th' : ['th', 'st', 'nd', 'rd', 'th', 'th', 'th', 'th', 'th', 'th'][n % 10]); };
      var clock = function (t) { var m = /^(\d{1,2}):(\d{2})/.exec(t || ''); if (!m) return esc(t || ''); var hh = +m[1]; return (hh % 12 || 12) + ':' + m[2] + ' ' + (hh < 12 ? 'AM' : 'PM'); };
      var K = { council: ['City Council districts', 'council-district', 'Council District '], assembly: ['Assembly districts in the city', 'assembly-district', 'Assembly District '], senate: ['State Senate districts in the city', 'senate-district', 'Senate District '], congress: ['congressional districts in the city', '', 'Congressional District '] }[c.kind] || ['districts', '', 'District '];
      var WC = { 'People in vehicles': '#2f5fa8', 'Pedestrians': '#c1121f', 'Cyclists': '#1f8a80', 'Others': '#a8a49c' };
      var who = [['People in vehicles', y.veh[0]], ['Pedestrians', y.ped[0]], ['Cyclists', y.cyc[0]], ['Others', y.other[0]]].filter(function (r) { return r[1] > 0; }).sort(function (a, b) { return b[1] - a[1]; });
      var dead = (c.deaths && c.deaths[Y]) || [];
      var h4 = function (t) { return '<div style="font-weight:700;font-size:.9rem;color:#0d1b4b;margin:14px 0 6px">' + t + '</div>'; };
      var h = '<div class="dd-card"><h3>Crashes</h3><p class="sub">January 1 to ' + day(y.to, true) + ', from NYPD crash reports</p>'
        + '<div class="dd-tiles" style="margin:0 0 10px">' + [[y.crashes, 'Crashes'], [y.injured, 'People injured'], [y.killed, 'People killed']].map(function (t) { return '<div class="dd-tile"><div class="v">' + fmt(t[0]) + '</div><div class="k">' + t[1] + '</div></div>'; }).join('') + '</div>'
        + '<p class="sub"><b>' + ord(y.rank) + '</b> most people injured of the ' + y.of + ' ' + K[0] + ' so far this year.' + (prev ? ' All of ' + P + ': ' + fmt(prev.crashes) + ' crashes, ' + fmt(prev.injured) + ' people injured, ' + fmt(prev.killed) + ' killed.' : '') + '</p>';
      if (who.length) h += h4('People injured, by how they were traveling') + circle(who, y.injured, function (r) { return WC[r[0]]; }, short(y.injured), 'injured');
      if (y.killed) h += h4('People killed: ' + fmt(y.killed)) + dead.map(function (d) {
        return '<div style="padding:6px 0;border-top:1px solid #e5e2db"><b>' + esc(d[4]) + '</b><br><span style="color:#6b6760;font-size:.8rem">' + esc(d[2]) + (d[3] ? ' \u00b7 ' + clock(d[3]) : '') + '</span><br><span style="color:#a11d2b;font-size:.8rem;font-weight:600">' + (d[7] ? esc(d[7]) + ' killed' : d[5] + ' killed') + (d[6] ? ' \u00b7 ' + d[6] + ' injured' : '') + '</span></div>'; }).join('');
      if (y.causes && y.causes.length) h += h4('What police recorded as the cause, most often') + y.causes.map(function (r) { return '<div class="dd-row"><span>' + esc(r[0]) + '</span><span class="n">' + fmt(r[1]) + '</span></div>'; }).join('')
        + '<p class="sub" style="margin-top:6px">Police recorded a cause for ' + fmt(y.with_cause) + ' of the ' + fmt(y.crashes) + ' crashes.</p>';
      h += '<div class="dd-src">NYPD Motor Vehicle Collisions, NYC Open Data, January 1 to ' + day(y.to, true) + '. NYPD reports cover New York City only. A crash is counted in the district where it happened. Of the city\u2019s ' + fmt(y.citywide) + ' crashes, ' + fmt(y.nolocation) + ' have no location on record'
        + (y.outside ? ' and ' + fmt(y.outside) + ' fall outside every district line on file (bridges and the water\u2019s edge)' : '') + '; those are in no district\u2019s count. Updated daily.'
        + (K[1] ? ' <a href="https://crashcount.nyc/' + K[1] + '/' + esc(c.district) + '/?source=bkcb6.app" target="_blank" rel="noopener" style="color:#0d1b4b;font-weight:700">' + K[2] + esc(c.district) + ' on CrashCount \u203a</a>' : '') + '</div></div>';
      box.innerHTML = h;
    }).catch(function () {});
  }
  var X = {};
  function go() {
    var j = function (u) { return fetch(u).then(function (r) { return r.json(); }).catch(function () { return null; }); };
    [].forEach.call(document.querySelectorAll('[data-district-dash]'), function (el) {
      Promise.all([j('/data/dashboards/' + el.getAttribute('data-district-dash') + '.json'), j('/data/dashboards/_cd.json'), j('/data/dashboards/_resp.json'), j('/data/dashboards/_zip.json'), j('/data/dashboards/_wk.json'), j('/data/dashboards/_ehdp.json'), j('/data/dashboards/_housing.json')])
        .then(function (r) { if (!r[0]) return; X.cd = r[1]; X.resp = r[2]; X.zip = r[3]; X.wk = r[4]; X.ehdp = r[5]; X.h = r[6]; render(el, r[0]); });
    });
  }
  // community board pages: the housing and historic district cards on their own
  function goHousing() {
    var els = document.querySelectorAll('[data-district-housing]');
    if (!els.length) return;
    fetch('/data/dashboards/_housing.json').then(function (r) { return r.json(); }).then(function (H) {
      X.h = H; css();
      [].forEach.call(els, function (el) { el.innerHTML = '<div class="dd">' + housing(el.getAttribute('data-district-housing')) + '</div>'; });
    }).catch(function () {});
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', goHousing); else goHousing();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
