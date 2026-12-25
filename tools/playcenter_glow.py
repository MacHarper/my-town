"""Arcade room outline glows (Mac, Nov 29, 2026): the games bookcase and the game table, traced from images/play-center-room.jpg.
Same glow as the cafe and salon chair (community-cafe/tools/cafe_rooms.py glow()). Writes const PC_GLOW into index.html.
python3 tools/playcenter_glow.py [preview.png]"""
import base64, io, json, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

SHAPES = {   # spot box (x, y, w, h) and the outline in room coordinates
  'crane': ((0, 355, 285, 680), [   # the crane game machine at the left, traced close along its edges (Mac, Nov 29, 2026)
    [(0, 372), (50, 367), (98, 363), (160, 374), (222, 387), (232, 392), (238, 402), (238, 766), (262, 777), (270, 788), (270, 816),
     (240, 836), (238, 926), (200, 950), (150, 980), (97, 1012), (0, 1013)]]),   # bottom kept on the base so the glow follows the floor line (Mac, Nov 29, 2026)
  # the blue and yellow arcade machines, where the crane machine and the next machine don't cover them (Mac, Dec 18, 2026)
  'blue': ((236, 468, 148, 462), [[(200, 484), (237, 476), (264, 469), (270, 475), (370, 480), (371, 512), (334, 562), (344, 640), (382, 694), (382, 722), (368, 742), (368, 866), (272, 926), (200, 925)]]),   # its left side goes on behind the crane machine (Mac, Dec 24, 2026)
  'yellow': ((330, 480, 152, 382), [[(364, 480), (378, 482), (462, 488), (463, 520), (427, 560), (437, 632), (478, 668), (478, 698), (462, 716), (462, 818), (370, 858), (370, 742), (384, 722), (384, 692), (345, 638), (335, 562), (372, 512), (372, 486)]]),
  'games': ((1080, 596, 545, 248), [   # the table, its chairs and the games bookcase as one area: one glow (Mac, Nov 29, 2026)
    [(1093, 648), (1128, 650), (1137, 655), (1168, 640), (1170, 608), (1222, 606), (1228, 640), (1350, 645), (1360, 635), (1372, 628), (1398, 632),
     (1404, 652), (1479, 652), (1530, 658), (1611, 676), (1613, 833), (1595, 836), (1479, 782), (1440, 775), (1402, 772),
     (1385, 778), (1352, 810), (1305, 820), (1280, 800), (1212, 805), (1185, 795), (1135, 802), (1100, 782), (1093, 700)]]),
  'track': ((1600, 250, 362, 748), [   # the open door to the go-kart track at the right: the doorway and its open glass door (Mac, Dec 1, 2026)
    [(1613, 415), (1708, 420), (1708, 318), (1950, 258), (1960, 268), (1960, 992), (1900, 950), (1780, 868), (1778, 862), (1613, 896)]]),
  'window': ((686, 373, 579, 262), [   # the big window onto the go-kart track (Mac, Dec 20, 2026)
    [(686, 373), (1265, 373), (1265, 634), (686, 634)]]),
  'hockey': ((540, 660, 420, 330), 'auto'),   # the air hockey table, traced from the picture itself: its gray and white parts, not the orange floor (Mac, Dec 3, 2026)
}
OCCLUDE = {'blue': [(180, 440), (237, 440), (237, 769), (270, 783), (270, 816), (237, 830), (237, 960), (180, 960)],   # the crane machine and its button shelf stand in front of the blue machine
           'window': [(1171, 660), (1171, 616), (1176, 610), (1200, 607), (1224, 607), (1231, 613), (1231, 660)]}   # the chair's back stands in front of the window: the glow passes behind it
def auto_mask(box):   # the thing's own shape: low-color pixels (grays and whites), biggest piece, holes filled
    x, y, w, h = box; room = Image.open('images/play-center-room.jpg').convert('RGB').crop((x, y, x + w, y + h)); px = room.load()
    m = Image.new('L', (w, h), 0); mp = m.load()
    for j in range(h):
        for i in range(w):
            r, g, b = px[i, j]; mx, mn = max(r, g, b), min(r, g, b)
            if mx - mn < 45 or (mx < 120 and b >= r - 20): mp[i, j] = 255   # grays and whites, and the dark slate frame
    m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))   # close small gaps (puck circles, lines)
    # keep the biggest piece
    seen = set(); best = []
    for j in range(h):
        for i in range(w):
            if mp[i, j] and (i, j) not in seen:
                st, comp = [(i, j)], []; seen.add((i, j))
                while st:
                    a, c = st.pop(); comp.append((a, c))
                    for q in ((a + 1, c), (a - 1, c), (a, c + 1), (a, c - 1)):
                        if 0 <= q[0] < w and 0 <= q[1] < h and mp[q] and q not in seen: seen.add(q); st.append(q)
                if len(comp) > len(best): best = comp
    k = Image.new('L', (w, h), 0); kp = k.load()
    for q in best: kp[q] = 255
    # fill holes: anything not reachable from the edge through empty pixels
    out = set(); st = [(i, j) for i in range(w) for j in (0, h - 1)] + [(i, j) for j in range(h) for i in (0, w - 1)]
    while st:
        q = st.pop()
        if q in out or not (0 <= q[0] < w and 0 <= q[1] < h) or kp[q]: continue
        out.add(q); st += [(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)]
    for j in range(h):
        for i in range(w):
            if (i, j) not in out: kp[i, j] = 255
    big = Image.new('L', (w + 32, h + 32), 0); big.paste(k, (16, 16)); return big
def mask(box, pts):
    if pts == 'auto': return auto_mask(box)
    x, y, w, h = box; m = Image.new('L', (w + 32, h + 32), 0)
    for poly in pts: ImageDraw.Draw(m).polygon([(px - x + 16, py - y + 16) for px, py in poly], fill=255)
    return m
def glow(m):
    inner = m.filter(ImageFilter.MaxFilter(11)); outer = m.filter(ImageFilter.MaxFilter(23))
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(ring, inner.point(lambda v: 63 if v > 128 else 0))
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return im
def behind(im, box, poly):   # cut the thing in front out of a finished glow
    x, y = box[:2]; a = im.getchannel('A'); ImageDraw.Draw(a).polygon([(px - x + 16, py - y + 16) for px, py in poly], fill=0); im.putalpha(a); return im
def url(im):
    b = io.BytesIO(); im.save(b, 'WEBP', lossless=True); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

pics = {k: glow(mask(b, p)) for k, (b, p) in SHAPES.items()}
for k, poly in OCCLUDE.items(): behind(pics[k], SHAPES[k][0], poly)
if len(sys.argv) > 1:   # preview: both glows (made strong) over the room
    room = Image.open('images/play-center-room.jpg').convert('RGBA')
    for k, (b, p) in SHAPES.items():
        g = pics[k]; g.putalpha(g.getchannel('A').point(lambda v: min(255, v * 3))); room.alpha_composite(g, (b[0] - 16, b[1] - 16))
    room.crop((0, 240, 2000, 1060)).convert('RGB').save(sys.argv[1]); sys.exit()
s = open('index.html').read(); line = 'const PC_GLOW = ' + json.dumps({k: url(v) for k, v in pics.items()}) + ';'
s = re.sub(r'const PC_GLOW = .*;', lambda m: line, s) if 'const PC_GLOW = ' in s else s.replace('const CAFE_GLOW = ', line + '\nconst CAFE_GLOW = ', 1)
open('index.html', 'w').write(s); print('PC_GLOW written')
