"""The things you can win at the Waste and Recycling Center (Mac, Dec 16, 2026), as items/<id>.webp: Mac's 9 fruits and vegetables
(art/produce.jpg, cut off white), the banana peel, and small recycled things from Mac's cafe and center pictures.
python3 waste-center/cut_prizes.py [preview.png]   (run from the My Game folder)"""
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
out = {}
s = Image.open('waste-center/art/produce.jpg').convert('RGB'); n = s.width / 3
for i, k in enumerate('apple carrot banana broccoli strawberry eggplant orange tomato corn'.split()):
    c = s.crop((round(i % 3 * n), round(i // 3 * n), round((i % 3 + 1) * n), round((i // 3 + 1) * n)))
    c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
    d = ImageChops.invert(c); r, g, b = d.split(); far = ImageChops.lighter(ImageChops.lighter(r, g), b)   # how far from white
    bg = far.point(lambda v: 0 if v < 26 else 255); ImageDraw.floodfill(bg, (0, 0), 128); a = bg.point(lambda v: 0 if v == 128 else 255)
    if k in ('broccoli', 'carrot'):   # the white gaps between stalks and leaves
        a = ImageChops.darker(a, far.point(lambda v: 0 if v < 26 else 255))
    a = a.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(1.6)); core = a.point(lambda v: 255 if v > 250 else 0).filter(ImageFilter.MinFilter(5))
    solid = Image.composite(c, Image.new('RGB', c.size), core); R = solid.filter(ImageFilter.GaussianBlur(5)); M = core.filter(ImageFilter.GaussianBlur(5))   # edge pixels take the color just inside: no white rim
    px, rp, mp, cp, ap = c.load(), R.load(), M.load(), core.load(), a.load()
    for y in range(c.height):
        for x in range(c.width):
            if ap[x, y] and not cp[x, y] and mp[x, y] > 16: m = mp[x, y]; px[x, y] = tuple(min(255, round(v * 255 / m)) for v in rp[x, y])
    c = c.convert('RGBA'); c.putalpha(a); out['food-' + k] = c.crop(a.point(lambda v: 255 if v > 40 else 0).getbbox())
W, C = 'waste-center/art/items/', 'community-cafe/art/items/'
for k, f in {'banana-peel': W + 'banana', 'junk-water-bottle': W + 'water', 'junk-watering-can': W + 'can', 'junk-sponge': W + 'sponge', 'junk-spoon': C + 'tablespoon', 'junk-cup': C + 'cup-1',
             'junk-tin-can': W + 'tin', 'junk-whisk': C + 'whisk', 'junk-muffin-pan': C + 'muffin-tin-empty', 'junk-soda-can': W + 'cola', 'junk-pan': C + 'brownie-pan-empty',
             'junk-box': C + 'box-closed-plain', 'junk-paper-ball': W + 'paper', 'junk-newspapers': W + 'news', 'junk-milk-carton': C + 'f-milk', 'junk-tape': C + 'tape-roll'}.items():
    im = Image.open(f + '.png').convert('RGBA'); out[k] = im.crop(im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
for k, im in out.items(): im.thumbnail((360, 360), Image.LANCZOS); im.save(f'items/{k}.webp', quality=90, method=6)
print(len(out), 'things')
if len(sys.argv) > 1:
    p = Image.new('RGB', (1300, 480), (120, 95, 140))
    for i, (k, im) in enumerate(out.items()): t = im.copy(); t.thumbnail((140, 140)); p.paste(t, (8 + i % 9 * 143, 8 + i // 9 * 156), t)
    p.save(sys.argv[1])
