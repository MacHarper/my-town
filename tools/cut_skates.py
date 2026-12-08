"""Cut the 9 skateboards from Mac's green sheet (dress-up/art/skate-sheet.webp) into items/sport-skate-<name>.webp.
Dec 7, 2026: the old cut had thin white lines around the boards. The green is taken off from the edges in, the edge fades
over the last pixels and any green glow on it is taken out. python3 tools/cut_skates.py"""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
SRC = 'dress-up/art/skate-sheet.webp'
NAMES = [['skull', 'space', 'flame'], ['sunset', 'checker', 'pizza'], ['tiedye', 'alien', 'camo']]
im = Image.open(SRC).convert('RGB'); W, H = im.size; BG = im.getpixel((5, 5))
px = im.load()
# how far each pixel is from the green
d = Image.new('L', im.size); dp = d.load()
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]; dp[x, y] = min(255, int(((r - BG[0]) ** 2 + (g - BG[1]) ** 2 + (b - BG[2]) ** 2) ** .5))
near = d.point(lambda v: 255 if v < 30 else 0)
m = near.copy(); ImageDraw.floodfill(m, (5, 5), 128)       # only green that touches the sheet's edge (the aliens' green stays)
bg = m.point(lambda v: 255 if v == 128 else 0)
fg = ImageChops.invert(bg)
# soft edge: inside the board stays solid; the last pixels fade by how green they are
core = fg.filter(ImageFilter.MinFilter(5))
soft = d.point(lambda v: max(0, min(255, (v - 15) * 255 // 55)))
a = ImageChops.lighter(core, ImageChops.multiply(soft, fg.filter(ImageFilter.MaxFilter(3))))
a = a.filter(ImageFilter.GaussianBlur(.6))
a = ImageChops.multiply(a, fg.filter(ImageFilter.MaxFilter(3)))
# take the green glow off the edge: green no brighter than the other two colors' top there
out = im.copy(); op = out.load(); cp = core.load(); ap = a.load()
for y in range(H):
    for x in range(W):
        if 0 < ap[x, y] < 235 and not cp[x, y]:   # only the see-through edge (the pizza board's green wheels stay)
            r, g, b = op[x, y]; op[x, y] = (r, min(g, max(r, b) + 10), b)
out = out.convert('RGBA'); out.putalpha(a)
# each board: its own patch of the sheet (3 columns, 3 rows on the left)
lab = a.point(lambda v: 255 if v > 40 else 0)
cols = [(250, 470), (470, 690), (690, 930)]; rows = [(30, 380), (380, 700), (700, 1040)]
for r, (y0, y1) in enumerate(rows):
    for c, (x0, x1) in enumerate(cols):
        # the board touching the middle of its patch (boards overlap the patch lines a little)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        seed = next((cx + k * dx, cy) for dx in range(0, 120, 2) for k in (1, -1) if lab.getpixel((cx + k * dx, cy)) == 255)
        one = lab.copy(); ImageDraw.floodfill(one, seed, 128); one = one.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(7))
        bb = one.getbbox(); keep = ImageChops.multiply(out.getchannel('A'), one)
        piece = out.copy(); piece.putalpha(keep); piece = piece.crop((bb[0] - 1, bb[1] - 1, bb[2] + 1, bb[3] + 1))
        piece = piece.resize((round(piece.width * 252 / piece.height), 252), Image.LANCZOS)
        f = f'items/sport-skate-{NAMES[r][c]}.webp'; piece.save(f, 'WEBP', quality=92, method=6); print(NAMES[r][c], piece.size)
