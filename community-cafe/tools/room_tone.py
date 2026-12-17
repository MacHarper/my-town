"""Cafe rooms for the game (Mac, Nov 26: too bright, the counter blended into the wall): a little less bright, more contrast and color,
and the pale walls and ceiling warmed toward the plan's coffee beige. Only the wall areas change: each is filled from a point on it
and stops at the edges of things, so the counter top, oven, lamps, glass and doorways keep their own colors.
python3 community-cafe/tools/room_tone.py  -> images/cafe-kitchen-room.jpg and images/cafe-packing-room.jpg"""
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter, ImageChops
SEEDS = {   # points on the walls and ceiling (on the 2000 x 1116 picture); ceiling ones are warmed half as much
    'kitchen': ([(60, 300), (60, 650), (300, 220), (380, 500), (760, 620), (740, 180), (1250, 620), (1270, 200), (1450, 200), (1640, 300), (1900, 300), (1950, 700)], [(1000, 40), (300, 40), (1700, 40)]),
    'packing': ([(60, 300), (60, 650), (300, 220), (380, 600), (780, 620), (760, 250), (1250, 620), (1250, 250)], [(1000, 40), (300, 40)]),
}
TINT = (.925, .86, .78)
for name in ('kitchen', 'packing'):
    im = Image.open(f'community-cafe/art/cafe-{name}.jpg').convert('RGB')
    im = ImageEnhance.Brightness(im).enhance(.96); im = ImageEnhance.Contrast(im).enhance(1.12); im = ImageEnhance.Color(im).enhance(1.12)
    masks = []
    for seeds in SEEDS[name]:
        work = im.copy()
        for s in seeds: ImageDraw.floodfill(work, s, (255, 0, 255), thresh=14)
        m = Image.frombytes('L', im.size, bytes(255 if p == (255, 0, 255) else 0 for p in work.getdata()))
        masks.append(m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1)))   # reach the soft edge pixels too
    out = im.copy()
    for m, k in zip(masks, (1, .55)):
        tinted = Image.merge('RGB', [c.point(lambda v, f=f: round(v * (1 - k + k * f))) for c, f in zip(im.split(), TINT)])
        out = Image.composite(tinted, out, m)
    out.save(f'images/cafe-{name}-room.jpg', quality=85, optimize=True); print(name, 'done')
