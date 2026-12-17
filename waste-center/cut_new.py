"""Cut Mac's Dec 17, 2026 sheets (machines, vehicles, blocks, plants, prizes) into waste-center/art/items/*.png and items/<prize>.webp.
Only what the recycling made is kept: no eggs, plants, cups, pencils or seeds. The greens match the center's beams.
python3 waste-center/cut_new.py [preview.png]   (run from the My Game folder)"""
import sys, colorsys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
A = 'waste-center/art/'
BEAM = (74, 150, 108)   # the green of the center's beams and trim
POST = (72, 141, 122)   # the recycling room's posts
S = {}
def sheet(f): 
    if f not in S: S[f] = Image.open(A + f + '.jpg').convert('RGB')
    return S[f]
def crop(f, b): return sheet(f).crop(b)

# ---- small clean-ups inside a picture (z: how the spots below were measured: zoomed k times) ----
def grow(m, n): return m.filter(ImageFilter.MaxFilter(n))
def flat(m, c, col): c.paste(col, (0, 0), m); return c
def eggs(c):
    k = 740 / 450; m = Image.new('L', c.size, 0)
    for pts in ([(150, 340), (225, 345), (130, 380)], [(340, 330), (415, 340), (350, 360), (425, 370)], [(530, 330), (610, 345), (600, 360)], [(130, 430), (225, 450), (90, 500), (170, 512)], [(340, 430), (435, 450), (300, 505), (370, 510)], [(550, 430), (645, 450), (510, 505), (590, 512)]):
        for x, y in pts:
            t = c.copy(); p = (round(x / k), round(y / k)); ImageDraw.floodfill(t, p, (255, 0, 255), thresh=26)
            m = ImageChops.lighter(m, Image.eval(ImageChops.difference(t, c).convert('L'), lambda v: 255 if v else 0))
    m = grow(m, 7).filter(ImageFilter.MinFilter(3)); lim = Image.new('L', c.size, 0); d = ImageDraw.Draw(lim)
    for b in ((92, 287, 246, 520), (292, 287, 443, 520), (490, 287, 643, 520), (68, 362, 252, 640), (276, 362, 460, 640), (484, 362, 668, 640)): d.ellipse([v / k for v in b], fill=255)
    d.rectangle((0, 523 / k, 999, 999), fill=0); m = ImageChops.darker(m, lim)
    big = Image.new('RGB', (c.width * 4, c.height * 4), (204, 169, 121)); d = ImageDraw.Draw(big); q = 4 / k
    R = lambda *b: [v * q for v in b]
    d.rectangle(R(0, 326, 740, 352), fill=(238, 208, 160)); d.rectangle(R(0, 350, 740, 700), fill=(188, 144, 100))
    for x in (172, 368, 564): d.ellipse(R(x - 62, 362, x + 62, 424), fill=(164, 119, 78))
    for x in (160, 368, 576): d.ellipse(R(x - 78, 428, x + 78, 520), fill=(164, 119, 78))
    c.paste(big.resize(c.size, Image.LANCZOS), (0, 0), m.filter(ImageFilter.GaussianBlur(.7))); return c
def sideways(c, m):   # paint the spots in m with what is right beside them, row by row
    p, q = c.load(), m.load()
    for y in range(c.height):
        x = 0
        while x < c.width:
            if not q[x, y]: x += 1; continue
            a = x
            while x < c.width and q[x, y]: x += 1
            l, r = p[max(0, a - 1), y], p[min(c.width - 1, x), y]
            for i in range(a, x): t = (i - a + .5) / (x - a); p[i, y] = tuple(round(u + (v - u) * t) for u, v in zip(l, r))
    return c
def pots(c):
    m = Image.new('L', c.size); m.putdata([255 if g > r + 4 and g > b + 25 else 0 for r, g, b in c.getdata()]); return sideways(c, grow(m, 9))
