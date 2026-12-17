"""Cut a building picture off its plain background (Mac, Dec 4, 2026: the Rec Center came on teal, not magenta).
python3 tools/cut_building.py <source> <out png> <bg: teal|magenta|white|teal2|pink|blue|blue2>  ->  800 px wide, the ground shadow gone (the map draws its own)"""
import sys
from PIL import Image, ImageFilter, ImageChops, ImageDraw
src, out, kind = sys.argv[1:4]
im = Image.open(src).convert('RGB'); w, h = im.size; px = im.load()
if kind == 'teal': bg = lambda p: p[0] < 70 and p[1] > 95 and p[2] > 110 and p[1] - p[0] > 60 and -10 < p[2] - p[1] < 60   # the teal and its darker shadow
elif kind == 'teal2': bg = lambda p: p[0] < 70 and p[1] > 95 and p[2] - p[1] > 12 and p[1] - p[0] > 60   # a teal building on teal: only the bluer page goes
elif kind == 'blue2': bg = lambda p: p[0] < 75 and p[1] > 85 and p[2] - p[1] > 12 and p[1] - p[0] > 55   # the restaurant's second picture: a deeper blue page and its shadows (Mac, Dec 17, 2026)
elif kind == 'pink': bg = lambda p: p[0] > 170 and p[1] < 85 and 85 < p[2] < 175 and p[0] - p[2] > 60
elif kind == 'blue': bg = lambda p: abs(p[0] - 41) < 34 and abs(p[1] - 164) < 26 and abs(p[2] - 231) < 26   # the restaurant's bright blue page (Mac, Dec 17, 2026)
elif kind == 'white': bg = lambda p: min(p) > 243
else: bg = lambda p: p[0] > 150 and p[2] > 150 and p[1] < 110
m = Image.new('L', (w, h), 255); mp = m.load(); st = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
while st:
    x, y = st.pop()
    if not (0 <= x < w and 0 <= y < h) or mp[x, y] == 0 or not bg(px[x, y]): continue
    mp[x, y] = 0; st += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
if kind in ('teal2', 'pink', 'blue', 'blue2'):   # page showing through a carport or an arch: pieces big enough to be a gap go too
    for sx in range(0, w, 3):
        for sy in range(0, h, 3):
            if mp[sx, sy] != 255 or not bg(px[sx, sy]): continue
            st = [(sx, sy)]; got = []; mp[sx, sy] = 1
            while st:
                x, y = st.pop(); got.append((x, y))
                for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= a < w and 0 <= b < h and mp[a, b] == 255 and bg(px[a, b]): mp[a, b] = 1; st.append((a, b))
            v = 0 if len(got) > 250 else 254
            for g in got: mp[g] = v
    m = m.point(lambda v: 255 if v > 1 else 0)
m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # crumbs
a = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))   # trim the teal fringe, soft edge
if kind in ('pink', 'blue', 'blue2'):   # the last bits of pink along the edge take the building's own color just inside (Mac, Dec 15, 2026)
    core = m.filter(ImageFilter.MinFilter(11 if kind == 'pink' else 7))
    blk = Image.composite(im, Image.new('RGB', (w, h)), core).filter(ImageFilter.GaussianBlur(5)).load(); wt = core.filter(ImageFilter.GaussianBlur(5)).load(); cp = core.load()
    for y in range(h):
        for x in range(w):
            if cp[x, y] == 0 and m.getpixel((x, y)) and wt[x, y] > 8:
                r, g, b = px[x, y]
                if (kind in ('blue', 'blue2') and b - r > 40 and b > 70) or (kind == 'pink' and r - g > 50 and b - g > 14 and b > 60): px[x, y] = tuple(min(255, v * 255 // wt[x, y]) for v in blk[x, y])
o = im.convert('RGBA'); o.putalpha(a)
if len(sys.argv) > 4:   # a see-through fence: in this box (x0,y0,x1,y1) the white page between the wires turns clear, the gray wires stay
    x0, y0, x1, y1 = map(int, sys.argv[4].split(',')); op = o.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, al = op[x, y]
            if al and max(r, g, b) - min(r, g, b) < 26 and min(r, g, b) > 130:
                k = min(1, (255 - min(r, g, b)) / 130); op[x, y] = (110, 120, 132, round(al * k))
o = o.crop(a.getbbox())
o = o.resize((800, round(800 * o.height / o.width)), Image.LANCZOS); o.save(out); print(out, o.size)
