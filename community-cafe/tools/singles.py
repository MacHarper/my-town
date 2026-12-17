"""Cut single baked goods out of the baked pan pictures (for the Plate step): python3 community-cafe/tools/singles.py
Cupcakes, muffins and cookies: everything that isn't pan color, split into pieces. Brownies: the inside of the pan in a 3 x 3 grid.
Cinnamon rolls and the cake go over in one piece: the round inside of the pan."""
import os
from collections import deque
from PIL import Image, ImageDraw, ImageFilter
D = 'community-cafe/art/items/'; OUT = 'community-cafe/art/singles/'
def near(p, cols, t): return any(sum((p[i] - c[i]) ** 2 for i in range(3)) < t * t for c in cols)
def pieces(name, pan, t, minarea, cells=None):
    im = Image.open(D + name + '-baked.png').convert('RGBA'); W, H = im.size; px = im.load()
    m = [[px[x, y][3] > 200 and not near(px[x, y], pan, t) for x in range(W)] for y in range(H)]
    mi = Image.new('L', (W, H)); mi.putdata([255 if m[y][x] else 0 for y in range(H) for x in range(W)])
    mi = mi.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)); mp = mi.load()
    if cells:   # pieces that touch: each food pixel goes to the nearest spot in the pan's grid
        cols, rows = cells[:2]; bb = cells[2] if len(cells) > 2 else mi.getbbox(); res = []
        for j in range(rows):
            for i in range(cols):
                cx = bb[0] + (bb[2] - bb[0]) * (i + .5) / cols; cy = bb[1] + (bb[3] - bb[1]) * (j + .5) / rows
                a = Image.new('L', (W, H)); ap = a.load()
                for y in range(H):
                    for x in range(W):
                        if mp[x, y]:
                            fi = min(cols - 1, int((x - bb[0]) / (bb[2] - bb[0]) * cols)); fj = min(rows - 1, int((y - bb[1]) / (bb[3] - bb[1]) * rows))
                            if fi == i and fj == j: ap[x, y] = 255
                box = a.getbbox(); a = a.filter(ImageFilter.GaussianBlur(.7)); pc = im.copy(); pc.putalpha(a)
                res.append(((box[0] + box[2]) / 2 / W, (box[1] + box[3]) / 2 / H, pc.crop(box)))
        return res
    seen, out = set(), []
    for y in range(H):
        for x in range(W):
            if mp[x, y] and (x, y) not in seen:
                q, comp = deque([(x, y)]), []; seen.add((x, y))
                while q:
                    a, b = q.popleft(); comp.append((a, b))
                    for c, d in ((a+1, b), (a-1, b), (a, b+1), (a, b-1)):
                        if 0 <= c < W and 0 <= d < H and mp[c, d] and (c, d) not in seen: seen.add((c, d)); q.append((c, d))
                if len(comp) >= minarea: out.append(comp)
    res = []
    for comp in out:
        xs = [c[0] for c in comp]; ys = [c[1] for c in comp]; box = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
        a = Image.new('L', (W, H)); ap = a.load()
        for c in comp: ap[c] = 255
        a = a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7))
        p = im.copy(); p.putalpha(a); res.append(((box[0] + box[2]) / 2 / W, (box[1] + box[3]) / 2 / H, p.crop(box)))
    return res
def grid(name, inner, n=3):
    im = Image.open(D + name + '-baked.png').convert('RGBA'); x0, y0, x1, y1 = inner; res = []
    for j in range(n):
        for i in range(n):
            b = (round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * j / n), round(x0 + (x1 - x0) * (i + 1) / n), round(y0 + (y1 - y0) * (j + 1) / n))
            res.append(((b[0] + b[2]) / 2 / im.width, (b[1] + b[3]) / 2 / im.height, im.crop(b)))
    return res
def disk(name, inner):
    im = Image.open(D + name + '-baked.png').convert('RGBA'); a = Image.new('L', im.size); ImageDraw.Draw(a).ellipse(inner, fill=255)
    a = a.filter(ImageFilter.GaussianBlur(1)); p = im.copy(); p.putalpha(Image.composite(a, Image.new('L', im.size), im.getchannel('A')))
    return [((inner[0] + inner[2]) / 2 / im.width, (inner[1] + inner[3]) / 2 / im.height, p.crop(inner))]
if __name__ == '__main__':
    import json, sys
    os.makedirs(OUT, exist_ok=True); info = {}
    INNER = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    sets = {
        'cupcake': pieces('cupcake-tin', [(192, 112, 80), (192, 112, 96), (176, 96, 72), (208, 128, 96)], 34, 600, (3, 3, (26, 0, 300, 184))),
        'muffin': pieces('muffin-tin', [(128, 144, 96), (112, 128, 80), (144, 160, 112), (96, 112, 72)], 40, 600, (2, 3)),
        'cookie': pieces('cookie-tray', [(240, 208, 192), (240, 224, 208), (208, 176, 160), (224, 192, 176), (250, 240, 232)], 26, 300),
    }
    if 'brownie' in INNER: sets['brownie'] = grid('brownie-pan', INNER['brownie'])
    if 'roll' in INNER: sets['roll'] = disk('roll-pan', INNER['roll'])
    if 'cake' in INNER: sets['cake'] = disk('cake-pan', INNER['cake'])
    for k, lst in sets.items():
        lst.sort(key=lambda v: (round(v[1] * 6), v[0])); info[k] = []
        for i, (cx, cy, p) in enumerate(lst):
            p.save(f'{OUT}{k}-{i}.png'); info[k].append([round(cx, 4), round(cy, 4), p.width, p.height])
        print(k, len(lst))
    json.dump(info, open(OUT + 'singles.json', 'w'))

def front_row_only():
    """Cupcakes and muffins overlap the row behind, so only the front row comes out whole: every spot uses a front-row picture
    (its largest piece, so tin bits below are dropped). singles.json keeps all 9 (or 6) spots with 'pic' = which picture."""
    import json
    from PIL import ImageChops
    info = json.load(open(OUT + 'singles.json'))
    for k, n in (('cupcake', 3), ('muffin', 2)):
        spots = info[k]; front = list(range(len(spots) - n, len(spots)))
        for j, i in enumerate(front):
            im = Image.open(f'{OUT}{k}-{i}.png'); a = im.getchannel('A').point(lambda v: 255 if v > 128 else 0)
            W, H = im.size; ap = a.load(); best = []; seen = set()
            for y in range(H):
                for x in range(W):
                    if ap[x, y] and (x, y) not in seen:
                        q, comp = deque([(x, y)]), []; seen.add((x, y))
                        while q:
                            u, v = q.popleft(); comp.append((u, v))
                            for c, d in ((u+1, v), (u-1, v), (u, v+1), (u, v-1)):
                                if 0 <= c < W and 0 <= d < H and ap[c, d] and (c, d) not in seen: seen.add((c, d)); q.append((c, d))
                        if len(comp) > len(best): best = comp
            m = Image.new('L', im.size); mp = m.load()
            for c in best: mp[c] = 255
            m = ImageChops.darker(m.filter(ImageFilter.MaxFilter(3)), im.getchannel('A')); im.putalpha(m); im = im.crop(m.getbbox())
            im.save(f'{OUT}{k}-pic{j}.png')
        for f in os.listdir(OUT):
            if f.startswith(k + '-') and 'pic' not in f: os.remove(OUT + f)
        info[k] = [s[:2] + [i % n] for i, s in enumerate(spots)]
    json.dump(info, open(OUT + 'singles.json', 'w')); print('front rows done')
