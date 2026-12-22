"""The guitar's and drums' pictures, cut from Mac's (school-art/guitar/guitar-close.jpg, school-art/drums/drums-close.jpg, Dec 22, 2026). python3 school/guitar_drums_art.py, then python3 school/build.py
Guitar: the whole guitar on the Music Room's own wall, and its neck straightened into 7 boxes (C to B), one picture each. Drums: Mac's whole picture, and each drum's top and cymbal as its own piece."""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from PIL import Image, ImageChops, ImageDraw, ImageFilter
sys.argv = ['x', 'none']; exec(open('tools/crisp_zooms.py').read().split('def table')[0])   # big(): crisp and bigger
L = Image.LANCZOS; O = 'school/art/guitar/'; D = 'school/art/drums/'; os.makedirs(O, exist_ok=True); os.makedirs(D, exist_ok=True)
g = Image.open('school-art/guitar/guitar-close.jpg').convert('RGB')
# ---- the neck: its edges at the first and last metal bar (measured), straightened to a rectangle; each box's rows evened out so the strings are clean
FRETS = [250, 315.5, 373, 425.5, 472, 534, 587.5, 686]; lx = lambda y: 407.6 - (y - 250) * 6 / 436; rx = lambda y: 456.8 + (y - 250) * 5.4 / 436
BW, BH = 246, 452
for i in range(7):
    a, b = FRETS[i] + 2.2, FRETS[i + 1] - 2.2
    q = g.transform((BH, BW), Image.QUAD, (lx(a), a, lx(b), b, rx(b), b, rx(a), a), Image.BICUBIC).rotate(90, expand=True)   # the neck's top end goes to the left
    row = q.crop((30, 0, BW - 30, BH)).resize((1, BH), Image.BOX).resize((BW, BH))
    row = Image.blend(row, q.filter(ImageFilter.GaussianBlur(6)), .12)
    f = g.transform((BH, 8), Image.QUAD, (lx(b), b + .8, lx(b), b + 3.4, rx(b), b + 3.4, rx(b), b + .8), Image.BICUBIC).rotate(90, expand=True) if i < 6 else None
    if f: row.paste(Image.new('RGB', (7, BH), (176, 172, 172)), (BW - 7, 0)) if False else row.paste(f.resize((1, BH), Image.BOX).resize((7, BH)), (BW - 7, 0))
    row.resize((BW * 2, BH * 2), L).save(f'{O}neck-{i}.png')
# ---- the whole guitar on the room's wall, where it hangs in the room picture (the small guitar there is painted out with the wall beside it)
m = Image.open('school-art/music.jpg').convert('RGB'); k = 2720 / 2576; cx, top, bot = 1194 * k, 605 * k, 878 * k
gh = 1030; s = (bot - top) / gh; W, H = 2000 * s, 1116 * s; x0, y0 = cx - W / 2, top - 40 * s
x0r, y0r = round(x0), round(y0); wall = m.crop((x0r, y0r, round(x0 + W), round(y0 + H))); w, h = wall.size
l, r = round(1138 * k) - x0r, round(1256 * k) - x0r; px = wall.load()
for y in range(h):
    A, B = px[l, y], px[r, y]
    for x in range(l, r): t = (x - l) / (r - l); px[x, y] = tuple(round(A[c] + (B[c] - A[c]) * t) for c in range(3))
wall = big(wall, 3740, 2087)
bb = (240, 74, 672, 1118); G = g.crop(bb); Z = gh * 1.87 / G.height; G = big(G, round(G.width * Z), round(G.height * Z))
page = G.convert('L').point(lambda v: 255 if v > 200 else 0); sat = G.convert('HSV').getchannel('S').point(lambda v: 255 if v < 14 else 0); page = ImageChops.darker(page, sat)
for c in ((0, 0), (G.width - 1, 0), (0, G.height - 1), (G.width - 1, G.height - 1)):
    if page.getpixel(c) == 255: ImageDraw.floodfill(page, c, 100)
