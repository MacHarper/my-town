"""Make community-cafe/art/items/box-closed-plain.png: the closed box with its tape painted over in the box's own colors
(the tape shows up as you rub the tape roll). python3 community-cafe/tools/box_plain.py"""
from PIL import Image, ImageDraw
im = Image.open('community-cafe/art/items/box-closed.png').convert('RGBA'); W, H = im.size; px = im.load()
region = Image.new('L', im.size, 0); ImageDraw.Draw(region).polygon([(70, 60), (330, 0), (372, 30), (150, 125), (148, 205), (78, 205)], fill=255); rg = region.load()
from PIL import ImageFilter
m = Image.new('L', im.size, 0); mp = m.load()
for y in range(H):
    for x in range(W):
        if rg[x, y] and px[x, y][3] > 200 and px[x, y][1] > 160: mp[x, y] = 255
m = m.filter(ImageFilter.MaxFilter(9)); mp = m.load()   # the tape's soft edges and shadow too
tape = {(x, y) for y in range(H) for x in range(W) if mp[x, y] and rg[x, y] and px[x, y][3] > 200}
known = {}
for _ in range(60):   # grow the box color into the tape a pixel at a time
    new = {}
    for (x, y) in tape:
        acc = [0, 0, 0, 0]
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if 0 <= q[0] < W and 0 <= q[1] < H and px[q][3] > 200:
                c = known.get(q) or (px[q][:3] if q not in tape else None)
                if c: acc[0] += c[0]; acc[1] += c[1]; acc[2] += c[2]; acc[3] += 1
        if acc[3]: new[(x, y)] = tuple(v // acc[3] for v in acc[:3])
    known.update(new); tape -= set(new)
    if not tape: break
for q, c in known.items(): px[q] = c + (px[q][3],)
im.save('community-cafe/art/items/box-closed-plain.png'); print('painted', len(known), 'left', len(tape))
