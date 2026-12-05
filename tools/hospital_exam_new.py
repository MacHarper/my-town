"""Exam room (Mac, Dec 4, 2026): Mac's new picture hospital-art/new/exam-new.jpg becomes the first patient's room.
The otoscope and thermometer on the shelf and the stethoscope on the desk are painted out (the game puts its own tools there).
python3 tools/hospital_exam_new.py  ->  images/hospital-exam.jpg and images/hospital-exam-grandma.jpg (Mac's grandma picture, Dec 4)"""
from PIL import Image, ImageFilter
for src, out in [('hospital-art/new/exam-new.jpg', 'images/hospital-exam.jpg'), ('hospital-art/new/exam-grandma-new.jpg', 'images/hospital-exam-grandma.jpg')]:
    im = Image.open(src).convert('RGB'); px = im.load()
    d = lambda p, q: sum(abs(a - b) for a, b in zip(p, q))
    avg = lambda ps: tuple(sorted(p[i] for p in ps)[len(ps) // 2] for i in range(3))
    # the shelf: two flat panels (the back corner) meet at DIV
    X0, Y0, X1, Y1 = 1510, 444, 1642, 520
    DIV = next(x for x in range(1540, 1600) if d(px[x, 446], px[x + 1, 446]) > 25) + 1
    print('shelf corner at', DIV)
    for y in range(Y0, Y1):
        yy = min(y, 498)
        L = avg([px[x, y] for x in range(1508, 1514)]); R = avg([px[x, yy] for x in range(DIV + 50, DIV + 62)])
        for x in range(X0, X1): px[x, y] = L if x < DIV else R
    # the desk top: soft cream, from the clean desk just left of the stethoscope
    X0, Y0, X1, Y1 = 1430, 688, 1576, 748
    for y in range(Y0, Y1):
        L = avg([px[x, y] for x in range(1418, 1428)])   # the desk top is the same color all along a row
        for x in range(X0, X1): px[x, y] = L
    im.save(out, quality=92); print('saved', out)
