"""Track scenery from Mac's own Rec Center field picture (rec-center-art/field.jpg), and sharper ride fronts (Mac, Dec 22, 2026).
python3 go-kart/cut_scenery.py   -> go-kart/art/s-*.webp and front-*.webp (the fronts start from the 640 px ones in old versions/art-dec22)"""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from multiprocessing import Pool
from crisp import crisp, smooth
def even(o, r):   # the outline as one smooth line, no little steps
    p = Image.new('L', (o.width + 40, o.height + 40)); a = o.getchannel('A'); p.paste(a.resize((o.width + 40, o.height + 40)), (0, 0)); p.paste(a, (20, 20))
    for b, q in (((0, 0, o.width, 1), (20, 0, 20 + o.width, 20)), ((0, o.height - 1, o.width, o.height), (20, o.height + 20, 20 + o.width, o.height + 40))): p.paste(a.crop(b).resize((o.width, 20)), q)
    for b, q in (((20, 0, 21, p.height), (0, 0, 20, p.height)), ((o.width + 19, 0, o.width + 20, p.height), (o.width + 20, 0, o.width + 40, p.height))): p.paste(p.crop(b).resize((20, p.height)), q)
    o = o.copy(); o.putalpha(ImageChops.darker(smooth(p, r, 132, 60).crop((20, 20, 20 + o.width, 20 + o.height)), a.filter(ImageFilter.MaxFilter(3)))); return o
F = Image.open('rec-center-art/field.jpg').convert('RGB')
def cut(box, keep, seed, k, name, after=None):   # keep(r, g, b, x, y) in whole-picture places; only the piece touching seed stays
    c = F.crop(box); m = Image.new('L', c.size); p, q = c.load(), m.load()
    for y in range(c.height):
        for x in range(c.width):
            if keep(*p[x, y], x + box[0], y + box[1]): q[x, y] = 255
    m = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    ImageDraw.floodfill(m, (seed[0] - box[0], seed[1] - box[1]), 128); m = m.point(lambda v: 255 if v == 128 else 0)
    c = c.convert('RGBA'); c.putalpha(m)
    if after: c = after(c)
    c = c.crop(c.getbbox()); o = even(crisp(c, k), k * 1.1); o.save(f'go-kart/art/s-{name}.webp', quality=90, method=6); print(name, o.size)
def trunk(c):   # behind the fence the trunk is hidden: its last clean rows go on down, a little wider at the foot
    y0 = 428 - 285; row = c.crop((0, y0 - 3, c.width, y0 - 2)); b = [x for x in range(c.width) if row.getpixel((x, 0))[3]]; x0, x1 = b[0], b[-1] + 1
    o = Image.new('RGBA', (c.width, y0 + 42)); o.paste(c.crop((0, 0, c.width, y0 - 2)), (0, 0)); bit = row.crop((x0, 0, x1, 1))
    for i in range(44): w = x1 - x0 + round((i / 44) ** 3 * 8); o.paste(bit.resize((w, 1), Image.LANCZOS), (round((x0 + x1 - w) / 2), y0 - 2 + i))
    return o
def job(n):
    if n == 'tree': cut((1495, 285, 1645, 440), lambda r, g, b, x, y: b < 150 and y < 429 and (y < 416 or 1550 < x < 1580), (1565, 340), 5, 'tree', trunk)
    if n == 'cone': cut((275, 910, 435, 1045), lambda r, g, b, x, y: r > 145 and b < 95 and r > g * 1.45, (385, 960), 5, 'cone')
    if n == 'light': cut((670, 125, 772, 497), lambda r, g, b, x, y: (y < 188 and (b - r < 45 and (r > 215 or b < 175))) or (188 <= y < 418 and 714 <= x <= 725 and b < 200) or (418 <= y < 494 and 711 <= x <= 730), (720, 300), 4, 'light')
    if n == 'flag': cut((478, 745, 556, 958), lambda r, g, b, x, y: r > 185 and b < 110 and not (y > 850 and x > 492), (495, 770), 4, 'flag')
    if n == 'bush': cut((850, 432, 1035, 492), lambda r, g, b, x, y: (g > b + 44 or y > 474 and g > b + 25) and g < 142 and r < 118 and ((x - 943) / 90) ** 2 + ((y - 488) / 53) ** 2 < 1, (940, 475), 5, 'bush')
    if n == 'treeline':
        # the far treeline: from the light pole to the scoreboard, then the same mirrored, so it goes around without a seam
        c = F.crop((776, 368, 1066, 427)); m = c.copy().split()[2].point(lambda v: 255 if v < 150 else 0); m.paste(0, (282, 0, 290, 8))
        c = c.convert('RGBA'); c.putalpha(m); c = even(crisp(c, 3), 3); c = c.crop((9, 0, c.width - 9, c.height - 9)); o = Image.new('RGBA', (c.width * 2, c.height)); o.paste(c, (0, 0)); o.paste(c.transpose(Image.FLIP_LEFT_RIGHT), (c.width, 0))
        o.save('go-kart/art/s-treeline.webp', quality=88, method=6); print('treeline', o.size)
    if n in ('kart', 'bike', 'wagon', 'bumper'):
        o = even(crisp(Image.open(f'go-kart/old versions/art-dec22/front-{n}.webp'), 2.6), 4); o.save(f'go-kart/art/front-{n}.webp', quality=88, method=6); print(n, o.size)
if __name__ == '__main__':
    with Pool(4) as p: p.map(job, sys.argv[1:] or ['kart', 'bike', 'wagon', 'bumper', 'tree', 'cone', 'light', 'flag', 'bush', 'treeline'], 1)
