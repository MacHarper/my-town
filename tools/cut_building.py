"""Cut a building picture off its plain background (Mac, Dec 4, 2026: the Rec Center came on teal, not magenta).
python3 tools/cut_building.py <source> <out png> <bg: teal|magenta>  ->  800 px wide, the ground shadow gone (the map draws its own)"""
import sys
from PIL import Image, ImageFilter, ImageChops, ImageDraw
src, out, kind = sys.argv[1:4]
im = Image.open(src).convert('RGB'); w, h = im.size; px = im.load()
if kind == 'teal': bg = lambda p: p[0] < 70 and p[1] > 95 and p[2] > 110 and p[1] - p[0] > 60 and -10 < p[2] - p[1] < 60   # the teal and its darker shadow
else: bg = lambda p: p[0] > 150 and p[2] > 150 and p[1] < 110
m = Image.new('L', (w, h), 255); mp = m.load(); st = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
while st:
    x, y = st.pop()
    if not (0 <= x < w and 0 <= y < h) or mp[x, y] == 0 or not bg(px[x, y]): continue
    mp[x, y] = 0; st += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # crumbs
a = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))   # trim the teal fringe, soft edge
o = im.convert('RGBA'); o.putalpha(a); o = o.crop(a.getbbox())
o = o.resize((800, round(800 * o.height / o.width)), Image.LANCZOS); o.save(out); print(out, o.size)
