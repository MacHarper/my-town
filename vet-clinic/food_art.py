"""Mac's pet food pictures (Dec 21, 2026) -> vet-clinic/art/food/*.webp. python3 vet-clinic/food_art.py [preview.png]  (run from the My Game folder)
The open containers have their lids standing in front: the hidden corner comes from the same container in Mac's closed-lid picture."""
import os, random, sys; sys.path.insert(0, 'tools')
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat
from crisp import cut_page
A = 'vet-clinic/art/'; O = A + 'food/'; os.makedirs(O, exist_ok=True)
one, closed, opened, cat = (Image.open(A + f'food-sheet-{n}.jpg').convert('RGB') for n in ('1', '2-closed', '3-open', '4-cat'))
res = {}
def save(name, im, h):
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS) if im.height > h else im
    im.save(O + name + '.webp', quality=90, method=6); res[name] = im; print(name, im.size)
def cut(im, box, page=238, holes=0): return cut_page(im.crop(box), 1, page, holes=holes)
# ---- open containers with nothing in front ----
def whole(box, src, lid, test, s0):
    """box: container and lid in the open picture; src: the closed one's body; lid: the part the lid hides; test: a clear part to line them up on"""
    best = None; goal = opened.crop(test); g2 = goal.resize((goal.width // 2, goal.height // 2))
    def score(s, x, y): return sum(ImageStat.Stat(ImageChops.difference(g2, closed.transform(g2.size, Image.AFFINE, (2 / s, 0, src[0] + (test[0] - x) / s, 0, 2 / s, src[1] + (test[1] - y) / s), Image.BILINEAR))).mean)
    s, x, y = s0; step = (.02, 8, 8)
    best = score(s, x, y)
    while step[1] > .2:
        moved = False
        for ds in (-1, 0, 1):
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    c = (s + ds * step[0], x + dx * step[1], y + dy * step[2]); v = score(*c)
                    if v < best - 1e-6: best, new, moved = v, c, True
        if moved: s, x, y = new
        else: step = tuple(v / 2 for v in step)
    print('  lined up', round(s, 3), round(x, 1), round(y, 1), 'off by', round(best / 3, 1))
    fill = closed.transform(opened.size, Image.AFFINE, (1 / s, 0, src[0] - x / s, 0, 1 / s, src[1] - y / s), Image.BICUBIC)
    m = Image.new('L', opened.size, 0); ImageDraw.Draw(m).rectangle(lid, fill=255)
    out = opened.copy(); out.paste(fill, mask=m.filter(ImageFilter.GaussianBlur(1))); return out.crop(box)
big = whole((195, 225, 540, 815), (118, 290), (40, 700, 392, 870), (290, 420, 510, 700), (.89, 194, 305))
save('bin', cut_page(big, 1, 246), 560)
small = whole((200, 1055, 500, 1360), (142, 1110), (40, 1275, 362, 1390), (300, 1165, 470, 1272), (.87, 202, 1130))
save('bin-small', cut_page(small, 1, 246), 290)
def pick(im, box, ok):   # just the part of a picture that is these colors, with one smooth edge
    c = im.crop(box); m = Image.new('L', c.size); m.putdata([255 if ok(p) else 0 for p in c.getdata()])
    m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: max(0, min(255, (v - 128) * 3 + 100)))
    c = c.convert('RGBA'); c.putalpha(m); return c.crop(m.point(lambda v: 255 if v > 20 else 0).getbbox())
save('lid', pick(opened, (50, 705, 392, 858), lambda p: p[0] > 230 and p[1] > 175 and p[2] < 165), 153)
kib = pick(closed, (630, 1078, 935, 1196), lambda p: p[0] > p[2] + 25); save('pile-dry', kib, 120)
wet = pick(one, (815, 1100, 1185, 1212), lambda p: p[1] > p[2] + 14 and p[0] > 120); save('pile-wet', wet, 110)
save('can', cut(cat, (595, 220, 950, 685), 240, 14), 440)
save('spoon-tbsp', cut(closed, (1060, 915, 1260, 1360), 240, 14).rotate(180), 420)
save('spoon-tsp', cut(closed, (1285, 985, 1430, 1360), 240, 14).rotate(180), 352)
# ---- kibble for the cup and the bowls: Mac's own round kibble, cut out and piled up ----
def disc(cx, cy, r=15):   # one round piece from the open jar
    b = opened.crop((cx - r, cy - r, cx + r, cy + r)).convert('RGBA'); m = Image.new('L', (r * 8, r * 8)); ImageDraw.Draw(m).ellipse((5, 5, r * 8 - 5, r * 8 - 5), fill=255)
    b.putalpha(m.resize(b.size, Image.LANCZOS)); return b
random.seed(4)
BALLS = [disc(*c) for c in ((761, 678), (788, 642), (722, 728), (709, 608), (677, 718), (744, 703), (790, 575), (792, 697))]
def shade(b, k): a = b.getchannel('A'); b = b.convert('RGB').point(lambda v: round(v * k)).convert('RGBA'); b.putalpha(a); return b
LIGHT, MID = [BALLS[i] for i in (0, 3, 6)], [BALLS[i] for i in (1, 2, 4, 5, 7)]; DARK = [shade(b, .84) for b in MID]   # the art's three browns
def heap(w, h, step, k=1, seed=4):   # rows of kibble piled up, back ones first
    r = random.Random(seed); im = Image.new('RGBA', (w, h), (146, 92, 56, 255)); y = -4
    spots = [(x + (row % 2) * step / 2 + r.uniform(-4, 4), row * step * .8 + r.uniform(-4, 4)) for row in range(-1, int(h / step / .8) + 2) for x in range(-20, w + 20, step)]
    r.shuffle(spots)
    for i, (sx, sy) in enumerate(spots):   # dark ones behind, light ones in front
        b = r.choice((DARK, MID, LIGHT)[min(2, i * 100 // len(spots) // 38)]); b = b.resize((round(b.width * k),) * 2, Image.LANCZOS) if k != 1 else b; im.alpha_composite(b, (max(0, min(w - b.width, round(sx)),), max(0, min(h - b.height, round(sy)))))
    return im
save('kibble', heap(560, 480, 25).convert('RGB'), 480)
save('ball', BALLS[1], 30)
def rounded(im):   # a round spoonful
    n = im.width; m = Image.new('L', (n * 4, n * 4)); ImageDraw.Draw(m).ellipse((4, 4, n * 4 - 4, n * 4 - 4), fill=255); im = im.convert('RGBA'); im.putalpha(m.resize((n, n), Image.LANCZOS)); return im
save('load-dry', rounded(heap(140, 140, 30, 1.15, 9)), 140)
save('load-wet', rounded(one.crop((945, 1118, 1035, 1208)).resize((140, 140), Image.LANCZOS)), 140)
mix = wet.copy(); r = random.Random(3); W, H = mix.size   # mixed: the wet food with kibble stirred in
for i in range(15):
    x, y = W * (.1 + .8 * ((i * .618) % 1)), H * (.25 + .55 * ((i * .7549) % 1)); b = BALLS[i % 8].resize((30, 30), Image.LANCZOS); mix.alpha_composite(b, (round(x - 15), round(y - 15)))
mix.putalpha(ImageChops.darker(mix.getchannel('A'), wet.getchannel('A'))); save('pile-mix', mix, 110)
if __name__ == '__main__' and len(sys.argv) > 1:
    p = Image.new('RGB', (1500, 900), '#8fc7a4'); x = y = 10
    for k, im in res.items(): 
        if x + im.width > 1500: x, y = 10, 580
        im = im.convert('RGBA'); p.paste(im, (x, y), im); x += im.width + 14
    p.save(sys.argv[1])
