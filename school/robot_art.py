"""The robot course game's pictures (Mac, Dec 22, 2026) -> school/art/robots/. python3 school/robot_art.py
course.jpg: Mac's whole course with an empty floor (the robots, flag, cone, ramp and painted lines are taken off, so the robot can drive anywhere), course-lab's shape 2000 x 1116.
r-front, r-frontside, r-side, r-back, r-backside: the robot's views, all at one size, standing on their wheels. cone, flag, controller; b-up, b-down, b-left, b-right: the controller's own buttons."""
import os, sys
sys.path.insert(0, 'tools')
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from crisp import cut_page
SRC, OUT = 'school-art/robots/', 'school/art/robots/'; os.makedirs(OUT, exist_ok=True)
ONLY = sys.argv[1:]
def course():
    im = Image.open('school-art/engineering/robot-course.jpg').convert('RGB'); Y = 880; W = im.width; px = im.load()
    def erase(poly, ref, thr, keep=None):
        """inside poly, whatever is not the plain color of its row goes; the row's plain color comes from ref(y)"""
        m = Image.new('L', im.size); ImageDraw.Draw(m).polygon([(x, y + Y) for x, y in poly], fill=255); mp = m.load(); bad = Image.new('L', im.size); bp = bad.load(); x0, y0, x1, y1 = m.getbbox()
        for y in range(y0, y1):
            c = ref(y - Y)
            for x in range(x0, x1):
                if mp[x, y] and sum(abs(a - b) for a, b in zip(px[x, y], c)) > thr: bp[x, y] = 255
        bad = ImageChops.multiply(bad.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(9)), m); bp = bad.load(); fill = im.copy(); fp = fill.load()
        for y in range(y0, y1):
            c = ref(y - Y)
            for x in range(x0, x1):
                if bp[x, y]: fp[x, y] = c
        return fill, bad.filter(ImageFilter.GaussianBlur(1))
    def row(xs):   # the middle color of a clean stretch of the same row, smoothed over rows
        def f(y):
            v = sorted((px[x, yy + Y] for yy in range(y, y + 1) if 0 <= yy + Y < im.height for x in range(*xs, 7)), key=sum); return v[len(v) // 2]
        return f
    g = sorted((px[x, y + Y] for x in range(680, 740, 5) for y in range(500, 600, 5)), key=sum); gray = g[len(g) // 2]
    print('floor', gray)
    for poly, ref, thr in (([(508, 262), (612, 262), (612, 373), (504, 373), (508, 300)], row((612, 700)), 14), ([(1080, 288), (1420, 288), (1420, 374), (1080, 374)], row((900, 1050)), 14), ([(505, 371), (690, 371), (690, 378), (505, 378)], row((880, 960)), 12), ([(700, 374), (1440, 374), (1440, 378), (700, 378)], row((880, 960)), 12), ([(985, 370), (1440, 370), (1440, 376), (985, 376)], row((880, 960)), 12), ([(366, 643), (420, 643), (420, 654), (366, 654)], row((290, 360)), 14),
        ([(505, 375), (1522, 375), (1604, 508), (1472, 510), (1472, 575), (1505, 646), (1340, 646), (1326, 690), (1326, 795), (720, 795), (718, 690), (700, 646), (300, 646), (352, 585), (430, 480)], lambda y: gray, 16)):
        fill, bad = erase(poly, ref, thr); im.paste(fill, mask=bad); px = im.load()
    top = 2000 - round(W * 1116 / 2000); print('top', top)
    o = im.crop((0, top, W, 2000)); s = 3000 / W; o = o.resize((3000, 1674), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.8, percent=80, threshold=2)); o.save(OUT + 'course.jpg', quality=92)
def views():
    im = Image.open(SRC + 'robot-views.jpg').convert('RGB'); k = im.width / 2000; box = {'r-front': (100, 170, 620, 680), 'r-frontside': (675, 170, 1325, 700), 'r-side': (1385, 170, 1900, 680), 'r-back': (100, 820, 620, 1335), 'r-backside': (675, 800, 1325, 1355)}
    for n, b in box.items():
        c = cut_page(im.crop([round(v * k) for v in b]), 1, 244, holes=30); c = c.crop(c.getchannel('A').point(lambda v: 255 if v > 30 else 0).getbbox()); c.save(f'{OUT}{n}.png'); print(n, c.size)
def things():
    c = cut_page(Image.open(SRC + 'cone.jpg').convert('RGB').resize((900, 900), Image.LANCZOS), 1, 240); c = c.crop(c.getchannel('A').getbbox()); c.save(OUT + 'cone.png')
    im = Image.open(SRC + 'robot-things.jpg').convert('RGB'); k = im.width / 1932; f = cut_page(im.crop([round(v * k) for v in (330, 1070, 790, 1690)]), 1, 247); f = f.crop(f.getchannel('A').getbbox()); f.save(OUT + 'flag.png'); print('flag', f.size)
    im = Image.open(SRC + 'controller.jpg').convert('RGB'); k = im.width / 1932; c = cut_page(im.resize((1400, 1400), Image.LANCZOS), 1, 240); b = c.getchannel('A').getbbox(); c.crop(b).save(OUT + 'controller.png'); q = 1400 / 1932
    print('controller', (b[2] - b[0], b[3] - b[1]), {n: (round(x * q - 318 * q), round(y * q - 297 * q)) for n, x, y in (('up', 966, 933), ('left', 764, 1073), ('right', 1167, 1073), ('down', 966, 1214))}, 'r', round(78 * q))
    for n, x, y in (('up', 965.5, 932.5), ('left', 764.5, 1073), ('right', 1167, 1073), ('down', 965.5, 1214)):
        r = 74; b = im.crop([round(v * k) for v in (x - r, y - r, x + r, y + r)]).resize((240, 240), Image.LANCZOS).convert('RGBA'); m = Image.new('L', (960, 960)); ImageDraw.Draw(m).ellipse((8, 8, 951, 951), fill=255); b.putalpha(m.resize((240, 240), Image.LANCZOS)); b.save(f'{OUT}b-{n}.png')
for n, f in (('course', course), ('views', views), ('things', things)):
    if not ONLY or n in ONLY: f()
