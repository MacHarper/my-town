"""Department Store room in the colors of its building (Mac, Dec 16, 2026): coral side walls, alcoves in the soft green of the
building's bushes, brick red signs and platforms. Only those parts change; the toys, clothes, shelves and floor stay the same.
python3 tools/dept_warm.py <room before.webp> <out.webp> [alcove r,g,b]"""
import sys
from PIL import Image, ImageFilter
SRC, OUT = sys.argv[1], sys.argv[2]
im = Image.open(SRC).convert('RGB'); W, H = im.size; K = W / 1500; P = im.load()
WALL, CORAL = (184, 222, 241), (244, 168, 138)
SAGE = tuple(int(v) for v in sys.argv[3].split(',')) if len(sys.argv) > 3 else (197, 214, 178)
REF, BRICK = (255, 130, 104), (205, 96, 82)                         # the old coral, the building's brick red
FACE, BROWN, CREAM, DARK = (254, 237, 229), (210, 135, 94), (255, 241, 218), (184, 80, 68)
RINGS = [(127, 221, 60, 74), (420, 235, 64, 64), (666, 235, 64, 64), (851, 235, 64, 64), (1092, 235, 64, 64), (1376, 221, 60, 74)]
FACES = [(133, 221, 41, 58), (420, 235, 50, 50), (666, 235, 50, 50), (851, 235, 50, 50), (1092, 235, 50, 50), (1369, 221, 41, 58)]
cl = lambda v: 0 if v < 0 else 1 if v > 1 else v
def zone(x, y):   # which wall a spot (1500 wide) is on
    if y < 690 and (x < 192 or x > 1308): return CORAL
    if 226 < y < 572 and (290 < x < 550 or 962 < x < 1222): return SAGE
flat = Image.new('L', (W, H), 0); F = flat.load()
for j in range(int(690 * K)):
    y = j / K
    for i in range(W):
        p = P[i, j]
        if abs(p[0] - 184) < 16 and abs(p[1] - 222) < 16 and abs(p[2] - 241) < 16 and zone(i / K, y): F[i, j] = 255
near = flat.filter(ImageFilter.MaxFilter(17)); N = near.load(); out = im.copy(); Q = out.load()
def coral(p, ring):   # how much of a pixel is the old coral: not the floor (lighter), not the toys (redder or more orange)
    r, g, b = p
    if r < 140 or g < r * .34: return 0
    return cl((r - 140) / 20) * (cl((r - g - 45) / 50) if ring else cl((.63 - g / r) / .08) * cl((b / g - .66) / .08))
def on_plat(x, y): return (225 < x < 585 and 512 < y < 718) or (755 < x < 945 and 570 < y < 612)
# the platforms' faces, without the thin edges of the toys on them
pm = Image.new('L', (W, H), 0); M = pm.load()
for j in range(int(512 * K), int(718 * K)):
    for i in range(int(225 * K), int(945 * K)):
        if on_plat(i / K, j / K) and coral(P[i, j], False) > .5: M[i, j] = 255
pm = pm.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MaxFilter(21)); M = pm.load()
for j in range(int(720 * K)):
    y = j / K; row = [c for c in RINGS if abs(y - c[1]) < c[3] * 1.2]
    for i in range(W):
        x = i / K; r, g, b = p = P[i, j]; z = zone(x, y)
        if z and r > 112 and b - r < 78 and 130 < g < 251:   # the wall and its shadows: same light and dark, new color; nothing blue is left at the edges
            side = z == CORAL; signs = any(((x - c[0]) / c[2]) ** 2 + ((y - c[1]) / c[3]) ** 2 < 1.4 for c in row)
            if N[i, j] or signs or (side and ((y > 300 and (x < 62 or x > 1438)) or y > 560)):
                t = 1 if F[i, j] else cl((b - r - 2) / 12); k = min(1.04, g / 222)
                if t: Q[i, j] = tuple(min(255, round(c * (1 - t) + n * k * t)) for c, n in zip(p, z))
        ring = None
        for c in row:
            if ((x - c[0]) / c[2]) ** 2 + ((y - c[1]) / c[3]) ** 2 < 1: ring = c
        if ring:
            f = FACES[RINGS.index(ring)]
            if ((x - f[0]) / f[2]) ** 2 + ((y - f[1]) / f[3]) ** 2 < 1:   # the sign's cream middle and its picture
                t = cl((FACE[2] - b) / (FACE[2] - BROWN[2])); Q[i, j] = tuple(round(a * (1 - t) + d * t) for a, d in zip(CREAM, DARK)); continue
        if ring or (on_plat(x, y) and M[i, j]):
            t = coral(p, ring)
            if t:
                k = [c * n / o for c, n, o in zip(p, BRICK, REF)] if b < 112 else [c + (n - o) * cl((r - b) / 151) for c, n, o in zip(p, BRICK, REF)]
                Q[i, j] = tuple(max(0, min(255, round(c * (1 - t) + n * t))) for c, n in zip(p, k))
out.save(OUT, quality=90, method=6); print('saved', OUT, out.size)
