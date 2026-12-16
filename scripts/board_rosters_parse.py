# Pulls the member names out of the pages saved by scripts/board_rosters_crawl.py. The result goes into scripts/board_rosters_found.json, which scripts/board_rosters.py builds into data/board-rosters.json.
import re,glob,os,sys,json
ROLE=r'(?:board\s+)?(?:chair(?:person|man|woman)?(?:\s+of\s+the\s+board)?|(?:\d(?:st|nd|rd|th)|first|second|third|fourth)\s*vice[\s\-–]*chair(?:person|man)?|vice[\s\-–]*chair(?:person|man)?|co-?chair(?:person)?|secretary|treasurer|parliamentarian|sergeant[\s-]at[\s-]arms|member[\s-]at[\s-]large|compliance officer|executive secretary|recording secretary|corresponding secretary|financial secretary|ass(?:istan|\')?t\.?\s+(?:secretary|treasurer)|asst\.?\s+(?:secretary|treasurer)|immediate past chair(?:person)?)'
TOK=r"[A-Z][\w'’.\-]*"
NAME=re.compile(r"^(?:%s)(?:\s+(?:%s|de|la|del|van|von|da|bin|St\.|\"[^\"]+\"|“[^”]+”|\([A-Z][a-z]+\))){1,5}(?:,?\s*(?:Jr\.?|Sr\.?|II|III|IV|Esq\.?|Ph\.?D\.?|M\.?D\.?|LMSW|CPA|RN))*$"%(TOK,TOK))
BAD=re.compile(r'\b(Community|Board|Committee|Street|Avenue|District|Council|Office|Meeting|Contact|About|New York|Brooklyn|Bronx|Queens|Manhattan|Staten|Members?|Officers?|Staff|President|Manager|Public|Health|Parks|Housing|Land|Education|Youth|Transportation|Services?|Resources|Calendar|Budget|Safety|Borough|City|Hall|Home|Search|Menu|Language|Share|Print|Email|Page|View|Click|Map|Road|Blvd|Place|Plaza|Floor|Suite|Affairs|Development|Environment|Sanitation|Economic|Culture|Aging|Veterans|Zoning|Planning|Assembly|Senate|Congress|Vacant|Term|Expires?|Elected|Overview|Select|Committees|Profile|Handbook|Laws|Government|Message|History|Location|Executive|Standing|Appointed|Welcome|Mission|Statement|Vice|Chair|Chairperson|Secretary|Treasurer)\b')
def clean(n):
    n=re.sub(r'^(Hon\.?|Dr\.?|Rev\.?|Mr\.?|Ms\.?|Mrs\.?|Rabbi|Pastor|Bishop|Father|Sister|Deacon|Minister|Apostle|Elder|Capt\.?|Sgt\.?)\s+','',n.strip())
    n=re.sub(r'\s+',' ',n).strip(' ,;:-–—*•·')
    return n
STOP=re.compile(r"^(board members?|committee members?|executive (board|committee)( members?)?|general membership|open records|frequently asked questions|message from.*|member resources|city council|community board.*|council district.*|elected officers?|board officers?|board staff|public members?|select .*|new york.*|about .*|contact.*|district manager|chairperson|vice chairperson|treasurer|secretary|recording secretary|sergeant-at-arms|equal employment opportunity|.*accessibility.*|.*handbook.*|.*commission|parliamentary.*|standing committees|elected officials|overview|membership|members|committees|share|print)$",re.I)
def nm(c):
    c=clean(c)
    c=re.sub(r'\s*\([^)]*\)\s*$','',c).strip()
    if re.search(r'[a-z]{2}\.$',c): c=c[:-1]
    if c.isupper() and len(c)>5: c=' '.join(w.capitalize() if not re.match(r"^(MC|O')",w) else w[:2].capitalize()+w[2:].capitalize() for w in c.split())
    return c
JUNK=set('guidelines vacancies information priorities needs statement chairperson chairman chairwoman development committees committee maps contact directory participation officers officer executive policy portal application applications community board economic municipal services budget district zoning responsible nonstanding overview appointment job co-naming hoc vice chair membership members meetings resources calendar minutes agendas agenda resolutions reports report newsletter events links forms documents staff elected officials office agency department bylaws by-laws laws rules hearing hearings projects capital expense requests request faq records standing treasurer secretary parliamentarian defunct screening media social history location committees: profile mission welcome'.split())
def ok(c):
    if not NAME.match(c) or STOP.match(c) or len(c.split())<2 or re.search(r'\d',c): return False
    return not any(w.strip('.,()').lower() in JUNK for w in c.split())
