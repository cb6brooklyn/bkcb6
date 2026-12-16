/* A community board's profile page (/cb-xx-n.html), laid out like the Old Stone House profile with the 311 district
   page's cards: one name band with the board's banner, the short description, where it is (the district map and who
   represents it), what is coming up, the board's own details, the district by the numbers, where to go next, and then
   every data section the page already had, each as one titled card that opens when tapped.
   Nothing the page had is dropped: the sections are moved, not removed. Loaded by profile-tiles.js on board pages. */
(function () {
  'use strict';
  var m = /^\/cb-(mn|bx|bk|qn|si)-(\d+)\.html$/.exec(location.pathname);
  var pw = document.querySelector('.page-wrap');
  if (!m || !pw || window.__boardProfile) return;
  window.__boardProfile = 1;
  var B = { mn: ['Manhattan', 1, 'manhattan-cbs', 'mncb', '#0c549c', '#0c306c'], bx: ['Bronx', 2, 'bronx-cbs', 'bxcb', '#3054a8', '#f06c0c'], bk: ['Brooklyn', 3, 'brooklyn-cbs', 'bkcb', '#003060', '#f2c94c'],
    qn: ['Queens', 4, 'queens-cbs', 'qncb', '#8a7440', '#b85040'], si: ['Staten Island', 5, 'staten-island-cbs', 'sicb', '#486c60', '#a6c4b8'] }[m[1]];
  var num = +m[2], cd = String(B[1] * 100 + num), code = m[1].toUpperCase() + 'CB' + num;
  // each borough in the colors of its seal; BKCB6 in its own navy and orange
  var C0 = cd === '306' ? '#0d1b4b' : B[4], C1 = cd === '306' ? '#f47920' : B[5];
  var tiles = document.querySelector('[data-profile-tiles]');
  function esc(v) { return String(v == null ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function clean(s) { return String(s || '').replace(/[\u2190-\u21FF\u25A0-\u25FF\u2600-\u27BF\u21EA\uFE0F\u200D]|[\uD83C-\uD83E][\uDC00-\uDFFF]/g, ' ').replace(/\s+/g, ' ').trim(); }
  function J(u) { return fetch(u).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }); }
  function fmt(n) { return Number(n).toLocaleString('en-US'); }
  function path(h) { try { return new URL(h, location.href).pathname.replace(/\/index\.html$/, '/') + new URL(h, location.href).search; } catch (e) { return h; } }

  // ---------- the look ----------
  var st = document.createElement('style');
  st.textContent =
    'body{background:#f8f7f4!important}' +
    '.page-wrap{max-width:860px!important;width:100%!important;margin:0 auto!important;padding:0!important;background:#fff!important;border-left:1px solid #e5e2db;border-right:1px solid #e5e2db;box-sizing:border-box!important;visibility:visible!important}' +
    '#bp{font-family:"DM Sans",-apple-system,system-ui,sans-serif;color:#0d1b4b;text-align:left}#bp *{box-sizing:border-box}' +
    '#bp .bp-head{background:' + C0 + ';color:#fff;padding:20px 18px 22px;display:flex;gap:16px;align-items:center;border-bottom:5px solid ' + C1 + '}' +
    '#bp .bp-mark{flex:none;width:132px;height:66px;border-radius:10px;background:#fff;overflow:hidden;display:block}#bp .bp-mark img{width:100%;height:100%;object-fit:contain;display:block}' +
    '#bp .bp-crumb{font-family:"DM Mono",monospace;font-size:.62rem;text-transform:uppercase;letter-spacing:.12em;color:rgba(255,255,255,.7)}#bp .bp-crumb a{color:#fff;text-decoration:none}#bp .bp-crumb img.ll{display:none}' +
    '#bp h1{font-size:clamp(1.45rem,4.4vw,2rem);line-height:1.12;font-weight:900;margin:5px 0 0;color:#fff;letter-spacing:-.01em;text-wrap:balance}' +
    '#bp .bp-seat{font-family:"DM Mono",monospace;font-size:.75rem;color:rgba(255,255,255,.82);margin-top:6px;line-height:1.5}' +
    '@media(max-width:520px){#bp .bp-head{flex-direction:column;align-items:flex-start;gap:12px}#bp .bp-mark{width:112px;height:56px}}' +
    '#bp .bp-sec{padding:16px 18px;border-top:1px solid #e5e2db}#bp .bp-head+.bp-sec{border-top:0}' +
    '#bp .bp-h{font-family:"DM Mono",monospace;font-size:.63rem;text-transform:uppercase;letter-spacing:.11em;color:#6b6760;font-weight:500;margin:0 0 9px}' +
    '#bp .bp-h2{margin-top:16px}' +
    '#bp .bp-card{border:1px solid #e5e2db;border-radius:11px;padding:14px 15px;background:#fff}' +
    '#bp .bp-bio{border:0;border-left:4px solid #f47920;border-radius:0 11px 11px 0;background:#f8f7f4;padding:14px 16px}#bp .bp-bio p{font-size:.92rem;color:#1f2937;line-height:1.65;margin:0}#bp .bp-bio p+p{margin-top:9px}#bp .bp-bio p{font-family:inherit!important;font-size:.92rem!important;line-height:1.65!important;margin-bottom:0!important}' +
    '#bp .bp-kv{list-style:none;margin:0;padding:0}#bp .bp-kv li{display:flex;gap:10px;padding:10px 0;border-top:1px solid #eceae4;font-size:.9rem;line-height:1.5}#bp .bp-kv li:first-child{border-top:0;padding-top:0}#bp .bp-kv li:last-child{padding-bottom:0}' +
    '#bp .bp-kv .k{flex:none;width:96px;font-family:"DM Mono",monospace;font-size:.6rem;text-transform:uppercase;letter-spacing:.09em;color:#6b6760;font-weight:700;padding-top:4px}#bp .bp-kv .v{flex:1;min-width:0;color:#0d1b4b;font-weight:600}' +
    '#bp .bp-kv li.wide{display:block}#bp .bp-kv li.wide .k{display:block;width:auto;padding:0 0 3px}#bp .bp-kv li.wide .v{display:block;font-weight:400;color:#1f2937}' +
    '#bp .bp-kv .v a{color:#0d1b4b;font-weight:700;text-decoration:underline;text-underline-offset:2px;text-decoration-color:#f47920;text-decoration-thickness:2px}' +
    '#bp .bp-ev{background:' + C0 + ';color:#fff;border-radius:12px;padding:15px 16px;box-shadow:0 3px 14px rgba(13,27,75,.18)}' +
    '#bp .bp-evk{font-family:"DM Mono",monospace;font-size:.57rem;font-weight:700;text-transform:uppercase;letter-spacing:.12em;color:rgba(255,255,255,.75);margin-bottom:6px}' +
    '#bp .bp-evt{font-size:1.3rem;font-weight:900;line-height:1.2}#bp .bp-evl{font-size:.86rem;line-height:1.5;margin-top:4px;color:rgba(255,255,255,.95)}' +
    '#bp .bp-evm{list-style:none;margin:12px 0 0;padding:10px 0 0;border-top:1px solid rgba(255,255,255,.25)}#bp .bp-evm li{font-size:.86rem;line-height:1.65;color:#fff}#bp .bp-evm li.t{font-family:"DM Mono",monospace;font-size:.57rem;letter-spacing:.12em;text-transform:uppercase;color:rgba(255,255,255,.75);font-weight:700;margin-bottom:2px}' +
    '#bp .bp-evn{font-size:.76rem;line-height:1.45;color:rgba(255,255,255,.8);margin-top:10px}' +
    '#bp .bp-evb{display:inline-block;margin-top:12px;font-family:"DM Mono",monospace;font-size:.72rem;font-weight:500;color:#fff;text-decoration:none;border:1.5px solid rgba(255,255,255,.6);border-radius:999px;padding:7px 14px}' +
    '#bp .bp-chips{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:7px}#bp .bp-chip{display:flex;align-items:center;gap:9px;text-decoration:none;border:1.5px solid #e5e2db;border-radius:11px;padding:7px 9px 7px 7px;background:#fff;color:#0d1b4b;min-width:0}' +
    '#bp .bp-chip img.ll{width:40px;height:40px;margin:0;border-radius:7px;flex:none;vertical-align:0;object-fit:contain}#bp .bp-chip span{display:block;min-width:0}#bp .bp-chip b{display:block;font-size:.82rem;font-weight:800;line-height:1.2;overflow-wrap:anywhere}#bp .bp-chip i{display:block;font-style:normal;font-size:.68rem;color:#6b6760;line-height:1.3;margin-top:2px}' +
    '@media(min-width:700px){#bp .bp-chips{grid-template-columns:repeat(auto-fill,minmax(190px,1fr))}}' +
    '#bp .bp-link{display:inline-block;margin-top:9px;font-size:.8rem;font-weight:800;color:#0d1b4b;text-decoration:none;border-bottom:2px solid #f47920}' +
    '#bp details.bp-more{margin-top:8px}#bp details.bp-more>summary{list-style:none;cursor:pointer;display:inline-flex;align-items:center;gap:7px;font-size:.8rem;font-weight:800;color:#0d1b4b;border:1.5px solid #0d1b4b;border-radius:8px;padding:8px 12px}#bp details.bp-more>summary::-webkit-details-marker{display:none}#bp details.bp-more[open]>summary{margin-bottom:8px}#bp details.bp-more>summary .arr{font-size:.62rem;transition:transform .15s}#bp details.bp-more[open]>summary .arr{transform:rotate(180deg)}' +
    '#bp .bp-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(138px,1fr));gap:8px}#bp .bp-stat{border:1px solid #e5e2db;border-radius:9px;padding:11px 12px;background:#fff}#bp .bp-stat .sv{font-size:1.3rem;font-weight:900;color:#0d1b4b;line-height:1.1}#bp .bp-stat .sl{font-size:.72rem;color:#6b6760;line-height:1.4;margin-top:3px}' +
    '#bp .bp-btns{display:flex;flex-wrap:wrap;gap:8px}#bp .bp-btn{font-size:.82rem;font-weight:800;text-decoration:none;padding:10px 14px;border-radius:8px;border:1.5px solid #0d1b4b;color:#0d1b4b;background:#fff;display:inline-flex;align-items:center}#bp .bp-btn.hot{background:#f47920;border-color:#f47920;color:#fff}' +
    '#bp #bp-map>*{margin:0!important;border-radius:11px!important;box-shadow:none!important;border:1px solid #e5e2db!important;max-width:100%!important}' +
    // the data cards: one plain white card per section, the same whether the page built it as a fold-out or not
    '#bp-data{padding:16px 18px 84px;background:#f8f7f4;border-top:1px solid #e5e2db}' +
    '#bp-data .bp-c{display:block!important;position:relative!important;width:100%!important;max-width:100%!important;margin:0 0 10px!important;padding:0!important;border:1px solid #e5e2db!important;border-radius:14px!important;background:#fff!important;overflow:hidden!important;box-shadow:none!important}' +
    '#bp-data .bp-c>.drop-toggle,#bp-data .bp-c>summary{width:100%!important;display:flex!important;align-items:center!important;justify-content:space-between!important;gap:12px!important;padding:15px 16px!important;margin:0!important;background:#fff!important;border:0!important;border-radius:0!important;text-align:left!important;cursor:pointer!important;font-family:"DM Sans",sans-serif!important;color:#0d1b4b!important;list-style:none!important;min-height:0!important}' +
    '#bp-data .bp-c>summary::-webkit-details-marker{display:none}' +
    '#bp-data .bp-ct{display:block;min-width:0;flex:1}#bp-data .bp-ct b{display:block;font-size:1rem;font-weight:800;line-height:1.25;color:#0d1b4b}#bp-data .bp-ct i{display:block;font-style:normal;font-family:"DM Mono",monospace;font-size:.6rem;font-weight:500;letter-spacing:.09em;text-transform:uppercase;color:#6b6760;line-height:1.45;margin-top:4px}' +
    '#bp-data .bp-arr{flex:none!important;font-size:.7rem!important;color:#6b6760!important;transition:transform .15s!important;transform:none}#bp-data .bp-c[open]>summary .bp-arr,#bp-data .bp-c>.drop-toggle.open .bp-arr{transform:rotate(180deg)!important}' +
    '#bp-data .bp-c>.drop-body{border:0!important;border-top:1px solid #e5e2db!important;border-radius:0!important;margin:0!important}' +
    '#bp-data .bp-c>.bp-in{border-top:1px solid #e5e2db;margin:0!important;max-width:100%!important;width:100%!important;border-radius:0!important;box-shadow:none!important;padding:12px 12px 14px!important}' +
    '#bp-data .bp-c>.bp-in.bp-flush{padding:0!important}' +
    '#bp-rest>*{max-width:100%!important}' +
    '.page-wrap>.cb-hero,.page-wrap>a.back-btn,.page-wrap>[data-profile-tiles],.page-wrap>.pbrief,#glance{display:none!important}';
  document.head.appendChild(st);

  // ---------- what the page already says about itself ----------
  var hero = pw.querySelector(':scope > .cb-hero'), meta = {};
  if (hero) Array.prototype.forEach.call(hero.querySelectorAll('.cb-meta-item'), function (it) {
    var l = it.querySelector('.label'), v = it.querySelector('.value'); if (!l || !v) return;
    var a = v.querySelector('a'); meta[l.textContent.trim().toLowerCase()] = { t: clean(v.textContent), h: a ? a.getAttribute('href') : '' };
  });
  var name = hero && hero.querySelector('h2') ? hero.querySelector('h2').textContent.trim() : B[0] + ' Community Board ' + num;
  var about = [], signed = null;
  Array.prototype.forEach.call(pw.children, function (n) { if (!signed && n.tagName === 'DIV' && !n.id && !n.className && !n.querySelector('h2, h3, iframe, button') && n.querySelectorAll(':scope > p').length > 1 && n.querySelector('a[href^="mailto:"]')) signed = n; });
  Array.prototype.forEach.call(signed ? signed.querySelectorAll(':scope > p') : document.querySelectorAll('#sec-description .cd-description p'), function (p) { if (p.textContent.trim()) about.push(p.innerHTML); });
  // the old banner, title strip and trail above the page say the board's name three times over; the name band replaces them
  var oldHead = document.querySelector('.hdr-banner-wrap'); oldHead = oldHead && (oldHead.closest('header') || oldHead);
  var trail = document.querySelector('body > .breadcrumb'), boroLink = trail && trail.querySelectorAll('a')[1];
  if (oldHead) oldHead.style.display = 'none';
  if (trail) trail.style.display = 'none';
  var boroHref = boroLink ? boroLink.getAttribute('href') : '';

  var root = document.createElement('div'); root.id = 'bp';
  root.innerHTML =
    '<div class="bp-head"><span class="bp-mark"><img src="/banners/banner-' + m[1] + '-' + num + '.png" alt=""></span><div style="min-width:0">' +
      '<div class="bp-crumb"><a href="/">bkcb6.app</a> &middot; ' + (boroHref ? '<a href="' + esc(boroHref) + '">' + esc(B[0]) + '</a>' : esc(B[0])) + ' &middot; Community board</div>' +
      '<h1>' + esc(name) + '</h1><div class="bp-seat" id="bp-seat"></div></div></div>' +
    (about.length ? '<div class="bp-sec"><div class="bp-bio">' + about.map(function (p) { return '<p>' + p + '</p>'; }).join('') + '</div></div>' : '') +
    '<div class="bp-sec"><h2 class="bp-h">Where it is</h2><div id="bp-map"></div><div id="bp-reps" hidden><h2 class="bp-h bp-h2">Who represents it</h2><div id="bp-who"></div></div></div>' +
    '<div class="bp-sec" id="bp-up" hidden><h2 class="bp-h">Coming up at ' + esc(code) + '</h2><div id="bp-ev"></div></div>' +
    '<div class="bp-sec"><h2 class="bp-h">The board</h2><div class="bp-card"><ul class="bp-kv" id="bp-kv"></ul></div></div>' +
    '<div class="bp-sec" id="bp-num" hidden><h2 class="bp-h">By the numbers</h2><div class="bp-stats" id="bp-stats"></div></div>' +
    '<div class="bp-sec"><h2 class="bp-h">Go on</h2><div class="bp-btns" id="bp-go"></div></div>' +
    '<div id="bp-data"><h2 class="bp-h" style="margin-bottom:11px">The district in detail</h2></div><div id="bp-rest"></div>';
  pw.insertBefore(root, pw.firstChild);
  var $ = function (id) { return document.getElementById(id); };

  // ---------- the board's own details ----------
  var web = meta.website && meta.website.h;
  function kv(g, b) {
    var rows = [];
    if (g['What it does']) rows.push(['What it does', esc(g['What it does']), 1]);
    if (g['You may need to know this if']) rows.push(['You may need to know this if', esc(g['You may need to know this if']), 1]);
    rows.push(['Full Board', esc(g['Full board meets'] || '')]);
    rows.push(['Chair', esc((meta.chairperson || {}).t || (b && b.chair) || '')]);
    rows.push(['District manager', esc((meta['district manager'] || {}).t || (b && b.dm) || '')]);
    rows.push(['Office', esc((b && b.office) || '')]);
    if (web) rows.push(['Website', '<a href="' + esc(web) + '" target="_blank" rel="noopener" data-ll="1">' + esc(web.replace(/^https?:\/\/(www\.)?/, '').replace(/\/.*$/, '')) + ' &#8599;</a>']);
    $('bp-kv').innerHTML = rows.filter(function (r) { return r[1]; }).map(function (r) { return '<li' + (r[2] ? ' class="wide"' : '') + '><span class="k">' + esc(r[0]) + '</span><span class="v">' + r[1] + '</span></li>'; }).join('');
  }
  kv({}, null);

  // ---------- where it is: the district map the page already draws ----------
  var map = pw.querySelector(':scope > #sec-map');
  if (map) {
    $('bp-map').appendChild(map);
    var bar = map.firstElementChild, bh = bar && bar.tagName === 'DIV' && bar.children.length <= 2 ? bar.querySelector('h3') : null, full = bh ? bar.querySelector(':scope > a[href]') : null;
    if (bh && bar.querySelector('p')) bh.style.display = 'none';   // the bar also explains the map: only its title, which repeats the board's name, goes
    else if (full) { bar.style.display = 'none'; var fl = document.createElement('a'); fl.className = 'bp-link'; fl.href = full.getAttribute('href'); fl.textContent = 'Open the full map'; fl.setAttribute('data-ll', '1'); $('bp-map').appendChild(fl); }
  }

  // ---------- go on ----------
  var go = [], goSeen = {};
  function addGo(label, href, out) { var k = path(href); if (!href || goSeen[k] || goSeen[label]) return; goSeen[k] = goSeen[label] = 1; go.push([label, href, out]); }
  if (tiles) [['data-elections', 'Election results'], ['data-parks', 'Parks and activities'], ['data-zoning', 'Land use, zoning and housing']].forEach(function (x) { addGo(x[1], tiles.getAttribute(x[0])); });
  addGo('311 reports', '/311-district.html?cd=' + m[1] + '-' + num);
  function drawGo() { $('bp-go').innerHTML = go.map(function (x, i) { return '<a class="bp-btn' + (i ? '' : ' hot') + '" href="' + esc(x[1]) + '"' + (x[2] ? ' target="_blank" rel="noopener"' : '') + ' data-ll="1">' + esc(x[0]) + (x[2] ? ' &#8599;' : '') + '</a>'; }).join(''); }

  // ---------- every data section the page already has, one card each ----------
  // title and the line under it, by section; a section not listed keeps its own heading
  var T = {
    'sec-description': ['About this district', ''],
    'tools': [code + ' maps and tools', 'Calendar, budget, maps, 311, permits and parks'],
    'crash': ['Traffic crashes', 'Deaths and injuries on this district\u2019s streets'],
    'ny4p': ['Open space', 'How its parks and open space compare with the city'],
    'sec-parks-map': ['Parks and activities map', 'Courts, fields, pools, playgrounds and dog runs'],
    'sec-rent-map-boro': [B[0] + ' median rent by board', 'Where this district ranks in the borough'],
    'sec-rent-map': ['New York City median rent by board', 'Where this district ranks in the city'],
    'sec-atlas': ['The district in numbers', 'People, households, income and housing'],
    'sec-homes': ['Homes and historic districts', 'Built, lost and being built, year by year'],
    'sec-registration': ['Voter registration by party', 'Every election district, searchable by address'],
    'sec-rephistory': ['Who represented ' + code + ', on any date', 'Pick a date to see who held each seat'],
    'sec-results': ['2025 election results', 'Mayor and the ballot questions'],
    'sec-health-profile': ['Community health profile', 'City Health Department, 2026'],
    'sec-landuse-zoning': ['Land use and zoning', 'What the land is used for and how it is zoned'],
    'sec-health-data': ['Health and environment', 'Life expectancy and the other measures the city publishes'],
    'sec-business': ['Businesses and licenses', 'Liquor licenses, sidewalk cafes and licensed businesses'],
    'sec-publicsafety': ['Public safety', 'Crime, arrests, shootings, tickets and the precincts here'],
    'cb-publicsafety-link': ['Public safety', 'Crime, arrests, shootings, tickets and the precincts here'],
    'sec-overlaps': ['Precincts, sectors and school districts', 'Every one that crosses this district'],
    'overlaps': ['Precincts, sectors and school districts', 'Every one that crosses this district'],
    'sec-elected': ['District representatives', 'Council, Assembly, State Senate and Congress, district by district'],
    'leg-overlap-map': ['Legislative overlap map', 'Every elected official\u2019s district that overlaps this one']
  };
  var LINKS = { 'sec-transportmap': 'Transportation map', 'transportmap': 'Transportation map', 'crashes': 'Crash Count', 'sec-crashes': 'Crash Count' };   // sections that are one link: a button under Go on
  var data = $('bp-data'), rest = $('bp-rest');
  function headHTML(t, cap) { return '<span class="bp-ct"><b>' + esc(t) + '</b>' + (cap ? '<i>' + esc(cap) + '</i>' : '') + '</span><span class="bp-arr">&#9660;</span>'; }
  // A frame inside a closed card would load at no size, and a map in it would open on the whole East Coast:
  // each frame waits for its card to open, and the outside parts (Crash Count, New Yorkers for Parks) open with it.
  function hold(scope) { Array.prototype.forEach.call(scope.querySelectorAll('iframe[src]'), function (f) { f.setAttribute('data-bp-src', f.getAttribute('src')); f.removeAttribute('src'); f.removeAttribute('loading'); f.dataset.refreshed = '1'; }); }   // "refreshed" keeps the page's own re-stamp of the parks frame from firing on an empty address
  function opened(id, scope) {
    Array.prototype.forEach.call(scope.querySelectorAll('iframe[data-bp-src]'), function (f) { f.setAttribute('src', f.getAttribute('data-bp-src')); f.removeAttribute('data-bp-src'); });
    Array.prototype.forEach.call(scope.querySelectorAll('details.ccx, details.n4x'), function (d) { d.open = true; });
    try { if (id) history.replaceState(null, '', '#' + id); } catch (e) {}
    setTimeout(function () { window.dispatchEvent(new Event('resize')); }, 60);
  }
  function card(n, key) {
    if (n.dataset.bpDone) return true;
    var info = T[key || n.id] || null;
    if (n.classList.contains('drop-section')) {
      var tg = n.querySelector(':scope > .drop-toggle'), bd = n.querySelector(':scope > .drop-body'); if (!tg || !bd) return false;
      n.dataset.bpDone = '1'; n.classList.add('bp-c');
      var t0 = clean((tg.querySelector('.drop-title') || tg.querySelector('span:not(.drop-arr):not(.drop-arrow)') || tg).textContent);
      tg.innerHTML = headHTML(info ? info[0] : t0, info ? info[1] : '');
      hold(bd);
      tg.addEventListener('click', function () { setTimeout(function () { if (bd.classList.contains('open')) opened(n.id, bd); }, 0); });
      // a second fold-out inside the first (the rent maps) opens with its card
      Array.prototype.forEach.call(bd.querySelectorAll('button[id^="map-toggle-"]'), function (b2) { b2.style.display = 'none'; var c = b2.nextElementSibling; if (c) c.style.display = 'block'; if (b2.parentNode && b2.parentNode !== bd) { b2.parentNode.style.border = '0'; b2.parentNode.style.margin = '0'; b2.parentNode.style.borderRadius = '0'; } });
      data.appendChild(n); return true;
    }
    var h = n.querySelector('h2, h3'), title = info ? info[0] : h ? clean(h.textContent) : '';
    if (!title) return false;
    n.dataset.bpDone = '1'; hold(n);
    var d = document.createElement('details'); d.className = 'bp-c';
    var sm = document.createElement('summary'); sm.innerHTML = headHTML(title.replace(new RegExp('^' + name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*[\u2014\u2013-]\\s*'), ''), info ? info[1] : '');
    d.appendChild(sm); data.appendChild(d); d.appendChild(n);
    n.classList.add('bp-in'); n.style.margin = '0'; n.style.maxWidth = '100%';
    if (n.querySelector(':scope > iframe') && n.children.length <= 2) n.classList.add('bp-flush');
    // the card's title says it: the section's own heading goes, and so does a title bar that only repeats it beside a link the frame under it has too
    if (h && h.parentNode === n) h.style.display = 'none';
    else if (h && h.parentNode && h.parentNode.parentNode === n && h.parentNode === n.firstElementChild && h.parentNode.children.length <= 2) { if (n.querySelector(':scope > iframe')) h.parentNode.style.display = 'none'; else h.style.display = 'none'; }
    d.addEventListener('toggle', function () { if (d.open) opened(n.id, d); });
    return true;
  }
  // The pages are not all built alike. On some, the sections after the health profile sit outside the page's own column;
  // on one (Brooklyn CB1) the election results were left open around the sections that follow. Every section is gathered
  // from wherever it sits, in page order.
  var emptied = [];
  function gather(parent) {
    var out = [];
    Array.prototype.slice.call(parent.children).forEach(function (n) {
      if (n === root || n.id || n.tagName !== 'DIV' || !n.querySelector(':scope > [id^="sec-"]')) { out.push(n); return; }
      var lead = [], inner = [];
      Array.prototype.slice.call(n.children).forEach(function (c) { if (/^sec-/.test(c.id)) inner.push(c); else if (!/^(SCRIPT|STYLE)$/.test(c.tagName)) lead.push(c); });
      var res = inner.filter(function (c) { return c.id === 'sec-results'; })[0], into = res && (res.querySelector(':scope > .drop-body > .results-wrap') || res.querySelector(':scope > .drop-body'));
      if (lead.length && into) {
        var own = into.querySelector(':scope > .section-head'), at = own ? own.nextSibling : into.firstChild;
        lead.forEach(function (c) { if (own && c.classList.contains('section-head')) { c.style.display = 'none'; return; } into.insertBefore(c, at); });
      } else if (lead.length) { var lw = document.createElement('div'); lw.className = n.className; lead.forEach(function (c) { lw.appendChild(c); }); n.insertBefore(lw, n.firstChild); inner.unshift(lw); }
      out = out.concat(inner); emptied.push(n);
    });
    return out;
  }
  var all = gather(pw).concat(Array.prototype.filter.call(document.body.children, function (n) { return n !== pw && (n.classList.contains('drop-section') || /^sec-/.test(n.id)); }));
  var late = [];
  all.forEach(function (n) {
    if (n === root || n === hero || n === tiles || /^(SCRIPT|STYLE|LINK|TEMPLATE)$/.test(n.tagName)) return;
    if (n.id === 'embedModal' || n.id === 'share-modal' || n.classList.contains('embed-modal-bg') || n.classList.contains('embed-fab') || n.classList.contains('pbrief')) return;
    var pos = getComputedStyle(n).position; if (pos === 'fixed') return;
    if (n === signed) { n.style.display = 'none'; return; }                    // its words are the description at the top
    if (n.id === 'sec-description' && !signed) { n.style.display = 'none'; return; }
    if (n.classList.contains('cb6-nav-grid')) { var ng = document.createElement('div'); ng.id = 'bp-tools'; pw.insertBefore(ng, n); ng.appendChild(n); card(ng, 'tools'); data.insertBefore(ng.parentNode, data.children[1] || null); return; }
    if (n.tagName === 'BUTTON') { if (/share/i.test(n.textContent) && pw.querySelectorAll('button[onclick*="openShareModal"], .embed-fab').length > 1) n.style.display = 'none'; return; }   // the same button is at the foot of the page
    if (n.tagName === 'A') {
      // a loose link: the one back to the borough is in the trail, the one to the parks page is a Go on button; any other becomes a button
      var ah = n.getAttribute('href') || '', back = /^\s*\u2190/.test(n.textContent) || (boroHref && path(ah) === path(boroHref));
      if (!back) addGo(tiles && path(ah) === path(tiles.getAttribute('data-parks') || '') ? 'Parks and activities' : clean(n.textContent), ah);
      n.style.display = 'none'; return;
    }
    if (LINKS[n.id]) { var a = n.querySelector('a[href]'); if (a) { addGo(LINKS[n.id], a.getAttribute('href'), /^https?:/.test(a.getAttribute('href'))); n.style.display = 'none'; return; } }
    if (!n.textContent.trim() && !n.querySelector('iframe, img, canvas, svg, [data-rep-board], [data-crashcount]')) return;
    if (n.classList.contains('ccsec')) {
      // two outside sources share this block: Crash Count, and New Yorkers for Parks' open space profile; one card each
      var ny = n.querySelector('[data-ny4p]');
      card(n, 'crash');
      if (ny) { var nw2 = document.createElement('div'); nw2.appendChild(ny); pw.appendChild(nw2); card(nw2, 'ny4p'); }
      return;
    }
    if (!card(n)) { if (n.querySelector('[data-rep-board]') || n.id) late.push(n); else rest.appendChild(n); }
  });
  emptied.forEach(function (n) { n.style.display = 'none'; });   // the wrapper itself, now that its sections are cards
  if (meta['crash count'] && meta['crash count'].h && !document.querySelector('[data-crashcount]')) addGo('Crash Count', meta['crash count'].h, 1);
  drawGo();
  // a section another script fills in later (who has held each seat) becomes a card once it has its heading
  late.forEach(function (n) {
    n.style.display = 'none';
    var done = false, tryIt = function () {
      if (done) return;
      var ds = n.querySelector(':scope > .drop-section, :scope > div > .drop-section');
      if (ds && ds.querySelector('.drop-toggle')) { done = true; n.style.display = ''; if (card(ds, n.id)) n.style.display = 'none'; return; }
      if (n.querySelector('h2, h3, .rh')) { done = true; n.style.display = ''; card(n); }
    };
    tryIt();
    if (!done && window.MutationObserver) { var ob = new MutationObserver(function () { tryIt(); if (done) ob.disconnect(); }); ob.observe(n, { childList: true, subtree: true }); }
  });
  // a link to a section of the page opens its card
  function openHash() {
    var t = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1))); if (!t) return;
    var c = t.closest('.bp-c'); if (!c) return;
    if (c.tagName === 'DETAILS') c.open = true;
    else { var tg = c.querySelector(':scope > .drop-toggle'), bd = c.querySelector(':scope > .drop-body'); if (tg && bd && !bd.classList.contains('open')) tg.click(); }
    setTimeout(function () { c.scrollIntoView({ block: 'start' }); }, 120);
  }
  window.addEventListener('hashchange', openHash); setTimeout(openHash, 400);
  document.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[href^="#"]'); if (a && a.getAttribute('href').length > 1) setTimeout(openHash, 0); });

  // ---------- the parts that come from the site's data files ----------
  var hour = Math.floor(Date.now() / 3600000);
  Promise.all([J('/profiles/glance.json'), J('/app/data/civic/boards.json'), J('/data/civic-calendar/' + B[2] + '.json?_=' + hour), J('/data/officials-wide.json'), J('/data/dashboards/_cd.json'), J('/data/dashboards/_housing.json')]).then(function (r) {
    var G = {}; ((r[0] && r[0][location.pathname]) || []).forEach(function (x) { G[x[0]] = x[1]; });
    var b = null; (r[1] || []).forEach(function (x) { if (String(x.borocd) === cd) b = x; });
    if (!web && b && b.website) web = b.website;
    kv(G, b);
    $('bp-seat').textContent = cd === '306' ? 'Park Slope \u00b7 Carroll Gardens \u00b7 Cobble Hill \u00b7 Red Hook \u00b7 Gowanus \u00b7 Columbia Street Waterfront District' : (G.Neighborhoods || '').split(/,\s*/).filter(Boolean).join(' \u00b7 ');

    // coming up: the next Full Board dates from the board's calendar, read each time the page opens, so a date that has passed is gone
    var cal = r[2] && r[2].boards && r[2].boards[String(num)];
    if (cal) {
      var today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date()), yr = today.slice(0, 4), seen = {};
      // a meeting that began three hours ago or more today is over, and comes off the list like any past date
      var hm = new Intl.DateTimeFormat('en-GB', { timeZone: 'America/New_York', hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date()).split(':'), nowMin = (+hm[0] % 24) * 60 + (+hm[1]);
      var began = function (t) { var x = /(\d{1,2})(?::(\d{2}))?\s*([ap])\.?\s*m/i.exec(t || ''); return x ? ((+x[1] % 12) + (/p/i.test(x[3]) ? 12 : 0)) * 60 + (+(x[2] || 0)) : null; };
      var ev = (cal.events || []).filter(function (e) {
        if (e.date < today || seen[e.date]) return false;
        if (e.date === today && began(e.time) != null && nowMin >= began(e.time) + 180) return false;
        if (e.source !== 'standing' && !/\b(full board|general board|monthly board)\b/i.test(e.label || '')) return false;
        seen[e.date] = 1; return true;
      }).slice(0, 4);
      var day = function (d, long) { var p = d.split('-'), x = new Date(+p[0], +p[1] - 1, +p[2]); var o = { weekday: long ? 'long' : 'short', month: long ? 'long' : 'short', day: 'numeric' }; if (p[0] !== yr) o.year = 'numeric'; return x.toLocaleDateString('en-US', o); };
      var h = '<div class="bp-ev">';
      if (ev.length) {
        var where = [ev[0].time, ev[0].location].filter(Boolean).join(' \u00b7 ');
        h += '<div class="bp-evk">Next Full Board meeting</div><div class="bp-evt">' + esc(day(ev[0].date, 1)) + '</div>' + (where ? '<div class="bp-evl">' + esc(where) + '</div>' : '');
        if (ev.length > 1) h += '<ul class="bp-evm"><li class="t">After that</li>' + ev.slice(1).map(function (e) { return '<li>' + esc(day(e.date)) + (e.time ? ' \u00b7 ' + esc(e.time) : '') + '</li>'; }).join('') + '</ul>';
        if (ev.some(function (e) { return e.source === 'standing'; })) h += '<div class="bp-evn">From the board\u2019s standing schedule. Boards move meetings for holidays, so check with the board before you go.</div>';
      } else h += '<div class="bp-evk">Full Board meetings</div><div class="bp-evl">' + esc(cal.standing_rule || G['Full board meets'] || 'See the board\u2019s calendar for dates.') + '</div>';
      h += '<a class="bp-evb" href="/gov/' + B[3] + num + '.html" data-ll="1">Full calendar</a></div>';
      $('bp-ev').innerHTML = h; $('bp-up').hidden = false;
    }

    // who represents it, local first: City Council, Borough President, Assembly, State Senate, Congress, District Attorney;
    // then the Comptroller, Public Advocate and Mayor, the state's officials, and the two U.S. senators
    var W = r[3] || {}, dists = (tiles && tiles.getAttribute('data-dists') || '').split('|').filter(Boolean).map(function (x) { return x.split(';'); });
    var chip = function (href, nm, sub) { return '<a class="bp-chip" href="' + esc(href) + '"><span><b>' + esc(nm) + '</b><i>' + esc(sub) + '</i></span></a>'; };
    // the seat goes under the name, so the name itself drops its title
    var bare = function (nm) { return nm.replace(/^(Council Member|Assembly Member|Assemblymember|State Senator|Senator|Representative|Congress Member|Rep\.)\s+/i, ''); };
    var pick = function (re) { return dists.filter(function (p) { return re.test(p[0]); }).map(function (p) {
      var sl = (p[1] || '').split('/')[1], nm = p[2] || p[0];
      if (/^NY-/.test(p[0]) && W.names && W.names[sl]) nm = W.names[sl];
      return chip(p[1], bare(nm), /^NY-/.test(p[0]) ? 'Congress, ' + p[0] : p[0].replace(/^Senate District/, 'State Senate District')); }).join(''); };
    var SEAT = { comptroller: 'NYC Comptroller', publicadvocate: 'Public Advocate', mayor: 'Mayor', attorneygeneral: 'Attorney General', statecomptroller: 'State Comptroller', governor: 'Governor', lieutenantgovernor: 'Lieutenant Governor' };
    var one = function (o, seat) { return o ? chip('/' + o[0] + '/', o[1], seat || SEAT[o[0]] || (/^ussen/.test(o[0]) ? 'U.S. Senator' : o[2])) : ''; };
    var local = pick(/^Council/) + one(W.bp && W.bp[B[0]], 'Borough President') + pick(/^Assembly/) + pick(/^Senate/) + pick(/^NY-/) + one(W.da && W.da[B[0]], 'District Attorney');
    var each = function (o) { return one(o); }, wide = (W.city || []).map(each).join('') + (W.state || []).map(each).join('') + (W.us || []).map(each).join('');
    if (local || wide) {
      var nw = (W.city || []).length + (W.state || []).length + (W.us || []).length;
      $('bp-who').innerHTML = '<div class="bp-chips">' + local + '</div>' + (wide ? '<details class="bp-more"><summary>Citywide and statewide officials \u00b7 ' + nw + '<span class="arr">&#9660;</span></summary><div class="bp-chips">' + wide + '</div></details>' : '');
      $('bp-reps').hidden = false;
    }

    // by the numbers
    var S = [], c = r[4] && r[4].cd && r[4].cd[cd], hx = r[5] && r[5].d && r[5].d['cb-' + cd];
    if (c && c.Overall_Pop) { var py = r[4].chp && r[4].chp.Overall_Pop && r[4].chp.Overall_Pop.years; S.push([fmt(Math.round(c.Overall_Pop)), 'residents' + (py ? ', ' + py + ' estimate' : '')]); }
    if (hx) {
      var sum = function (o) { var t = 0; for (var k in (o || {})) t += +o[k] || 0; return t; }, ys = Object.keys(hx.built || {}).sort(), span = ys.length ? ', ' + ys[0] + ' to ' + ys[ys.length - 1] : '';
      if (hx.homes) S.push([fmt(hx.homes), 'homes']);
      if (ys.length) { S.push([fmt(sum(hx.built)), 'homes built' + span]); S.push([fmt(sum(hx.lost)), 'homes lost' + span]); }
      if (hx.under != null) S.push([fmt(hx.under), 'homes being built now']);
      if (hx.hd && hx.hd.length) S.push([fmt(hx.hd.length), hx.hd.length === 1 ? 'historic district' : 'historic districts']);
    }
    if (S.length) { $('bp-stats').innerHTML = S.map(function (x) { return '<div class="bp-stat"><div class="sv">' + esc(x[0]) + '</div><div class="sl">' + esc(x[1]) + '</div></div>'; }).join(''); $('bp-num').hidden = false; }
    document.dispatchEvent(new Event('ll:run'));   // the logo beside each person, from the site's link logos
  });
})();
