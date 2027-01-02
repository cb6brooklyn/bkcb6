#!/usr/bin/env python3
"""The two printable sheets for every CB6 block, made ahead of time: /block/<slug>/<slug>.pdf (one page) and <slug>-fridge-card.pdf.
Draws them in Chrome with the block page's own code (window.CB6PDF in assets/blocks/block-pdf.js, layout in block-cb6.js), then keeps
only the letters each sheet uses and brings its logos down to print size (2 MB becomes about 0.1 MB).
Makes only the blocks whose facts, officials, results, logos or layout changed since their last sheets: data/block-pdfs.json.
Usage: python3 scripts/block_pdfs.py [--all] [slug ...]     Needs playwright, pikepdf, pillow, fonttools."""
import concurrent.futures as cf, functools, hashlib, http.server, io, json, os, re, sys, threading, time
import pikepdf
from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
VENDOR = os.environ.get('BLOCK_PDF_VENDOR')   # a folder holding jspdf.umd.min.js and qrcode.js, where the CDN cannot be reached
RD = lambda p: open(p, 'rb').read()
W = json.loads(RD('assets/blocks/bk/306.json')); X = json.loads(RD('assets/blocks/extra-306.json')); INDEX = 'data/block-pdfs.json'
done = json.loads(RD(INDEX)) if os.path.exists(INDEX) else {}
@functools.lru_cache(None)
def fh(p): return hashlib.md5(RD(p)).hexdigest() if os.path.isfile(p) else ''
CODE = ''.join(fh(p) for p in ('assets/blocks/block-pdf.js', 'assets/blocks/block-cb6.js', 'assets/pdf-fonts.json', 'scripts/block_pdfs.py'))
def key(s):
    b = {k: v for k, v in W['blocks'][s].items() if k not in ('built', 'near', 'byday')}
    e = (X.get('eds') or {}).get(s) or []
    x = [b, [W['segs'][i] for i in W['blocks'][s].get('near') or []], e, [X['res']['eds'].get(k) for k in e], X['res'].get('final'), (X.get('park') or {}).get(s), s in (X.get('noasp') or [])]
    return hashlib.md5((json.dumps(x, sort_keys=True, ensure_ascii=False) + CODE + ''.join(fh((y.get('logo') or '').split('?')[0].lstrip('/')) for y in b.get('ents') or [])).encode()).hexdigest()[:16]

