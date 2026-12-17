"""The cafe's finished foods on plates (Mac's sheet, Dec 16, 2026): items/food-*.webp and the Eat at the cafe button picture (the brownie, art/eat-plate.png).
python3 community-cafe/tools/eat_food.py   (the older drawn toppings are in tools/old versions)"""
from PIL import Image, ImageDraw, ImageFilter
A = 'community-cafe/art/'
im = Image.open(A + 'eat/foods-on-plates-2026-12-16.jpg').convert('RGB'); W, H = im.size
NAMES = ['cake', 'cupcake', 'muffin', 'cookie', 'brownie', 'roll']
PLATE = {'cake': 170, 'cupcake': 228, 'muffin': 215, 'cookie': 92, 'brownie': 100, 'roll': 150}   # where the plate starts, below the top of the food
for i, k in enumerate(NAMES):
    c = im.crop((i % 3 * W // 3, i // 3 * H // 2, (i % 3 + 1) * W // 3, (i // 3 + 1) * H // 2)); w, h = c.size; px = c.load()
    m = Image.new('L', (w, h)); m.putdata([0 if min(p) >= 250 else 255 for p in c.getdata()])
    ImageDraw.floodfill(m, (w // 2, h * 3 // 4), 128)   # the food and its plate are one piece; specks left in the white are not
    m = m.point(lambda v: 255 if v == 128 else 0); o = Image.new('L', (w + 2, h + 2)); o.paste(m, (1, 1)); ImageDraw.floodfill(o, (0, 0), 90)   # fill white spots inside (sugar, shine)
    ob = o.load(); top = next(y for y in range(h) if any(ob[x, y] == 255 for x in range(1, w + 1)))   # above the plate, whitish edge bits (and the gaps in the leaves) are background too
    if k == 'cake':
        for y in range(top, top + 24):
            for x in range(1, w + 1):
                if min(px[x - 1, y - 1]) > 205: ob[x, y] = 90
    st = [(x, y) for y in range(1, top + PLATE[k]) for x in range(1, w + 1) if ob[x, y] == 90]
    while st:
        x, y = st.pop()
        for X, Y in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 1 <= X <= w and 1 <= Y < top + PLATE[k] and ob[X, Y] != 90 and min(px[X - 1, Y - 1]) > 215: ob[X, Y] = 90; st.append((X, Y))
    m = o.point(lambda v: 0 if v == 90 else 255).crop((1, 1, w + 1, h + 1)); core = m.filter(ImageFilter.MinFilter(5)); C, S = core.load(), m.load()
    r = Image.new('RGBA', (w, h)); R = r.load(); ring = sorted(((x, y) for x in range(-5, 6) for y in range(-5, 6)), key=lambda q: q[0] ** 2 + q[1] ** 2)
    for y in range(h):
        for x in range(w):
            if C[x, y]: R[x, y] = px[x, y] + (255,); continue
            if not S[x, y]: continue
            f = next((px[x + a, y + b] for a, b in ring if 0 <= x + a < w and 0 <= y + b < h and C[x + a, y + b]), None)
            dark = min((px[x + a, y + b] for a, b in ring[:25] if 0 <= x + a < w and 0 <= y + b < h), key=min)   # thin tips (leaves): the strongest color close by
            if not f or min(dark) < min(f) - 60 and min(px[x, y]) > 200: f = dark
            p = px[x, y]; d = sum((255 - v) ** 2 for v in f)   # an edge pixel: how much of it is the white behind
            al = sum((255 - a) * (255 - b) for a, b in zip(p, f)) / d if d else 1
            R[x, y] = (p + (255,)) if al >= 1 else (f + (round(255 * al),))
    r = r.crop(r.getbbox()); print(k, r.size, end='  '); r.save(f'items/food-{k}.webp', quality=92, method=6)
    if k == 'brownie': r.save(A + 'eat-plate.png')
print()
