"""Cut Mac's second cat toy sheet (Dec 17, 2026; 3 x 3) into items/cat-<id>.webp, like cut_dog_toys.py.
The eyes and the fish's mouth are filled with the color around them (no faces, Mac's rule). python3 tools/cut_cat_toys.py"""
import sys; sys.path.insert(0, 'tools'); from defringe_items import defringe
from PIL import Image, ImageDraw, ImageFilter, ImageChops
SRC = 'vet-clinic/art/cat-toys/cat-toys-sheet-2.jpg'
im = Image.open(SRC).convert('RGB'); W, H = im.size; T = [0, W // 3, 2 * W // 3, W]
NAMES = [['feather-wand', 'ball-tower', 'fish'], ['rope-mouse', 'spinner', 'balls'], ['tunnel', 'mouse', 'yarn-ball']]
# eyes and mouths to fill (cell picture boxes, then the darkness limit): only very dark pixels in the box go
FACE = {'fish': [((146, 371, 38), 256), ((55, 395, 105, 435), 140)],   # the fish's eye with its white ring, and its mouth
        'rope-mouse': [((179, 413, 17), 256), ((245, 442, 22), 256)],
        'mouse': [((131, 319, 17), 256), ((212, 343, 22), 256)]}
def unface(cell, boxes):
    px = cell.load(); m = Image.new('L', cell.size, 0); mp = m.load()
    for box, lim in boxes:
        if len(box) == 3:   # a circle: everything in it goes
            cx, cy, rad = box
            for y in range(cy - rad, cy + rad):
                for x in range(cx - rad, cx + rad):
                    if (x - cx) ** 2 + (y - cy) ** 2 < rad * rad: mp[x, y] = 255
            continue
        x0, y0, x1, y1 = box
        for y in range(max(0, y0), y1):
            for x in range(max(0, x0), x1):
                if sum(px[x, y]) / 3 < lim: mp[x, y] = 255
    m = m.filter(ImageFilter.MaxFilter(7))
    keep = ImageChops.invert(m); src = cell.copy()
    for r in (4, 8, 14, 22):   # fill from the outside in with the blurred color around
        blur = Image.composite(src, Image.new('RGB', cell.size), keep).filter(ImageFilter.GaussianBlur(r))
        wt = keep.filter(ImageFilter.GaussianBlur(r)).load(); bp = blur.load(); sp = src.load(); kp = keep.load()
        for y in range(cell.size[1]):
            for x in range(cell.size[0]):
                if mp[x, y] and wt[x, y] > 30 and not kp[x, y]:
                    sp[x, y] = tuple(min(255, v * 255 // wt[x, y]) for v in bp[x, y]); kp[x, y] = 255
    return src
for r in range(3):
    for c in range(3):
        name = NAMES[r][c]
        if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
        cell = im.crop((T[c], T[r], T[c + 1], T[r + 1])); w, h = cell.size
        if name in FACE: cell = unface(cell, FACE[name])
        m = cell.convert('L').point(lambda v: 255 if v > 246 else 0)
        for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
            if m.getpixel(seed) == 255: ImageDraw.floodfill(m, seed, 128)
        bg = m.point(lambda v: 255 if v == 128 else 0)
        fg = ImageChops.invert(bg).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
        a = fg.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
        out = cell.convert('RGBA'); out.putalpha(a)
        bb = a.point(lambda v: 255 if v > 20 else 0).getbbox(); out = out.crop((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6))
        out.thumbnail((320, 320), Image.LANCZOS)
        f = f'items/cat-{name}.webp'; out.save(f, 'WEBP', lossless=True); out = defringe(f)[0]
        out.save(f, 'WEBP', quality=92, method=6); print(name, out.size)
