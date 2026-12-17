"""Side-by-side style check (Nov 22, 2026).
Cuts a new picture off its white background and puts it next to a reference picture,
same height, on a town-green background, so the two can be judged together.

python3 tools/style_compare.py <new picture> <reference picture> <output.png> [--save <cut-out.png>]
Reference for buildings: images/boutique-building.png. Prints sizes and a color-strength comparison."""
import sys, colorsys
from PIL import Image, ImageDraw, ImageFilter, ImageChops


def cut_white(path):
    im = Image.open(path).convert('RGBA')
    if im.getchannel('A').getextrema()[0] < 250:   # already see-through
        return im.crop(im.getchannel('A').getbbox())
    rgb = im.convert('RGB'); W, H = rgb.size
    c = rgb.point(lambda v: 255 if v > 236 else 0).split()
    m = ImageChops.multiply(ImageChops.multiply(c[0], c[1]), c[2])
    for x, y in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1), (W // 2, 0), (W // 2, H - 1), (0, H // 2), (W - 1, H // 2)]:
        if m.getpixel((x, y)) == 255: ImageDraw.floodfill(m, (x, y), 128)
    a = ImageChops.invert(m.point(lambda v: 255 if v == 128 else 0))
    a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = rgb.convert('RGBA'); out.putalpha(a)
    return out.crop(a.point(lambda v: 255 if v > 20 else 0).getbbox())


def strength(im):
    """Average color strength (saturation) and darkness of the solid pixels, 0-100."""
    s = v = n = 0
    small = im.resize((max(1, im.size[0] // 4), max(1, im.size[1] // 4)))
    for p in small.getdata():
        if p[3] > 250:
            h, ss, vv = colorsys.rgb_to_hsv(p[0] / 255, p[1] / 255, p[2] / 255); s += ss; v += vv; n += 1
    return round(100 * s / n), round(100 * v / n)


new, ref, out = sys.argv[1:4]
a, b = cut_white(new), cut_white(ref)
H = 400
a2 = a.resize((round(a.size[0] * H / a.size[1]), H)); b2 = b.resize((round(b.size[0] * H / b.size[1]), H))
can = Image.new('RGBA', (a2.size[0] + b2.size[0] + 60, H + 40), (170, 205, 140, 255))
can.alpha_composite(b2, (20, 20)); can.alpha_composite(a2, (40 + b2.size[0], 20))
can.convert('RGB').save(out)
print('new', a.size, 'color strength / brightness', strength(a))
print('ref', b.size, 'color strength / brightness', strength(b))
if '--save' in sys.argv:
    a.save(sys.argv[sys.argv.index('--save') + 1], optimize=True)
