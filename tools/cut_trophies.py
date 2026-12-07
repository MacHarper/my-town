"""Cut Mac's trophy sheet (play-center-art/trophies/trophies-sheet-1.jpg, 3 x 3, Dec 6, 2026) into items/trophy-<id>.webp.
White background taken off from the edges in; the soft shadow under each base stays (nothing floats). python3 tools/cut_trophies.py"""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
SRC = 'play-center-art/trophies/trophies-sheet-1.jpg'
COLS, ROWS = [(0, 640), (640, 1330), (1330, 2000)], [(0, 690), (690, 1345), (1345, 2000)]
NAMES = [['bb1', 'bb2', 'bb3'], ['sc1', 'sc2', 'sc3'], ['tt1', 'tt2', 'ah2']]
im = Image.open(SRC).convert('RGB')
SINGLES = {'ah1': 'play-center-art/trophies/trophy-ah1.jpg'}   # one trophy to a picture (Mac, Dec 6, 2026)
jobs = [(NAMES[r][c], im.crop((x0, y0, x1, y1))) for r, (y0, y1) in enumerate(ROWS) for c, (x0, x1) in enumerate(COLS)]
jobs += [(k, Image.open(f).convert('RGB')) for k, f in SINGLES.items()]
for name, cell in jobs:
        w, h = cell.size
        # how white each pixel is: near-white touching the edge is background
        lo = cell.convert('L').point(lambda v: 255 if v > 250 else 0)   # only paper white: the balls' warm white stays
        m = lo.copy()
        for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1)]:
            if m.getpixel(seed) == 255: ImageDraw.floodfill(m, seed, 128)
        bg = m.point(lambda v: 255 if v == 128 else 0)
        fg = ImageChops.invert(bg).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))   # closes the shine on a ball's edge
        a = fg.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
        out = cell.convert('RGBA'); out.putalpha(a)
        bb = a.point(lambda v: 255 if v > 20 else 0).getbbox(); out = out.crop((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6))
        out.thumbnail((420, 420), Image.LANCZOS)
        out.save(f'items/trophy-{name}.webp', 'WEBP', quality=92, method=6); print(name, out.size)
