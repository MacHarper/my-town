"""Mac's new Department Store room (Dec 18, 2026), straight from the full-size picture: the dark red wall up by the ceiling becomes the floor's cream,
and every sign's glow is traced from the sign itself.
python3 tools/dept_room_dec18.py "<Game Objects/Interiors>/Department Store Red.jpeg" [preview.jpg]"""
import base64, io, json, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
L = Image.LANCZOS; im = Image.open(sys.argv[1]).convert('RGB'); W, H = im.size; K = W / 2000
FLOOR, SIDE = (236, 227, 212), (243, 235, 222)      # the floor's cream; the side walls a touch lighter, so the corners show
def grow(m, r):   # rounder than a square filter
    o = m.copy()
    for a in range(-r, r + 1):
        w = round((r * r - a * a) ** .5)
        for q in {-w, w, 0}: o = ImageChops.lighter(o, ImageChops.offset(m, q, a))
    return o.filter(ImageFilter.MedianFilter(3))
def poly(pts):   # smooth-edged shape, points in 2000-wide numbers
    m = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(m).polygon([(x * K * 2, y * K * 2) for x, y in pts], fill=255); return m.resize((W, H), L)
def paint(im, m, old, new):
    P, M = im.load(), m.load(); x0, y0, x1, y1 = m.getbbox()
    for j in range(y0, y1):
        for i in range(x0, x1):
            k = M[i, j] / 255
            if not k: continue
            p = P[i, j]; t = max(0, min(1, (238 - p[1]) / (238 - old[1] - 12))) * k   # how much of this spot is red wall (its edges are mixed with the trim)
            sh = p[0] / old[0]; sh = min(1, sh + .04) if t > .97 and sh < .95 else 1   # only real shadows stay, so the wall is one flat color
            P[i, j] = tuple(max(0, min(255, round(c + t * (n * sh - (c if t > .97 else o))))) for c, o, n in zip(p, old, new))
back = poly([(252, 166), (1748, 166), (1748, 340), (252, 340)])
for x in (354, 1244): ImageDraw.Draw(back).rectangle([x * K, 201 * K, (x + 402) * K, 304 * K], fill=0)   # the windows stay
paint(im, back, (163, 62, 46), FLOOR)
paint(im, poly([(0, 6), (252, 160), (252, 340), (0, 254)]), (181, 80, 63), SIDE)
paint(im, poly([(2000, 6), (1748, 160), (1748, 340), (2000, 254)]), (181, 80, 63), SIDE)
im = im.crop((0, round(4 * K), W, round(1120 * K)))   # 2000 x 1116, like every room
# glows: each sign's own red rim, filled in
SIGNS = {'toys': (110, 458), 'sports': (405, 473), 'games': (700, 473), 'catToys': (999, 473), 'dogToys': (1298, 473), 'clothing': (1595, 473)}
small = im.resize((2000, 1116), L); G = {}; view = small.convert('RGBA')
for s, (cx, cy) in SIGNS.items():
    n = 180; x, y = cx - 90, cy - 90; c = small.crop((x, y, x + n, y + n))
    r, g, b = c.split(); m = g.point(lambda v: 255 if v < (99 if s == 'catToys' else 108) else 0)      # the rim and its side, not the wall or the sign's shadow
    d = ImageDraw.Draw(m); d.ellipse([90 - 34, 90 - 40, 90 + 34, 90 + 40], fill=0); d.rectangle([0, 160, n, n], fill=0)
    m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)); sx = next(i for i in range(60, 0, -1) if m.getpixel((i, 90)))
    ImageDraw.floodfill(m, (sx, 90), 128); m = m.point(lambda v: 255 if v == 128 else 0)
    o = m.copy(); ImageDraw.floodfill(o, (0, 0), 128); m = o.point(lambda v: 0 if v == 128 else 255)   # holes filled
    m = m.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 127 else 0)
    inner, outer = grow(m, 5), grow(m, 11)
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(ring, inner.point(lambda v: 63 if v > 128 else 0)); p = Image.new('RGBA', (n, n), (255, 246, 176, 0)); p.putalpha(a)
    b = io.BytesIO(); p.save(b, 'WEBP', lossless=True); G[s] = {'box': [x, y, n, n], 'img': 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()}
    print(s, 'sign box', m.getbbox()); view.alpha_composite(p, (x, y))
if len(sys.argv) > 2: view.convert('RGB').save(sys.argv[2], quality=90); sys.exit()
small.save('images/department-room.webp', quality=92, method=6)
big = im.resize((3740, 2087), L).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2)); b = io.BytesIO(); big.save(b, 'JPEG', quality=88, optimize=True, progressive=True)
u = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode(); s = open('index.html').read()
s, n = re.subn(r"(name: 'Department Store', view: \[2000, 1116\], img: ')[^']*'", lambda m: m.group(1) + u + "'", s); assert n == 1
s, n = re.subn(r'const DEPT_GLOW = .*;', lambda m: 'const DEPT_GLOW = ' + json.dumps(G) + ';', s); assert n == 1
open('index.html', 'w').write(s); print('room in', len(s) // 1024, 'KB')
