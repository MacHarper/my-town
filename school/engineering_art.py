"""The Engineering Lab job's room pictures, cut from Mac's pictures in school-art/engineering/ into school/art/engineering/ (Dec 21, 2026).
python3 school/engineering_art.py   What still comes from Mac: school-art/engineering-lab-plan.md."""
import os
from PIL import Image, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S, D = 'school-art/engineering/', 'school/art/engineering/'; os.makedirs(D, exist_ok=True)
def view(name, x, y, w):   # the part of a picture (in its 2000-wide units) that fills the game's 2000 x 1116 room
    im = Image.open(S + name + '.jpg').convert('RGB'); k = im.width / 2000
    c = im.crop([round(v * k) for v in (x, y, x + w, y + w * 1116 / 2000)]).resize((2720, 1518), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)); c.save(D + name + '.jpg', quality=93); print(name, c.size)
view('whiteboard', 480, 180, 1250)
view('table', 0, 5, 2000)
for n in ('under', 'under-liner', 'hole', 'liner'): view(n, 0, 5, 2000)   # the ground cut open, and the landfill's hole, each without and with the liner
# the items on magenta: how much of each pixel is background comes from how magenta it is, then the magenta is taken out of the edge
sheet = Image.open(S + 'items.jpg').convert('RGB'); k = sheet.width / 2000
BOX = {'roll': (120, 480, 530, 1020), 'plant': (550, 460, 965, 1000), 'plant-sick': (1030, 530, 1440, 1000), 'badge-environment': (1475, 525, 1905, 960),
       'icon-ask': (95, 1120, 510, 1520), 'icon-plan': (570, 1100, 970, 1540), 'icon-create': (1015, 1115, 1440, 1520), 'icon-test': (1485, 1105, 1895, 1530)}
for n, b in BOX.items():
    c = sheet.crop([round(v * k) for v in b]); px = c.load(); o = Image.new('RGBA', c.size); q = o.load()
    for y in range(c.height):
        for x in range(c.width):
            r, g, bl = px[x, y]; m = max(0, min(r, bl) - g) / 255; a = max(0, min(1, (1 - m - .2) / .74)) if m > .06 else 1   # 0: background, 1: the item
            if a < 1 and a > 0: r, g, bl = [max(0, min(255, round((v - (1 - a) * w) / a))) for v, w in ((r, 255), (g, 0), (bl, 255))]
            if min(r, bl) > g + 12: r, bl = min(r, g + 12), min(bl, g + 12)   # no pink left on the edge
            q[x, y] = (r, g, bl, round(a * 255))
    if n == 'roll': o = o.transpose(Image.FLIP_LEFT_RIGHT)   # it rolls to the right, so its loose end trails on the left
    o = o.crop(o.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()); o.save(D + n + '.png'); print(n, o.size)
