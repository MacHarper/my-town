"""Cut Mac's trophy sheet into items/trophy-<id>.webp. Dec 7, 2026: sheet 2 (new angle, no plaque, no shadow; 3 x 3).
White background taken off from the edges in, and the white mixed into the edge taken out. python3 tools/cut_trophies.py"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
SRC = 'play-center-art/trophies/trophies-sheet-3.jpg'   # Mac's head-on versions (Dec 15, 2026)
COLS, ROWS = [(0, 620), (620, 1330), (1330, 2000)], [(0, 670), (670, 1340), (1340, 2000)]
NAMES = [['bb1', 'bb2', 'bb3'], ['sc1', 'sc2', 'sc3'], ['tt1', 'tt2', 'ah2']]
im = Image.open(SRC).convert('RGB')
SHEET_B, B = 'play-center-art/trophies/trophies-sheet-3b.jpg', {'ah1': (0, 690), 'vt2': (690, 1305), 'vt1': (1305, 2000)}   # the mallet, pets and bone, head on (Dec 15, 2026)
BALLS = {'sc1': (349, 1061 - 670, 101), 'sc2': (1004 - 620, 903 - 670, 67), 'sc3': (1634 - 1330, 803 - 670, 95)}   # soccer balls: middle and radius in their cell
ONLY = sys.argv[1:]   # python3 tools/cut_trophies.py ah1 vt1: cut only these
jobs = [(NAMES[r][c], im.crop((x0, y0, x1, y1))) for r, (y0, y1) in enumerate(ROWS) for c, (x0, x1) in enumerate(COLS)]
sb = Image.open(SHEET_B).convert('RGB'); jobs += [(k, sb.crop((x0, 0, x1, sb.height))) for k, (x0, x1) in B.items()]
for name, cell in jobs:
        if ONLY and name not in ONLY: continue
        w, h = cell.size
        # paper = every channel near white. Paper reached from the page edge goes, and so do shut-in gaps (nets, between pillars, under the hockey table)
        den = cell.filter(ImageFilter.MedianFilter(3)); c = den.split()
        lo = ImageChops.darker(ImageChops.darker(c[0], c[1]), c[2]).point(lambda v: 255 if v > 228 else 0)
        if name in BALLS: bx, by, br = BALLS[name]; ImageDraw.Draw(lo).ellipse((bx - br, by - br, bx + br, by + br), fill=0)   # a soccer ball's white is not paper
        pad = Image.new('L', (w + 2, h + 2), 255); pad.paste(lo, (1, 1)); ImageDraw.floodfill(pad, (0, 0), 50); px = pad.load()
        top = 0 if name != 'ah2' else 1655 - 1340   # the hockey table's white top stays
        for y in range(1, h):
            for x in range(1, w):
                if px[x, y] == 255 and y > top:
                    ImageDraw.floodfill(pad, (x, y), 100); big = pad.histogram()[100] >= (150 if name == 'vt2' else 14)   # the shine in the pets' eyes stays
                    ImageDraw.floodfill(pad, (x, y), 50 if big else 0)
        bg = pad.point(lambda v: 255 if v == 50 else 0).crop((1, 1, w + 1, h + 1))
        fg = ImageChops.invert(bg); near = bg.filter(ImageFilter.MaxFilter(9)).load(); core = fg.filter(ImageFilter.MinFilter(11)); cp = core.load()
        # the edge: each pixel there is the true color just inside, mixed with paper. Work out how much is paper and take it out (smooth edge, no white, no smear)
        soft = fg.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)).load(); bp = bg.load()
        dp = den.load(); al = Image.new('L', (w, h)); ap = al.load(); out = cell.convert('RGBA'); op = out.load()
        for y in range(h):
            for x in range(w):
                if bp[x, y]: continue
                if not near[x, y]: ap[x, y] = 255; continue
                p = dp[x, y]; best = None
                for R in (5, 7):   # the nearest inside color; on thin parts (a net string) the darkest color close by
                    for dy in range(-R, R + 1):
                        for dx in range(-R, R + 1):
                            u, v = x + dx, y + dy
                            if 0 <= u < w and 0 <= v < h and cp[u, v]:
                                d = dx * dx + dy * dy
                                if best is None or d < best[0]: best = (d, dp[u, v])
                    if best: break
                F = best[1] if best else min((dp[min(w - 1, max(0, x + i)), min(h - 1, max(0, y + j))] for i in range(-3, 4) for j in range(-3, 4)), key=sum)
                q = [255 - v for v in F]; n = sum(v * v for v in q)
                if min(F) > 205 or n < 2500: ap[x, y] = soft[x, y]; continue   # a ball's white
                k = max(0, min(1, sum((255 - p[i]) * q[i] for i in range(3)) / n))
                ap[x, y] = round(255 * k)
                if 0 < k < 1: op[x, y] = tuple(max(0, min(255, round(255 - (255 - p[i]) / k))) if k > .6 else F[i] for i in range(3)) + (255,)
        a = al; out.putalpha(a)
        bb = a.point(lambda v: 255 if v > 20 else 0).getbbox(); out = out.crop((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6))
        out.thumbnail((420, 420), Image.LANCZOS)
        f = f'items/trophy-{name}.webp'; out.save(f, 'WEBP', quality=92, method=6); print(name, out.size)
