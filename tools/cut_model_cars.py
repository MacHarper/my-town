"""Cut Mac's model cars (Dec 7, 2026): play-center-art/model-cars/model-cars-sheet.jpg (2x2) -> items/toy-car-*.webp, each on its stand."""
from PIL import Image
from collections import deque
SRC = 'play-center-art/model-cars/model-cars-sheet.jpg'
NAMES = ['toy-car-classic', 'toy-car-bat', 'toy-car-red', 'toy-car-race']   # left to right, top to bottom
im = Image.open(SRC).convert('RGBA'); W, H = im.size
for k, name in enumerate(NAMES):
    c = im.crop(((k % 2) * W // 2, (k // 2) * H // 2, (k % 2 + 1) * W // 2, (k // 2 + 1) * H // 2)); w, h = c.size; px = c.load()
    seen = bytearray(w * h); q = deque([(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)])
    while q:   # clear the white page from the edges in; soften the edge one step
        x, y = q.popleft()
        if not (0 <= x < w and 0 <= y < h) or seen[y * w + x]: continue
        seen[y * w + x] = 1; r, g, b, a = px[x, y]
        m = min(r, g, b)
        if m < 238: continue
        px[x, y] = (r, g, b, 0 if m > 248 else int((248 - m) * 25)); q.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
    c = c.crop(c.getbbox()); c.thumbnail((440, 440), Image.LANCZOS)
    c.save('items/' + name + '.webp', quality=90); print(name, c.size)
