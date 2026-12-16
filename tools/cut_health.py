"""Cut Mac's health pictures (images/health/, magenta background, Dec 16, 2026) into items/health-1..9.webp and images/health/<meter|pin|trash|icon>.webp.
python3 tools/cut_health.py   prints each piece's box on the sheet"""
from PIL import Image, ImageFilter
M = (255, 0, 255)
def cut(path):   # clean edges: each edge pixel takes the color of the nearest solid pixel and only its see-through amount from the magenta
    im = Image.open(path).convert('RGB'); w, h = im.size; px = list(im.getdata())
    solid = Image.new('L', im.size); solid.putdata([255 if sum((c - m) ** 2 for c, m in zip(p, M)) > 150 ** 2 else 0 for p in px])
    core = list(solid.filter(ImageFilter.MinFilter(7)).getdata()); near = list(solid.filter(ImageFilter.MaxFilter(5)).getdata())
    ring = sorted(((x, y) for x in range(-6, 7) for y in range(-6, 7)), key=lambda q: q[0] ** 2 + q[1] ** 2); out = []
    for i, p in enumerate(px):
        if core[i]: out.append(p + (255,)); continue
        if not near[i]: out.append((0, 0, 0, 0)); continue
        x, y = i % w, i // w
        f = next((px[(y + dy) * w + x + dx] for dx, dy in ring if 0 <= x + dx < w and 0 <= y + dy < h and core[(y + dy) * w + x + dx]), None)
        if not f: out.append(p + (255 if solid.getpixel((x, y)) else 0,)); continue
        d = [f[k] - M[k] for k in range(3)]; al = sum((p[k] - M[k]) * d[k] for k in range(3)) / max(1, sum(v * v for v in d))
        out.append(f + (round(255 * min(1, al)) if al > .06 else 0,))
    r = Image.new('RGBA', im.size); r.putdata(out); return r
def piece(im, box, out, size):
    c = im.crop(box); b = c.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox(); c = c.crop(b)
    print(out, (box[0] + b[0], box[1] + b[1], box[0] + b[2], box[1] + b[3])); c.thumbnail((size, size), Image.LANCZOS); c.save(out, quality=92, method=6)
im = cut('images/health/badges.jpg'); t = im.width // 3
for i in range(9): piece(im, (i % 3 * t, i // 3 * t, (i % 3 + 1) * t, (i // 3 + 1) * t), f'items/health-{i + 1}.webp', 290)
im = cut('images/health/meter-sheet.jpg'); h = im.width // 2
for i, k in enumerate(('meter', 'pin', 'trash', 'icon')): piece(im, (i % 2 * h, i // 2 * h, (i % 2 + 1) * h, (i // 2 + 1) * h), f'images/health/{k}.webp', 430 if k == 'meter' else 326 if k == 'pin' else 200)
