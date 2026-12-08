"""Cut the five toolbar icons from Mac's green-screen sheet (images/toolbar-icons-green.webp, Dec 7, 2026).
python3 tools/cut_toolbar_icons.py <out folder>   -> icon-trophy/town/badge/bag/card.png, 256 px, see-through around"""
import sys
from PIL import Image, ImageDraw, ImageFilter
im = Image.open('images/toolbar-icons-green.webp').convert('RGB')
BG = (48, 201, 76)
B = {'trophy': (720, 112, 1088, 592), 'town': (1280, 136, 1832, 568), 'badge': (1128, 488, 1376, 1040), 'bag': (72, 496, 552, 1008), 'card': (624, 648, 1016, 912)}
dist = lambda p: sum((p[i] - BG[i]) ** 2 for i in range(3)) ** .5
for k, b in B.items():
    c = im.crop(b); w, h = c.size
    key = Image.frombytes('L', c.size, bytes(255 if dist(p) < 90 else 0 for p in c.getdata()))   # green screen
    pad = Image.new('L', (w + 2, h + 2), 255); pad.paste(key, (1, 1)); ImageDraw.floodfill(pad, (0, 0), 128)
    outside = pad.crop((1, 1, w + 1, h + 1)).point(lambda v: 255 if v == 128 else 0)   # only green joined to the edge
    holes = Image.frombytes('L', c.size, bytes(255 if dist(p) < 30 else 0 for p in c.getdata()))   # pure green inside handles and the lanyard (not the town's bushes)
    outside = Image.composite(holes, outside, holes)
    if k == 'town': ImageDraw.Draw(outside).rectangle([0, 500 - b[1], 1335 - b[0], h], fill=255)   # the badge's lanyard pokes into this box
    a = outside.point(lambda v: 255 - v).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    px = c.load(); al = a.load()
    for y in range(h):   # take the green glow off the edge pixels
        for x in range(w):
            if 0 < al[x, y] < 255 or (al[x, y] == 255 and outside.getpixel((min(x + 2, w - 1), y)) or al[x, y] == 255 and outside.getpixel((max(x - 2, 0), y))):
                r, g, bb = px[x, y]; px[x, y] = (r, min(g, max(r, bb) + 10), bb)
    t = c.convert('RGBA'); t.putalpha(a); t = t.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
    s = 256 / max(t.size); t = t.resize((round(t.width * s), round(t.height * s)), Image.LANCZOS)
    sq = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); sq.paste(t, ((256 - t.width) // 2, (256 - t.height) // 2)); sq.save(f'{sys.argv[1]}/icon-{k}.png'); print(k, t.size)
