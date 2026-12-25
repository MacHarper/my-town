"""Rec Center rooms (Mac, Dec 5, 2026): the lobby you enter (rec-center-art/lobby.jpg) and the upstairs gym (rec-center-art/upstairs-gym.jpg).
Writes REC_LOBBY, REC_GYM, REC_COURTS (rec-center-art/courts.jpg, through the lobby's glass window and door), REC_FIELD (rec-center-art/field.jpg, through the lobby's back window and door; its field and near goal open soccer/soccer.html, the building goes back to the lobby), REC_LOGO (the building's round dumbbell sign) and REC_GLOW (stairs up, stairs down) into index.html
between the REC_ROOMS markers. Same outline glow as the Arcade (tools/playcenter_glow.py).
Run tools/sharpen_pictures.py after this.   python3 tools/rec_rooms.py [preview.png]"""
import base64, io, json, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

SHAPES = {   # spot box (x, y, w, h) and the outline in room coordinates
  'up': ('lobby', (1350, 325, 480, 505), [   # the staircase on the right of the lobby: rails, steps and the stringer down to the floor; the plant, desk and monitor in front hide it (Mac, Dec 7, 2026)
    (1360, 765), (1360, 612), (1658, 376), (1695, 382), (1820, 335), (1822, 390), (1704, 432), (1704, 580),
    (1442, 822), (1425, 818), (1370, 770)]),
  'down': ('upstairs-gym', (1295, 720, 705, 396), [   # the stair railing at the front right of the gym: the way back down (traced from Mac's red lines, Dec 6, 2026)
    (1303, 727), (1742, 727), (1995, 865), (1995, 1116), (1445, 1116), (1303, 940)]),
  'pt': ('upstairs-gym', (190, 278, 640, 530), [   # the glass physical therapy room (Mac's red lines, Dec 6, 2026)
    (197, 286), (630, 284), (821, 407), (822, 635), (645, 800), (197, 801)]),
  'pingpong': ('lobby', (860, 735, 392, 298), [   # the ping-pong table in the lobby: table tennis (Mac, Dec 6, 2026)
    (900, 755), (955, 741), (1165, 741), (1214, 754), (1215, 800), (1246, 868), (1246, 890), (1218, 892), (1218, 1026), (1197, 1026),
    (1197, 892), (918, 892), (918, 1027), (898, 1027), (898, 890), (867, 889), (867, 870), (899, 800)]),
  'courts': ('lobby', (52, 150, 550, 768), [(55, 152), (482, 330), (498, 334), (600, 366), (600, 740), (482, 745), (55, 915)]),   # the glass window and door at the left of the lobby, down to the floor: the courts (Mac, Dec 7, 2026; the furniture in front hides the glow, OCCLUDE)
  'field': ('lobby', (708, 353, 417, 344), [(710, 355), (1123, 355), (1123, 695), (710, 695)]),   # the back window: the soccer field; the plant in front hides it (Mac, Dec 7, 2026)
  'fieldDoor': ('lobby', (1168, 353, 160, 374), [(1170, 355), (1326, 355), (1326, 725), (1170, 725)]),   # the back door: the soccer field; the water cooler in front hides it (Mac, Dec 7, 2026)
  'building': ('field', (0, 0, 524, 862), [   # the whole Rec Center building at the left of the field: back into the lobby (traced from Mac's red lines, Dec 6, 2026)
    (0, 0), (228, 0), (522, 191), (522, 602), (4, 860), (0, 860)]),
  'pitch': ('field', (494, 522, 1506, 524), [   # the soccer field's outside lines, and the near goal: the soccer game (traced from Mac's red lines, Dec 6, 2026)
    (822, 524), (1593, 524), (2000, 598), (2000, 1044), (1816, 1044), (1667, 942), (496, 941)]),
  'lobby': ('courts', (45, 358, 495, 390), [(45, 358), (412, 438), (540, 438), (540, 705), (412, 712), (412, 725), (220, 735), (45, 742)]),   # the courts' glass window and doors back into the lobby (Mac's new courts, Dec 6, 2026)
  'hoops': ('courts', (0, 440, 1093, 617), [   # the basketball court inside its lines, and its hoop, backboard and pole: the basketball game (Mac, Dec 6, 2026)
    (771, 440), (900, 440), (900, 522), (870, 522), (870, 686), (1053, 686), (1093, 1057), (0, 1057), (0, 929), (650, 686), (852, 686), (852, 522), (771, 522)]),
  'tennis': ('courts', (1176, 684, 824, 302), [   # the tennis court inside its outside lines, and its net: tennis and pickleball (Mac, Dec 24, 2026)
    (1182, 688), (1568, 688), (1590, 695), (1872, 693), (1872, 777), (2000, 817), (2000, 981), (1497, 981), (1278, 776), (1231, 776), (1231, 736)]),
}
# Things standing in front of a glowing window or door (Mac, Dec 7, 2026): the glow goes behind them, as if it skips that part.
# For each shape: (box in the room, test for the thing's colors) — the plant, the blue sofa and the orange chair in front of the courts window and door.
OCCLUDE = {'courts': [((40, 680, 262, 1012), lambda r, g, b: (g > r + 15 and g > b + 10) or (r > 150 and 60 < g < 125 and b < 95)),
                      ((205, 698, 578, 978), lambda r, g, b: b > r + 60 and b > 110 and r < 100),
                      ((552, 652, 722, 832), lambda r, g, b: r > 195 and 85 < g < 175 and b < 95)],
            'field': [((660, 540, 760, 730), lambda r, g, b: (g > r + 15 and g > b + 10) or (r > 150 and 60 < g < 115 and b < 95))],                                  # the plant at the window's left
            'fieldDoor': [[(1128, 550), (1178, 550), (1180, 606), (1188, 610), (1188, 740), (1120, 740), (1120, 610), (1127, 606)]],   # the water cooler
            'up': [((1432, 676, 1542, 842), lambda r, g, b: (g > r + 15 and g > b + 10) or (r > 150 and 60 < g < 115 and b < 95)),                                    # the plant at the foot of the stairs
                   [(1516, 702), (1545, 686), (1885, 752), (1885, 1010), (1516, 1010)],   # the desk
                   [(1618, 606), (1722, 606), (1722, 706), (1618, 706)]],         # the monitor on the desk
            'lobby': [((35, 725, 230, 805), lambda r, g, b: (r > 180 and 80 < g < 150 and b < 80) or (b > r + 40 and r < 90))],   # the courts: the ball cart in front of the glass
            'tennis': [[(1694, 1002), (1700, 986), (1738, 976), (1776, 984), (1800, 1000)]],   # the racket on the bench at the front
            'pt': [[(0, 655), (235, 655), (240, 700), (262, 745), (280, 760), (280, 850), (0, 850)],   # the gym: the dumbbell rack
                   [(310, 792), (628, 792), (628, 915), (310, 915)],                                 # the weight bench
                   ((760, 618, 905, 810), lambda r, g, b: (r > 190 and 80 < g < 170 and b < 90) or (b > r + 30 and r < 110))],   # the bike
            'building': [((335, 555, 425, 700), lambda r, g, b: (g > r + 15 and g > b + 10) or (r > 150 and 60 < g < 115 and b < 95)),   # the field: the potted plant
                         [(425, 588), (508, 580), (508, 665), (425, 668)], [(472, 560), (498, 560), (502, 600), (468, 600)],   # the ball rack and the cone
                         [(0, 712), (122, 712), (125, 860), (0, 862)]]}               # the trash cans