def tray(c):
    k = 740 / 480; big = Image.new('RGB', (c.width * 4, c.height * 4), 'white'); d = ImageDraw.Draw(big); q = 4 / k; R = lambda *b: [v * q for v in b]
    d.rectangle(R(0, 283, 740, 306), fill=(236, 205, 156)); d.rectangle(R(0, 305, 740, 400), fill=(199, 157, 111))
    for x in (207, 543): d.ellipse(R(x - 108, 312, x + 108, 400), fill=(160, 114, 74))
    m = Image.new('L', big.size, 0); d = ImageDraw.Draw(m); d.rectangle(R(0, 0, 740, 282), fill=255)
    for a, b, e, f in ((78, 334, 305, 104), (414, 670, 641, 440)): d.polygon([v * q for v in (a, 275, b, 275, e + 5, 378, (e + f) / 2, 385, f - 2, 379)], fill=255)
    c.paste(big.resize(c.size, Image.LANCZOS), (0, 0), m.resize(c.size, Image.LANCZOS)); return c
def pencils(c):   # the case is the same on both sides, so its left side fills in behind the pencils
    ax = (1413 + 1853) / 2 - 1380; f = c.transpose(Image.FLIP_LEFT_RIGHT); o = Image.new('RGB', c.size, 'white'); o.paste(f, (round(2 * ax - c.width), 0))
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).polygon([(250, 0), (480, 0), (480, 60), (452, 84), (262, 84)], fill=255); c.paste(o, (0, 0), m); return c
def seeds(c):   # nothing inside, just the dark doorway
    m = Image.new('L', (c.width * 4, c.height * 4), 0); ImageDraw.Draw(m).polygon([v * 4 for v in (110, 196, 203, 196, 203, 311, 110, 292)], fill=255); return flat(m.resize(c.size, Image.LANCZOS), c, c.getpixel((165, 180)))
def hull(q):
    q = sorted(q); out = []
    for pts in (q, q[::-1]):
        h = []
        for p in pts:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        out += h[:-1]
    return out