def from_line(l, comma_first, insec):
    l=l.strip().lstrip('•*-–·0123456789.) ').strip()
    l=re.sub(r'\*+$','',l).strip()
    if not l or STOP.match(l): return None
    # "Title: Name" / "Title – Name"
    m=re.match(r'^(?:%s|.{0,40}?%s)\s*[:–\-—,]\s*(.+)$'%(ROLE,ROLE),l,re.I)
    if m and ok(nm(m.group(1))): return nm(m.group(1))
    m=re.match(r'^%s\s+(.+)$'%ROLE,l,re.I)
    if m and ok(nm(m.group(1))): return nm(m.group(1))
    # "Name, Title" / "Name – Title" / "Name (Title)"
    m=re.match(r'^(.+?)(?:\s*,\s*|\s+[–\-—]\s*|\s*[–—]\s*|\s*\(\s*)(?:.{0,30}?)%s.*$'%ROLE,l,re.I)
    if m:
        c=m.group(1).strip()
        if ',' in c and comma_first: x,y=[t.strip() for t in c.split(',',1)]; c=y+' '+x
        if ok(nm(c)): return nm(c)
    if not insec: return None
    c=re.sub(r'\s*\([^)]*\)\s*$','',l).strip()
    m=re.match(r'^(.+?)\s+[–—-]\s+(.+)$',c)          # "Name — Neighborhood"
    if m and ok(nm(m.group(1))): return nm(m.group(1))
    m=re.match(r"^([A-Z][\w'’.\- ]{1,30}?),\s*([A-Z][\w'’.\- ]{1,30})$",c)
    if m and comma_first and ok(nm(m.group(2)+' '+m.group(1))): return nm(m.group(2)+' '+m.group(1))
    if ok(nm(c)): return nm(c)
    return None
SKIP=re.compile(r'^(board\s+)?staff\b|^district office|^office staff|^city council|^council\s*(members?|district)|^elected officials|^ex[\s-]officio|^public members|^non[\s-]board|^past\s|^former\s|^in memoriam|^emerit|^member resources|^board member resources',re.I)
HEAD=re.compile(r'\b(board members?|members|membership|members of the board|roster)\b',re.I)
import difflib
def same(a,b):
    x=re.sub(r'[^a-z ]','',a.lower()); y=re.sub(r'[^a-z ]','',b.lower())
    if x==y: return True
    xs,ys=x.split(),y.split()
    if not xs or not ys: return False
    r=difflib.SequenceMatcher(None,x,y).ratio()
    if r>=.9: return True
    if xs[-1]==ys[-1] and xs[0][0]==ys[0][0] and r>=.72: return True
    if xs[0]==ys[0] and (x.startswith(y) or y.startswith(x)): return True      # "Jeanny Hernandez" / "Jeanny Hernandez Tellez"
    if sorted(xs)==sorted(ys): return True                                      # "Guy Herman" / "Herman Guy"
    return False
def parse(key):
    L=open('/tmp/rosters/%s.txt'%key).read().split('\n'); url=L[0][4:]; L=L[1:]
    commas=sum(1 for l in L if re.match(r"^(?:Hon\.?\s+)?[A-Z][\w'’\-]+,\s+[A-Z][\w'’.\-]+(?:\s+[A-Z]\.?)?(?:\s*\(.*\))?$",l.strip()))
    comma_first=commas>=12
    lst=[]; roles=[]; skip=False; insec=False
    for l in L:
        s=l.strip()
        if len(s)<70 and SKIP.search(s): skip=True; insec=False; continue
        if len(s)<70 and HEAD.search(s) and not from_line(s,comma_first,False): skip=False; insec=True; continue
        if skip: continue
        r=from_line(s,comma_first,False)
        if r: roles.append(r); continue
        n=from_line(s,comma_first,insec)
        if n: lst.append(n)
    def near(a,b):
        x=re.sub(r'[^a-z ]','',a.lower()); y=re.sub(r'[^a-z ]','',b.lower())
        return x==y or sorted(x.split())==sorted(y.split()) or difflib.SequenceMatcher(None,x,y).ratio()>=.93
    names=[]
    for n in lst:                       # the page's own list: only the same name spelled almost the same way is one person
        if not any(near(n,m) for m in names): names.append(n)
    for n in roles:                     # an officer named again above the list is the same person
        if not any(same(n,m) for m in names): names.append(n)
    return url,names,comma_first
if __name__=='__main__':
    keys=sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob('/tmp/rosters/*.txt') if '.pdf' not in f)
    for k in keys:
        url,names,cf=parse(k)
        print(k,len(names),'LF' if cf else '','|',', '.join(names[:3]),'...',', '.join(names[-3:]))
