/* A community board's profile page (/cb-xx-n.html), laid out like the app.
   The look and the parts are the board front door's (assets/boardfront/front.css and front.js): the board's banner,
   the Apple map card with Address / Street and cross street, the key above the map and the layer pills under it,
   the next-meeting card, logo rows for who represents the district, number tiles, tool tiles, and a tab bar at the
   foot of the screen. Five short screens instead of one long page:
     Home        the map, the next Full Board meeting, the description, every tool for the district
     Board       where the board is, who chairs and manages it, what a board does
     Represents  everyone who represents the district, local first
     Numbers     the district in numbers
     Data        every data section the page already had, one card each, closed until tapped
   Nothing the page had is dropped: the sections are moved into cards, not rebuilt.
   Loaded by profile-tiles.js on board pages. The scoped styles are built by scripts/board_profile_css.py. */
(function () {
  'use strict';
  var m = /^\/cb-(mn|bx|bk|qn|si)-(\d+)\.html$/.exec(location.pathname);
  var pw = document.querySelector('.page-wrap');
  if (!m || !pw || window.__boardProfile) return;
  window.__boardProfile = 1;
  var V = '4';
  var B = { mn: ['Manhattan', 1, 'manhattan-cbs', 'mncb'], bx: ['Bronx', 2, 'bronx-cbs', 'bxcb'], bk: ['Brooklyn', 3, 'brooklyn-cbs', 'bkcb'], qn: ['Queens', 4, 'queens-cbs', 'qncb'], si: ['Staten Island', 5, 'staten-island-cbs', 'sicb'] }[m[1]];
  var num = +m[2], cd = String(B[1] * 100 + num), code = m[1].toUpperCase() + 'CB' + num, slug = m[1] + 'cb' + num;
  var tiles = document.querySelector('[data-profile-tiles]');
  function esc(v) { return String(v == null ? '' : v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function clean(s) { return String(s || '').replace(/[\u2190-\u21FF\u25A0-\u25FF\u2600-\u27BF\uFE0F\u200D]|[\uD83C-\uD83E][\uDC00-\uDFFF]/g, ' ').replace(/\s+/g, ' ').trim(); }
  function J(u) { return fetch(u).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }); }
  function fmt(n) { return Number(n).toLocaleString('en-US'); }
  function path(h) { try { var u = new URL(h, location.href); return u.pathname.replace(/\/index\.html$/, '/') + u.search; } catch (e) { return h; } }
  var $ = function (id) { return document.getElementById(id); };

  // ---------- the look ----------
  function add(tag, attrs) { var e = document.createElement(tag); for (var k in attrs) e.setAttribute(k, attrs[k]); document.head.appendChild(e); return e; }
  add('link', { rel: 'stylesheet', href: 'https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700;800;900&display=swap' });
  var sheet = add('link', { rel: 'stylesheet', href: '/assets/boardfront/profile.css?v=' + V });
  var st = document.createElement('style');
  st.textContent =
    'body{background:#f4f6f9!important;padding-bottom:calc(78px + env(safe-area-inset-bottom))!important}' +
    '.page-wrap{max-width:none!important;width:100%!important;margin:0!important;padding:0!important;background:#f4f6f9!important;border:0!important;box-sizing:border-box!important;visibility:visible!important}' +
    '#bp{font-family:"DM Sans",-apple-system,BlinkMacSystemFont,sans-serif;color:#12233f;text-align:left}#bp.wait{visibility:hidden}' +
    '#bpa .about p{font-size:.93rem;line-height:1.6;color:#12233f;margin-top:8px}#bpa .about p:first-child{margin-top:0}#bpa .about a{color:var(--blue);font-weight:700}' +
    '#bpa .what .eyebrow{margin-top:14px}#bpa .what .eyebrow:first-child{margin-top:0}#bpa .what p{font-size:.93rem;line-height:1.55;margin-top:5px}' +
    '#bpa .fbline a,#bpa .src a{color:var(--blue);font-weight:700}' +
    '#bpa .sharerow{display:flex;justify-content:center;padding:4px 0 6px}' +
    '#bpa .embed-fab{position:static!important;box-shadow:none!important;background:#fff!important;color:var(--blue)!important;border:1.5px solid var(--blue)!important;border-radius:999px!important;font:700 .9rem "DM Sans",sans-serif!important;padding:9px 16px!important;z-index:auto!important}' +
    '#bpa .dsub{font-size:.86rem;color:var(--muted);margin:-6px 4px 12px;line-height:1.4}' +
    // Home's charts: the district against the borough and the city, 311 by kind, homes built and lost by year
    '#bpa .dash .eyebrow{margin-bottom:10px}#bpa .dash .src{margin:14px 0 0}#bpa .dash .src a{white-space:nowrap}' +
    '#bpa .trio{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}#bpa .trio div{background:var(--tint);border-radius:12px;padding:11px 6px;text-align:center}' +
    '#bpa .trio b{display:block;font-size:1.16rem;font-weight:800;line-height:1.1;color:var(--deep)}#bpa .trio span{display:block;font-size:.72rem;line-height:1.25;color:var(--muted);margin-top:4px}' +
    '#bpa .cmp{margin-top:15px}#bpa .cmp h4{font-size:.88rem;font-weight:700;line-height:1.3;color:var(--ink);margin:0 0 2px}' +
    '#bpa .cb{display:flex;align-items:center;gap:8px;font-size:.8rem;line-height:1.1;margin-top:6px}#bpa .cb span{flex:none;width:94px;color:var(--muted)}' +
    '#bpa .cb i{flex:1;height:12px;background:#eef1f5;border-radius:6px;overflow:hidden}#bpa .cb u{display:block;height:100%;border-radius:6px;background:#b4bdca;transform-origin:left;animation:bpGrow .55s ease both}' +
    '#bpa .cb b{flex:none;min-width:62px;text-align:right;font-weight:700;color:var(--ink)}#bpa .cb.me span{color:var(--deep);font-weight:700}#bpa .cb.me u{background:var(--blue)}' +
    '@keyframes bpGrow{from{transform:scaleX(0)}to{transform:scaleX(1)}}@keyframes bpRise{from{transform:scaleY(0)}to{transform:scaleY(1)}}' +
    '#bpa .big{display:flex;align-items:baseline;gap:9px;flex-wrap:wrap}#bpa .big b{font-size:1.9rem;font-weight:800;line-height:1;color:var(--deep)}#bpa .big span{font-size:.86rem;color:var(--muted)}' +
    '#bpa .sub2{font-size:.86rem;line-height:1.4;color:var(--muted);margin-top:5px}#bpa .sub2 b{color:var(--ink)}' +
    '#bpa .strip{display:flex;height:14px;border-radius:7px;overflow:hidden;margin:13px 0 2px}#bpa .strip i{display:block;height:100%}' +
    '#bpa .cr{margin-top:9px}#bpa .cr div{display:flex;align-items:center;gap:7px;font-size:.86rem;line-height:1.2}#bpa .cr em{flex:none;width:10px;height:10px;border-radius:3px}' +
    '#bpa .cr span{flex:1;min-width:0;font-weight:600;color:var(--ink)}#bpa .cr b{flex:none;font-weight:700;color:var(--ink)}#bpa .cr small{flex:none;width:36px;text-align:right;font-size:.78rem;color:var(--muted)}' +
    '#bpa .cr p{font-size:.78rem;line-height:1.45;color:var(--muted);margin:4px 0 0 17px}#bpa .cr i{display:block;height:6px;border-radius:3px;background:#eef1f5;margin-top:4px;overflow:hidden}#bpa .cr u{display:block;height:100%;border-radius:3px;transform-origin:left;animation:bpGrow .55s ease both}' +
    '#bpa .h4{font-size:.88rem;font-weight:700;color:var(--ink);margin:16px 0 0}' +
    '#bpa .yrs{display:flex;align-items:flex-end;gap:3px;height:56px;margin-top:8px}#bpa .yrs i{flex:1;min-height:2px;border-radius:3px 3px 0 0;background:var(--blue);transform-origin:bottom;animation:bpRise .5s ease both}#bpa .yrs i.part{opacity:.38}' +
    '#bpa .yl{display:flex;justify-content:space-between;font:500 10.5px "DM Mono",monospace;color:var(--muted);margin-top:4px}' +
    '#bpa .hc{display:flex;gap:3px;margin-top:10px}#bpa .hc>div{flex:1;display:flex;flex-direction:column}#bpa .hc .up{display:flex;align-items:flex-end}#bpa .hc .dn{display:flex;align-items:flex-start;border-top:1px solid #c9d1dc}' +
    '#bpa .hc i{display:block;width:100%}#bpa .hc .up i{background:var(--blue);border-radius:3px 3px 0 0;transform-origin:bottom;animation:bpRise .5s ease both}#bpa .hc .dn i{background:#cc3340;border-radius:0 0 3px 3px}#bpa .hc .part i{opacity:.38}' +
    '#bpa .lg{display:flex;flex-wrap:wrap;gap:5px 14px;font-size:.8rem;color:var(--muted);margin-top:9px}#bpa .lg em{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}' +
    // the data cards: the app's fold, one per section, the same whether the page built it as a fold-out or not
    '#bp-data,#bp-rest{max-width:760px;margin:0 auto;padding:0 12px;display:none;box-sizing:border-box}#bp.t-data #bp-data,#bp.t-home #bp-rest{display:block}#bp-rest>*{max-width:100%!important}' +
    '#bp-data .bp-c{display:block!important;position:relative!important;width:100%!important;max-width:100%!important;margin:0 0 10px!important;padding:0!important;border:1px solid #dfe4ec!important;border-radius:16px!important;background:#fff!important;overflow:hidden!important;box-shadow:none!important;box-sizing:border-box!important}' +
    '#bp-data .bp-c>.drop-toggle,#bp-data .bp-c>summary{width:100%!important;box-sizing:border-box!important;display:flex!important;align-items:center!important;justify-content:space-between!important;gap:12px!important;padding:14px 16px!important;margin:0!important;background:#fff!important;border:0!important;border-radius:0!important;text-align:left!important;cursor:pointer!important;font-family:"DM Sans",sans-serif!important;list-style:none!important;min-height:0!important}' +
    '#bp-data .bp-c>summary::-webkit-details-marker{display:none}' +
    '#bp-data .bp-ct{display:block;min-width:0;flex:1}#bp-data .bp-ct b{display:block;font-size:.98rem;font-weight:800;line-height:1.25;color:var(--bp-deep,#0c306c)}#bp-data .bp-ct i{display:block;font-style:normal;font-size:.8rem;font-weight:400;color:#5b6675;line-height:1.35;margin-top:2px}' +
    '#bp-data .bp-arr{flex:none!important;font-size:.72rem!important;color:var(--bp-blue,#0c549c)!important;transition:transform .15s!important;transform:none}#bp-data .bp-c[open]>summary .bp-arr,#bp-data .bp-c>.drop-toggle.open .bp-arr{transform:rotate(180deg)!important}' +
    '#bp-data .bp-c>.drop-body{border:0!important;border-top:1px solid #eef1f5!important;border-radius:0!important;margin:0!important}' +
    '#bp-data .bp-c>.bp-in{border-top:1px solid #eef1f5;margin:0!important;max-width:100%!important;width:100%!important;border-radius:0!important;box-shadow:none!important;padding:12px 12px 14px!important;box-sizing:border-box!important}' +
    '#bp-data .bp-c>.bp-in.bp-flush{padding:0!important}' +
    '#bp-data .bp-g{margin:0 0 6px}#bp-data .bp-gh{font:800 .98rem/1.2 "DM Sans",sans-serif;color:var(--bp-deep,#0c306c);margin:18px 4px 9px}#bp-data .bp-g:first-child .bp-gh{margin-top:2px}' +
    '@keyframes bpIn{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}#bp-data .bp-c[open]>.bp-in,#bp-data .bp-c>.drop-body.open{animation:bpIn .22s ease}' +
    '#bp-data .bp-c>.drop-toggle,#bp-data .bp-c>summary{transition:background .15s ease}#bp-data .bp-c>.drop-toggle:active,#bp-data .bp-c>summary:active{background:#f4f6f9!important}' +
    '.page-wrap>.cb-hero,.page-wrap>a.back-btn,.page-wrap>[data-profile-tiles],.page-wrap>.pbrief,#glance{display:none!important}';
  document.head.appendChild(st);

  // ---------- what the page already says about itself ----------
  var hero = pw.querySelector(':scope > .cb-hero'), meta = {};
  if (hero) Array.prototype.forEach.call(hero.querySelectorAll('.cb-meta-item'), function (it) {
    var l = it.querySelector('.label'), v = it.querySelector('.value'); if (!l || !v) return;
    var a = v.querySelector('a'); meta[l.textContent.trim().toLowerCase()] = { t: clean(v.textContent), h: a ? a.getAttribute('href') : '' };
  });
  var name = hero && hero.querySelector('h2') ? hero.querySelector('h2').textContent.trim() : B[0] + ' Community Board ' + num;
  // a signed introduction on the page (BKCB6's) is the description; the generated one then stays as its own card
  var about = [], signed = null;
  Array.prototype.forEach.call(pw.children, function (n) { if (!signed && n.tagName === 'DIV' && !n.id && !n.className && !n.querySelector('h2, h3, iframe, button') && n.querySelectorAll(':scope > p').length > 1 && n.querySelector('a[href^="mailto:"]')) signed = n; });
  Array.prototype.forEach.call(signed ? signed.querySelectorAll(':scope > p') : document.querySelectorAll('#sec-description .cd-description p'), function (p) { if (p.textContent.trim()) about.push(p.innerHTML); });
  // the old banner, title strip and trail above the page say the board's name three times over; the banner replaces them
  var oldHead = document.querySelector('.hdr-banner-wrap'); oldHead = oldHead && (oldHead.closest('header') || oldHead);
  var trail = document.querySelector('body > .breadcrumb'), boroLink = trail && trail.querySelectorAll('a')[1];
  if (oldHead) oldHead.style.display = 'none';
  if (trail) trail.style.display = 'none';
  var boroHref = boroLink ? boroLink.getAttribute('href') : '';

  // ---------- the shell: the front door's own markup ----------
  var ICON = {
    home: '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
    board: '<circle cx="9" cy="8" r="3.2"/><path d="M2.5 20c.6-3.6 3.2-5.6 6.5-5.6s5.9 2 6.5 5.6"/><circle cx="17.5" cy="9" r="2.5"/><path d="M17 14.5c2.6.1 4.2 1.8 4.7 4.5"/>',
    reps: '<path d="M3 21h18M5 21V10M9.5 21V10M14.5 21V10M19 21V10M2.5 10h19L12 3z"/>',
    numbers: '<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>',
    data: '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 12.5l9 5 9-5"/><path d="M3 17l9 5 9-5"/>'
  };
  var TABS = [['home', 'Home'], ['board', 'Board'], ['reps', 'Represents'], ['numbers', 'Numbers'], ['data', 'Data']];
  var root = document.createElement('div'); root.id = 'bp'; root.className = 'wait t-home';
  root.innerHTML =
    '<div id="bpa" data-nologo>' +
    '<header class="hd"><h1 class="sr">' + esc(name) + '</h1><img src="/banners/banner-' + m[1] + '-' + num + '.png" width="540" height="270" alt="' + esc(name) + '"><p id="bp-hoods"></p></header>' +
    '<div class="bpmain">' +
    '<section class="view on" id="bpv-home">' +
      '<div class="card"><div class="top">' +
        '<div class="seg"><button id="bpf-m-addr" class="on" type="button">Address</button><button id="bpf-m-corner" type="button">Street and cross street</button></div>' +
        '<div id="bpf-addr-wrap"><div class="box"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#12233f" stroke-width="2.6" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>' +
          '<input id="bpf-q" type="search" placeholder="Address" autocomplete="off" aria-label="Address"></div><div class="drop"><ul id="bpf-ac"></ul></div></div>' +
        '<div id="bpf-corner-wrap" class="corner"><select id="bpf-st" aria-label="Street"><option value="">Street</option></select><select id="bpf-cx" aria-label="Cross street"><option value="">Cross street</option></select><button id="bpf-go" type="button">Go</button></div>' +
        '</div><div id="bpf-res" class="result"></div><div id="bpf-map"></div>' +
        '<div class="foot"><p class="mnote" id="bpf-mnote"></p><div class="eyebrow">Key</div><div class="key" id="bpf-key"></div>' +
        '<div class="pills"><span class="pgrp" id="bpf-pills"></span><span class="pgrp" id="bpf-dpills"></span></div><div class="acts" id="bpf-acts"></div></div></div>' +
      '<div class="card" id="bp-next" hidden></div>' +
      '<div id="bp-dash"></div><div class="card pad dash" id="bp-311" hidden></div><div id="bp-built"></div>' +
      '<div id="bpf-groups"></div>' +
      (about.length ? '<div class="card pad about">' + (signed ? '' : '<div class="eyebrow">About the district</div>') + about.map(function (p) { return '<p>' + p + '</p>'; }).join('') + '</div>' : '') +
      '<div class="sharerow" id="bp-share"></div>' +
    '</section>' +
    '<section class="view" id="bpv-board"><h2 class="vt">The board</h2><div class="card" id="bp-bcard"></div><div class="card" id="bp-people"></div><div class="card pad what" id="bp-what" hidden></div></section>' +
    '<section class="view" id="bpv-reps"><h2 class="vt">Who represents ' + esc(code) + '</h2><div id="bpf-rp"></div></section>' +
    '<section class="view" id="bpv-numbers"><h2 class="vt">' + esc(code) + ' in numbers</h2><div id="bpf-nums"></div><div id="bp-homes"></div></section>' +
    '<section class="view" id="bpv-data"><h2 class="vt">' + esc(code) + ' in detail</h2><p class="dsub">Charts and records for the district, by subject. Tap one to open it. The maps are on Home.</p></section>' +
    '</div>' +
    '<nav class="tabs" aria-label="Sections"><div>' + TABS.map(function (t, i) { return '<button type="button" data-v="' + t[0] + '"' + (i ? '' : ' class="on"') + '><svg viewBox="0 0 24 24">' + ICON[t[0]] + '</svg>' + t[1] + '</button>'; }).join('') + '</div></nav>' +
    '</div><div id="bp-data"></div><div id="bp-rest"></div>';
  pw.insertBefore(root, pw.firstChild);

  // ---------- the tab bar ----------
  var VIEWS = TABS.map(function (t) { return t[0]; }), theMap = null, mapData = null;
  function drawMap() {
    if (theMap || !mapData || !window.BoardFront || !window.L || !$('bpv-home').classList.contains('on')) return;
    try { window.BoardFront.prefix('bpf-'); theMap = window.BoardFront.mapcard(mapData); } catch (e) { if (window.console) console.error(e); }
  }
  function show(v, push) {
    if (VIEWS.indexOf(v) < 0) v = 'home';
    VIEWS.forEach(function (x) { $('bpv-' + x).classList.toggle('on', x === v); });
    root.className = root.className.replace(/\bt-\w+/, 't-' + v);
    Array.prototype.forEach.call(root.querySelectorAll('.tabs button'), function (b) { b.classList.toggle('on', b.getAttribute('data-v') === v); });
    if (push) { try { history.replaceState(null, '', v === 'home' ? location.pathname + location.search : '#' + v); } catch (e) {} window.scrollTo(0, 0); }
    if (v === 'home') { if (theMap) setTimeout(function () { theMap.invalidateSize(); }, 60); else drawMap(); }
  }
  Array.prototype.forEach.call(root.querySelectorAll('.tabs button'), function (b) { b.addEventListener('click', function () { show(b.getAttribute('data-v'), true); }); });

  // ---------- every data section the page already has, one card each ----------
  // title and the line under it, by section; a section not listed keeps its own heading
  var T = {
    'sec-map': ['Interactive map', 'Every layer and overlay on one map'],
    'sec-description': ['About this district', ''],
    'tools': [code + ' maps and tools', 'Calendar, budget, maps, 311, permits and parks'],
    'crash': ['Traffic crashes', 'Deaths and injuries on this district\u2019s streets'],
    'ny4p': ['Open space', 'How its parks and open space compare with the city'],
    'sec-parks-map': ['Parks and activities map', 'Courts, fields, pools, playgrounds and dog runs'],
    'sec-rent-map-boro': [B[0] + ' median rent by board', 'Where this district ranks in the borough'],
    'sec-rent-map': ['New York City median rent by board', 'Where this district ranks in the city'],
    'sec-atlas': ['Census atlas', 'People, households, income and housing, mapped'],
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
  var LINKS = { 'sec-transportmap': ['Transportation map', 'Speed limits, bikes, buses, subway and trucks on one map'], 'transportmap': ['Transportation map', 'Speed limits, bikes, buses, subway and trucks on one map'],
    'crashes': ['Crash Count', 'Deaths and injuries from crashes, day by day'], 'sec-crashes': ['Crash Count', 'Deaths and injuries from crashes, day by day'] };   // sections that are one link: a tile on Home
  var data = $('bp-data'), rest = $('bp-rest'), extra = [];
  function addTile(label, sub, href, group) { if (href) extra.push([label, sub, href, group || 'Getting around']); }
  // the Data screen, by subject, so a person can find their way in a glance
  var GROUPS = [['home', 'Homes and land'], ['votes', 'Votes and representation'], ['health', 'Health and safety'], ['parks', 'Parks and open space'], ['services', 'Business and services'], ['more', 'More']], GEL = {};
  var GOF = { 'sec-homes': 'home', 'sec-landuse-zoning': 'home', 'sec-results': 'votes', 'sec-rephistory': 'votes', 'sec-elected': 'votes', 'leg-overlap-map': 'votes',
    'crash': 'health', 'sec-health-profile': 'health', 'sec-health-data': 'health', 'sec-publicsafety': 'health', 'cb-publicsafety-link': 'health', 'ny4p': 'parks',
    'sec-business': 'services', 'sec-overlaps': 'services', 'overlaps': 'services' };
  GROUPS.forEach(function (g) { var d = document.createElement('div'); d.className = 'bp-g'; d.hidden = true; d.innerHTML = '<h3 class="bp-gh">' + g[1] + '</h3>'; data.appendChild(d); GEL[g[0]] = d; });
  function place(el, key, first) { var g = GEL[GOF[key] || 'more']; g.hidden = false; if (first) g.insertBefore(el, g.children[1] || null); else g.appendChild(el); }
  // A section that is only another page of the site inside a frame is a page in a page: its own search, its own
  // buttons, its own map. It opens as its own screen from a tile on Home instead; most already have that tile.
  var FRAMED = { 'sec-map': 0, 'sec-parks-map': 0, 'sec-atlas': 0, 'sec-registration': 0,
    'sec-rent-map-boro': [B[0] + ' rents by board', 'Asking rents in every ' + B[0] + ' district, month by month', 'Land use and housing'],
    'sec-rent-map': ['New York City rents by board', 'Asking rents in every district in the city', 'Land use and housing'],
    'sec-compplan': ['', 'What the borough\u2019s plan says about the district', 'Land use and housing'] };
  function framed(n) {
    if (!(n.id in FRAMED)) return false;
    if (n.id === 'sec-map' && !n.querySelector('iframe')) {   // BKCB6 carries its whole map inside the page, under a link to the same map on its own page
      var full = n.querySelector('.map-header a[href]'); if (!full) return false;
      addTile('District map', 'Every layer on one map', new URL(full.getAttribute('href'), location.href).pathname, 'Land use and housing');
      n.style.display = 'none'; return true;
    }
    var fs = n.querySelectorAll('iframe'); if (fs.length !== 1) return false;
    var src = fs[0].getAttribute('src') || ''; if (!src || (/^https?:/.test(src) && src.indexOf(location.origin) !== 0)) return false;
    var t = FRAMED[n.id];
    if (t) {
      var u = new URL(src, location.href); u.searchParams.delete('embed'); u.searchParams.delete('v');
      var h = n.querySelector('h2, h3, .drop-toggle');
      addTile(t[0] || clean(h ? h.textContent : '').replace(/^.{0,12}? in the /, ''), t[1], u.pathname + u.search, t[2]);
    }
    fs[0].removeAttribute('src'); n.style.display = 'none';
    return true;
  }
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
      place(n, key || n.id); return true;
    }
    var h = n.querySelector('h2, h3'), title = info ? info[0] : h ? clean(h.textContent) : '';
    if (!title) return false;
    n.dataset.bpDone = '1'; hold(n);
    var d = document.createElement('details'); d.className = 'bp-c';
    var sm = document.createElement('summary'); sm.innerHTML = headHTML(title.replace(new RegExp('^' + name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*[\u2014\u2013-]\\s*'), ''), info ? info[1] : '');
    d.appendChild(sm); place(d, key || n.id, key === 'tools'); d.appendChild(n);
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
  var late = [], fab = document.querySelector('.embed-fab');
  all.forEach(function (n) {
    if (n === root || n === hero || n === tiles || n === fab || /^(SCRIPT|STYLE|LINK|TEMPLATE)$/.test(n.tagName)) return;
    if (n.id === 'embedModal' || n.id === 'share-modal' || n.classList.contains('embed-modal-bg') || n.classList.contains('pbrief')) return;
    if (getComputedStyle(n).position === 'fixed') return;
    if (n === signed) { n.style.display = 'none'; return; }                    // its words are the description on Home
    if (n.id === 'sec-description' && !signed) { n.style.display = 'none'; return; }
    if (n.classList.contains('cb6-nav-grid')) { var ng = document.createElement('div'); ng.id = 'bp-tools'; pw.insertBefore(ng, n); ng.appendChild(n); card(ng, 'tools'); return; }
    if (framed(n)) return;
    if (n.tagName === 'BUTTON') { if (/share/i.test(n.textContent) && document.querySelectorAll('button[onclick*="openShareModal"], .embed-fab').length > 1) n.style.display = 'none'; return; }   // the same button is at the foot of Home
    if (n.tagName === 'A') {
      // a loose link: the one back to the borough and the one to the parks page are covered by the tiles on Home; any other becomes a tile
      var ah = n.getAttribute('href') || '', back = /^\s*\u2190/.test(n.textContent) || (boroHref && path(ah) === path(boroHref));
      if (!back && !(tiles && path(ah) === path(tiles.getAttribute('data-parks') || ''))) addTile(clean(n.textContent), '', ah, 'More');
      n.style.display = 'none'; return;
    }
    if (LINKS[n.id]) { var a = n.querySelector('a[href]'); if (a) { addTile(LINKS[n.id][0], LINKS[n.id][1], a.getAttribute('href'), 'Getting around'); n.style.display = 'none'; return; } }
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
  if (meta['crash count'] && meta['crash count'].h && !document.querySelector('[data-crashcount]')) addTile('Crash Count', 'Deaths and injuries from crashes, day by day', meta['crash count'].h);
  // the floating Share / Embed button covered the page's own words: it sits at the foot of Home instead
  if (fab) $('bp-share').appendChild(fab);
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

  // ---------- the address bar: #board, #reps, #numbers, #data open that screen; a section's own id opens its card ----------
  function route() {
    var h = decodeURIComponent(location.hash.slice(1));
    if (!h) return;
    if (VIEWS.indexOf(h) >= 0) { show(h, false); return; }
    var t = document.getElementById(h), c = t && t.closest('.bp-c'); if (!c) return;
    show('data', false);
    if (c.tagName === 'DETAILS') c.open = true;
    else { var tg = c.querySelector(':scope > .drop-toggle'), bd = c.querySelector(':scope > .drop-body'); if (tg && bd && !bd.classList.contains('open')) tg.click(); }
    setTimeout(function () { c.scrollIntoView({ block: 'start' }); }, 120);
  }
  window.addEventListener('hashchange', route);
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]'); if (!a || a.getAttribute('href').length < 2) return;
    var h = a.getAttribute('href').slice(1);
    if (VIEWS.indexOf(h) >= 0) { e.preventDefault(); show(h, true); } else setTimeout(route, 0);
  });

  // ---------- the parts that come from the site's data files ----------
  var ready = 0, shown = false;
  function reveal() { if (shown) return; shown = true; root.classList.remove('wait'); route(); drawMap(); }
  function step() { if (++ready >= 2) reveal(); }
  sheet.addEventListener('load', step); sheet.addEventListener('error', step);
  setTimeout(reveal, 3500);
  var lib = document.createElement('script'); lib.src = '/assets/boardfront/front.js?v=p' + V; lib.setAttribute('data-lib', '1'); lib.onload = function () { fill(); };
  document.head.appendChild(lib);
  var D = null, G = {}, cal = null, hx = null, hxPart = '', got = false;
  var hour = Math.floor(Date.now() / 3600000);
  Promise.all([J('/' + slug + '/data.json?v=' + hour), J('/profiles/glance.json'), J('/data/civic-calendar/' + B[2] + '.json?_=' + hour), J('/data/dashboards/_housing.json'), J('/app/data/civic/board-offices.json')]).then(function (r) {
    D = r[0];
    if (D) D.office = (r[4] && r[4].boards && r[4].boards[cd]) || null;   // where the board's logo goes on the map ((r[1] && r[1][location.pathname]) || []).forEach(function (x) { G[x[0]] = x[1]; });
    cal = r[2] && r[2].boards && r[2].boards[String(num)]; hx = r[3] && r[3].d && r[3].d['cb-' + cd]; hxPart = (r[3] && r[3].partial_year) || '';
    got = true; fill(); step();
  });

  function fill() {
    if (!got || !window.BoardFront || fill.done) return;
    fill.done = true;
    var F = window.BoardFront; F.prefix('bpf-');
    var a = $('bpa');
    if (D) {
      var th = D.theme || {};
      ['blue', 'deep', 'accent', 'tint'].forEach(function (k) { if (th[k]) a.style.setProperty('--' + k, th[k]); });
      if (th.blue) root.style.setProperty('--bp-blue', th.blue); if (th.deep) root.style.setProperty('--bp-deep', th.deep);
      $('bp-hoods').innerHTML = (D.board.hoods || []).map(esc).join(' &middot; ');
      if (D.example) $('bpf-q').placeholder = 'Address, e.g. ' + D.example;
    }

    // the next Full Board meeting, from the board's calendar, read each time the page opens, so a date that has passed is gone
    var nx = $('bp-next'), gov = '/gov/' + B[3] + num + '.html';
    if (cal) {
      var today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date()), yr = today.slice(0, 4), seen = {};
      // a meeting that began three hours ago or more today is over, and comes off like any past date
      var hm = new Intl.DateTimeFormat('en-GB', { timeZone: 'America/New_York', hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date()).split(':'), nowMin = (+hm[0] % 24) * 60 + (+hm[1]);
      var began = function (t) { var x = /(\d{1,2})(?::(\d{2}))?\s*([ap])\.?\s*m/i.exec(t || ''); return x ? ((+x[1] % 12) + (/p/i.test(x[3]) ? 12 : 0)) * 60 + (+(x[2] || 0)) : null; };
      var ev = (cal.events || []).filter(function (e) {
        if (e.date < today || seen[e.date]) return false;
        if (e.date === today && began(e.time) != null && nowMin >= began(e.time) + 180) return false;
        if (e.source !== 'standing' && !/\b(full board|general board|monthly board)\b/i.test(e.label || '')) return false;
        seen[e.date] = 1; return true;
      }).slice(0, 4);
      var dt = function (d) { var p = d.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); };
      var long = function (d) { var o = { weekday: 'long', month: 'long', day: 'numeric' }; if (d.slice(0, 4) !== yr) o.year = 'numeric'; return dt(d).toLocaleDateString('en-US', o); };
      var short = function (d) { return dt(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }); };
      var h = '';
      if (ev.length) {
        var e0 = ev[0], place = String(e0.location || '').replace(/,\s*United States$/, '').replace(/,?\s*(NY|New York),?\s*\d{5}(-\d{4})?$/, ''), where = [e0.time, place].filter(Boolean).join(' \u00b7 ');
        h = '<a class="next" href="' + gov + '"><div class="dchip"><b>' + dt(e0.date).toLocaleDateString('en-US', { month: 'short' }).toUpperCase() + '</b><span>' + dt(e0.date).getDate() + '</span></div>' +
          '<div><div class="eyebrow">Next Full Board meeting</div><div class="t">' + esc(long(e0.date)) + '</div>' + (where ? '<div class="s">' + esc(where) + '</div>' : '') + '</div><span class="go">&rsaquo;</span></a>';
        if (ev.length > 1) h += '<div class="fbline">After that: ' + ev.slice(1).map(function (e) { return '<b>' + esc(short(e.date)) + '</b>'; }).join(', ') + '. <a href="' + gov + '">Full calendar &rsaquo;</a></div>';
        if (ev.some(function (e) { return e.source === 'standing'; })) h += '<div class="note">From the board\u2019s standing schedule. Boards move meetings for holidays, so check with the board before you go.</div>';
      } else {
        h = '<a class="sched schedl" href="' + gov + '"><div class="eyebrow">Full Board meetings</div><div class="t">' + esc(cal.standing_rule || G['Full board meets'] || 'Dates are on the board\u2019s calendar') + '</div><div class="s">Dates, place and agendas are on the board\u2019s calendar.</div></a>';
      }
      nx.innerHTML = h; nx.hidden = false;
    }

    // every tool for the district: the front door's tiles, less the one that points back at this page, plus the page's own loose links
    if (D) {
      var pn = function (h) { try { return new URL(h, location.href).pathname.replace(/\/index\.html$/, '/'); } catch (e) { return h; } };
      var here = pn(location.pathname), seenT = {}, groups = (D.tiles || []).map(function (g) { return [g[0], g[1], g[2].filter(function (t) { var k = pn(t[2]); if (k === here) return false; seenT[k] = seenT[t[0]] = 1; return true; })]; }).filter(function (g) { return g[2].length; });
      extra.forEach(function (t) {
        var k = pn(t[2]); if (seenT[k] || seenT[t[0]]) return; seenT[k] = seenT[t[0]] = 1;
        var gr = groups.filter(function (g) { return g[0].toLowerCase() === String(t[3]).toLowerCase(); })[0];
        if (!gr) { gr = [t[3], '/app/data/Logos/cb' + cd + '.png', []]; groups.push(gr); }
        gr[2].push([t[0], t[1], t[2]]);
      });
      try { F.groups({ tiles: groups }); } catch (e) {}
      Array.prototype.forEach.call(a.querySelectorAll('#bpf-groups a[href^="http"]'), function (x) { x.target = '_blank'; x.rel = 'noopener'; });
    }

    // the board: where it is, who chairs and manages it, what a board does
    if (D) {
      var Bd = D.board, O = Bd.office || {}, row = function (k, v, w) { return '<div class="irow"><span class="k"' + (w ? ' style="width:' + w + 'px"' : '') + '>' + k + '</span><span class="v">' + v + '</span></div>'; };
      var bh = '<div class="bhead"><div><h3>' + esc(Bd.name) + '</h3><p>' + esc(Bd.hoods_text || '') + '</p></div></div><div class="info">';
      if (Bd.bounds_text) bh += row('Covers', esc(Bd.bounds_text));
      if (O.addr) bh += row('Office', (O.maps ? '<a href="https://maps.apple.com/?address=' + encodeURIComponent(O.maps) + '" target="_blank" rel="noopener">' + esc(O.addr) + '</a>' : esc(O.addr)) + (O.cross ? '<small>' + esc(O.cross) + '</small>' : ''));
      if (O.phone) bh += row('Phone', '<a href="tel:' + esc(O.tel) + '">' + esc(O.phone) + '</a>');
      if (O.email) bh += row('Email', '<a href="mailto:' + esc(O.email) + '">' + esc(O.email) + '</a>');
      if (O.web) bh += row('Website', '<a href="' + esc(O.web) + '" target="_blank" rel="noopener">' + esc(O.weblabel || O.web) + '</a>');
      $('bp-bcard').innerHTML = bh + '</div>';
      // a row can carry a first day and a last day, so a change of chair shows on its date
      var td = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date());
      var ph = (Bd.people || []).filter(function (o) { return /^((interim|acting)\s+)?(chair|chairperson|co-chair|chair elect|district manager)$/i.test(o[0]) && (!o[3] || td >= o[3]) && (!o[4] || td <= o[4]); })
        .map(function (o) { return row(esc(o[0]), '<b>' + esc(o[1]) + '</b>' + (o[2] ? '<em>' + esc(o[2]) + '</em>' : ''), 132); }).join('');
      if (G['Full board meets']) ph += row('Full Board', esc(G['Full board meets']) + '<small><a href="' + gov + '">Full calendar &rsaquo;</a></small>', 132);
      $('bp-people').innerHTML = ph;
    }
    var wh = '';
    if (G['What it does']) wh += '<div class="eyebrow">What it does</div><p>' + esc(G['What it does']) + '</p>';
    if (G['You may need to know this if']) wh += '<div class="eyebrow">You may need to know this if</div><p>' + esc(G['You may need to know this if']) + '</p>';
    if (wh) { $('bp-what').innerHTML = wh; $('bp-what').hidden = false; }

    // who represents it, and the district in numbers: the front door's own parts
    if (D) { try { F.reps(D); } catch (e) {} try { F.numbers(D); } catch (e) {} }
    if (hx) {
      var sum = function (o) { var t = 0; for (var k in (o || {})) t += +o[k] || 0; return t; }, ys = Object.keys(hx.built || {}).sort(), span = ys.length ? ys[0] + ' to ' + ys[ys.length - 1] : '';
      var S = [];
      if (ys.length) { S.push(['Homes built', fmt(sum(hx.built)), span]); S.push(['Homes lost', fmt(sum(hx.lost)), span]); }
      if (hx.under != null) S.push(['Being built now', fmt(hx.under), 'Homes in buildings under construction']);
      if (hx.hd && hx.hd.length) S.push(['Historic districts', fmt(hx.hd.length), '']);
      if (S.length) $('bp-homes').innerHTML = '<h2 class="vt">Homes built and lost</h2><div class="sgrid">' + S.map(function (x) { return '<div class="stat"><div class="l">' + x[0] + '</div><div class="n">' + x[1] + '</div>' + (x[2] ? '<div class="c">' + x[2] + '</div>' : '') + '</div>'; }).join('') +
        '</div><div class="src"><a href="#sec-homes">Year by year, and each historic district &rsaquo;</a></div>';
    }
    homeCharts();
    mapData = D; drawMap();
  }

  // ---------- Home: the district in charts ----------
  // The same figures the Numbers screen and the 311 page give, drawn so they are seen without a tap.
  var CATC = { parking: '#c1121f', housing: '#2f5fa8', noise: '#e8a33d', streets: '#1f8a80', sanitation: '#5c9a3a', social: '#5f6b7a', snow: '#7fd4e8', food: '#8e4ec6', graffiti: '#d9558f', trees: '#2f6b3f', other: '#a8a49c' };
  var CATL = { noise: 'Noise', parking: 'Parking and vehicles', housing: 'Housing and buildings', streets: 'Streets and infrastructure', sanitation: 'Sanitation', social: 'Social and police', snow: 'Snow and weather', food: 'Food and business', graffiti: 'Graffiti', trees: 'Trees and parks', other: 'Other' };
  function ord(n) { var v = n % 100, sfx = (v > 10 && v < 14) ? 'th' : ['th', 'st', 'nd', 'rd', 'th', 'th', 'th', 'th', 'th', 'th'][n % 10]; return n + sfx; }
  function homeCharts() {
    var S0 = D && D.stats, h = '';
    if (S0 && S0.cd && S0.boro && S0.city) {
      var c = S0.cd, usd = function (v) { return '$' + fmt(Math.round(v)); }, pc = function (v) { return (+v).toFixed(1) + '%'; };
      var M = [['Median household income', 'median_income', usd], ['Median rent paid', 'median_rent', usd], ['Renters paying 30% or more of income in rent', 'rent_burden_pct', pc], ['Below the poverty line', 'poverty_pct', pc]];
      h += '<div class="card pad dash"><div class="eyebrow">' + esc(code) + ' in numbers</div>' +
        '<div class="trio"><div><b>' + fmt(Math.round(c.pop)) + '</b><span>Residents</span></div><div><b>' + fmt(Math.round(c.units)) + '</b><span>Homes</span></div><div><b>' + pc(c.renter_pct) + '</b><span>of households rent</span></div></div>' +
        M.map(function (x) {
          var mx = Math.max(c[x[1]], S0.boro[x[1]], S0.city[x[1]]) || 1;
          var bar = function (lab, v, cls) { return '<div class="cb ' + cls + '"><span>' + lab + '</span><i><u style="width:' + Math.max(2, v / mx * 100).toFixed(1) + '%"></u></i><b>' + x[2](v) + '</b></div>'; };
          return '<div class="cmp"><h4>' + x[0] + '</h4>' + bar(esc(code), c[x[1]], 'me') + bar(esc(D.boro.cmp), S0.boro[x[1]], 'bo') + bar('New York City', S0.city[x[1]], 'ci') + '</div>';
        }).join('') +
        '<div class="src">' + esc(S0.acs) + ', U.S. Census Bureau.' + (S0.shared ? ' The Census Bureau reports ' + esc(S0.shared) + ' as one area, so these figures cover both.' : '') + ' <a href="#numbers">All the numbers &rsaquo;</a></div></div>';
    }
    $('bp-dash').innerHTML = h;

    // homes built and lost, a column for each year on one scale
    var ys = hx ? Object.keys(hx.built || {}).sort() : [];
    if (ys.length) {
      var sum = function (o) { var t = 0; for (var k in (o || {})) t += +o[k] || 0; return t; };
      var mb = Math.max.apply(null, ys.map(function (y) { return +hx.built[y] || 0; })) || 1, ml = Math.max.apply(null, ys.map(function (y) { return +(hx.lost || {})[y] || 0; })), UP = 92, DN = Math.max(6, Math.round(UP * ml / mb));
      var cols = ys.map(function (y) {
        var b = +hx.built[y] || 0, l = +(hx.lost || {})[y] || 0;
        return '<div' + (y === hxPart ? ' class="part"' : '') + ' title="' + y + ': ' + fmt(b) + ' built, ' + fmt(l) + ' lost"><div class="up" style="height:' + UP + 'px"><i style="height:' + (b ? Math.max(1, b / mb * UP) : 0).toFixed(1) + 'px"></i></div><div class="dn" style="height:' + DN + 'px"><i style="height:' + (l ? Math.max(1, l / mb * UP) : 0).toFixed(1) + 'px"></i></div></div>';
      }).join('');
      $('bp-built').innerHTML = '<div class="card pad dash"><div class="eyebrow">Homes built and lost</div>' +
        '<div class="trio"><div><b>' + fmt(sum(hx.built)) + '</b><span>Built, ' + ys[0] + ' to ' + ys[ys.length - 1] + '</span></div><div><b>' + fmt(sum(hx.lost)) + '</b><span>Lost, ' + ys[0] + ' to ' + ys[ys.length - 1] + '</span></div>' +
        (hx.under != null ? '<div><b>' + fmt(hx.under) + '</b><span>Being built now</span></div>' : '<div></div>') + '</div>' +
        '<div class="hc">' + cols + '</div><div class="yl"><span>' + ys[0] + '</span><span>' + ys[Math.floor((ys.length - 1) / 2)] + '</span><span>' + ys[ys.length - 1] + '</span></div>' +
        '<div class="lg"><span><em style="background:var(--blue)"></em>Built</span><span><em style="background:#cc3340"></em>Lost</span>' + (hxPart && ys.indexOf(hxPart) >= 0 ? '<span>' + hxPart + ' is the year so far</span>' : '') + '</div>' +
        '<div class="src">NYC Department of City Planning, Housing Database. <a href="#sec-homes">Year by year, and each historic district &rsaquo;</a></div></div>';
    }

    // 311: what the district reports, by kind, for the last full year, and every year's total
    Promise.all([J('/33159by5-rank.json'), J('/33159by5-cats.json')]).then(function (x) {
      var R = x[0], C = x[1]; if (!R || !C || !R.years || !C.years) return;
      var key = ('0' + num).slice(-2) + ' ' + B[0].toUpperCase(), by = +String(R.built || '').slice(0, 4), years = Object.keys(R.years).sort().filter(function (y) { return R.years[y][key] != null; });
      var full = years.filter(function (y) { return !by || +y < by; }), Y = full[full.length - 1]; if (!Y || !C.years[Y] || !C.years[Y][key]) return;
      var tot = R.years[Y][key], cats = C.years[Y][key], rows = Object.keys(cats).filter(function (k) { return k.charAt(0) !== '_'; }).map(function (k) { return [k, cats[k]]; }).sort(function (a, b) { return b[1] - a[1]; });
      var all = Object.keys(R.years[Y]).map(function (k) { return R.years[Y][k]; }).sort(function (a, b) { return b - a; }), place = all.indexOf(tot) + 1;
      var top = rows.slice(0, 5), rest = rows.slice(5), restN = rest.reduce(function (t, r) { return t + r[1]; }, 0), pctOf = function (n) { var p = n / tot * 100; return (p < 10 ? p.toFixed(1) : Math.round(p)) + '%'; };
      var link = ''; (D && D.tiles || []).forEach(function (g) { g[2].forEach(function (t) { if (t[0] === '311') link = t[2].replace('{FROM}', Y).replace('{TO}', Y); }); });
      var mx = Math.max.apply(null, years.map(function (y) { return R.years[y][key]; })) || 1, part = years.filter(function (y) { return full.indexOf(y) < 0; });
      var el = $('bp-311');
      el.innerHTML = '<div class="eyebrow">311 in ' + esc(code) + '</div>' +
        '<div class="big"><b>' + fmt(tot) + '</b><span>reports to 311 in ' + Y + '</span></div>' +
        '<div class="sub2">' + (place ? '<b>' + ord(place) + '</b> most of the city\u2019s ' + all.length + ' community districts.' : '') + (cats._t ? ' The most common: <b>' + esc(cats._t) + '</b>, ' + fmt(cats._tn) + '.' : '') + '</div>' +
        '<div class="strip">' + rows.map(function (r) { return '<i style="width:' + (r[1] / tot * 100).toFixed(2) + '%;background:' + (CATC[r[0]] || '#a8a49c') + '" title="' + esc(CATL[r[0]] || r[0]) + ': ' + fmt(r[1]) + '"></i>'; }).join('') + '</div>' +
        top.map(function (r) { return '<div class="cr"><div><em style="background:' + (CATC[r[0]] || '#a8a49c') + '"></em><span>' + esc(CATL[r[0]] || r[0]) + '</span><b>' + fmt(r[1]) + '</b><small>' + pctOf(r[1]) + '</small></div><i><u style="width:' + (r[1] / top[0][1] * 100).toFixed(1) + '%;background:' + (CATC[r[0]] || '#a8a49c') + '"></u></i></div>'; }).join('') +
        (rest.length ? '<div class="cr"><div><em style="background:#d5dae2"></em><span>' + rest.length + ' other kinds</span><b>' + fmt(restN) + '</b><small>' + pctOf(restN) + '</small></div><p>' + esc(rest.map(function (r) { return (CATL[r[0]] || r[0]) + ' ' + fmt(r[1]); }).join(' \u00b7 ')) + '</p></div>' : '') +
        '<div class="h4">Reports a year, ' + years[0] + ' to ' + years[years.length - 1] + '</div>' +
        '<div class="yrs">' + years.map(function (y) { var v = R.years[y][key]; return '<i' + (full.indexOf(y) < 0 ? ' class="part"' : '') + ' style="height:' + Math.max(3, v / mx * 100).toFixed(1) + '%" title="' + y + ': ' + fmt(v) + '"></i>'; }).join('') + '</div>' +
        '<div class="yl"><span>' + years[0] + '</span><span>' + years[Math.floor((years.length - 1) / 2)] + '</span><span>' + years[years.length - 1] + '</span></div>' +
        (part.length ? '<div class="sub2">' + part[0] + ' so far: <b>' + fmt(R.years[part[0]][key]) + '</b> (counted ' + esc(new Date(R.built + 'T12:00:00').toLocaleDateString('en-US', { month: 'long', day: 'numeric' })) + ').</div>' : '') +
        '<div class="src">NYC Open Data, 311 Service Requests.' + (link ? ' <a href="' + link + '">The full 311 breakdown &rsaquo;</a>' : '') + '</div>';
      el.hidden = false;
    });
  }
})();