def shrink(data):
    pdf = pikepdf.open(io.BytesIO(data)); page = pdf.pages[0]; res = page.Resources; used = {}; cur = None
    big = {}; m = (1, 0, 0, 1)
    for ops, op in pikepdf.parse_content_stream(page):
        if str(op) == 'cm': m = [float(z) for z in ops[:4]]
        elif str(op) == 'Do': big[str(ops[0])] = max(big.get(str(ops[0]), 0), abs(m[0]), abs(m[3]))   # the size it is drawn, in points
        elif str(op) == 'Tf': cur = str(ops[0])
        elif str(op) in ('Tj', "'", 'TJ') and cur:
            for o in (ops[0] if str(op) == 'TJ' else [ops[-1]]):
                if isinstance(o, pikepdf.String): b = bytes(o); used.setdefault(cur, set()).update(b[i] << 8 | b[i + 1] for i in range(0, len(b) - 1, 2)) if str(res.Font[cur].get('/Subtype')) == '/Type0' else used.setdefault(cur, set())
    for k in list(res.Font.keys()):
        if k not in used: del res.Font[k]; continue
        f = res.Font[k]
        if str(f.Subtype) != '/Type0': continue
        d = f.DescendantFonts[0].FontDescriptor; g = used[k]
        o = subset.Options(); o.retain_gids = True; o.notdef_outline = True; o.hinting = False; o.layout_features = []; o.name_IDs = []; o.drop_tables += ['GSUB', 'GPOS', 'GDEF', 'STAT', 'post', 'OS/2', 'name', 'DSIG', 'gasp']
        t = TTFont(io.BytesIO(d.FontFile2.read_bytes())); s = subset.Subsetter(o); s.populate(gids=g); s.subset(t); out = io.BytesIO(); t.save(out)
        d.FontFile2 = pdf.make_stream(out.getvalue(), Length1=len(out.getvalue()))
        w = f.DescendantFonts[0].get('/W'); wd = {}
        if w is not None:
            a = list(w); i = 0
            while i < len(a):
                if isinstance(a[i + 1], pikepdf.Array): wd.update({int(a[i]) + j: v for j, v in enumerate(a[i + 1])}); i += 2
                else: wd.update({c: a[i + 2] for c in range(int(a[i]), int(a[i + 1]) + 1)}); i += 3
            f.DescendantFonts[0].W = pikepdf.Array([y for c in sorted(g) if c in wd for y in (c, pikepdf.Array([wd[c]]))])
        tu = f.get('/ToUnicode')
        if tu is not None:
            m = re.findall(rb'<([0-9a-fA-F]{4})>\s*<([0-9a-fA-F]{4,})>', tu.read_bytes()); m = [(a, b) for a, b in m if int(a, 16) in g and a.lower() != b'ffff']
            body = b''.join(b'%d beginbfchar\n%s\nendbfchar\n' % (len(m[i:i + 90]), b'\n'.join(b'<%s><%s>' % z for z in m[i:i + 90])) for i in range(0, len(m), 90))
            f.ToUnicode = pdf.make_stream(b'/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n/CMapName /Adobe-Identity-UCS def\n/CMapType 2 def\n1 begincodespacerange\n<0000><ffff>\nendcodespacerange\n' + body + b'endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend')
    for k in list((res.get('/XObject') or {}).keys()):
        x = res.XObject[k]
        if str(x.Subtype) != '/Image': continue
        im = pikepdf.PdfImage(x).as_pil_image().convert('RGB'); sm = x.get('/SMask'); mask = pikepdf.PdfImage(sm).as_pil_image().convert('L') if sm is not None else None
        cols = im.getcolors(4); n = max(60, round(big.get(k, 60) * 250 / 72))   # 250 dots an inch on paper
        if mask is not None and mask.getextrema() == (255, 255): mask = None
        if not cols and max(im.size) > n:
            z = (max(1, round(im.width * n / max(im.size))), max(1, round(im.height * n / max(im.size)))); im = im.resize(z, Image.LANCZOS); mask = mask and mask.resize(z, Image.LANCZOS)
        q = im.quantize(64 if not cols else len(cols), dither=Image.Dither.NONE); pal = bytes(q.getpalette()[:3 * (q.getextrema()[1] + 1)])
        st = pdf.make_stream(q.tobytes(), Type=pikepdf.Name.XObject, Subtype=pikepdf.Name.Image, Width=im.width, Height=im.height, BitsPerComponent=8, ColorSpace=pikepdf.Array([pikepdf.Name.Indexed, pikepdf.Name.DeviceRGB, len(pal) // 3 - 1, pikepdf.String(pal)]))
        if mask is not None: st.SMask = pdf.make_stream(mask.tobytes(), Type=pikepdf.Name.XObject, Subtype=pikepdf.Name.Image, Width=im.width, Height=im.height, BitsPerComponent=8, ColorSpace=pikepdf.Name.DeviceGray)
        res.XObject[k] = st
    pdf.remove_unreferenced_resources(); out = io.BytesIO()
    pdf.save(out, compress_streams=True, recompress_flate=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, deterministic_id=True); return out.getvalue()

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def work(slugs, port, out):
    with sync_playwright() as p:
        ch = '/usr/bin/google-chrome'; b = p.chromium.launch(executable_path=ch) if os.path.exists(ch) else p.chromium.launch()
        c = b.new_context(timezone_id='America/New_York'); pg = c.new_page()
        def route(r):
            u = r.request.url
            if u.startswith(('http://127.0.0.1', 'data:', 'blob:')): return r.continue_()
            if 'jspdf' in u or 'qrcode' in u:
                return r.fulfill(body=RD(VENDOR + ('/jspdf.umd.min.js' if 'jspdf' in u else '/qrcode.js')), content_type='text/javascript') if VENDOR else r.continue_()
            r.abort()
        pg.route('**/*', route)
        import base64
        for n, s in enumerate(slugs):
            for t in range(3):
                try:
                    if t or n % 60 == 0: pg.goto('http://127.0.0.1:%d/block/%s/' % (port, s), wait_until='domcontentloaded'); pg.wait_for_function('!!window.CB6PDF', timeout=30000)
                    out.append((s, *(base64.b64decode(pg.evaluate('([s,k])=>window.CB6PDF(s,k)', [s, k])) for k in ('full', 'fridge')))); break
                except Exception as e:
                    if t == 2: print('FAILED', s, str(e)[:160], flush=True)
        b.close()
if __name__ == '__main__':
    arg = [a for a in sys.argv[1:] if not a.startswith('--')]
    path = lambda s, k='': 'block/%s/%s%s.pdf' % (s, s, k)
    keys = {s: key(s) for s in W['blocks']}
    todo = arg or [s for s in W['blocks'] if '--all' in sys.argv or done.get(s) != keys[s] or not os.path.exists(path(s)) or not os.path.exists(path(s, '-fridge-card'))]
    print(len(todo), 'of', len(keys), 'blocks need sheets', flush=True); t0 = time.time(); size = [0, 0]; n = 0
    if todo:
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
        N = min(int(os.environ.get('BLOCK_PDF_WORKERS', 4)), len(todo)); out = []
        with cf.ThreadPoolExecutor(N) as ex:
            fs = [ex.submit(work, todo[i::N], srv.server_address[1], out) for i in range(N)]
            while out or not all(f.done() for f in fs):
                if not out: time.sleep(.1); continue
                s, a, f = out.pop(0)
                for i, (k, d) in enumerate((('', a), ('-fridge-card', f))): d = shrink(d); size[i] += len(d); open(path(s, k), 'wb').write(d)
                done[s] = keys[s]; n += 1
                if n % 100 == 0: print(n, 'done', round(time.time() - t0), 's', flush=True)
            for f in fs: f.result()
    for s in [s for s in done if s not in keys]: del done[s]
    json.dump(done, open(INDEX, 'w'), separators=(',', ':'), sort_keys=True)
    print('made', n, 'of', len(todo), '| average', [round(z / max(n, 1) / 1024) for z in size], 'KB'); sys.exit(n != len(todo))
