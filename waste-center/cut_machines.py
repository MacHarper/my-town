"""Recut Mac's machines sheet (press frame, press plate and pole, recycling machine and its gears) at 2x, with crisp edges (Mac, Dec 17, 2026:
they looked blurry and glitchy). Same pieces, same shapes and the same steps as cut_new.py, every size doubled; the game places them by their own
sizes, so nothing moves. python3 waste-center/cut_machines.py [preview.png]   (run from the My Game folder)"""
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
sys.path.insert(0, 'waste-center')
from cut_new import green, POST, A
K = 2
SHEET = Image.open(A + 'machines.jpg').convert('RGB')

def crop2(box):
    c = SHEET.crop(box); return c.resize((c.width * K, c.height * K), Image.LANCZOS)

def crisp(c, white=236):
    """Cut off the white with a smooth, straight edge: the outline is found at 4x the sheet, then shrunk to 2x for soft edges."""
    big = c.resize((c.width * 2, c.height * 2), Image.LANCZOS); r, g, b = big.split()
    lo = ImageChops.darker(ImageChops.darker(r, g), b)
    m = lo.point(lambda v: 255 if v < white else 0).filter(ImageFilter.MedianFilter(7))
    a = m.resize(c.size, Image.LANCZOS)
    core = a.point(lambda v: 255 if v > 250 else 0).filter(ImageFilter.MinFilter(5))   # edge colors come from just inside, so no white fringe
    solid = Image.composite(c, Image.new('RGB', c.size), core); bl, k = solid.filter(ImageFilter.GaussianBlur(4)), core.filter(ImageFilter.GaussianBlur(4))
    out = [p if cc else tuple(min(255, round(v * 255 / kk)) for v in bb) if kk > 8 else p for p, cc, kk, bb in zip(c.getdata(), core.getdata(), k.getdata(), bl.getdata())]
    c = Image.new('RGB', c.size); c.putdata(out); c = c.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2)); c.putalpha(a)
    bb = a.point(lambda v: 255 if v > 40 else 0).getbbox(); return c.crop(bb), bb

show = []
# ---- the press frame (the old cut's soft edge ate the top of its cap)
f, _ = crisp(crop2((110, 650, 690, 1345)))
fp = f.load()   # the top of the cap: one clean edge in the cap's own blue, with no pale line or speck along it (Mac, Dec 17, 2026)
for x in range(f.width):
    if fp[x, 12][3] < 200 or not 150 < x < f.width - 150: continue
    for y in range(12):
        if fp[x, y][3] > 10: fp[x, y] = fp[x, 12][:3] + ((255 if y > 1 else 150 if y else 60) if fp[x, y][3] > 10 else 0,)
y = 350 * K; o = Image.new('RGBA', (f.width, f.height + 80 * K))   # taller posts, as before
o.paste(f.crop((0, 0, f.width, y)), (0, 0)); o.paste(f.crop((0, y, f.width, y + 1)).resize((f.width, 80 * K)), (0, y)); o.paste(f.crop((0, y, f.width, f.height)), (0, y + 80 * K))
o.save(A + 'items/pressframe.png'); show.append(('pressframe', o))
# ---- the plate and its pole
p, _ = crisp(crop2((760, 830, 1240, 1170))); n = p.width / 2
p.crop((round(n - 19 * K), 90 * K, round(n + 20 * K), 140 * K)).save(A + 'items/presspole.png')
o = Image.new('RGBA', (p.width, p.height - 72 * K)); o.paste(p.crop((0, 0, p.width, 85 * K)), (0, 0)); o.paste(p.crop((0, 157 * K, p.width, p.height)), (0, 85 * K))
o.save(A + 'items/pressplate.png'); show += [('pressplate', o), ('presspole', Image.open(A + 'items/presspole.png'))]
# ---- the recycling machine: its gears come out so they can turn; the window behind them is dark
c = green(crop2((1310, 670, 1890, 1330)), (85, 171, 133), to=POST); src = c.copy(); spots = {}
for k, (x, y, rad, hub), ok in (('gear1', (232, 386, 74, 23), lambda r, g, b: r > 190 and g > 160 and b < 170), ('gear2', (327, 448, 60, 19), lambda r, g, b: r > 190 and 80 < g < 158 and b < 130)):
    x, y, rad, hub = x * K, y * K, rad * K, hub * K
    m = Image.new('L', c.size); w = c.width; m.putdata([255 if (i % w - x) ** 2 + (i // w - y) ** 2 < rad * rad and (ok(*q) or (i % w - x) ** 2 + (i // w - y) ** 2 < hub * hub) else 0 for i, q in enumerate(src.getdata())])
    m = m.filter(ImageFilter.MedianFilter(5)); l, t, r, b = m.getbbox(); cx, cy = (l + r) / 2, (t + b) / 2; R = round(max(r - l, b - t) / 2) + 3 * K; box = tuple(round(v) for v in (cx - R, cy - R, cx + R, cy + R))
    im = src.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2)); im.putalpha(m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))); im.crop(box).save(f'{A}items/{k}.png')
    c.paste((46, 72, 88), (0, 0), m.filter(ImageFilter.MaxFilter(13))); spots[k] = box; show.append((k, im.crop(box)))
im, bb = crisp(c); im.save(f'{A}items/maker.png'); show.append(('maker', im))
print('maker', im.size, 'gears at (1x)', {k: tuple(round(v / K) for v in (q[0] - bb[0], q[1] - bb[1], q[2] - q[0])) for k, q in spots.items()}, 'frame', show[0][1].size, 'plate', show[1][1].size)
if len(sys.argv) > 1:
    W = sum(i.width for _, i in show) + 20 * len(show); s = Image.new('RGB', (W, max(i.height for _, i in show)), (250, 246, 240)); x = 0
    for _, i in show: s.paste(i, (x, 0), i); x += i.width + 20
    s.save(sys.argv[1])