def eyes(c):   # the can openings looked like eyes: now plain gray ovals
    m = Image.new('L', c.size); m.putdata([255 if b > r + 6 and r < 100 else 0 for r, g, b in c.getdata()]); m = m.filter(ImageFilter.MinFilter(3)); d = ImageDraw.Draw(c)
    for y in range(0, c.height, 4):
        for x in range(0, c.width, 4):
            if m.getpixel((x, y)) == 255:
                ImageDraw.floodfill(m, (x, y), 100); q = [(i % c.width, i // c.width) for i, v in enumerate(m.getdata()) if v == 100]; m = m.point(lambda v: 0 if v == 100 else v)
                if len(q) > 60: h = hull(q); d.polygon(h, fill=(132, 139, 147)); d.line(h + h[:1], fill=(132, 139, 147), width=5)
    return c
def green(c, frm, tune=1.0, to=BEAM):   # its green becomes the beams' green, light and dark parts stay light and dark
    h0, s0, v0 = colorsys.rgb_to_hsv(*[v / 255 for v in frm]); h1, s1, v1 = colorsys.rgb_to_hsv(*[v / 255 for v in to]); seen = {}
    def f(p):
        if p in seen: return seen[p]
        h, s, v = colorsys.rgb_to_hsv(*[u / 255 for u in p]); q = p
        if abs(h - h0) < .1 and s > .12: q = tuple(round(u * 255) for u in colorsys.hsv_to_rgb(h1 + (h - h0) * .5, min(1, s * s1 / s0), min(1, v * v1 / v0 * tune)))
        seen[p] = q; return q
    c.putdata([f(p) for p in c.getdata()]); return c

# ---- cut off the white ----
def cut(c, trim=True, pale=False, white=247, box=False):
    lo = c.filter(ImageFilter.MedianFilter(3)).split(); lo = ImageChops.darker(ImageChops.darker(*lo[:2]), lo[2])
    c = ImageChops.invert(ImageChops.invert(c)); pad = Image.new('L', (c.width + 2, c.height + 2), 255); pad.paste(lo.point(lambda v: 255 if v >= (250 if pale else 242) else 0), (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    if white:
        p = pad.load(); l = lo.load()
        for y in range(3, c.height, 3):
            for x in range(3, c.width, 3):
                if p[x + 1, y + 1] == 255 and l[x, y] >= white:
                    n0 = pad.histogram()[128]; ImageDraw.floodfill(pad, (x + 1, y + 1), 128)
                    if pad.histogram()[128] - n0 < 25: ImageDraw.floodfill(pad, (x + 1, y + 1), 0)
    m = pad.crop((1, 1, c.width + 1, c.height + 1)).point(lambda v: 0 if v == 128 else 255)
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(2)); a = m.point(lambda v: max(0, min(255, (v - 100) * 255 // 90)))   # a smooth edge, a hair inside the white
    m = m.point(lambda v: 255 if v > 145 else 0)
    core = m.filter(ImageFilter.MinFilter(5)); solid = Image.composite(c, Image.new('RGB', c.size), core); b, k = solid.filter(ImageFilter.GaussianBlur(3)), core.filter(ImageFilter.GaussianBlur(3))
    out = [p if cc or kk <= 8 else tuple(min(255, round(v * 255 / kk)) for v in bb) for p, cc, kk, bb in zip(c.getdata(), core.getdata(), k.getdata(), b.getdata())]
    c = Image.new('RGB', c.size); c.putdata(out); c.putalpha(a); bb = a.point(lambda v: 255 if v > 40 else 0).getbbox(); c = c.crop(bb) if trim else c; return (c, bb) if box else c

P1, P2, P3, P4, P5 = 'paper-prizes', 'plastic-prizes-1', 'plastic-prizes-2', 'plastic-prizes-3', 'metal-prizes'
PRIZE = {
  'junk-egg-carton': (P1, (160, 110, 610, 520), eggs), 'junk-paper-bag': (P1, (820, 70, 1180, 520)), 'junk-plant-pots': (P1, (1380, 90, 1860, 520), pots), 'junk-newspapers': (P1, (140, 620, 630, 940)),
  'junk-notebook': (P1, (800, 590, 1125, 970)), 'junk-drink-tray': (P1, (1380, 600, 1860, 950), tray), 'junk-box': (P1, (170, 1055, 595, 1415)), 'junk-takeout-box': (P1, (770, 1075, 1230, 1405)),
  'junk-notepad': (P4, (815, 105, 1113, 490)),
  'junk-watering-can': (P2, (140, 110, 620, 485)), 'junk-backpack': (P2, (210, 1020, 555, 1430)), 'junk-tote-bag': (P2, (1450, 1025, 1790, 1425)),
  'junk-recycling-bin': (P3, (840, 85, 1160, 505)), 'junk-red-bin': (P3, (1415, 125, 1830, 465)), 'junk-shovel-pail': (P3, (170, 600, 595, 960)), 'junk-water-bottle': (P3, (905, 565, 1090, 995)), 'junk-birdhouse': (P3, (1410, 600, 1830, 960), seeds),
  'junk-thermos': (P4, (265, 75, 500, 520)), 'junk-food-box': (P4, (1385, 150, 1855, 445)), 'junk-umbrella': (P4, (180, 590, 580, 970)),
  'junk-pencil-case': (P4, (1380, 630, 1860, 920), pencils), 'junk-camera': (P4, (140, 1090, 625, 1360)), 'junk-radio': (P4, (1505, 1025, 1735, 1425)),
  # things made from old cans (Mac's second sheet, Dec 17, 2026; the spoon next to the whisk is left out)
  'junk-metal-bottle': (P5, (235, 115, 500, 615)), 'junk-tin-can': (P5, (845, 145, 1155, 590)), 'junk-saucepan': (P5, (1375, 175, 1885, 560)), 'junk-desk-lamp': (P5, (165, 750, 570, 1250)), 'junk-stapler': (P5, (765, 815, 1240, 1185)),
  'junk-padlock': (P5, (1460, 770, 1795, 1235)), 'junk-travel-mug': (P5, (190, 1385, 570, 1885)), 'junk-flashlight': (P5, (750, 1440, 1250, 1830)), 'junk-whisk': (P5, (1455, 1385, 1640, 1885)),
}
PALE = ('junk-newspapers', 'junk-tote-bag', 'junk-camera')
B, V, M = 'blocks-tools', 'vehicles', 'machines'
ITEM = {'baleplastic': (B, (100, 340, 640, 760)), 'balemetal': (B, (740, 340, 1265, 760), eyes), 'balepaper': (B, (1355, 340, 1900, 760)), 'scoop': ('scoop-empty', (700, 740, 1290, 1290)), 'scoopfull': ('scoop-full', (60, 740, 640, 1270)),
  'truck': (V, (290, 190, 1740, 930), lambda c: green(c, (76, 164, 71))), 'dozer': (V, (350, 1085, 1615, 1840)), 'pressframe': (M, (110, 650, 690, 1345)), 'pressplate': (M, (760, 830, 1240, 1170)), 'maker': (M, (1310, 670, 1890, 1330), lambda c: green(c, (85, 171, 133), to=POST))}
show = []
def do(v): c = crop(v[0], v[1]); return v[2](c) if len(v) > 2 else c
def nowhite(im):
    """The little gaps between the leafy plant's stems: nothing in that picture is white, so any white left is background."""
    out = []
    for r, g, b, a in im.convert('RGBA').getdata():
        k = max(0, min(1, (b - 105) / 130)); f = 1 - k
        out.append((r, g, b, a) if k == 0 else (0, 0, 0, 0) if f < .08 else tuple(max(0, min(255, round((c - 255 * k) / f))) for c in (r, g, b)) + (round(a * f),))
    im = im.convert('RGBA'); im.putdata(out); return im

def wires(im):   # the last bits of white between the whisk's wires
    p = im.load()
    for y in range(round(im.height * .55)):
        for x in range(im.width):
            if min(p[x, y][:3]) > 205: p[x, y] = (150, 158, 166, round(p[x, y][3] * max(0, 235 - min(p[x, y][:3])) / 30) if min(p[x, y][:3]) < 235 else 0)
    return im

if __name__ == '__main__':
    for k, v in PRIZE.items():
        im = cut(do(v), pale=k in PALE, white=0 if k in ('junk-newspapers', 'junk-flashlight') else 251 if k in PALE else 247); im = wires(im) if k == 'junk-whisk' else im; im.thumbnail((360, 360), Image.LANCZOS); im.save(f'items/{k}.webp', quality=90, method=6); show.append((k, im))
    for k, a in (('whisk', 90), ('flashlight', 30)):   # lying down, for the recycling room's shelf
        im = Image.open(f'items/junk-{k}.webp').rotate(-a, Image.BICUBIC, expand=True); im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()).save(f'items/made-{k}.webp', quality=90, method=6)
    for k, v in ITEM.items(): im = cut(do(v)); im.save(f'{A}items/{k}.png'); show.append((k, im))
    # the board is drawn on a slant: turned so it lies straight and wide
    im = cut(crop(B, (105, 1090, 635, 1725))).rotate(-72.4, Image.BICUBIC, expand=True); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()); im.save(f'{A}items/board.png'); show.append(('board', im))
    # potted plants: all in the same frame, so the pot never moves when one takes the place of another
    for i, k in enumerate('droopy leafy sunflower daisy tulip succulent'.split()):
        cx, by = (373, 999, 1626)[i % 3], (950, 1857)[i // 3]; im = cut(crop('plants', (cx - 275, by - 815, cx + 275, by + 6)), trim=False); im = nowhite(im) if k == 'leafy' else im; im.save(f'{A}items/plant-{k}.png'); show.append((k, im))
        if i > 0: p = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()); p.thumbnail((360, 360), Image.LANCZOS); p.save(f'items/plant-{k}.webp', quality=90, method=6)
    # an empty pot (the sunflower's, with the stem painted out) for things that grow down in the soil
    c = crop('plants', (1626 - 275, 135, 1626 + 275, 956)); ImageDraw.Draw(c).rectangle((0, 0, 550, 498), fill='white'); m = Image.new('L', c.size); m.putdata([255 if g > r + 4 and g > b + 25 else 0 for r, g, b in c.getdata()])
    im = cut(sideways(c, grow(m, 9)), trim=False); im.save(f'{A}items/plant-pot.png'); show.append(('pot', im))
    # the machine's two gears come out so they can turn; the window behind them is dark
    c = do(ITEM['maker']); src = c.copy(); spots = {}
    for k, (x, y, rad, hub), ok in (('gear1', (232, 386, 74, 23), lambda r, g, b: r > 190 and g > 160 and b < 170), ('gear2', (327, 448, 60, 19), lambda r, g, b: r > 190 and 80 < g < 158 and b < 130)):
        m = Image.new('L', c.size); w = c.width; m.putdata([255 if (i % w - x) ** 2 + (i // w - y) ** 2 < rad * rad and (ok(*p) or (i % w - x) ** 2 + (i // w - y) ** 2 < hub * hub) else 0 for i, p in enumerate(src.getdata())])
        m = m.filter(ImageFilter.MedianFilter(3)); l, t, r, b = m.getbbox(); cx, cy = (l + r) / 2, (t + b) / 2; R = round(max(r - l, b - t) / 2) + 3; q = tuple(round(v) for v in (cx - R, cy - R, cx + R, cy + R))
        im = src.copy(); im.putalpha(m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))); im.crop(q).save(f'{A}items/{k}.png'); flat(grow(m, 7), c, (46, 72, 88)); spots[k] = q; show.append((k, im.crop(q)))
    im, bb = cut(c, box=True); im.save(f'{A}items/maker.png'); show.append(('maker', im)); print('maker', im.size, 'gears at', {k: (q[0] - bb[0], q[1] - bb[1], q[2] - q[0]) for k, q in spots.items()})
    # the press: taller posts and a shorter handle pole, so there is room to press; the pole is also its own piece
    f = Image.open(A + 'items/pressframe.png'); y = 350; o = Image.new('RGBA', (f.width, f.height + 80)); o.paste(f.crop((0, 0, f.width, y)), (0, 0)); o.paste(f.crop((0, y, f.width, y + 1)).resize((f.width, 80)), (0, y)); o.paste(f.crop((0, y, f.width, f.height)), (0, y + 80)); o.save(A + 'items/pressframe.png')
    f = Image.open(A + 'items/pressplate.png'); n = f.width / 2; f.crop((round(n - 19), 90, round(n + 20), 140)).save(A + 'items/presspole.png')
    o = Image.new('RGBA', (f.width, f.height - 72)); o.paste(f.crop((0, 0, f.width, 85)), (0, 0)); o.paste(f.crop((0, 157, f.width, f.height)), (0, 85)); o.save(A + 'items/pressplate.png')
    show += [(k, Image.open(f'{A}items/{k}.png')) for k in ('pressframe', 'pressplate', 'presspole')]
    # the dirt that covers the trash: the big hill from Mac's landfill picture
    P = [905, 742, 960, 712, 1010, 683, 1060, 664, 1110, 640, 1160, 612, 1205, 590, 1240, 558, 1290, 528, 1360, 520, 1410, 498, 1495, 478, 1520, 482, 1560, 512, 1600, 531, 1690, 522, 1720, 532, 1790, 575, 1860, 628, 1915, 655, 1950, 685, 1982, 712, 1930, 730, 1840, 737, 1760, 744, 1650, 762, 1500, 766, 1300, 759, 1230, 746, 1120, 755, 1060, 750, 1000, 742]
    c = crop('landfill', (900, 470, 1990, 775)); m = Image.new('L', (c.width * 4, c.height * 4), 0); ImageDraw.Draw(m).polygon([(v - (470 if i % 2 else 900)) * 4 for i, v in enumerate(P)], fill=255)
    c.putalpha(m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, (v - 128) * 2)).resize(c.size, Image.LANCZOS)); c.save(A + 'items/hill.png'); show.append(('hill', c))
    print(len(show), 'pictures')
    if len(sys.argv) > 1:
        p = Image.new('RGB', (1800, 1350), (64, 128, 190))
        for i, (k, im) in enumerate(show): t = im.copy(); t.thumbnail((190, 215)); p.paste(t, (5 + i % 9 * 200, 5 + i // 9 * 225), t)
        p.save(sys.argv[1])
