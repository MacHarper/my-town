"""The Restaurant's meals and desserts (Mac's two sheets, Dec 17, 2026) -> items/food-*.webp, cut off their white page.
python3 tools/restaurant_food.py"""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
SHEETS = [('restaurant-art/meals-sheet.jpg', 3, 3, 'salmon grillchicken tofu burrito spaghetti turkeyburger baconburger tenders pizza'.split()),
          ('restaurant-art/desserts-sheet.jpg', 3, 1, 'cheesecake chocolatecake icecream'.split())]
for path, nx, ny, names in SHEETS:
    im = Image.open(path).convert('RGB'); W, H = im.size
    for i, k in enumerate(names):
        c = im.crop((i % nx * W // nx, i // nx * H // ny, (i % nx + 1) * W // nx, (i // nx + 1) * H // ny)); w, h = c.size; px = c.load()
        m = Image.new('L', (w, h)); m.putdata([0 if min(p) >= 249 else 255 for p in c.getdata()])
        o = Image.new('L', (w + 2, h + 2)); o.paste(m, (1, 1)); ImageDraw.floodfill(o, (0, 0), 90)   # the page, from the outside only: white spots inside the food stay
        m = o.point(lambda v: 0 if v == 90 else 255).crop((1, 1, w + 1, h + 1)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
        # above the plate's back rim, the whitish halo around the food is page too
        bb = m.getbbox(); mp = m.load(); cx, a2 = (bb[0] + bb[2]) / 2, (bb[2] - bb[0]) / 2; left = bb[0] + 1
        cy = sum(ys := [y for y in range(bb[1], bb[3]) if mp[left, y] or mp[left + 1, y]]) / len(ys)
        top = next(y for y in range(bb[1], bb[3]) if mp[bb[0] + 40, y]); b2 = (cy - top) / (1 - ((a2 - 40) / a2) ** 2) ** .5
        lim = 247 if k == 'icecream' else 222; out = lambda x, y: y < cy and ((x - cx) / a2) ** 2 + ((y - cy) / b2) ** 2 > 1.0
        st = [(x, y) for y in range(h) for x in range(w) if not mp[x, y] and out(x, y)]
        while st:
            x, y = st.pop()
            for X, Y in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= X < w and 0 <= Y < h and mp[X, Y] and out(X, Y) and min(px[X, Y]) > lim - (0 if k == 'icecream' else 22) * (max(px[X, Y]) - min(px[X, Y]) < 14) and max(px[X, Y]) - min(px[X, Y]) < 22: mp[X, Y] = 0; st.append((X, Y))
        m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
        big = m.copy(); ImageDraw.floodfill(big, (w // 2, next(y for y in range(h - 1, 0, -1) if m.getpixel((w // 2, y))) - 12), 128)   # the food and its plate are one piece; specks are not
        m = big.point(lambda v: 255 if v == 128 else 0); core = m.filter(ImageFilter.MinFilter(5)); C, S = core.load(), m.load()
        r = Image.new('RGBA', (w, h)); R = r.load(); ring = sorted(((x, y) for x in range(-5, 6) for y in range(-5, 6)), key=lambda q: q[0] ** 2 + q[1] ** 2)
        for y in range(h):
            for x in range(w):
                if C[x, y]: R[x, y] = px[x, y] + (255,); continue
                if not S[x, y]: continue
                f = next((px[x + a, y + b] for a, b in ring if 0 <= x + a < w and 0 <= y + b < h and C[x + a, y + b]), px[x, y]); p = px[x, y]
                d = sum((255 - v) ** 2 for v in f); al = sum((255 - a) * (255 - b) for a, b in zip(p, f)) / d if d else 1
                R[x, y] = p + (255,) if al >= 1 else f + (round(255 * max(0, al)),)
        r = r.crop(r.getbbox()); print(k, r.size, end='  '); r.save(f'items/food-{k}.webp', quality=92, method=6)
print()
