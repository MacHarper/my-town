"""Cut Mac's trophy sheet into items/trophy-<id>.webp. Dec 7, 2026: sheet 2 (new angle, no plaque, no shadow; 3 x 3).
White background taken off from the edges in, then the white edge is darkened (tools/defringe_items.py). python3 tools/cut_trophies.py"""
import sys; sys.path.insert(0, 'tools'); from defringe_items import defringe
from PIL import Image, ImageDraw, ImageFilter, ImageChops
SRC = 'play-center-art/trophies/trophies-sheet-2.jpg'
COLS, ROWS = [(0, 620), (620, 1330), (1330, 2000)], [(0, 700), (700, 1340), (1340, 2000)]
NAMES = [['bb1', 'bb2', 'bb3'], ['sc1', 'sc2', 'sc3'], ['tt1', 'tt2', 'ah2']]
im = Image.open(SRC).convert('RGB')
SINGLES = {'ah1': 'play-center-art/trophies/trophy-ah1-mallet.jpg', 'vt1': 'vet-clinic/art/trophies/trophy-vt1-bone.jpg', 'vt2': 'vet-clinic/art/trophies/trophy-vt2-pets.jpg'}   # Mac's single pictures (Dec 7, 2026)
ONLY = sys.argv[1:]   # python3 tools/cut_trophies.py ah1 vt1: cut only these
jobs = [(NAMES[r][c], im.crop((x0, y0, x1, y1))) for r, (y0, y1) in enumerate(ROWS) for c, (x0, x1) in enumerate(COLS)]
jobs += [(k, Image.open(f).convert('RGB')) for k, f in SINGLES.items()]
for name, cell in jobs:
        if ONLY and name not in ONLY: continue
        w, h = cell.size
        # how white each pixel is: near-white touching the edge is background
        lo = cell.convert('L').point(lambda v: 255 if v > 244 else 0)   # only paper white: the balls' warm white stays
        m = lo.copy()
        for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1)]:
            if m.getpixel(seed) == 255: ImageDraw.floodfill(m, seed, 128)
        bg = m.point(lambda v: 255 if v == 128 else 0)
        fg = ImageChops.invert(bg).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))   # closes the shine on a ball's edge
        # paper white shut inside a trophy (goal net, between pillars) is background too; the balls' white is grayer (<= 242)
        pw = cell.point(lambda v: 255 if v > 248 else 0).split(); pw = ImageChops.multiply(ImageChops.multiply(pw[0], pw[1]), pw[2])
        pw = ImageChops.multiply(pw, fg) if name != 'ah2' else Image.new('L', cell.size); px = pw.load()   # the hockey table's top is white
        for y in range(0, h, 2):
            for x in range(0, w, 2):
                if px[x, y] == 255:
                    ImageDraw.floodfill(pw, (x, y), 100); big = pw.histogram()[100] >= 40
                    ImageDraw.floodfill(pw, (x, y), 50 if big else 0)
        holes = pw.point(lambda v: 255 if v == 50 else 0).filter(ImageFilter.MaxFilter(3))
        fg = ImageChops.subtract(fg, holes)
        a = fg.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
        out = cell.convert('RGBA'); out.putalpha(a)
        bb = a.point(lambda v: 255 if v > 20 else 0).getbbox(); out = out.crop((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6))
        out.thumbnail((420, 420), Image.LANCZOS)
        f = f'items/trophy-{name}.webp'; out.save(f, 'WEBP', lossless=True); out = defringe(f)[0]
        out.save(f, 'WEBP', quality=92, method=6); print(name, out.size)
