"""Cut Mac's two item sheets (art/trash-items.jpg and art/compost-items.jpg, Dec 15, 2026) off their magenta into art/items/*.png.
python3 waste-center/cut_items.py   (run from the My Game folder; add preview.png to see them all on a belt color)"""
import os, sys
from PIL import Image, ImageChops, ImageFilter
A = 'waste-center/art/'; os.makedirs(A + 'items', exist_ok=True)
SHEETS = {'trash-items.jpg': (4, 3, 'pizza chips toycar sponge pouch sock plate mug candy block leverbase lever'),
          'compost-items.jpg': (4, 4, 'banana apple eggs carrot lettuce orange coffee bread leaves sticks pile chopper can fork worm1 worm2')}
def cut(c):
    r, g, b = c.split(); m = ImageChops.subtract(ImageChops.darker(r, b), g)   # how magenta each pixel is: 255 is background, under 50 is the thing
    a = m.point(lambda v: 255 if v < 50 else max(0, round(255 - (v - 50) * 255 / 170)))
    core = a.point(lambda v: 255 if v == 255 else 0).filter(ImageFilter.MinFilter(7)); out = c.copy()   # edge pixels take the color just inside, so no pink rim is left
    solid = Image.composite(c, Image.new('RGB', c.size), core); layers = []
    for rad in (2, 5, 10): layers.append((solid.filter(ImageFilter.GaussianBlur(rad)), core.filter(ImageFilter.GaussianBlur(rad))))
    ip, cp, ap = out.load(), core.load(), a.load(); lp = [(x.load(), y.load()) for x, y in layers]
    for y in range(c.height):
        for x in range(c.width):
            if ap[x, y] and not cp[x, y]:
                mg = min(ip[x, y][0], ip[x, y][2]) - ip[x, y][1]
                if ap[x, y] == 255 and mg < 12: continue
                hit = False
                for pi, pm in lp:
                    k = pm[x, y]
                    if k > 24: ip[x, y] = tuple(min(255, round(v * 255 / k)) for v in pi[x, y]); hit = True; break
                if not hit and mg > 0: R, Gr, B = ip[x, y]; d = max(0, B - round(Gr * .7)); ip[x, y] = (max(0, R - d), Gr, B - d)   # a tiny piece (a stem, a crumb): take the pink out
    out = out.convert('RGBA'); out.putalpha(a); return out.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox())
done = []
for f, (nx, ny, names) in SHEETS.items():
    s = Image.open(A + f).convert('RGB'); w, h = s.width / nx, s.height / ny
    for i, n in enumerate(names.split()):
        x, y = i % nx, i // nx; im = cut(s.crop((round(x * w), round(y * h), round((x + 1) * w), round((y + 1) * h)))); im.save(f'{A}items/{n}.png'); done.append((n, im))
print(len(done), 'items', {n: im.size for n, im in done})
if len(sys.argv) > 1:
    p = Image.new('RGB', (1400, 800), (84, 82, 88))
    for i, (n, im) in enumerate(done): t = im.copy(); t.thumbnail((170, 170)); p.paste(t, (15 + i % 7 * 198, 15 + i // 7 * 198), t)
    p.save(sys.argv[1])
