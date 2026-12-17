"""Remove outer outlines where an object meets the wall or floor: outline pixels take the object's own fill color,
then the new edge is smoothed so it isn't jagged. Thin things with no fill (stems, hoses, cords) stay.
python3 tools/room_outlines.py in.jpg out.png
Made for the Vet Clinic room (images/vet-room.jpg comes from the 2000-wide Gemini picture). Regions and colors are for that room."""
import sys
from PIL import Image, ImageFilter, ImageChops, ImageDraw

WALL, FLOOR = (190, 229, 202), None
def near(p, c, t): return all(abs(p[i] - c[i]) < t[i] for i in range(3))
def is_wall_or_floor(p):
    r, g, b = p
    return near(p, WALL, (28, 22, 26)) or (r > 225 and 150 < g < 205 and 90 < b < 150)

# region: (box, boxes to leave alone, extra colors that count as "outside" in this region)
REG = {
    "plant": ((0, 360, 235, 745), [(150, 515, 235, 745)], []),
    "sink":  ((1375, 365, 1645, 745), [(1480, 365, 1560, 475)], [((206, 204, 205), (16, 16, 18))]),   # the tub's gray next to the sink
    "tub":   ((1600, 330, 2000, 800), [(1810, 330, 1930, 520)], []),
    "shelf": ((1000, 330, 1240, 745), [], []),
    "scale": ((1230, 680, 1410, 750), [], []),
}

def clean(im):
    out = im.copy()
    for name, (b, skip, extra) in REG.items():
        c = im.crop(b); W, H = c.size
        outside = lambda p: is_wall_or_floor(p) or any(near(p, col, t) for col, t in extra)
        closed = c.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))
        gain = ImageChops.subtract(closed.convert("L"), c.convert("L")).point(lambda v: 255 if v > 30 else 0)
        bgm = Image.frombytes("L", c.size, bytes(255 if outside(p) else 0 for p in c.getdata()))
        O = ImageChops.multiply(gain, bgm.filter(ImageFilter.MaxFilter(13))).filter(ImageFilter.MaxFilter(3))
        d = ImageDraw.Draw(O)
        for s in skip: d.rectangle([s[0] - b[0], s[1] - b[1], s[2] - b[0], s[3] - b[1]], fill=0)
        o = O.load(); bg = bgm.load(); px = c.load()
        known, todo = {}, {(x, y) for y in range(H) for x in range(W) if o[x, y] > 128 and not bg[x, y]}
        for _ in range(5):   # grow the object's own color into the outline, a pixel at a time
            new = {}
            for (x, y) in todo:
                acc = [0, 0, 0, 0]
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                    q = (x + dx, y + dy)
                    if 0 <= q[0] < W and 0 <= q[1] < H:
                        if q in known: col = known[q]
                        elif o[q] <= 128 and not bg[q]: col = px[q]
                        else: continue
                        acc[0] += col[0]; acc[1] += col[1]; acc[2] += col[2]; acc[3] += 1
                if acc[3]: new[(x, y)] = tuple(v // acc[3] for v in acc[:3])
            known.update(new); todo -= set(new)
        for q, col in known.items(): px[q] = col
        # smooth the new edge: soften only a thin band around the changed pixels
        ch = Image.new("L", c.size, 0); cp = ch.load()
        for q in known: cp[q] = 255
        band = ch.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.6))
        c = Image.composite(c.filter(ImageFilter.GaussianBlur(.7)), c, band)
        out.paste(c, b[:2]); print(name, len(known), "fixed,", len(todo), "kept")
    return out

if __name__ == "__main__":
    clean(Image.open(sys.argv[1]).convert("RGB")).save(sys.argv[2])