# an entry is (box, color test) for a thing picked out by its colors, or a list of points for a thing traced by hand
def hide_behind(k, room, box, im):
    """takes the glow off wherever furniture stands in front of it"""
    if k not in OCCLUDE: return im
    src = Image.open(f'rec-center-art/{room}.jpg').convert('RGB'); px = src.load()
    m = Image.new('L', src.size, 0); mp = m.load()
    for o in OCCLUDE[k]:
        if isinstance(o, list): ImageDraw.Draw(m).polygon(o, fill=255); continue
        (x0, y0, x1, y1), test = o
        for y in range(y0, min(y1, src.size[1])):
            for x in range(x0, x1):
                if test(*px[x, y]): mp[x, y] = 255
    m = m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1))
    x, y, w, h = box; cut = m.crop((x - 16, y - 16, x - 16 + im.size[0], y - 16 + im.size[1]))
    im.putalpha(ImageChops.multiply(im.getchannel('A'), ImageChops.invert(cut))); return im
def mask(box, pts):
    x, y, w, h = box; m = Image.new('L', (w + 32, h + 32), 0)
    ImageDraw.Draw(m).polygon([(px - x + 16, py - y + 16) for px, py in pts], fill=255); return m
def glow(m):
    inner = m.filter(ImageFilter.MaxFilter(11)); outer = m.filter(ImageFilter.MaxFilter(23))
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(ring, inner.point(lambda v: 63 if v > 128 else 0))
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return im
def logo():   # Mac's icon (Dec 6, 2026): the orange dumbbell on a blue circle, cut off its white background
    im = Image.open('rec-center-art/logo-source.png').convert('RGBA'); px = im.convert('RGB').load(); w, h = im.size
    blue = [(i, j) for j in range(0, h, 2) for i in range(0, w, 2) if px[i, j][2] > px[i, j][0] + 60]
    x0, x1 = min(p[0] for p in blue), max(p[0] for p in blue); y0, y1 = min(p[1] for p in blue), max(p[1] for p in blue)
    S = 4; m = Image.new('L', (w * S, h * S), 0); ImageDraw.Draw(m).ellipse((x0 * S, y0 * S, (x1 + 2) * S, (y1 + 2) * S), fill=255)
    im.putalpha(m.resize((w, h), Image.LANCZOS))
    return im.crop((x0, y0, x1 + 2, y1 + 2)).resize((240, 240), Image.LANCZOS)