out = page.point(lambda v: 255 if v == 100 else 0).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
at = (round(1870 - (431 - bb[0]) * Z), round(40 * 1.87)); under = wall.crop((*at, at[0] + G.width, at[1] + G.height))
wall.paste(Image.composite(ImageChops.multiply(under, G), G, out), at); wall.save(O + 'guitar-close.jpg', quality=93)
t = G.copy(); t.putalpha(out.point(lambda v: 255 - v)); solid = page.point(lambda v: 0 if v == 100 else 255)
t = t.crop(solid.getbbox()); t.thumbnail((520, 520), L); t.save('items/trophy-thing-guitar.webp', quality=92, method=6)
# ---- drums
d = Image.open('school-art/drums/drums-close.jpg').convert('RGB'); K = 2
B2 = big(d, d.width * K, d.height * K); B2.save(D + 'drums-kit.jpg', quality=93)
c = d.crop((0, 100, 1066, 695)); big(c, 3740, 2087).save(D + 'drums-close.jpg', quality=92)
# piece: a place on it, the box around it, how it is told apart (cream top or gold)
P = {'H': ((100, 400), (36, 352, 286, 470), 'gold'), 'C1': ((210, 180), (150, 122, 436, 242), 'gold'), 'C2': ((760, 200), (694, 104, 1004, 256), 'gold'),
     'T1': ((445, 325), (354, 270, 537, 356), 'cream'), 'T2': ((680, 325), (594, 264, 788, 356), 'cream'), 'S': ((381, 552), (244, 482, 516, 626), 'cream'),
     'F': ((869, 520), (732, 452, 1006, 590), 'cream'), 'B': ((600, 600), (440, 500, 716, 766), 'cream')}
for n, (seed, box, kind) in P.items():
    b = [v * K for v in box]; im = B2.crop(b); hs = im.convert('HSV'); hh, ss, vv = hs.split()
    if kind == 'gold': mk = ImageChops.darker(ss.point(lambda v: 255 if v > 95 else 0), ImageChops.darker(hh.point(lambda v: 255 if 18 < v < 40 else 0), vv.point(lambda v: 255 if v > 120 else 0)))
    else: mk = ImageChops.darker(ss.point(lambda v: 255 if 12 < v < 70 else 0), ImageChops.darker(hh.point(lambda v: 255 if 18 < v < 50 else 0), vv.point(lambda v: 255 if v > 175 else 0)))
    mk = mk.filter(ImageFilter.MinFilter(3)); p = (seed[0] * K - b[0], seed[1] * K - b[1])
    if mk.getpixel(p) != 255: print('seed off', n)
    ImageDraw.floodfill(mk, p, 128); mk = mk.point(lambda v: 255 if v == 128 else 0)
    hole = mk.copy(); hole = ImageChops.lighter(hole, Image.new('L', hole.size)); big_ = Image.new('L', (hole.width + 2, hole.height + 2)); big_.paste(hole, (1, 1)); ImageDraw.floodfill(big_, (0, 0), 77)
    if n != 'B': mk = big_.point(lambda v: 0 if v == 77 else 255).crop((1, 1, hole.width + 1, hole.height + 1))   # the bolt in the middle belongs to it; the bass drum's pedal does not
    mk = mk.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)); im.putalpha(mk); im.save(f'{D}drum-{n}.png')
# ---- the drum set by itself (off the room), for the Health list: the same color picking as its glow (tools/school_rooms.py), from the room picture
src = open('tools/school_rooms.py').read(); TOP = 4; exec(src[src.index('def picked('):src.index("SHAPES['guitar']")])
(bx, by, bw, bh), mk = picked((206, 838, 806, 1262), kitpart, [(604, 1130), (502, 1016), (618, 1002), (364, 1006), (422, 1006), (676, 993)])
s = 2720 / 2000; r = m.crop((round(bx * s), round((by + TOP) * s), round((bx + bw) * s), round((by + TOP + bh) * s))); r.putalpha(mk.resize(r.size, L).filter(ImageFilter.GaussianBlur(.8))); r.thumbnail((240, 240), L); r.save('items/act-drums.webp', quality=92, method=6)
