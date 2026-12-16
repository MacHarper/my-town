"""Waste and Recycling Center pictures (Mac, Dec 15, 2026). python3 waste-center/cut_art.py   (run from the My Game folder)
From Mac's room (art/room.jpg) and recycling picture (art/recycling.jpg): the three stations (bg-*.jpg), the sign,
and the building's logo (its round sign)."""
import colorsys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
A = 'waste-center/art/'
def crisp(im, k, passes=4):
    """enlarge a flat picture and keep its edges clean: each edge pixel takes the nearer of the two colors beside it"""
    im = im.convert('RGB').resize((round(im.width * k), round(im.height * k)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k * .35))
    for _ in range(passes):
        lo, hi = im.filter(ImageFilter.MinFilter(3)), im.filter(ImageFilter.MaxFilter(3)); out = []
        for c, l, h in zip(im.split(), lo.split(), hi.split()):
            up = ImageChops.subtract(ImageChops.subtract(c, l), ImageChops.subtract(h, c)).point(lambda v: 255 if v > 0 else 0)
            edge = ImageChops.subtract(h, l).point(lambda v: 255 if v > 6 else 0)
            out.append(Image.composite(Image.composite(h, l, up), c, edge))
        im = Image.merge('RGB', out)
    return im.filter(ImageFilter.GaussianBlur(.9))
def poly(size, pts, S=3):
    m = Image.new('L', (size[0] * S, size[1] * S), 0); ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in pts], fill=255)
    return m.resize(size, Image.LANCZOS)
# Mac's four simpler pictures (Dec 15, 2026; 1344 x 756) are enlarged so they stay sharp. The whole picture is kept; only the top and bottom lose a hair (2000 x 1125 to 2000 x 1116).
def clean(s):   # the belt's drawn bottle pokes up over the rail, past the moving belt: that bit of rail is painted straight across
    p = s.load()
    for y in range(496, 520):
        l, r = p[377, y], p[449, y]
        for x in range(378, 449): k = (x - 377) / 72; p[x, y] = tuple(round(l[c] * (1 - k) + r[c] * k) for c in range(3))
def big(name, w): s = Image.open(A + name).convert('RGB'); clean(s) if name == 'trash.jpg' else None; return s.resize((w, round(w * 9 / 16)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 45, 2))
trim = lambda im: im.crop((0, round(im.width * .0025), im.width, round(im.width * .5605)))
rec = big('recycling.jpg', 2000)
trim(big('recycling.jpg', 2800)).save(A + 'bg-recycle.jpg', quality=93)
trim(big('trash.jpg', 2600)).save(A + 'bg-trash.jpg', quality=93)   # the things drawn on its belt are under the game's moving belt
big('compost.jpg', 3600).save(A + 'bg-compost.jpg', quality=93)   # the whole picture: the job starts on all of it, then moves in to the box you fill

# the blue recycling sign, round
g = rec.crop((864, 318, 1136, 590)).convert('RGBA'); gm = Image.new('L', (1088, 1088), 0); ImageDraw.Draw(gm).ellipse((16, 16, 1072, 1072), fill=255); g.putalpha(gm.resize((272, 272), Image.LANCZOS)); g.save(A + 'sign.png')

s = Image.open('images/waste-recycling-source.webp').convert('RGB').crop((1000, 361, 1188, 549)); w = 480
s = crisp(s, w / 188, 4).resize((w, w)); lm = Image.new('L', (w * 2, w * 2), 0); ImageDraw.Draw(lm).ellipse((14, 14, w * 2 - 20, w * 2 - 20), fill=255)
s.putalpha(lm.resize((w, w), Image.LANCZOS)); s.resize((240, 240), Image.LANCZOS).save(A + 'logo.png'); print('done')
