"""Department Store side-wall sign glows (Mac, Dec 4, 2026): the Toys and Games and puzzles signs are ovals seen from the side,
so their glow is traced from the sign itself (its red rim and face, holes filled), like PC_GLOW. Writes const DEPT_GLOW into index.html.
python3 tools/dept_sign_glow.py [preview.png]"""
import base64, io, json, re, sys
from PIL import Image, ImageFilter, ImageChops
def glow(m):   # same glow look as tools/playcenter_glow.py
    inner = m.filter(ImageFilter.MaxFilter(11)); outer = m.filter(ImageFilter.MaxFilter(23))
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(ring, inner.point(lambda v: 63 if v > 128 else 0))
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return im
def url(im):
    b = io.BytesIO(); im.save(b, 'WEBP', lossless=True); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

BOXES = {'toys': (60, 190, 280, 210), 'games': (1720, 190, 250, 210)}   # x, y, w, h around each sign
def room():
    t = open('index.html').read(); i = t.find("{ id: 'toys', name: 'Toys'"); j = t.rfind("img: 'data:image", 0, i)
    m = re.match(r"img: 'data:image/\w+;base64,([^']+)'", t[j:]); return Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGB')
def sign_mask(im, box):
    x, y, w, h = box; c = im.crop((x, y, x + w, y + h)); px = c.load()
    m = Image.new('L', (w, h), 0); mp = m.load()
    for j in range(h):
        for i in range(w):
            r, g, b = px[i, j]
            if r - g > 45 and r - b > 45: mp[i, j] = 255   # the red rim and its side
    m = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    seen, best = set(), []
    for j in range(h):
        for i in range(w):
            if mp[i, j] and (i, j) not in seen:
                st, comp = [(i, j)], []; seen.add((i, j))
                while st:
                    a, q = st.pop(); comp.append((a, q))
                    for n in ((a + 1, q), (a - 1, q), (a, q + 1), (a, q - 1)):
                        if 0 <= n[0] < w and 0 <= n[1] < h and mp[n] and n not in seen: seen.add(n); st.append(n)
                if len(comp) > len(best): best = comp
    keep = set(best); out = set(); st = [(i, j) for i in range(w) for j in (0, h - 1)] + [(i, j) for j in range(h) for i in (0, w - 1)]
    while st:
        q = st.pop()
        if q in out or not (0 <= q[0] < w and 0 <= q[1] < h) or q in keep: continue
        out.add(q); st += [(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)]
    k = Image.new('L', (w, h), 0); kp = k.load()
    for j in range(h):
        for i in range(w):
            if (i, j) not in out: kp[i, j] = 255
    big = Image.new('L', (w + 32, h + 32), 0); big.paste(k, (16, 16)); return big

im = room(); pics = {k: glow(sign_mask(im, b)) for k, b in BOXES.items()}
if len(sys.argv) > 1:
    r = im.convert('RGBA')
    for k, b in BOXES.items():
        g = pics[k].copy(); g.putalpha(g.getchannel('A').point(lambda v: min(255, v * 3))); r.alpha_composite(g, (b[0] - 16, b[1] - 16))
    a = r.crop((40, 170, 360, 430)); z = r.crop((1700, 170, 2000, 430)); o = Image.new('RGB', (620, 260)); o.paste(a, (0, 0)); o.paste(z, (320, 0)); o.save(sys.argv[1]); sys.exit()
s = open('index.html').read()
line = 'const DEPT_GLOW = ' + json.dumps({k: {'box': [b[0] - 16, b[1] - 16, b[2] + 32, b[3] + 32], 'img': url(pics[k])} for k, b in BOXES.items()}) + ';'
s = re.sub(r'const DEPT_GLOW = .*;', lambda m: line, s) if 'const DEPT_GLOW = ' in s else s.replace('const PC_GLOW = ', line + '\nconst PC_GLOW = ', 1)
open('index.html', 'w').write(s); print('DEPT_GLOW written')
