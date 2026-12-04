"""Section layout for the historic district pages.

The long sections are gathered into a few groups. Each group shows as one rounded Landmarks-brown banner with a
line on what is inside and "See more"; inside it, each section is a thin row that opens on its own. Sections that
sit on their own (the application steps, the map key) are thin rows too.
Used by historic_overview.py and historic_district_pages.py.
"""
import json, re

GROUPS = [
    {"t": "Historic districts and landmarks",
     "b": "What a historic district is, how to tell you're in one, and CB6's individual landmarks.",
     "m": ["What a historic district is", "How to tell you are in a historic district", "Individual landmarks in CB6"],
     "req": "How to tell you are in a historic district"},
    {"t": "Applications and approvals",
     "b": "What LPC staff approve, what goes to a public hearing, and how applications come before CB6.",
     "m": ["Certificates of Appropriateness and legalizations", "Bringing an application to Community Board 6"]},
    {"t": "Homes and prices",
     "b": "Homes, Landmarks records and sale prices in the historic districts, and what designation means for housing.",
     "m": ["By the numbers", "The wider argument", "Homes lost", "Sale prices"]},
    # district pages
    {"t": "About this historic district",
     "b": "What a historic district is, how this one came to be, its zoning and its streets.",
     "m": ["How historic districts came to be", "Historic districts and zoning", "Streets in this district"],
     "also": ["What a historic district is"]},
    {"t": "Landmarks rules and CB6",
     "b": "What needs a Landmarks permit, who approves it, and how applications come to CB6.",
     "m": ["What the Landmarks Preservation Commission does", "Brooklyn Community Board 6's part"]},
]

CSS = ('<style id="bn-css">'
       'details.bng{background:#fff;border-radius:14px;margin:14px 15px;overflow:hidden;box-shadow:0 2px 10px rgba(60,30,20,.12)}'
       'details.bng>summary{display:block;list-style:none;cursor:pointer;background:#953f28;color:#fff;padding:16px 18px 14px;position:relative;min-height:0;height:auto}'
       'details.bng>summary::-webkit-details-marker{display:none}'
       'details.bng>summary .bt{display:block;font:700 1.1rem/1.3 "DM Sans",sans-serif;color:#fff}'
       'details.bng>summary .bb{display:block;font:400 .86rem/1.45 "DM Sans",sans-serif;color:#fbe6dc;margin-top:4px;padding-right:96px}'
       'details.bng>summary .bm{position:absolute;right:14px;bottom:12px;background:#fff;color:#953f28;font:700 .74rem "DM Sans",sans-serif;border-radius:20px;padding:5px 11px;white-space:nowrap}'
       'details.bng>.gin{padding:8px 10px 10px}'
       'details.rw{background:#fff!important;border:1px solid #e2dfd6!important;border-left:4px solid #953f28!important;border-radius:10px!important;margin:8px 0!important;padding:0!important;box-shadow:none!important}'
       'details.rw>summary{display:block!important;list-style:none!important;cursor:pointer;position:relative;padding:12px 40px 12px 14px!important;margin:0!important;'
       'font:700 .95rem/1.3 "DM Sans",sans-serif!important;color:#0d1b4b!important;background:none!important;height:auto!important;min-height:0!important}'
       'details.rw>summary *{font:inherit!important;color:inherit!important}'
       'details.rw>summary::-webkit-details-marker{display:none}details.rw>summary:before{content:none!important;display:none!important}'
       'details.rw>summary:after{content:"+"!important;display:block!important;position:absolute!important;right:14px!important;top:50%!important;transform:translateY(-50%)!important;'
       'font:700 1.2rem "DM Sans",sans-serif!important;color:#953f28!important}'
       'details.rw[open]>summary:after{content:"\\2212"!important}'
       'details.rw[open]>summary{border-bottom:1px solid #f0ebe4}'
       'details.rw>:not(summary){margin-left:14px!important;margin-right:14px!important}details.rw[open]{padding-bottom:10px!important}'
       '</style>')

JS = ('<script>(function(){var G=' + json.dumps(GROUPS) + ';'
      'function tt(d){var s=d.querySelector(":scope>summary");return s?s.textContent.replace(/\\s+/g," ").trim():""}'
      'function pick(k){return [].filter.call(document.querySelectorAll("details"),function(d){return !d.closest(".bng")&&!d.classList.contains("bng")&&tt(d).indexOf(k)===0})[0]}'
      'function go(){if(document.querySelector("details.bng"))return;'
      'G.forEach(function(g){if(g.req&&!pick(g.req))return;var M=g.m.map(pick).filter(Boolean);if(!M.length)return;'
      '(g.also||[]).forEach(function(k){var d=pick(k);if(d)M.unshift(d)});'
      'var w=document.createElement("details");w.className="bng";'
      'w.innerHTML="<summary><span class=\\"bt\\">"+g.t+"</span><span class=\\"bb\\">"+g.b+"</span><span class=\\"bm\\">See more</span></summary><div class=\\"gin\\"></div>";'
      'M[0].parentNode.insertBefore(w,M[0]);var gin=w.querySelector(".gin");M.forEach(function(d){gin.appendChild(d)});'
      'w.addEventListener("toggle",function(){w.querySelector(".bm").textContent=w.open?"See less":"See more"})});'
      'var f=document.querySelector("details.bng");if(f&&!document.getElementById("morehd")){var h=document.createElement("section");h.id="morehd";h.style.cssText="margin:34px 15px 0";h.innerHTML="<h2 class=\\"sec\\" style=\\"margin:0\\">Learn more</h2>";f.parentNode.insertBefore(h,f)}'
      '[].forEach.call(document.querySelectorAll("details"),function(d){if(d.classList.contains("bng")||d.classList.contains("hd")||d.classList.contains("nowd")||d.closest("#dists"))return;d.classList.add("rw")})}'
      'function hs(){var H={coa:"Certificates of Appropriateness"}[location.hash.slice(1)];if(!H)return;var d=[].filter.call(document.querySelectorAll("details"),function(x){return tt(x).indexOf(H)===0})[0];if(!d)return;d.open=true;var b=d.closest(".bng");if(b)b.open=true;setTimeout(function(){d.scrollIntoView()},60)}setTimeout(hs,900);'
      'function start(){setTimeout(go,0)}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start);else start();setTimeout(go,700)})();</script>')

BLOCK = '<!--hd-banners-->' + CSS + JS + '<!--/hd-banners-->'

def apply(t):
    t = re.sub(r'<!--hd-banners-->.*?<!--/hd-banners-->\n?', '', t, flags=re.S)
    return t.replace('</body>', BLOCK + '\n</body>', 1)
