# Reads each nyc.gov board site, finds the page or PDF that lists its members and saves its text in /tmp/rosters. Then scripts/board_rosters_parse.py pulls the names out.
import json,re,os,sys,html,subprocess,urllib.request,urllib.parse
# For each board whose site is on nyc.gov: find the page (or PDF) that lists its members and save its text.
L=json.load(open('/home/claude/bkcb6/scripts/board_fronts_listing.json'))
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
def get(u,binary=False):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=40); b=r.read()
        return b if binary else b.decode('utf-8','replace')
    except Exception as e: return None
def text(h):
    i=h.find('<h1'); j=h.find('class="agency-footer'); 
    if j<0: j=h.find('<footer')
    h=h[i if i>0 else 0: j if j>0 else len(h)]
    h=re.sub(r'(?is)<(script|style|nav|form)[^>]*>.*?</\1>',' ',h)
    h=re.sub(r'(?i)<(br|/p|/li|/tr|/h\d|/div|/td)[^>]*>','\n',h)
    t=html.unescape(re.sub(r'<[^>]+>',' ',h))
    return '\n'.join(x for x in (re.sub(r'[ \t\xa0]+',' ',l).strip() for l in t.split('\n')) if x)
only=sys.argv[1:]
for key,v in L.items():
    w=v.get('web') or ''
    m=re.match(r'https?://(?:www1?\.)?nyc\.gov/site/([^/]+)/',w)
    if not m or (only and key not in only): continue
    slug=m.group(1); base='https://www.nyc.gov/site/%s/'%slug
    idx=get(base+'index.page')
    if not idx: print(key,'NO INDEX'); continue
    links=set(re.findall(r'href="(/site/%s/[^"#]+\.page)"[^>]*>(.*?)</a>'%slug,idx,flags=re.S))
    cand=[]; pdfs=[]
    for href,txt in links:
        t=re.sub(r'<[^>]+>','',txt).strip()
        if re.search(r'member|roster|who-we-are|our-board|leadership|officers|board-of|the-board|about',href+' '+t,re.I): cand.append((href,t))
    # the members page first, then about pages
    cand.sort(key=lambda c:(0 if re.search(r'member|roster',c[0]+c[1],re.I) else 1, len(c[0])))
    best=None; seen=set()
    queue=[c[0] for c in cand][:10]
    for g in ['about/board-members.page','about/members.page','about/board-members-and-staff.page','about/officers-and-board-members.page','board-members/board-members.page','about/board-roster.page','about/membership.page','about/board-member-list.page','about/our-board.page','about/board.page','about/members-of-the-board.page']:
        if '/site/%s/%s'%(slug,g) not in queue: queue.insert(0,'/site/%s/%s'%(slug,g))
    while queue and len(seen)<26:
        href=queue.pop(0)
        if href in seen: continue
        seen.add(href)
        h=get('https://www.nyc.gov'+href)
        if not h: continue
        t=text(h)
        for ph,pt in re.findall(r'href="([^"]+\.pdf)"[^>]*>(.*?)</a>',h,flags=re.S|re.I):
            ptt=re.sub(r'<[^>]+>','',pt).strip()
            if re.search(r'member|roster',ph+' '+ptt,re.I): pdfs.append((urllib.parse.urljoin('https://www.nyc.gov'+href,ph),ptt))
        for h2,t2 in re.findall(r'href="(/site/%s/[^"#]+\.page)"[^>]*>(.*?)</a>'%slug,h,flags=re.S):
            if re.search(r'member|roster',h2+' '+re.sub(r'<[^>]+>','',t2),re.I) and h2 not in seen: queue.insert(0,h2)
        # name-like lines: two to five capitalised words, no digits
        names=[l for l in t.split('\n') if re.fullmatch(r"(?:Hon\.\s+|Dr\.\s+|Rev\.\s+|Mr\.\s+|Ms\.\s+|Mrs\.\s+)?[A-Z][\w'.\-]+(?:,?\s+(?:[A-Z][\w'.\-]*|de|la|del|van|von|da|bin|St\.)){1,4}(?:,?\s*(?:Jr\.?|Sr\.?|II|III|Esq\.?|Ph\.?D\.?))?",l.strip()) and not re.search(r'Community|Board|Committee|Street|Avenue|District|Council|Office|Meeting|Contact|About|New York|Brooklyn|Bronx|Queens|Manhattan|Staten',l)]
        score=len(names)+(40 if re.search(r'member|roster',href,re.I) else 0)
        if not best or score>best[0]: best=(score,href,t,len(names))
    out={'key':key,'page':best and best[1],'names_guess':best and best[3],'pdfs':list(dict.fromkeys(pdfs))[:4]}
    if best: open('/tmp/rosters/%s.txt'%key,'w').write('URL https://www.nyc.gov'+best[1]+'\n'+best[2])
    for n,(pu,pt) in enumerate(out['pdfs'][:3]):
        b=get(pu,True)
        if b:
            fp='/tmp/rosters/%s-%d.pdf'%(key,n); open(fp,'wb').write(b)
            try: subprocess.run(['pdftotext','-layout',fp,fp[:-4]+'.pdf.txt'],timeout=60)
            except Exception as e: pass
    print(json.dumps(out),flush=True)
