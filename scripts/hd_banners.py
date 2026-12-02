"""Section banners for the historic district pages.

Every collapsible section shows as a rounded Landmarks-brown banner with its title and a couple of lines on
what it is; "See more" opens the full section. Used by historic_overview.py and historic_district_pages.py.
"""
import json

BLURBS = {
    "How an application moves": "Filed with Landmarks, reviewed by CB6's committee and Full Board, then decided by the LPC at a public hearing.",
    "How an application goes through CB6": "Filed with Landmarks, reviewed by CB6's committee and Full Board, then decided by the LPC at a public hearing.",
    "What the map shows": "CB6's historic districts, the applications before CB6 now, and a search for any address.",
    "What a historic district is": "An area the Landmarks Preservation Commission protects for its architecture and history. Changing the outside of a building there needs LPC approval.",
    "How to tell you are in a historic district": "Rule of thumb: brown street signs usually mean you are in one. Green usually means you are not.",
    "Certificates of Appropriateness and legalizations": "Most work is approved by LPC staff. Bigger changes go to a public hearing, and those come to CB6 first.",
    "Certificates of Appropriateness reviewed by CB6": "Every application in this district that CB6 reviewed and the LPC decided, searchable by address or the work.",
    "Individual landmarks in CB6": "Single buildings and sites protected on their own, inside or outside a historic district.",
    "Bringing an application to Community Board 6": "For applicants: how to get on the agenda, post the public notice and present to the committee.",
    "By the numbers": "Properties, homes, LPC permit records and Certificates of Appropriateness across CB6's historic districts.",
    "The wider argument": "What the research and the sale records say about historic districts, home prices and new building.",
    "Homes lost": "Most homes are lost one building at a time, as apartments are combined. The loss runs faster inside the historic districts.",
    "Sale prices": "Every sale the city recorded in CB6 from 2016 through 2025, inside and outside the historic districts.",
    "How historic districts came to be": "The Landmarks Law of 1965, passed after Penn Station was torn down, and how a district gets designated.",
    "Historic districts and zoning": "A historic district is not a zoning district. Both sets of rules apply at once.",
    "What the Landmarks Preservation Commission does": "What needs an LPC permit, who approves it, and how the rules are enforced.",
    "Brooklyn Community Board 6's part": "Certificates of Appropriateness come to CB6 before the LPC hearing. How applicants get on the agenda.",
    "Streets in this district": "Every street in the district, with its brown street sign.",
}

CSS = ('<style id="bn-css">'
       'details.bn{background:#fff!important;border:0!important;border-radius:14px!important;padding:0!important;margin:12px 0!important;overflow:hidden;box-shadow:0 2px 10px rgba(60,30,20,.12)}'
       'details.bn>summary{display:block!important;list-style:none!important;cursor:pointer;background:#953f28!important;color:#fff!important;'
       'padding:16px 18px 14px!important;border-radius:14px;position:relative;margin:0!important;font:inherit!important}'
       'details.bn>summary::-webkit-details-marker{display:none}details.bn>summary:after,details.bn>summary:before{content:none!important;display:none!important}'
       'details.bn>summary .bt{display:block;font:700 1.08rem/1.25 "DM Sans",sans-serif;color:#fff}'
       'details.bn>summary .bt *{color:#fff!important}'
       'details.bn>summary .bb{display:block;font:400 .86rem/1.45 "DM Sans",sans-serif;color:#fbe6dc;margin-top:4px;padding-right:96px}'
       'details.bn>summary .bm{position:absolute;right:14px;bottom:12px;background:#fff;color:#953f28;font:700 .74rem "DM Sans",sans-serif;'
       'border-radius:20px;padding:5px 11px;white-space:nowrap}'
       'details.bn[open]>summary{border-radius:14px 14px 0 0}'
       'details.bn>:not(summary){margin-left:14px;margin-right:14px}'
       'details.bn[open]{padding-bottom:12px!important}details.bn.secd{margin:12px 15px!important}'
       'details.bn>summary~*:first-of-type{margin-top:12px}'
       '</style>')

JS = ('<script>(function(){var B=' + json.dumps(BLURBS) + ';'
      'function go(){[].forEach.call(document.querySelectorAll("details"),function(d){'
      'if(d.classList.contains("bn")||d.classList.contains("hd")||d.classList.contains("nowd")||d.closest("#dists"))return;'
      'var s=d.querySelector(":scope>summary");if(!s)return;var t=s.textContent.replace(/\\s+/g," ").trim(),b=null;'
      'for(var k in B){if(t.indexOf(k)===0){b=B[k];break}}if(!b)return;'
      'if(d.querySelector(".indl li"))b=d.querySelectorAll(".indl li").length+" "+b.charAt(0).toLowerCase()+b.slice(1);'
      'var h=s.innerHTML;s.innerHTML="<span class=\\"bt\\">"+h+"</span><span class=\\"bb\\">"+b+"</span><span class=\\"bm\\">"+(d.open?"See less":"See more")+"</span>";'
      'd.classList.add("bn");d.addEventListener("toggle",function(){var m=s.querySelector(".bm");if(m)m.textContent=d.open?"See less":"See more"})})}'
      'if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go();setTimeout(go,600)})();</script>')

BLOCK = '<!--hd-banners-->' + CSS + JS + '<!--/hd-banners-->'

def apply(t):
    import re
    t = re.sub(r'<!--hd-banners-->.*?<!--/hd-banners-->\n?', '', t, flags=re.S)
    return t.replace('</body>', BLOCK + '\n</body>', 1)
