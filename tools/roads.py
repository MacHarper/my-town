"""Draws the My Town road map (roundabout layout) as a sharp PNG. Change the numbers and rerun.
python3 tools/roads.py  ->  images/roads-5760.png and images/roads-layout.json (for car lanes)"""
import math, json
from PIL import Image, ImageDraw
W, H, SS = 3840, 2160, 3                       # layout size; drawn at 3x then shrunk to OUT x for smooth edges
OUT = 1.5                                      # saved 1.5x bigger (5760x3240) so the map stays sharp (Mac, Dec 17, 2026)
ROAD, WALK = 150, 34                           # road width, sidewalk width on each side
GRASS, GRAY, CREAM, WHITE = (157, 197, 109), (158, 158, 160), (210, 214, 215), (255, 255, 255)   # CREAM: now the school sidewalk gray (Mac, Dec 17, 2026)
EDGE = (192, 197, 199)                         # faint line where sidewalk meets grass
CURB_R, WALK_R = 34, 46                        # how round the corners are where roads meet
DOWN = 112                                      # the roads sit this much lower than the middle: less road at the bottom, more room on top (Mac, Dec 18, 2026)
CX, CY = W / 2, H / 2 + DOWN
RB = 300                                       # roundabout: radius of the road's middle line
RING = (CX - 1040, CY - 600, CX + 1040, CY + 600)   # ring road middle line box
RR = 260                                       # ring road corner radius (middle line)
DASH, GAP, DW = 64, 48, 11                     # dash length, gap, thickness

s = lambda v: v * SS
from PIL import ImageFilter
def mask(width, island):
    m = Image.new('L', (W * SS, H * SS), 0); md = ImageDraw.Draw(m); w = s(width)
    md.rectangle([s(CX) - w / 2, 0, s(CX) + w / 2, s(H)], fill=255)
    md.rectangle([0, s(CY) - w / 2, s(W), s(CY) + w / 2], fill=255)
    x0, y0, x1, y1 = RING
    md.rounded_rectangle([s(x0) - w / 2, s(y0) - w / 2, s(x1) + w / 2, s(y1) + w / 2], radius=s(RR) + w / 2, outline=255, width=int(w))
    md.ellipse([s(CX - RB) - w / 2, s(CY - RB) - w / 2, s(CX + RB) + w / 2, s(CY + RB) + w / 2], fill=255)
    md.ellipse([s(CX - island), s(CY - island), s(CX + island), s(CY + island)], fill=0)
    return m
def rounded(m, r, cut=128):
    """Round the inside corners where roads meet: blur, then a soft threshold (smooth edges)."""
    b = m.filter(ImageFilter.GaussianBlur(s(r) / 2.2))
    return b.point(lambda v: max(0, min(255, (v - cut) * 64 + 128)))
r_in = RB - ROAD / 2
walk = mask(ROAD + 2 * WALK, r_in - WALK); road = mask(ROAD, r_in)
im = Image.new('RGB', (W * SS, H * SS), GRASS)
im.paste(EDGE, mask=rounded(walk, WALK_R, 112))  # faint edge line just outside the sidewalk
im.paste(CREAM, mask=rounded(walk, WALK_R))
im.paste(GRAY, mask=rounded(road, CURB_R))
d = ImageDraw.Draw(im)

# ---- dashed middle lines ----
def ring_path():
    x0, y0, x1, y1 = RING; R = RR; P = []
    def arc(cx, cy, a0, a1):
        for i in range(0, 91):
            a = math.radians(a0 + (a1 - a0) * i / 90); P.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    P.append((x0 + R, y0)); P.append((x1 - R, y0)); arc(x1 - R, y0 + R, -90, 0)
    P.append((x1, y1 - R)); arc(x1 - R, y1 - R, 0, 90)
    P.append((x0 + R, y1)); arc(x0 + R, y1 - R, 90, 180)
    P.append((x0, y0 + R)); arc(x0 + R, y0 + R, 180, 270)
    return P
def circle_path(r):
    return [(CX + r * math.cos(math.radians(a / 4)), CY + r * math.sin(math.radians(a / 4))) for a in range(0, 1441)]
