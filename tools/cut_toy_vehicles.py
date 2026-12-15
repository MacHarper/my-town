"""Cut Mac's toy vehicles (Dec 7, 2026): play-center-art/toy-vehicles/sheet-1.jpg and sheet-2.jpg (3x2 each) -> items/toy-*.webp, each on its stand.
Dec 14, 2026: sheet-4.jpg and sheet-5.jpg replace sheets 1 to 3 (flattest angle, sits best on the closet shelf). python3 tools/cut_toy_vehicles.py sheet-4 cuts only that sheet;
don't run defringe_items.py on these: it smudges corners and brings back its old backup copies."""
import sys
from PIL import Image, ImageFilter
from collections import deque
SHEETS = {'play-center-art/toy-vehicles/sheet-4.jpg': ['toy-bus', 'toy-jeep', 'toy-fire-truck', 'toy-army-truck', 'toy-tour-bus', 'toy-tank'],
          'play-center-art/toy-vehicles/sheet-5.jpg': ['toy-bat-car', 'toy-speedboat', 'toy-pickup', 'toy-monster-truck', 'toy-helicopter', 'toy-submarine']}
for src, names in SHEETS.items():
    if len(sys.argv) > 1 and sys.argv[1] not in src: continue
    im = Image.open(src).convert('RGBA'); W, H = im.size
    for k, name in enumerate(names):
        c = im.crop(((k % 3) * W // 3, (k // 3) * H // 2, (k % 3 + 1) * W // 3, (k // 3 + 1) * H // 2)); w, h = c.size; px = c.load()
        seen = bytearray(w * h); q = deque([(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)])
        while q:   # clear the white page from the edges in; soften the edge one step
            x, y = q.popleft()
            if not (0 <= x < w and 0 <= y < h) or seen[y * w + x]: continue
            seen[y * w + x] = 1; r, g, b, a = px[x, y]
            m = min(r, g, b)
            if m < (246 if name == 'toy-speedboat' else 238): continue   # the boat's deck is nearly white
            px[x, y] = (r, g, b, 0 if m > 248 else int((248 - m) * 25)); q.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
        for y0 in range(h):   # white page showing through holes (roll bars, between wheels): pure white patches closed in by the picture
            for x0 in range(w):
                if seen[y0 * w + x0] or min(px[x0, y0][:3]) < 251: continue
                patch = []; q = deque([(x0, y0)])
                while q:
                    x, y = q.popleft()
                    if not (0 <= x < w and 0 <= y < h) or seen[y * w + x] or min(px[x, y][:3]) < 246: continue
                    seen[y * w + x] = 1; patch.append((x, y)); q.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
                if len(patch) > 8 and name != 'toy-speedboat':
                    print('  hole', name, len(patch), patch[0])
                    for x, y in patch: px[x, y] = px[x, y][:3] + (0,)
        c.putalpha(c.getchannel('A').filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.7)))   # take off the pale edge
        a = c.split()[3].point(lambda v: 255 if v > 40 else 0); c = c.crop(a.getbbox()); c.thumbnail((440, 440), Image.LANCZOS)
        c.save('items/' + name + '.webp', quality=90); print(name, c.size)
