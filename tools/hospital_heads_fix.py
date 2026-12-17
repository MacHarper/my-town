"""Exam room patients (Mac, Dec 4, 2026): the heads' edges were ragged where the old x-ray board was taken out from behind them.
Smooths each head's outline, fills it with the head's own flat colors and blends it softly onto the wall.
Reads hospital-art/old versions/exam-1204/*.jpg, writes images/hospital-exam*.jpg.  python3 tools/hospital_heads_fix.py"""
from PIL import Image, ImageFilter, ImageChops
NAMES = ['hospital-exam', 'hospital-exam-grandma', 'hospital-exam-kid2']
X0, Y0, X1, Y1 = 820, 334, 1040, 534      # where the board was behind the heads (the body below was never touched)
for n in NAMES:
    a = Image.open(f'hospital-art/old versions/exam-1204/{n}.jpg').convert('RGB'); pa = a.load()
    wall = {y: tuple(round(sum(pa[x, y][c] for x in range(606, 636)) / 30) for c in range(3)) for y in range(Y0, Y1 + 12)}
    d = lambda p, q: sum(abs(i - j) for i, j in zip(p, q))
    m = Image.new('L', a.size, 0); mp = m.load()
    for y in range(Y0, Y1 + 12):
        for x in range(X0, X1):
            p = pa[x, y]
            if d(p, wall[y]) > 30 and not (y < 505 and min(p) > 215): mp[x, y] = 255   # the board's white frame is not part of the head
    # keep only what joins the body at the bottom (drops crumbs), fill holes, then round off the jaggies
    k = 11 if 'grandma' in n else 5   # her hair had a gray bit of the board's frame stuck to it
    m = m.filter(ImageFilter.MinFilter(k)).filter(ImageFilter.MaxFilter(k))
    from PIL import ImageDraw
    ImageDraw.floodfill(m, (942, 470), 128)   # from the middle of the face; m = m.point(lambda v: 255 if v == 128 else 0)
    inv = m.point(lambda v: 0 if v else 255); ImageDraw.floodfill(inv, (X0 + 2, Y0 + 2), 0); m = ImageChops.lighter(m, inv)
    m = m.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 140 else 0)
    # fill pixels inside the outline that are wall-colored or blurred with what is just inside them
    good = Image.new('L', a.size, 0); gp = good.load(); mp = m.load()
    core = m.filter(ImageFilter.MinFilter(5)).load()
    for y in range(Y0, Y1 + 12):
        for x in range(X0, X1):
            if core[x, y] and d(pa[x, y], wall[y]) > 40 and not (y < 505 and min(pa[x, y]) > 215): gp[x, y] = 255
    col = a.copy(); cp = col.load()
    todo = [(x, y) for y in range(Y0, Y1 + 12) for x in range(X0, X1) if mp[x, y] and not gp[x, y]]
    for _ in range(40):
        if not todo: break
        nxt = []
        for x, y in todo:
            nb = [cp[q] for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1), (x, y-2)) if gp[q]]
            if nb: cp[x, y] = tuple(sorted(c[i] for c in nb)[len(nb) // 2] for i in range(3)); gp[x, y] = 1
            else: nxt.append((x, y))
        for x, y in todo:
            if gp[x, y] == 1: gp[x, y] = 255
        todo = nxt
    bg = a.copy(); bp = bg.load()
    for y in range(Y0, Y1 + 12):
        for x in range(X0, X1): bp[x, y] = wall[y]
    alpha = m.filter(ImageFilter.GaussianBlur(.9))
    patch = Image.composite(col, bg, alpha)
    # only inside the old board's area, fading into the untouched picture at its bottom
    reg = Image.new('L', a.size, 0); ImageDraw.Draw(reg).rectangle([X0, Y0, X1 - 1, Y1 - 4], fill=255)
    for y in range(Y1 - 4, Y1 + 8): ImageDraw.Draw(reg).line([X0, y, X1 - 1, y], fill=max(0, 255 - (y - Y1 + 4) * 21))
    out = Image.composite(patch, a, reg)
    out.save(f'images/{n}.jpg', quality=92); print('saved', n)
