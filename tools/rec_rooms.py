"""Rec Center rooms (Mac, Dec 5, 2026): the lobby you enter (rec-center-art/lobby.jpg) and the upstairs gym (rec-center-art/upstairs-gym.jpg).
Writes REC_LOBBY, REC_GYM, REC_COURTS (rec-center-art/courts.jpg, through the lobby's glass window and door), REC_FIELD (rec-center-art/field.jpg, through the lobby's back window and door; its field and near goal open soccer/soccer.html, the building goes back to the lobby), REC_LOGO (the building's round dumbbell sign) and REC_GLOW (stairs up, stairs down) into index.html
between the REC_ROOMS markers. Same outline glow as the Play Center (tools/playcenter_glow.py).
Run tools/sharpen_pictures.py after this.   python3 tools/rec_rooms.py [preview.png]"""
import base64, io, json, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

SHAPES = {   # spot box (x, y, w, h) and the outline in room coordinates
  'up': ('lobby', (1350, 325, 480, 500), [   # the staircase on the right of the lobby: rails, steps and the bottom posts (the desk stays out)
    (1360, 765), (1360, 612), (1658, 376), (1695, 382), (1820, 335), (1822, 390), (1704, 432), (1704, 580),
    (1528, 702), (1452, 815), (1425, 815), (1370, 770)]),   # the near side follows the orange stringer under the steps down to the desk (Mac, Dec 6, 2026)
  'down': ('upstairs-gym', (1295, 720, 705, 396), [   # the stair railing at the front right of the gym: the way back down (traced from Mac's red lines, Dec 6, 2026)
    (1303, 727), (1742, 727), (1995, 865), (1995, 1116), (1445, 1116), (1303, 940)]),
  'pt': ('upstairs-gym', (190, 278, 640, 530), [   # the glass physical therapy room (Mac's red lines, Dec 6, 2026)
    (197, 286), (630, 284), (821, 407), (822, 635), (645, 800), (197, 801)]),
  'pingpong': ('lobby', (860, 735, 392, 298), [   # the ping-pong table in the lobby: table tennis (Mac, Dec 6, 2026)
    (900, 755), (955, 741), (1165, 741), (1214, 754), (1215, 800), (1246, 868), (1246, 890), (1218, 892), (1218, 1026), (1197, 1026),
    (1197, 892), (918, 892), (918, 1027), (898, 1027), (898, 890), (867, 889), (867, 870), (899, 800)]),
  'courts': ('lobby', (52, 152, 546, 586), [(52, 152), (485, 320), (498, 330), (598, 366), (598, 730), (568, 736), (500, 738), (475, 720), (460, 700), (230, 702), (200, 692), (150, 680), (90, 692), (52, 696)]),   # the glass window and door at the left of the lobby: the courts (Mac, Dec 6, 2026)
  'field': ('lobby', (710, 355, 413, 340), [(710, 355), (1123, 355), (1123, 695), (762, 695), (756, 640), (745, 580), (726, 562), (710, 566)]),   # the back window: the soccer field (Mac, Dec 6, 2026)
  'fieldDoor': ('lobby', (1170, 355, 156, 370), [(1170, 355), (1326, 355), (1326, 725), (1182, 725), (1182, 560), (1170, 558)]),   # the back door: the soccer field
  'building': ('field', (0, 0, 528, 808), [   # the whole Rec Center building at the left of the field: back into the lobby (Mac, Dec 6, 2026)
    (0, 0), (240, 0), (526, 184), (524, 218), (512, 218), (512, 322), (526, 327), (524, 347), (512, 347), (512, 586),
    (300, 690), (280, 722), (122, 796), (0, 806)]),
  'pitch': ('field', (480, 508, 1520, 544), [   # the soccer field's outside lines, and the near goal: the soccer game (Mac, Dec 6, 2026)
    (818, 510), (1595, 510), (2000, 590), (2000, 1050), (1790, 1050), (1735, 950), (484, 950)]),
  'lobby': ('courts', (45, 358, 495, 390), [(45, 358), (412, 438), (540, 438), (540, 705), (412, 712), (412, 725), (220, 735), (45, 742)]),   # the courts' glass window and doors back into the lobby (Mac's new courts, Dec 6, 2026)
  'hoops': ('courts', (0, 440, 1093, 617), [   # the basketball court inside its lines, and its hoop, backboard and pole: the basketball game (Mac, Dec 6, 2026)
    (771, 440), (900, 440), (900, 522), (870, 522), (870, 686), (1053, 686), (1093, 1057), (0, 1057), (0, 929), (650, 686), (852, 686), (852, 522), (771, 522)]),
}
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

pics = {k: glow(mask(b, p)) for k, (_, b, p) in SHAPES.items()}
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
