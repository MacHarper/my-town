"""Exam room (Mac, Dec 4, 2026): the door on the left becomes the closed wooden door from her picture hospital-art/new/exam-blurry.jpg,
and the x-ray board moves right to where it is in that picture (its board, a little sharpened). Each patient keeps their own head.
Reads hospital-art/old versions/hospital-exam*.jpg, writes images/hospital-exam*.jpg.  python3 tools/hospital_exam_fix.py"""
from PIL import Image, ImageFilter, ImageDraw
NAMES = ['hospital-exam', 'hospital-exam-grandma', 'hospital-exam-kid2']
A = [Image.open(f'hospital-art/old versions/{n}.jpg').convert('RGB') for n in NAMES]
B = Image.open('hospital-art/new/exam-blurry.jpg').convert('RGB')
W, H = A[0].size
BOX = (640, 334, 1000, 534)          # the old board and its shadow
NEW = (1062, 334, 1414, 540)         # the board in Mac's picture
near = lambda p, q, t=30: sum(abs(a - b) for a, b in zip(p, q)) < t
wallish = lambda p: p[0] > 200 and p[0] - p[1] < 65 and p[1] - p[2] < 45 and p[0] >= p[2]
sat = lambda p: max(p) - min(p)
for n, a in zip(NAMES, A):
    gray = 'grandma' in n   # gray hair looks like the board's gray frame: only the bluish board and the wall go
    pa = a.load(); others = [b.load() for b in A if b is not a]
    keep = Image.new('L', a.size, 255); kp = keep.load()
    for y in range(BOX[1], BOX[3]):
        for x in range(BOX[0], BOX[2]):
            p = pa[x, y]
            head = gray and ((x - 945) / 60) ** 2 + ((y - 468) / 62) ** 2 < 1   # around the grandma's gray hair
            board = p[2] - p[0] >= 22 if head else wallish(p) or (y < 526 and ( ((sat(p) < 45 and any(near(p, q[x, y]) for q in others)) or p[2] - p[0] >= 15)))
            kp[x, y] = 0 if board else 255
    keep = keep.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # drop crumbs
    inner = keep.filter(ImageFilter.MinFilter(7)).load(); kp = keep.load()   # the head's edge: gray pixels mixed with the board go too
    for y in range(BOX[1], BOX[3]):
        for x in range(BOX[0], BOX[2]):
            if kp[x, y] and not inner[x, y] and sat(pa[x, y]) < 40 and not (gray and ((x - 945) / 60) ** 2 + ((y - 468) / 62) ** 2 < 1): kp[x, y] = 0
    soft = keep.filter(ImageFilter.GaussianBlur(.8))
    wall = a.copy(); wp = wall.load()
    for y in range(BOX[1], BOX[3]):
        L = tuple(round(sum(pa[x, y][c] for x in range(606, 636)) / 30) for c in range(3))
        for x in range(BOX[0], BOX[2]): wp[x, y] = L
    m = Image.new('L', a.size, 0); m.paste(255, BOX)
    out = Image.composite(a, wall, Image.composite(soft, Image.new('L', a.size, 255), m))
    # the board in its new place, only over the wall (the monitor stays in front)
    nb = B.crop(NEW).filter(ImageFilter.UnsharpMask(2, 60, 2)); o = out.load(); np_ = nb.load()
    for y in range(nb.height):
        for x in range(nb.width):
            X, Y = NEW[0] + x, NEW[1] + y
            if wallish(o[X, Y]): o[X, Y] = np_[x, y]
    # the door from image 8, faded in over the old doorway
    dm = Image.new('L', a.size, 0); ImageDraw.Draw(dm).rectangle([0, 0, 520, H], fill=255); dm = dm.filter(ImageFilter.GaussianBlur(6))
    out = Image.composite(B, out, dm)
    out.save(f'images/{n}.jpg', quality=92); print('saved', n)
