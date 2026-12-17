"""The pans seen from the counter's angle (Mac's sheet, Dec 16, 2026): empty, raw and baked, cut at double size with clean edges.
python3 community-cafe/tools/counter_pans.py   then counter_singles.py"""
import os, sys
from collections import deque
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(__file__)); from cut_sheet import background, runs
A = 'community-cafe/art/'; IT = A + 'items/'
PANS = ['cupcake-tin', 'cookie-tray', 'muffin-tin', 'brownie-pan', 'roll-pan', 'cake-pan']
def clean(c, m, pale):
    """the edge pixels take the color just inside them, so no white or gray line shows around the pan"""
    if pale:   # the pale rims blend into the white: every row is filled side to side, then the outline is evened out
        b = m.load()
        for y in range(m.height):
            xs = [x for x in range(m.width) if b[x, y]]
            if xs: ImageDraw.Draw(m).line([(xs[0], y), (xs[-1], y)], fill=255)
        m = m.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(8)).point(lambda v: 255 if v > 128 else 0)
    m = m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 128 else 0)
    core = m.filter(ImageFilter.MinFilter(9)); out = c.copy(); o, k = out.load(), core.load(); W, H = c.size
    seen = bytearray(W * H); q = deque()
    for y in range(H):
        for x in range(W):
            if k[x, y]: seen[y * W + x] = 1; q.append((x, y))
    while q:
        x, y = q.popleft()
        for X, Y in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= X < W and 0 <= Y < H and not seen[Y * W + X]: seen[Y * W + X] = 1; o[X, Y] = o[x, y]; q.append((X, Y))
    out.putalpha(m.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.9)))
    return out.crop(out.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
def sheet(white=240):
    im = Image.open(A + 'sheet-b4-pans-2026-12-16.jpg').convert('RGB'); im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS); W, H = im.size
    fg = ImageChops.invert(background(im, white)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)); px = fg.load(); out = {}
    bands = [r for r in runs([1 if sum(1 for x in range(0, W, 2) if px[x, y]) > 2 else 0 for y in range(H)], 24) if r[1] - r[0] > 40]; assert len(bands) == 3, bands
    for s, (a, b) in zip(('empty', 'raw', 'baked'), bands):
        cols = [c for c in runs([1 if sum(1 for y in range(a, b, 2) if px[x, y]) > 2 else 0 for x in range(W)], 12) if c[1] - c[0] > 40]; assert len(cols) == 6, cols
        for p, (l, r) in zip(PANS, cols): box = (l - 10, a - 10, r + 10, b + 10); out[p, s] = clean(im.crop(box), fg.crop(box), p in ('cookie-tray', 'cake-pan'))
    return out
if __name__ == '__main__':
    P, T = sheet(243), sheet(218)   # the pale pans keep their rims; the darker ones lose every bit of white
    for k in P:
        if k[0] not in ('cookie-tray', 'cake-pan'): P[k] = T[k]
    # the same pan in all three states: the empty ones as tall as the full ones
    for p in ('cookie-tray', 'roll-pan'): P[p, 'empty'] = P[p, 'empty'].resize(P[p, 'raw'].size, Image.LANCZOS)
    # Mac's second sheet: the empty cupcake tin with 9 cups and the tray with 9 doughs, set to the same angle as the other states
    im = Image.open(A + 'sheet-b5-pans-2026-12-16.jpg').convert('RGB'); h = im.width // 2
    for k, box, white, like in ((('cupcake-tin', 'empty'), (0, 0, h, im.height), 218, ('cupcake-tin', 'raw')), (('cookie-tray', 'raw'), (h, 0, im.width, im.height), 243, ('cookie-tray', 'baked'))):
        c = im.crop(box); m = ImageChops.invert(background(c, white)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)); P[k] = clean(c, m, k[0] == 'cookie-tray').resize(P[like].size, Image.LANCZOS)
    P['cookie-tray', 'empty'] = P['cookie-tray', 'empty'].resize(P['cookie-tray', 'baked'].size, Image.LANCZOS)
    for (p, s), im in P.items(): im.save(f'{IT}{p}-{s}.png'); print(p, s, im.size, end='; ')
