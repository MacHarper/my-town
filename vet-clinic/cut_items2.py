"""Cut Mac's new-angle Vet Clinic items (Dec 17, 2026, art/items-sheet-2.jpg) into art/<name>.webp, 360 wide like before.
White page off from the edges in; the cup's glass is see-through (alpha 170) and its handle hole clear. python3 vet-clinic/cut_items2.py"""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
im = Image.open('vet-clinic/art/items-sheet-2.jpg').convert('RGB')
BOX = {'bowl-water': (44, 120, 352, 308), 'bowl-food': (384, 120, 692, 308), 'cup': (716, 84, 976, 316), 'soap': (1028, 124, 1272, 288),
       'brush': (72, 480, 456, 636), 'towel': (864, 424, 1248, 660)}
for name, (x0, y0, x1, y1) in BOX.items():
    cell = im.crop((x0 - 14, y0 - 14, x1 + 14, y1 + 14)); w, h = cell.size
    m = cell.convert('L').point(lambda v: 255 if v > 247 else 0)
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        if m.getpixel(seed) == 255: ImageDraw.floodfill(m, seed, 128)
    if name == 'cup': ImageDraw.floodfill(m, (238, 120), 128)   # the hole inside the handle
    bg = m.point(lambda v: 255 if v == 128 else 0)
    fg = ImageChops.invert(bg).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    a = fg.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7))
    if name == 'cup':   # glass: pale see-through, the outline stays solid
        px = cell.load(); ap = a.load()
        for y in range(h):
            for x in range(w):
                r, g, b = px[x, y]
                if ap[x, y] > 200 and min(r, g, b) > 205: ap[x, y] = 170
    out = cell.convert('RGBA'); out.putalpha(a)
    bb = a.point(lambda v: 255 if v > 20 else 0).getbbox(); out = out.crop(bb)
    out = out.resize((360, round(360 * out.height / out.width)), Image.LANCZOS)
    out.save(f'vet-clinic/art/{name}.webp', 'WEBP', quality=92, method=6); print(name, out.size)