def sign_logo():   # the first logo: the round hanging sign from the building picture, made round and cut out
    src = Image.open('images/rec-center-source.jpg').convert('RGB').crop((1145, 690, 1240, 840)); px = src.load(); w, h = src.size
    m = Image.new('L', (w, h), 0); mp = m.load()
    for j in range(h):
        for i in range(w):
            r, g, b = px[i, j]
            if r > 150 and r - b > 40: mp[i, j] = 255   # the tan wood
    m = m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    bb = m.getbbox(); m = m.crop(bb); src = src.crop(bb)
    # fill the dumbbell hole: the disc is convex, so fill each row between its first and last wood pixel
    mp = m.load(); W, H = m.size
    for j in range(H):
        xs = [i for i in range(W) if mp[i, j]]
        for i in range(xs[0], xs[-1] + 1) if xs else []: mp[i, j] = 255
    S = 4; big = src.resize((W * S, H * S), Image.LANCZOS); bm = m.resize((W * S, H * S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2))
    out = big.convert('RGBA'); out.putalpha(bm)
    side = max(out.size); out = out.resize((side, side), Image.LANCZOS)   # the sign hangs sideways a little: make it round
    out = out.resize((960, 960), Image.LANCZOS)
    cx, cy, R = 960 * FACE[0], 960 * FACE[1], 960 * FACE[2]   # only the sign's front face: a clean circle, no side edge or hanger
    cm = Image.new('L', (960, 960), 0); ImageDraw.Draw(cm).ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
    out.putalpha(ImageChops.multiply(out.getchannel('A'), cm.filter(ImageFilter.GaussianBlur(1.5))))
    return out.crop((round(cx - R), round(cy - R), round(cx + R), round(cy + R))).resize((240, 240), Image.LANCZOS)
FACE = (.61, .52, .40)
def url(im, fmt='WEBP', **kw):
    b = io.BytesIO(); im.save(b, fmt, **kw); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()

pics = {k: hide_behind(k, n, b, glow(mask(b, p))) for k, (n, b, p) in SHAPES.items()}
if len(sys.argv) > 1:   # preview: the glows (made strong) over both rooms, and the logo
    sheet = Image.new('RGB', (2000 + 260, 1116 * 2), 'white'); rooms = []
    for name in ('lobby', 'upstairs-gym', 'courts', 'field'):
        room = Image.open(f'rec-center-art/{name}.jpg').convert('RGBA')
        for k, (n, b, p) in SHAPES.items():
            if n != name: continue
            g = pics[k].copy(); g.putalpha(g.getchannel('A').point(lambda v: min(255, v * 3))); room.alpha_composite(g, (b[0] - 16, b[1] - 16))
        rooms.append(room.resize((1000, 558)))
    for i, r in enumerate(rooms): sheet.paste(r.convert('RGB'), (0, i * 558))
    lg = logo(); sheet.paste(lg, (1020, 20), lg); sheet.crop((0, 0, 1280, 2232)).save(sys.argv[1]); sys.exit()
q = dict(quality=88, optimize=True, progressive=True)
block = '\n'.join([
  '// REC_ROOMS start (made by tools/rec_rooms.py)',
  f"const REC_LOBBY = '{url(Image.open('rec-center-art/lobby.jpg').convert('RGB'), 'JPEG', **q)}';",
  f"const REC_GYM = '{url(Image.open('rec-center-art/upstairs-gym.jpg').convert('RGB'), 'JPEG', **q)}';",
  f"const REC_COURTS = '{url(Image.open('rec-center-art/courts.jpg').convert('RGB'), 'JPEG', **q)}';",   # Mac's basketball and tennis courts (Dec 6, 2026)
  f"const REC_FIELD = '{url(Image.open('rec-center-art/field.jpg').convert('RGB'), 'JPEG', **q)}';",   # Mac's soccer field behind the Rec Center (Dec 6, 2026)
  f"const REC_LOGO = '{url(logo(), 'WEBP', quality=90)}';",
  'const REC_GLOW = ' + json.dumps({k: url(v, 'WEBP', lossless=True) for k, v in pics.items()}) + ';',
  '// REC_ROOMS end'])
s = open('index.html').read()
if '// REC_ROOMS start' in s: s = re.sub(r'// REC_ROOMS start.*?// REC_ROOMS end', lambda m: block, s, flags=re.S)
else: s = s.replace('const ROOMS = {', block + '\nconst ROOMS = {', 1)
open('index.html', 'w').write(s); print('REC_ROOMS written', len(s) // 1024, 'KB')
