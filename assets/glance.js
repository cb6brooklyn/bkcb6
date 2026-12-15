/* The top of a Directory profile page: Mike's guide to what it does and why you may need to know it
   (profiles/glance.json, built by scripts/profile_glance.py). Loaded by site-bar.js on every page. */
(function () {
  var path = location.pathname.replace(/index\.html$/, '');
  if (document.getElementById('glance')) return;
  fetch('/profiles/glance.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : {}; }).then(function (G) {
    var rows = G[path] || G[path + '/'] || G[path.replace(/\/$/, '')];
    if (!rows || document.getElementById('glance')) return;
    var esc = function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
    var st = document.createElement('style');
    st.textContent = '#glance{margin:14px 0 16px;border:2px solid #0d1b4b;border-left:8px solid #f47920;border-radius:12px;background:#fff;padding:12px 14px;font-family:"DM Sans",-apple-system,system-ui,sans-serif;box-shadow:0 3px 12px rgba(13,27,75,.12);text-align:left}'
      + '#glance .gr+.gr{margin-top:10px;padding-top:10px;border-top:1px solid #e5e2db}'
      + '#glance .gl{font-family:"DM Mono",ui-monospace,monospace;font-size:.68rem;letter-spacing:.09em;text-transform:uppercase;color:#c2410c;font-weight:500;margin-bottom:3px}'
      + '#glance .gv{font-size:1.02rem;line-height:1.45;font-weight:700;color:#0d1b4b}'
      + '#glance .gl2{margin-top:10px}#glance .gm{margin:2px 0 0;padding:0;list-style:none}#glance .gm li{font-size:1rem;line-height:1.5;font-weight:700;color:#0d1b4b}'
      + '#glance .gm li span{display:block;font-weight:400;font-size:.84rem;line-height:1.35;color:#4b5563;margin-bottom:4px}#glance .gn{font-size:.8rem;line-height:1.4;color:#4b5563;margin-top:6px}'
      + '#glance .gk{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}#glance .gk a{font-size:.84rem;font-weight:700;color:#0d1b4b;text-decoration:none;border:1.5px solid #0d1b4b;border-radius:999px;padding:6px 12px}';
    document.head.appendChild(st);
    var box = document.createElement('div'); box.id = 'glance';
    box.innerHTML = rows.map(function (r) { return '<div class="gr"><div class="gl">' + esc(r[0]) + '</div><div class="gv">' + esc(r[1]) + '</div></div>'; }).join('');
    // A community board's page: under "Full board meets", the next Full Board dates from the site's calendar for that board
    // (data/civic-calendar/<borough>-cbs.json, rebuilt every day), a link to that calendar and one to the board's own site.
    // Read each time the page opens, so a date that has passed is no longer listed.
    var m = /^\/cb-(mn|bx|bk|qn|si)-(\d+)\.html$/.exec(path);
    if (m) {
      var B = { mn: ['manhattan-cbs', 'mncb'], bx: ['bronx-cbs', 'bxcb'], bk: ['brooklyn-cbs', 'bkcb'], qn: ['queens-cbs', 'qncb'], si: ['staten-island-cbs', 'sicb'] }[m[1]];
      fetch('/data/civic-calendar/' + B[0] + '.json?_=' + Math.floor(Date.now() / 3600000)).then(function (r) { return r.ok ? r.json() : null; }).then(function (C) {
        var b = C && C.boards && C.boards[String(+m[2])]; if (!b) return;
        var today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date()), yr = today.slice(0, 4), seen = {};
        var ev = (b.events || []).filter(function (e) {
          if (e.date < today || seen[e.date]) return false;
          if (e.source !== 'standing' && !/\b(full board|general board|monthly board)\b/i.test(e.label || '')) return false;
          seen[e.date] = 1; return true;
        }).slice(0, 3);
        var att = function (x) { return esc(x).replace(/"/g, '&quot;'); };
        var fmt = function (d) { var p = d.split('-'), x = new Date(+p[0], +p[1] - 1, +p[2]); return x.toLocaleDateString('en-US', p[0] === yr ? { weekday: 'short', month: 'short', day: 'numeric' } : { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' }); };
        var row = null;
        [].forEach.call(box.querySelectorAll('.gr'), function (r) { if (/^full board meets$/i.test(r.querySelector('.gl').textContent)) row = r; });
        if (!row) { row = document.createElement('div'); row.className = 'gr'; row.innerHTML = '<div class="gl">Full board meets</div><div class="gv">' + esc(b.standing_rule || '') + '</div>'; box.appendChild(row); }
        var h = '';
        if (ev.length) h += '<div class="gl gl2">Next meetings</div><ul class="gm">' + ev.map(function (e) { return '<li>' + esc(fmt(e.date)) + (e.time ? ' \u00b7 ' + esc(e.time) : '') + (e.location ? '<span>' + esc(e.location) + '</span>' : '') + '</li>'; }).join('') + '</ul>';
        if (ev.some(function (e) { return e.source === 'standing'; })) h += '<div class="gn">From the board\u2019s standing schedule. Boards move meetings for holidays, so check with the board before you go.</div>';
        h += '<div class="gk"><a href="/gov/' + B[1] + (+m[2]) + '.html">Full calendar</a>' + (b.site ? '<a href="' + att(b.site) + '" target="_blank" rel="noopener">Board website</a>' : '') + '</div>';
        var d = document.createElement('div'); d.innerHTML = h; row.appendChild(d);
      }).catch(function () {});
    }
    var a = document.querySelector('.phead') || document.querySelector('.cb-hero');
    if (a) { a.parentNode.insertBefore(box, a.nextSibling); return; }
    a = document.querySelector('header');
    if (a && a.parentNode) { a.parentNode.insertBefore(box, a.nextSibling); return; }
    var h = document.querySelector('h1');
    if (h) { var b = h.closest('header,section,div') || h; b.parentNode.insertBefore(box, b.nextSibling); }
  }).catch(function () {});
})();
