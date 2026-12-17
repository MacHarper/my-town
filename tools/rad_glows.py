"""Radiology glows: the MRI and CT traced to their real edges, and the door back to the hallway (Mac, Dec 17, 2026). python3 tools/rad_glows.py, then tools/hospital_rooms.py"""
import sys, json, base64, io
sys.argv=[sys.argv[0]]
from PIL import Image, ImageDraw, ImageFilter, ImageChops
def b64(im, fmt='WEBP', **kw):
    b = io.BytesIO(); im.save(b, fmt, **kw); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
def ring(mask, pad):
    m = Image.new('L', (mask.width + 2 * pad, mask.height + 2 * pad), 0); m.paste(mask, (pad, pad))
    inner = m.filter(ImageFilter.MaxFilter(11)); outer = m.filter(ImageFilter.MaxFilter(23))
    r = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(r, inner.point(lambda v: 63 if v > 128 else 0))
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return im
im = Image.open('images/hospital-radiology.jpg').convert('RGB')
warm = lambda p: p[0] > p[2] + 15
pillar = lambda p: p[0] < 90 and p[1] > 120 and abs(p[1] - p[2]) < 15
frame = lambda p: p[1] > p[2] + 4 and p[0] < 120
machine = lambda p: not warm(p) and not pillar(p)
MASKS = []
def glow(P, seed, hide=None, arc=None):
    x0, y0 = min(p[0] for p in P), min(p[1] for p in P); x1, y1 = max(p[0] for p in P), max(p[1] for p in P)
    c = im.crop((x0, y0, x1, y1))
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in P], fill=255)
    k = Image.frombytes('L', c.size, bytes(255 if machine(p) else 0 for p in c.getdata()))
    if arc:   # where the ring meets the pillar behind it, the outline follows the ring's own curve
        (bx0, by0, bx1, by1), (cx, cy, rx, ry) = arc; a = Image.new('L', c.size, 255); d = ImageDraw.Draw(a)
        d.rectangle([bx0 - x0, by0 - y0, bx1 - x0, by1 - y0], fill=0); e = Image.new('L', c.size, 0)
        ImageDraw.Draw(e).ellipse([cx - rx - x0, cy - ry - y0, cx + rx - x0, cy + ry - y0], fill=255)
        k = ImageChops.multiply(k, ImageChops.lighter(a, e))
    m = ImageChops.multiply(m, k).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    ImageDraw.floodfill(m, (seed[0] - x0, seed[1] - y0), 128); m = m.point(lambda v: 255 if v == 128 else 0)
    m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
    pad = Image.new('L', (m.width + 2, m.height + 2), 0); pad.paste(m, (1, 1)); ImageDraw.floodfill(pad, (0, 0), 128)
    m = pad.crop((1, 1, m.width + 1, m.height + 1)).point(lambda v: 0 if v == 128 else 255)
    m = m.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 127 else 0)
    bb = m.getbbox(); m = m.crop(bb); x0, y0 = x0 + bb[0], y0 + bb[1]
    MASKS.append((m, x0, y0)); g = ring(m, 16)
    if hide:   # glows go behind things in front (the cart, the trash can)
        h = Image.new('L', g.size, 0); src = im.crop((x0 - 16, y0 - 16, x0 - 16 + g.width, y0 - 16 + g.height))
        for poly, test in hide:
            pm = Image.new('L', g.size, 0); ImageDraw.Draw(pm).polygon([(x - x0 + 16, y - y0 + 16) for x, y in poly], fill=255)
            if test: pm = ImageChops.multiply(pm, Image.frombytes('L', src.size, bytes(255 if test(p) else 0 for p in src.getdata())).filter(ImageFilter.MaxFilter(5)))
            h = ImageChops.lighter(h, pm)
        g.putalpha(ImageChops.multiply(g.getchannel('A'), ImageChops.invert(h.filter(ImageFilter.GaussianBlur(1)))))
    return {'box': [x0, y0, m.width, m.height], 'glow': b64(g, lossless=True)}, g
MRI_P = [(195, 430), (330, 368), (694, 368), (694, 721), (1010, 748), (1010, 775), (930, 820), (932, 905), (962, 912), (966, 988), (195, 992)]
CT_P = [(1150, 739), (1385, 723), (1377, 660), (1384, 590), (1404, 530), (1440, 482), (1480, 438), (1800, 438), (1800, 950), (1195, 950), (1195, 800), (1150, 795)]
CART = [(10, 735), (255, 735), (255, 1010), (10, 1010)]
yellow = lambda p: p[0] > 180 and p[1] > 150 and p[2] < 110
BIN = [(1715, 805), (1840, 805), (1840, 970), (1715, 970)]
MRI, mg = glow(MRI_P, (400, 700), arc=((440, 360, 694, 480), (518, 662, 180, 266)), hide=[(CART, lambda p: max(p) > 150 and p[2] >= p[0] - 10 and not (p[1] > p[2] + 4))])
CT, cg = glow(CT_P, (1560, 800), arc=((1430, 430, 1720, 530), (1578, 682, 200, 226)), hide=[(BIN, yellow)])
# the door back to the hallway (Mac, Dec 17, 2026): its frame, the glow hidden where the MRI and its bed are in front
D = (693, 360, 917, 745); dm = Image.new('L', (D[2] - D[0], D[3] - D[1]), 255); dg = ring(dm, 16)
front = Image.new('L', im.size, 0); mm, mx, my = MASKS[0]; front.paste(mm, (mx, my))
front = front.crop((D[0] - 16, D[1] - 16, D[2] + 16, D[3] + 16)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
dg.putalpha(ImageChops.multiply(dg.getchannel('A'), ImageChops.invert(front)))
DOOR = {'box': [D[0], D[1], D[2] - D[0], D[3] - D[1]], 'glow': b64(dg, lossless=True)}
json.dump({'MRI': MRI, 'CT': CT, 'DOOR': DOOR}, open('hospital-art/rad-glows.json', 'w'))
prev = im.convert('RGBA')
for d, g in [(MRI, mg), (CT, cg), (DOOR, dg)]: prev.alpha_composite(g, (d['box'][0] - 16, d['box'][1] - 16))
prev.convert('RGB').resize((1000, 558), Image.LANCZOS).save('/tmp/radprev.jpg', quality=88)
print('MRI', MRI['box'], 'CT', CT['box'])