def straight(p, q):
    return [p, q]
def dashes(P, skip):
    """Walk along polyline P, drawing dashes; skip(x, y) -> True where no dash goes (crossings)."""
    seg = []; pos = 0.0; on = True; left = DASH
    def flush():
        if len(seg) >= 2 and not any(skip(x, y) for x, y in (seg[0], seg[-1], seg[len(seg) // 2])):
            pts = [(s(x), s(y)) for x, y in seg]
            d.line(pts, fill=WHITE, width=s(DW), joint='curve')
            for x, y in (pts[0], pts[-1]):
                r = s(DW) / 2; d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        L = math.hypot(bx - ax, by - ay); t = 0.0
        while t < L:
            step = min(left, L - t); x, y = ax + (bx - ax) * (t / L), ay + (by - ay) * (t / L)
            if on: seg.append((x, y))
            t += step; left -= step
            if left <= 1e-6:
                if on: seg.append((ax + (bx - ax) * (t / L), ay + (by - ay) * (t / L))); flush(); seg.clear()
                on = not on; left = DASH if on else GAP
        if on: seg.append((bx, by))
near = ROAD / 2 + 30
def on_main(x, y): return abs(x - CX) < near or abs(y - CY) < near
def in_rb(x, y): return math.hypot(x - CX, y - CY) < RB + ROAD / 2 + 30
def on_ring(x, y):
    x0, y0, x1, y1 = RING
    return (min(abs(x - x0), abs(x - x1)) < near and y0 - near < y < y1 + near) or (min(abs(y - y0), abs(y - y1)) < near and x0 - near < x < x1 + near)
dashes(ring_path(), on_main)
# roundabout: evenly spaced dashes all the way around
def circle_dashes(r):
    n = round(2 * math.pi * r / (DASH + GAP)); step = 2 * math.pi / n; da = DASH / r
    for i in range(n):
        a0 = i * step
        seg = [(CX + r * math.cos(a0 + da * k / 12), CY + r * math.sin(a0 + da * k / 12)) for k in range(13)]
        pts = [(s(x), s(y)) for x, y in seg]
        d.line(pts, fill=WHITE, width=s(DW), joint='curve')
        for x, y in (pts[0], pts[-1]):
            rr = s(DW) / 2; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=WHITE)
circle_dashes(RB)
# main roads: dashes centered in each stretch between crossings, so short stretches still get dashes
def centered(p, q):
    L = math.hypot(q[0] - p[0], q[1] - p[1]); n = int((L + GAP) // (DASH + GAP))
    if n < 1: return
    start = (L - (n * DASH + (n - 1) * GAP)) / 2
    for i in range(n):
        t0 = (start + i * (DASH + GAP)) / L; t1 = t0 + DASH / L
        a = (s(p[0] + (q[0] - p[0]) * t0), s(p[1] + (q[1] - p[1]) * t0)); b = (s(p[0] + (q[0] - p[0]) * t1), s(p[1] + (q[1] - p[1]) * t1))
        d.line([a, b], fill=WHITE, width=s(DW))
        for x, y in (a, b):
            rr = s(DW) / 2; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=WHITE)
m = 14                                         # space between a dash and a crossing
x0, y0, x1, y1 = RING; e = ROAD / 2 + m; ro = RB + ROAD / 2 + m
for a, b in [(0, y0 - e), (y0 + e, CY - ro), (CY + ro, y1 - e), (y1 + e, H)]:
    centered((CX, a), (CX, b))
for a, b in [(0, x0 - e), (x0 + e, CX - ro), (CX + ro, x1 - e), (x1 + e, W)]:
    centered((a, CY), (b, CY))

im = im.resize((round(W * OUT), round(H * OUT)), Image.LANCZOS)
im.save('images/roads-5760.png', optimize=True)
json.dump({'size': [W, H], 'road': ROAD, 'walk': WALK, 'center': [CX, CY], 'roundabout_r': RB,
           'ring_box': RING, 'ring_corner_r': RR, 'note': 'all are middle lines of the roads, in pixels of the 3840x2160 picture'},
          open('images/roads-layout.json', 'w'), indent=1)
print('saved images/roads-5760.png')
