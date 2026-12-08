"""Cut Mac's dog toy sheet (Dec 7, 2026; 3 x 3, the squirrel is left out) into items/dog-<id>.webp.
White background taken off from the edges in (the ring's middle too), then the white edge is darkened. python3 tools/cut_dog_toys.py"""
import sys; sys.path.insert(0, 'tools'); from defringe_items import defringe
from PIL import Image, ImageDraw, ImageFilter, ImageChops
SRC = 'vet-clinic/art/dog-toys/dog-toys-sheet.jpg'
im = Image.open(SRC).convert('RGB'); W, H = im.size; T = [0, W // 3, 2 * W // 3, W]
NAMES = [['bone', 'treat-toy', 'tennis-ball'], ['rope', 'hedgehog', 'disc'], [None, 'ring', 'dumbbell']]
for r in range(3):
    for c in range(3):
        name = NAMES[r][c]
        if not name: continue
        cell = im.crop((T[c], T[r], T[c + 1], T[r + 1])); w, h = cell.size
        m = cell.convert('L').point(lambda v: 255 if v > 244 else 0)
        for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
            if m.getpixel(seed) == 255: ImageDraw.floodfill(m, seed, 128)
        if name == 'ring':   # the hole in the middle
            ImageDraw.floodfill(m, next((x, h // 2 - 33) for x in range(w // 2 - 40, w // 2 + 40) if m.getpixel((x, h // 2 - 33)) == 255), 128)
        bg = m.point(lambda v: 255 if v == 128 else 0)
        fg = ImageChops.invert(bg).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
        a = fg.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
        out = cell.convert('RGBA'); out.putalpha(a)
        bb = a.point(lambda v: 255 if v > 20 else 0).getbbox(); out = out.crop((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6))
        out.thumbnail((320, 320), Image.LANCZOS)
        f = f'items/dog-{name}.webp'; out.save(f, 'WEBP', lossless=True); out = defringe(f)[0]
        out.save(f, 'WEBP', quality=92, method=6); print(name, out.size)
