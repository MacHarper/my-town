"""Cut Mac's new-angle Vet Clinic items (Dec 17, 2026, art/items-sheet-2.jpg) into art/<name>.webp, crisp and 900 wide (Mac, Dec 18, 2026: they looked blurry; the cup's handle was cut short).
The page comes off from the edges in, on a picture already made 4 times bigger, so every outline is one smooth line. The cup's glass is see-through and its handle hole clear.
python3 vet-clinic/cut_items2.py   prints each size: the cup's must match CUP in game-parts.txt"""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from crisp import sharp, bleed, smooth
from PIL import Image, ImageDraw, ImageFilter, ImageChops
im = Image.open('vet-clinic/art/items-sheet-2.jpg').convert('RGB'); K = 4
BOX = {'bowl-water': (34, 110, 362, 318), 'bowl-food': (374, 110, 702, 318), 'cup': (704, 72, 1000, 326), 'soap': (1014, 112, 1286, 300),
       'brush': (56, 466, 470, 650), 'towel': (850, 410, 1262, 674)}
for name, b in BOX.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    cell = im.crop(b); soft = cell.filter(ImageFilter.MedianFilter(3)).resize((cell.width * K, cell.height * K), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
    r, g, bl = soft.split(); low = ImageChops.darker(ImageChops.darker(r, g), bl); w, h = low.size
    page = low.point(lambda v: 255 if v >= (246 if name == 'cup' else 230) else 0)
    ImageDraw.floodfill(page, (2, 2), 128)
    if name == 'cup': ImageDraw.floodfill(page, (round((930 - b[0]) * K), round((200 - b[1]) * K)), 128)   # the hole inside the handle
    fg = page.point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
    for _ in range(3): fg = fg.filter(ImageFilter.MinFilter(3))   # a hair inside the white
    a = smooth(fg, 7 if name == 'cup' else 5, 128, 50); core = fg.filter(ImageFilter.MinFilter(5 if name == 'cup' else 9))
    rgb = bleed(sharp(cell, K, True), core, 5)
    if name == 'cup':   # glass: pale and see-through, the outline stays solid
        glass = low.point(lambda v: round(255 - 85 * max(0, min(1, (v - 190) / 34)))); a = ImageChops.multiply(a, glass)
    out = rgb.convert('RGBA'); out.putalpha(a); bb = a.point(lambda v: 255 if v > 20 else 0).getbbox(); out = out.crop(bb)
    out = out.resize((900, round(900 * out.height / out.width)), Image.LANCZOS)
    out.save(f'vet-clinic/art/{name}.webp', 'WEBP', quality=92, method=6); print(name, out.size, 'on the sheet', [round(b[i % 2] + bb[i] / K, 1) for i in range(4)])
