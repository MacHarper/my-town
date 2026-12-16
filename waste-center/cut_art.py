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
room, rec = Image.open(A + 'room.jpg').convert('RGB'), Image.open(A + 'recycling.jpg').convert('RGB')
rec.crop((0, 5, 2000, 1121)).save(A + 'bg-recycle.jpg', quality=92)

# the trash station (Mac's picture art/trash.jpg, Dec 15, 2026): the things drawn on the belt are painted out, because the game's own things ride there
t = Image.open(A + 'trash.jpg').convert('RGB'); T0 = t.copy(); src, px = T0.load(), t.load()
def avg(x, y): return [sum(src[x + i, y][c] for i in (-1, 0, 1)) / 3 for c in range(3)]
def rows(x0, x1, y0, y1, ok=lambda x, y: True, right=True):   # each row runs from the color at its left to the color at its right
    for y in range(y0, y1):
        l, r = avg(x0 - 3, y), avg(x1 + 3 if right else x0 - 3, y)
        for x in range(x0, x1):
            if ok(x, y): k = (x - x0) / (x1 - x0); px[x, y] = tuple(round(l[c] * (1 - k) + r[c] * k) for c in range(3))
def flat(x0, x1, y0, y1):   # plain belt, shaded like the belt on both sides
    med = lambda x: [sorted(src[i, y][c] for i in range(x - 4, x + 5) for y in range(y0, y1))[int((y1 - y0) * 9 * .6)] for c in range(3)]; l, r = med(x0 - 6), med(x1 + 6)
    for y in range(y0, y1):
        for x in range(x0, x1): k = (x - x0) / (x1 - x0); px[x, y] = tuple(round(l[c] * (1 - k) + r[c] * k) for c in range(3))
def seams(box, lines):   # the belt's lines again, only inside the painted part
    S = 4; w, h = box[2] - box[0], box[3] - box[1]; m = Image.new('L', (w * S, h * S), 0); d = ImageDraw.Draw(m)
    for (xa, ya), (xb, yb) in lines: d.line([((xa - box[0]) * S, (ya - box[1]) * S), ((xb - box[0]) * S, (yb - box[1]) * S)], fill=235, width=6)
    t.paste((47, 46, 52), (box[0], box[1], box[2], box[3]), m.resize((w, h), Image.LANCZOS))
flat(192, 297, 788, 862); seams((192, 788, 297, 862), [((197, 797), (410, 815)), ((180, 829), (410, 818)), ((180, 863), (410, 820))])
flat(534, 645, 827, 885); seams((534, 827, 645, 885), [((548, 822), (487, 890)), ((647, 822), (602, 889))])
rows(564, 665, 744, 770); flat(564, 665, 770, 800); seams((564, 770, 665, 800), [((611, 767), (563, 806)), ((681, 767), (658, 806))])
below = lambda x, y: y > 643.3 + (x - 1299) * .39 + 2
rows(1250, 1340, 638, 680, lambda x, y: y > 643.3 + (x - 1299) * .39 - 3, right=False); rows(1334, 1394, 672, 712, below, right=False)
t = t.crop((0, 5, 2000, 1121)); sg = rec.crop((864, 318, 1136, 590)).resize((116, 116), Image.LANCZOS); sm = Image.new('L', (464, 464), 0); ImageDraw.Draw(sm).ellipse((10, 10, 452, 452), fill=255)
t.paste(sg, (332, 1046), sm.resize((116, 116), Image.LANCZOS)); t.save(A + 'bg-trash.jpg', quality=92)   # the green bin gets the recycling sign

# the compost station (Mac's picture art/compost.jpg, Dec 15, 2026), closer on the middle box, the one you fill: x = (picture x - 487) * 1.9, y = (picture y - 390) * 1.9
Image.open(A + 'compost.jpg').convert('RGB').crop((487, 390, 1540, 978)).resize((2000, 1116), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 90, 2)).save(A + 'bg-compost.jpg', quality=92)

# the blue recycling sign, round
g = rec.crop((864, 318, 1136, 590)).convert('RGBA'); gm = Image.new('L', (1088, 1088), 0); ImageDraw.Draw(gm).ellipse((16, 16, 1072, 1072), fill=255); g.putalpha(gm.resize((272, 272), Image.LANCZOS)); g.save(A + 'sign.png')

s = Image.open('images/waste-recycling-source.webp').convert('RGB').crop((1000, 361, 1188, 549)); w = 480
s = crisp(s, w / 188, 4).resize((w, w)); lm = Image.new('L', (w * 2, w * 2), 0); ImageDraw.Draw(lm).ellipse((14, 14, w * 2 - 20, w * 2 - 20), fill=255)
s.putalpha(lm.resize((w, w), Image.LANCZOS)); s.resize((240, 240), Image.LANCZOS).save(A + 'logo.png'); print('done')
