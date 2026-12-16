"""Cut Mac's two item sheets on white (art/recycle-items-1.jpg and -2.jpg, Dec 15, 2026) into art/items/*.png.
python3 waste-center/cut_white.py   (run from the My Game folder; add preview.png to see them all on a blue wall color)"""
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
A = 'waste-center/art/'
SHEETS = {'recycle-items-1.jpg': 'bluebin bag cola box water banana2 tin paper jar', 'recycle-items-2.jpg': 'greenbin carton cup glass news shopbag pizza2 apple2 battery'}
# Mac's head-on versions (Dec 16, 2026; 1024 px, enlarged to 2000): these replace the angled ones; the rest looks the same, so the sharper old ones stay
FRONT = {'recycle-items-1-front.jpg': ['box'], 'recycle-items-2-front.jpg': ['news', 'carton']}
SHEETS.update({f: SHEETS[f.replace('-front', '')] for f in FRONT})
USE = 'bag cola water tin paper jar cup glass shopbag'.split()   # the ones the game uses
PALE = 'paper news carton'.split()   # almost white themselves, so only the whitest white comes off
HOLES = {'shopbag': [(.312, .24), (.576, .264)]}   # see-through spots inside a thing (share of its cell, from the preview)
done = []
for f, names in SHEETS.items():
    s = Image.open(A + f).convert('RGB'); s = s.resize((2000, 2000), Image.LANCZOS) if f in FRONT else s; w = s.width / 3
    for i, n in enumerate(names.split()):
        if n not in FRONT.get(f, USE): continue
        c = s.crop((round(i % 3 * w), round(i // 3 * w), round((i % 3 + 1) * w), round((i // 3 + 1) * w)))
        lo = c.filter(ImageFilter.MedianFilter(3)).split(); lo = ImageChops.darker(ImageChops.darker(lo[0], lo[1]), lo[2])
        lim = 251 if n in PALE else 236; bg = lo.point(lambda v: 255 if v >= lim else 0)
        if n == 'cup': bg.paste(lo.point(lambda v: 255 if v >= 251 else 0).crop((0, 0, c.width, c.height // 2)), (0, 0))   # its lid is almost white
        ImageDraw.floodfill(bg, (2, 2), 128)   # only the white that reaches the sheet's edge
        for hx, hy in HOLES.get(n, []):
            q = [(x, y) for y in range(int(hy * c.height) - 12, int(hy * c.height) + 13) for x in range(int(hx * c.width) - 12, int(hx * c.width) + 13) if bg.getpixel((x, y)) == 255 and lo.getpixel((x, y)) >= 250]
            if q: ImageDraw.floodfill(bg, q[len(q) // 2], 128)
            else: print('no hole at', hx, hy)
        m = bg.point(lambda v: 0 if v == 128 else 255)
        big = m.copy(); seen = Image.new('L', m.size, 0)   # keep the thing itself, drop loose specks
        ImageDraw.floodfill(big, (c.width // 2, c.height // 2), 200); m = big.point(lambda v: 255 if v == 200 else 0)
        m = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(7))
        a = m.filter(ImageFilter.GaussianBlur(1.1))
        core = m.filter(ImageFilter.MinFilter(5)); out = c.copy()   # edge pixels take the color just inside, so no white rim is left
        solid = Image.composite(c, Image.new('RGB', c.size), core); b, k = solid.filter(ImageFilter.GaussianBlur(3)), core.filter(ImageFilter.GaussianBlur(3)); bp, kp, cp, op = b.load(), k.load(), core.load(), out.load()
        for y in range(c.height):
            for x in range(c.width):
                if not cp[x, y] and kp[x, y] > 8: op[x, y] = tuple(min(255, round(v * 255 / kp[x, y])) for v in bp[x, y])
        out = out.convert('RGBA'); out.putalpha(a); out = out.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox()); out.save(f'{A}items/{n}.png'); done.append((n, out))
print(len(done), 'items', {n: im.size for n, im in done})
if len(sys.argv) > 1:
    p = Image.new('RGB', (1500, 640), (64, 128, 190))
    for i, (n, im) in enumerate(done): t = im.copy(); t.thumbnail((240, 300)); p.paste(t, (5 + i % 6 * 250, 5 + i // 6 * 320), t)
    p.save(sys.argv[1])
