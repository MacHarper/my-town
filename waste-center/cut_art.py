"""Waste and Recycling Center pictures (Mac, Dec 15, 2026). python3 waste-center/cut_art.py   (run from the My Game folder)
From Mac's room (art/room.jpg) and recycling picture (art/recycling.jpg): the three close-ups (bg-*.jpg), the blue bin on the conveyor's right side, the sign,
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

t = crisp(room.crop((640, 590, 1370, 997)), 2000 / 730).resize((2000, 1116))
# the blue recycling bin: the front trash bin, flipped and turned blue, with the recycling sign; it stands over the small bin at the right
BIN = [(470, 690), (518, 611), (773, 611), (768, 690), (757, 716), (748, 938), (769, 945), (768, 1018), (742, 1026), (726, 1060), (704, 1074), (530, 1074), (512, 1056), (490, 722), (472, 716)]
b = t.crop((460, 600, 780, 1080)); m = poly((320, 480), [(x - 460, y - 600) for x, y in BIN]); px = b.load()
for y in range(480):
    for x in range(320):
        r, g, bl = px[x, y]; h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, bl / 255)
        if s > .12: px[x, y] = tuple(round(c * 255) for c in colorsys.hsv_to_rgb(.588, min(.78, s * 1.1 + .1), min(1, v * 1.5)))
b = b.transpose(Image.FLIP_LEFT_RIGHT); m = m.transpose(Image.FLIP_LEFT_RIGHT)
sg = rec.crop((864, 318, 1136, 590)).resize((148, 148), Image.LANCZOS); sm = Image.new('L', (592, 592), 0); ImageDraw.Draw(sm).ellipse((10, 10, 582, 582), fill=255); sm = sm.resize((148, 148), Image.LANCZOS)
b.paste(sg, (320 - 153 - 74, 260 - 74), sm)
sh = Image.new('L', t.size, 0); ImageDraw.Draw(sh).ellipse((1225, 1030, 1570, 1092), fill=80); t.paste((196, 118, 60), mask=sh.filter(ImageFilter.GaussianBlur(5)))
t.paste(b, (1212, 600), m); t.save(A + 'bg-trash.jpg', quality=90)

crisp(room.crop((1130, 590, 1690, 902)), 2000 / 560, 5).resize((2000, 1116)).save(A + 'bg-compost.jpg', quality=90)

# the blue recycling sign, round
g = rec.crop((864, 318, 1136, 590)).convert('RGBA'); gm = Image.new('L', (1088, 1088), 0); ImageDraw.Draw(gm).ellipse((16, 16, 1072, 1072), fill=255); g.putalpha(gm.resize((272, 272), Image.LANCZOS)); g.save(A + 'sign.png')

s = Image.open('images/waste-recycling-source.webp').convert('RGB').crop((1000, 361, 1188, 549)); w = 480
s = crisp(s, w / 188, 4).resize((w, w)); lm = Image.new('L', (w * 2, w * 2), 0); ImageDraw.Draw(lm).ellipse((14, 14, w * 2 - 20, w * 2 - 20), fill=255)
s.putalpha(lm.resize((w, w), Image.LANCZOS)); s.resize((240, 240), Image.LANCZOS).save(A + 'logo.png'); print('done')

# paint floor over the wheelbarrow's left handle, which stuck out beside the big compost box (each row takes the color just left of it)
c = Image.open(A + 'bg-compost.jpg').convert('RGB'); p = c.load()
for y in range(660, 848):
    s = [p[x, yy] for x in range(492, 506) for yy in (y - 1, y, y + 1)]; f = [sum(v[i] for v in s) / len(s) for i in range(3)]
    for x in range(506, 672):
        k = min(1, (x - 505) / 14); p[x, y] = tuple(round(p[x, y][i] * (1 - k) + f[i] * k) for i in range(3))
c.save(A + 'bg-compost.jpg', quality=93)
