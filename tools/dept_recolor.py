"""Recolor the new Department Store room (Mac's Nov 26 picture: navy and orange) to the store's colors (lavender walls,
light lavender-gray trim and rods, cream signs, shelves and platforms, coral rug). python3 tools/dept_recolor.py <in> <out.jpg>"""
import sys, colorsys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB').resize((2000, 1125), Image.LANCZOS).crop((0, 4, 2000, 1120))   # 2000 x 1116 like the old room
W, H = im.size; px = im.load(); Y0 = 4
def inside_poly(x, y, P):
    c = False
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
SIGNS = [(266, 308, 104), (580, 322, 78), (876, 322, 78), (1168, 322, 78), (1478, 322, 78), (1750, 304, 102)]
SHELVES = [(462, 690), (762, 990), (1066, 1308), (1378, 1606)]
KEEP = [(80, 700, 150, 780), (390, 640, 510, 775), (125, 570, 375, 760), (430, 520, 735, 650), (1600, 550, 1945, 785)]   # toys, bike, rack: never recolored
for i in range(4): KEEP.append((SHELVES[i][0], 400, SHELVES[i][1], 506))
LW = [(0, 180), (375, 292), (375, 600), (0, 745)]; RW = [(1650, 292), (2000, 180), (2000, 745), (1650, 600)]
def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
def ramp(L, dark, light, l0, l1): t = max(0, min(1, (L - l0) / (l1 - l0))); return mix(dark, light, t)
for y in range(H):
    yy = y + Y0
    for x in range(W):
        r, g, b = px[x, y]; L = .3 * r + .59 * g + .11 * b
        if any(a <= x < c and b0 <= yy < d for a, b0, c, d in KEEP):   # toys stay; only the light wall behind them changes
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if not ((L > 200 or (abs(r - 250) < 22 and abs(g - 170) < 26 and abs(b - 110) < 28)) and 8 <= hh * 360 <= 45 and ((292 <= yy < 600 and 375 <= x < 1650) or inside_poly(x, yy, LW) or inside_poly(x, yy, RW))): continue
            px[x, y] = ramp(L, (190, 165, 220), (240, 228, 250), 150, 240); continue
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255); h *= 360
        rug = ((x - 1000) / 485) ** 2 + ((yy - 930) / 128) ** 2 <= 1
        navy = b > r + 20 and b >= g and s > .2
        if navy:
            px[x, y] = ramp(L, (226, 110, 96), (246, 150, 134), 60, 120) if rug else ramp(L, (160, 146, 182), (200, 188, 216), 60, 120); continue
        if rug:
            if L > 200: px[x, y] = ramp(L, (250, 160, 140), (255, 184, 164), 200, 245)
            continue
        warm = 8 <= h <= 45 and s > .18
        if not warm: continue
        sign = next(((cx, cy, R) for cx, cy, R in SIGNS if (x - cx) ** 2 + (yy - cy) ** 2 <= R * R), None)
        if sign:   # the sign's orange face turns cream; its picture stays
            if L > 178: px[x, y] = ramp(L, (250, 228, 204), (255, 240, 222), 178, 215)
            continue
        shelf = any(a - 6 <= x <= c + 6 and 506 <= yy <= 552 for a, c in SHELVES)
        plat = yy >= 590 and (((x - 290) / 255) ** 2 + ((yy - 780) / 80) ** 2 <= 1 or ((x - 582) / 175) ** 2 + ((yy - 655) / 52) ** 2 <= 1 or ((x - 1772) / 190) ** 2 + ((yy - 785) / 45) ** 2 <= 1)
        if shelf or plat:
            px[x, y] = ramp(L, (236, 208, 184), (255, 236, 214), 120, 185); continue
        wall = (292 <= yy < 600 and 375 <= x < 1650) or inside_poly(x, yy, LW) or inside_poly(x, yy, RW)
        if wall: px[x, y] = ramp(L, (190, 165, 220), (240, 228, 250), 150, 240)
im.save(sys.argv[2], quality=90); print('saved', im.size)
