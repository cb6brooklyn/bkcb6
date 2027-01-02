/* This week's meetings: equal squares, each one opens its event. Data: https://bkcb6.app/data/week-banner.json
   Mount: <div id="week-banner"></div><script src="https://bkcb6.app/assets/week-banner.js"></script>
   On the app page (press/week-banner.html) the squares fill the frame's height and links open in place. */
(function () {
  var framed = /[?&]web=1/.test(location.search);
  var app = !framed && (/[?&]app=1/.test(location.search) || document.documentElement.hasAttribute('data-app'));
  function mount() {
    var el = document.getElementById('week-banner');
    if (!el) { el = document.createElement('div'); el.id = 'week-banner'; var c = document.getElementById('cb6-app-calendar'); if (!c) return; c.parentNode.insertBefore(el, c); }
    if (el.dataset.done) return; el.dataset.done = '1';
    if (!document.getElementById('wb-css')) {
      var st = document.createElement('style'); st.id = 'wb-css';
      st.textContent = '#week-banner .wb{display:grid;gap:6px;margin:0 0 14px}'
        + '#week-banner a{display:block;aspect-ratio:1/1;border-radius:8px;overflow:hidden;background:#fff;box-shadow:0 1px 4px rgba(0,0,0,.18);line-height:0;min-width:0}'
        + '#week-banner img{display:block;width:100%;height:100%;object-fit:cover;border:0}'
        + 'html[data-app] #week-banner .wb{margin:0;padding:4px 10px;justify-content:center}'
        + '@media(max-width:700px){#week-banner .wb.wb-web{grid-template-columns:repeat(var(--wbm),minmax(0,1fr))!important;gap:10px}#week-banner .wb.wb-web a{border-radius:10px}}';
      document.head.appendChild(st);
    }
    fetch('https://bkcb6.app/data/week-banner.json?_=' + Math.floor(Date.now() / 600000), { cache: 'no-cache' })
      .then(function (r) { return r.json(); }).then(function (d) {
        var now = Date.now();
        d.items = (d.items || []).filter(function (x) { return !x.ends || new Date(x.ends).getTime() > now; });
        // a meeting already shown in the page's own banner is not repeated as a square
        var fb = [].some.call(document.querySelectorAll('.cb6-fb-banner img'), function (x) { return /full board/i.test(x.alt || ''); });
        if (fb) d.items = d.items.filter(function (x) { return !/full board/i.test(x.alt || ''); });
        if (!d.items.length) { el.style.display = 'none'; return; }
        var n = d.items.length;
        el.innerHTML = '<div class="wb' + ((app || framed) ? '' : ' wb-web') + '" style="--wbm:' + Math.min(n, 3) + ';grid-template-columns:' + ((app || framed) ? 'repeat(' + n + ',min(calc((100vw - 20px - ' + (6 * (n - 1)) + 'px) / ' + n + '),calc(100vh - 8px)))' : 'repeat(' + n + ',minmax(0,1fr))') + '">' + d.items.map(function (x) {
          return '<a href="' + x.href + '"' + (app ? '' : ' target="_blank" rel="noopener"') + ' title="' + x.alt.replace(/"/g, '&quot;') + '"><img src="' + x.img + '" alt="' + x.alt.replace(/"/g, '&quot;') + '" loading="lazy" decoding="async"></a>';
        }).join('') + '</div>';
      }).catch(function () { el.style.display = 'none'; });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
  setTimeout(mount, 1500);

  /* Past meetings come down by themselves on brooklyncb6.cityofnewyork.us. A meeting pill (data-cb6-until) comes off when its
     meeting ends. The day after a meeting (New York time):
     a meeting banner from bkcb6.app/press/banners/ (its file name carries the date, like cb6-full-board-2026-12-09.png)
     is taken off the page, and so is the "Next CB6 meeting" tile once the date written on it has passed. */
  if (!/(^|\.)brooklyncb6\.cityofnewyork\.us$/.test(location.hostname) || /\/event\//.test(location.pathname)) return;
  var MON = { jan: 1, feb: 2, mar: 3, apr: 4, may: 5, jun: 6, jul: 7, aug: 8, sep: 9, oct: 10, nov: 11, dec: 12 };
  function two(n) { return ('0' + n).slice(-2); }
  function nyToday() {
    try {
      var o = {}; new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' })
        .formatToParts(new Date()).forEach(function (x) { o[x.type] = x.value; });
      if (o.year && o.month && o.day) return o.year + '-' + o.month + '-' + o.day;
    } catch (e) {}
    var d = new Date(); return d.getFullYear() + '-' + two(d.getMonth() + 1) + '-' + two(d.getDate());
  }
  function drop(node) {
    var box = node.parentNode; if (!box) return;
    box.removeChild(node);
    if (box.nodeType === 1 && box !== document.body && !box.children.length && !box.textContent.trim()) box.style.display = 'none';
  }
  // the only app the site lists is BKCB6
  function oneApp(){Array.prototype.forEach.call(document.querySelectorAll('a[href*="mobile-applications.page"]'),function(a){a.href='https://bkcb6.app/download/';a.textContent='BKCB6 App';});Array.prototype.forEach.call(document.querySelectorAll('a[href*="play.google.com/store/apps/developer"]'),function(a){a.href='https://play.google.com/store/apps/details?id=com.mikeracioppo.BKCB6App';});}
  function sweep() {
    oneApp();
    var today = nyToday();
    // meeting pills: data-cb6-until holds the meeting's end time; the pill comes off once it has passed
    [].forEach.call(document.querySelectorAll('[data-cb6-until]'), function (el) {
      var t = Date.parse(el.getAttribute('data-cb6-until'));
      if (t && Date.now() >= t) drop(el);
    });
    [].forEach.call(document.querySelectorAll('img[src*="bkcb6.app/press/banners/"]'), function (im) {
      if (im.closest('#week-banner')) return;
      var m = /(\d{4}-\d{2}-\d{2})/.exec((im.getAttribute('src') || '').split('?')[0].split('/').pop());
      if (m && m[1] < today) drop(im.closest('a') || im);
    });
    [].forEach.call(document.querySelectorAll('a > span:first-child'), function (sp) {
      if (!/^\s*next cb6 meeting\s*$/i.test(sp.textContent)) return;
      var a = sp.parentNode, last = a.lastElementChild;
      var m = last && last !== sp && /\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})\b/i.exec(last.textContent);
      if (!m) return;
      var y = +today.slice(0, 4), md = '-' + two(MON[m[1].toLowerCase()]) + '-' + two(m[2]), when = y + md;
      var gap = (Date.parse(when) - Date.parse(today)) / 864e5;
      // the tile has no year: a date more than 200 days off belongs to the year before or after
      if (gap < -200) when = (y + 1) + md; else if (gap > 200) when = (y - 1) + md;
      if (when < today) drop(a);
    });
  }
  sweep();
  document.addEventListener('DOMContentLoaded', sweep);
  if (window.MutationObserver) {
    var mo = new MutationObserver(sweep);
    mo.observe(document.documentElement, { childList: true, subtree: true });
    window.addEventListener('load', function () { setTimeout(function () { sweep(); mo.disconnect(); }, 4000); });
  }
})();
