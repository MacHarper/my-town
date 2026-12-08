"""Embed the Hospital rooms in index.html (between HOSPITAL_ROOMS start/end): the lobby (images/hospital-lobby.jpg) with an
outline glow on the open double doors, the exam room without tools (images/hospital-exam.jpg), and the three tools cut from
Mac's tool picture (hospital-art/tools-sheet.jpg), sized and placed where they sit in hospital-art/exam-with-tools.jpg.
python3 tools/hospital_rooms.py"""
import base64, io, json, re
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageMath

def b64(im, fmt='WEBP', **kw):
    b = io.BytesIO(); im.save(b, fmt, **kw); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()

def ring(mask, pad):
    """the room glow (same as cafe_rooms.py): a thin soft #fff6b0 line just outside the outline, faint fill over the thing"""
    m = Image.new('L', (mask.width + 2 * pad, mask.height + 2 * pad), 0); m.paste(mask, (pad, pad))
    inner = m.filter(ImageFilter.MaxFilter(11)); outer = m.filter(ImageFilter.MaxFilter(23))
    r = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(r, inner.point(lambda v: 63 if v > 128 else 0))
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return im

def defringe(t, shrink=3):
    """no light rim around a cut-out (Mac, Nov 29, 2026: the stethoscope and clipboard had a faint white outline):
    the edge pixels take the color of the solid picture just inside them, and the edge moves in a pixel or two"""
    a = t.getchannel('A'); solid = a.point(lambda v: 255 if v > 200 else 0).filter(ImageFilter.MinFilter(shrink))
    den = solid.filter(ImageFilter.BoxBlur(6)); chans = []
    for c in t.convert('RGB').split():
        num = ImageChops.multiply(c, solid).filter(ImageFilter.BoxBlur(6))
        f = ImageMath.unsafe_eval("convert(min(n * 255 / max(d, 1), 255), 'L')", n=num, d=den)
        chans.append(Image.composite(c, f, solid))
    out = Image.merge('RGB', chans)
    out.putalpha(ImageChops.darker(a, solid.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7)))); return out

# the lobby's double doors, closed (Mac's new lobby, Dec 4, 2026); tapping them shows them open for a moment, then the hallway
P = [(1604, 330), (1944, 290), (1944, 892), (1604, 830)]
x0, y0 = min(p[0] for p in P), min(p[1] for p in P); x1, y1 = max(p[0] for p in P), max(p[1] for p in P)
DOOR = [round(x0), round(y0), round(x1 - x0), round(y1 - y0)]
m = Image.new('L', (DOOR[2], DOOR[3]), 0); ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in P], fill=255)
door_glow = b64(ring(m, 16), lossless=True)

# the logo: Mac's cross picture, its ring in the plus sign's color (hospital-art/logo.png, Nov 29, 2026)
lob = Image.open('images/hospital-lobby.jpg').convert('RGB')
c = Image.open('hospital-art/logo.png')
logo = b64(c.resize((240, 240), Image.LANCZOS), quality=92)

# the tools: cut off the white background, then fit each into its place in the exam room picture
sheet = Image.open('hospital-art/tools-sheet.jpg').convert('RGB')
def cut(box, src=None):
    # only the white paper joined to the edge is background, so the thermometer's own white body stays solid (Mac, Nov 29, 2026)
    t = (src or sheet).crop(box); g = t.convert('L')
    sat = Image.frombytes('L', t.size, bytes(max(p) - min(p) for p in t.getdata()))
    paper = ImageChops.multiply(g.point(lambda v: 255 if v >= 246 else 0), sat.point(lambda v: 255 if v < 10 else 0))
    pm = paper.copy(); W, H = pm.size
    for sx, sy in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)]:
        if pm.getpixel((sx, sy)) == 255: ImageDraw.floodfill(pm, (sx, sy), 128)
    a = pm.point(lambda v: 0 if v == 128 else 255)
    a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8))
    t = t.convert('RGBA'); t.putalpha(a); t = defringe(t); a = t.getchannel('A'); bb = a.point(lambda v: 255 if v > 40 else 0).getbbox(); return t.crop(bb), (box[0] + bb[0], box[1] + bb[1])
# [id, name, sheet box, room box (from where image 1 and image 3 differ), tag color, the tip that touches the patient (sheet)]
TOOLS = [
    ['otoscope', 'Otoscope', (1370, 730, 1750, 1310), (1519, 450, 1562, 522), '#4c4f63', (1715, 862)],
    ['thermometer', 'Thermometer', (980, 320, 1900, 525), (1546, 500, 1638, 522), '#d0574b', (1012, 425)],
    ['stethoscope', 'Stethoscope', (60, 610, 1220, 1070), (1432, 692, 1572, 744), '#2f7a78', (935, 778)],
]
out = []
for tid, name, sb, rb, col, tip in TOOLS:
    t, o = cut(sb); bw, bh = rb[2] - rb[0], rb[3] - rb[1]
    s = min(bw / t.width, bh / t.height); w, h = t.width * s, t.height * s
    x, y = rb[0] + (bw - w) / 2, rb[3] - h   # bottom on the shelf or desk
    big = t.copy(); big.thumbnail((round(w * 4), round(h * 4)), Image.LANCZOS)   # sharp when held up big
    gm = t.getchannel('A').resize((round(w * 2), round(h * 2)), Image.LANCZOS)   # glow at 2 px per unit
    out.append({'id': tid, 'name': name, 'color': col, 'x': round(x, 1), 'y': round(y, 1), 'w': round(w, 1), 'h': round(h, 1),
                'tip': [round((tip[0] - o[0]) / t.width, 3), round((tip[1] - o[1]) / t.height, 3)], 'img': b64(big, quality=90), 'glow': b64(ring(gm, 24), lossless=True)})
    print(tid, round(w), 'x', round(h), 'at', round(x), round(y))

# the x-ray light board on the back wall (tap it for the x-ray), its outline glow; moved right (Mac, Dec 4, 2026)
BOARD = [1076, 345, 324, 183]
bm = Image.new('L', (BOARD[2], BOARD[3]), 0); ImageDraw.Draw(bm).rounded_rectangle([0, 0, BOARD[2] - 1, BOARD[3] - 1], 8, fill=255)
board_glow = b64(ring(bm, 16), lossless=True)
doc = Image.open('hospital-art/doctor-doll.webp')
# the patient's chart: Mac's clipboard, made wider for the chart; the board stretches, the clip keeps its shape
cb = Image.open('hospital-art/clipboard-cut.png')   # 548 x 776, white around it already see-through
def clipboard(W=700, H=760, x0=100, x1=448, y0=150, y1=600):
    """Mac's clipboard, a bit longer (Mac, Nov 29, 2026), with no light rim, and with depth: a darker edge under it and a soft shadow,
    so it stands off the wall like a button. The picture is 40 px taller than the board (CB_PAD) for the edge and shadow."""
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0)); mw, mh = W - x0 - (cb.width - x1), H - y0 - (cb.height - y1)
    rows = [(0, y0, 0, y0), (y0, y1, y0, mh), (y1, cb.height, y0 + mh, cb.height - y1)]
    for sy0, sy1, dy, dh in rows:
        out.paste(cb.crop((0, sy0, x0, sy1)).resize((x0, dh)), (0, dy))
        out.paste(cb.crop((x1, sy0, cb.width, sy1)).resize((cb.width - x1, dh)), (x0 + mw, dy))
        mid = cb.crop((420, 0, 448, y0)) if sy0 == 0 else cb.crop((x0, sy0, x1, sy1))
        out.paste(mid.resize((mw, dh)), (x0, dy))
    clip = cb.crop((135, 0, 415, y0)); out.alpha_composite(clip, ((W - clip.width) // 2, 0))
    out = defringe(out, 5)
    P = 40; full = Image.new('RGBA', (W + P, H + P), (0, 0, 0, 0)); a = out.getchannel('A')
    sh = Image.new('RGBA', full.size, (74, 59, 92, 0)); sa = Image.new('L', full.size, 0); sa.paste(a, (P // 2, P // 2 + 14))
    sh.putalpha(sa.filter(ImageFilter.GaussianBlur(9)).point(lambda v: round(v * .28))); full.alpha_composite(sh)
    edge = Image.new('RGBA', out.size, (122, 84, 50, 255)); edge.putalpha(a); full.alpha_composite(edge, (P // 2, P // 2 + 9))
    full.alpha_composite(out, (P // 2, P // 2)); return full
# the ear for the otoscope's close-up (Mac's ear picture, the right one), recolored to the patient's skin
ear = Image.open('hospital-art/ears.png').convert('RGBA'); ear = ear.crop((0, 0, ear.width // 2, ear.height))   # the left one: the otoscope looks in the patient's right ear (Mac, Nov 29, 2026)
er = ear.convert('RGB'); ea = ear.getchannel('A')
if ea.getextrema()[0] == 255:   # no see-through background: the white around it is
    ea = ImageChops.invert(er.convert('L').point(lambda v: 255 if v > 248 else 0))
EB = (241, 193, 164)
def ear_for(SK):
    e = Image.merge('RGB', [c.point(lambda v, k=SK[i] / EB[i]: min(255, round(v * k))) for i, c in enumerate(er.split())])
    e.putalpha(ea); e = e.crop(ea.getbbox()); e.thumbnail((360, 360), Image.LANCZOS); return e
# the x-ray: Mac's arm on the table and the same arm x-rayed, cropped the same; the cells are where the arm is
XB = (330, 330, 2000, 1290)   # starts partway along the upper arm, so the arm comes in from the edge (no rounded end)
arm = Image.open('hospital-art/arm.jpg').convert('RGB').crop(XB); xr = Image.open('hospital-art/arm-xray.jpg').convert('RGB').crop(XB)
skin = Image.frombytes('L', arm.size, bytes(255 if (p[0] - p[2] > 60 and p[0] > 150) else 0 for p in arm.getdata()))
cells = [[x, y] for x in range(40, 1670, 80) for y in range(250, 680, 60) if skin.getpixel((x, y))]
def arm_for(SK, BOY=(233, 156, 126)):   # the arm in this patient's skin (the arm picture already matches the first patient)
    soft = skin.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    tone = Image.merge('RGB', [c.point(lambda v, k=SK[i] / BOY[i]: min(255, round(v * k))) for i, c in enumerate(arm.split())])
    return Image.composite(tone, arm, soft)
# the patients (Mac, Nov 29, 2026): a different one comes in each time; [room picture, face skin color]
PATIENTS = [('images/hospital-exam.jpg', (233, 156, 126)), ('images/hospital-exam-grandma.jpg', (232, 155, 129))]   # two patients (Mac, Dec 4, 2026: no third)
def extra():   # the stethoscope lying on the chest, the x-ray tube on its track, and the x-ray board for the chart and task bar
    angles = Image.open('hospital-art/stethoscope-angles.jpg').convert('RGB')
    st, o = cut((1370, 160, 1975, 510), angles); s = 28 / 105   # its chest piece as big as the held stethoscope's
    tip = [round((1652 - o[0]) / st.width, 3), round((442 - o[1]) / st.height, 3)]
    tubes = Image.open('hospital-art/xray-tube-simple.jpg').convert('RGB')   # Mac's less detailed tube (Nov 29, 2026)
    tb, to = cut((660, 20, 1340, 680), tubes)
    bsrc = Image.open('hospital-art/xray-board-icon.png').convert('RGB')   # Mac's board with no head on the x-ray (Nov 29, 2026)
    board, _ = cut((0, 0, bsrc.width, 462), bsrc)   # the bit of wall under it is left out
    return {'steth': {'img': b64(st, quality=90), 'w': round(st.width * s, 1), 'h': round(st.height * s, 1), 'tip': tip},
            'tube': {'img': b64(tb, quality=90), 'w': tb.width, 'h': tb.height}, 'board': b64(board.resize((190, round(190 * board.height / board.width)), Image.LANCZOS), quality=90)}

# ---- the hallway, the operating room and radiology (Mac, Dec 4, 2026) ----
def glow_of(path, P, keep=None, seed=None, clip=None):
    """an outline glow for the thing inside polygon P: the polygon itself (a door), or only the pixels in it that pass keep()
    (a machine or the sink: its own shape, not the wall or the patient in front), joined to the seed point"""
    im = Image.open(path).convert('RGB'); x0, y0 = min(p[0] for p in P), min(p[1] for p in P); x1, y1 = max(p[0] for p in P), max(p[1] for p in P)
    m = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in P], fill=255)
    if keep:
        c = im.crop((x0, y0, x1, y1)); k = Image.frombytes('L', c.size, bytes(255 if keep(p) else 0 for p in c.getdata()))
        m = ImageChops.multiply(m, k).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
        if seed:
            ImageDraw.floodfill(m, (seed[0] - x0, seed[1] - y0), 128); m = m.point(lambda v: 255 if v == 128 else 0)
        m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))   # fill small holes
    g = ring(m, 16)
    if clip:   # the glow stays off things in front, like the patient's head (Mac, Dec 4, 2026)
        c = im.crop((x0 - 16, y0 - 16, x1 + 16, y1 + 16)); k = Image.frombytes('L', c.size, bytes(255 if clip(p) else 0 for p in c.getdata()))
        g.putalpha(ImageChops.darker(g.getchannel('A'), k.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))))
    return {'box': [x0, y0, x1 - x0, y1 - y0], 'glow': b64(g, lossless=True)}
cool = lambda p: p[2] >= p[0] - 12                      # gray, blue and teal machines (not the cream wall, red trim or orange floor)
steel = lambda p: max(p) - min(p) < 40 and sum(p) > 420 and p[2] - p[0] < 30  # the steel sink (not the light blue pillow)
behind = lambda p: steel(p) or (p[0] > 225 and p[1] > 190 and p[2] > 135) or (p[0] > 160 and p[1] < 110 and p[2] < 110)   # sink, cream wall, red trim: not the patient
HALL = {
    'or': glow_of('images/hospital-hallway.jpg', [(200, 272), (446, 338), (446, 842), (206, 928)]),
    'rad': glow_of('images/hospital-hallway.jpg', [(694, 358), (918, 358), (918, 772), (694, 772)]),
    'exam': glow_of('images/hospital-hallway.jpg', [(1604, 344), (1822, 302), (1818, 966), (1604, 860)]),
}
# the sink's glow comes from the sink's own picture: every gray-blue pixel of the basin and cabinet joined to the middle,
# with holes filled and the edge smoothed, so there are no specks (color tracing of only the steel left gaps; Mac, Dec 5, 2026)
def sink_glow(path, box, seed, hidden=None, front=None, outline=None):
    im = Image.open(path).convert('RGB'); x0, y0, x1, y1 = box; c = im.crop(box)
    if outline:   # traced by hand along the sink's real edges (Mac, Dec 7, 2026: the color tracing went past the left side and onto the baseboard)
        m = Image.new('L', c.size, 0); ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in outline], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 127 else 0)
        g = ring(m, 16)
        if front:
            src = im.crop((x0 - 16, y0 - 16, x1 + 16, y1 + 16)); f = Image.frombytes('L', src.size, bytes(255 if front(p) else 0 for p in src.getdata()))
            f = f.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
            g.putalpha(ImageChops.multiply(g.getchannel('A'), ImageChops.invert(f)))
        return {'box': [x0, y0, x1 - x0, y1 - y0], 'glow': b64(g, lossless=True)}
    grayblue = lambda p: max(p) - min(p) < 45 and p[2] >= p[0] and sum(p) < 690
    m = Image.frombytes('L', c.size, bytes(255 if grayblue(p) else 0 for p in c.getdata()))
    area = Image.new('L', c.size, 0); ImageDraw.Draw(area).polygon([(x - x0, y - y0) for x, y in SINK_AREA], fill=255)
    m = ImageChops.multiply(m, area)   # only where the sink can be (not the bed rail, faucets or trash can next to it)
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # drop specks
    ImageDraw.floodfill(m, (seed[0] - x0, seed[1] - y0), 128); m = m.point(lambda v: 255 if v == 128 else 0)   # only the sink
    if hidden:   # the part of the sink behind the patient's blanket: the glow follows the sink's real edge there (Mac, Dec 7, 2026)
        ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in hidden], fill=255)
    m = m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.MinFilter(15))   # close gaps
    pad = Image.new('L', (m.width + 2, m.height + 2), 0); pad.paste(m, (1, 1)); ImageDraw.floodfill(pad, (0, 0), 128)
    m = pad.crop((1, 1, m.width + 1, m.height + 1)).point(lambda v: 0 if v == 128 else 255)   # fill holes
    m = m.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 127 else 0)   # smooth edge
    g = ring(m, 16)
    if front:   # glows go behind things in front (Mac, Dec 7, 2026): no glow where the blanket covers the sink
        src = im.crop((x0 - 16, y0 - 16, x1 + 16, y1 + 16)); f = Image.frombytes('L', src.size, bytes(255 if front(p) else 0 for p in src.getdata()))
        f = f.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
        g.putalpha(ImageChops.multiply(g.getchannel('A'), ImageChops.invert(f)))
    return {'box': [x0, y0, x1 - x0, y1 - y0], 'glow': b64(g, lossless=True)}
SINK_AREA = [(1028, 607), (1285, 607), (1326, 646), (1313, 713), (1299, 713), (1287, 858), (1023, 858), (1029, 713), (993, 713), (985, 646)]
SINK = [sink_glow('images/hospital-or.jpg', (980, 600, 1335, 862), (1150, 680),
                  outline=[(1032, 609), (1278, 609), (1300, 620), (1316, 640), (1321, 660), (1314, 690), (1309, 706), (1294, 712), (1294, 852),
                           (1029, 852), (1029, 712), (998, 708), (993, 690), (993, 660), (1002, 640), (1022, 620)],   # basin and cabinet only
                  front=lambda p: p[1] > p[0] + 40 and p[2] > p[0] + 40)]   # the patient's teal blanket
MRI = glow_of('images/hospital-radiology.jpg', [(202, 575), (220, 510), (255, 465), (320, 432), (410, 410), (480, 398), (540, 392), (600, 408), (650, 445), (685, 500), (702, 570), (707, 650), (702, 715), (720, 722), (1015, 758), (1028, 772), (1025, 795), (1010, 810), (925, 825), (902, 840), (902, 905), (945, 910), (950, 950), (870, 975), (600, 948), (590, 945), (395, 952), (250, 948), (248, 742), (202, 735)])   # traced by hand around the MRI and its bed (Mac, Dec 6, 2026: color tracing caught the door frame)
CT = glow_of('images/hospital-radiology.jpg', [(1378, 722), (1378, 680), (1385, 620), (1405, 565), (1440, 515), (1485, 478), (1540, 454), (1600, 456), (1660, 460), (1720, 478), (1765, 520), (1785, 580), (1792, 680), (1785, 760), (1765, 810), (1720, 822), (1718, 900), (1610, 888), (1540, 870), (1490, 900), (1485, 922), (1340, 930), (1225, 910), (1216, 893), (1305, 870), (1345, 868), (1310, 802), (1270, 792), (1180, 788), (1158, 775), (1155, 752), (1190, 735)])   # traced by hand: the whole round ring, the housing and the bed (Mac, Dec 6, 2026)
for k, g in [('or', HALL['or']), ('rad', HALL['rad']), ('exam', HALL['exam']), ('sink', SINK[0]), ('mri', MRI), ('ct', CT)]: print(k, g['box'])
small = lambda im: b64(im.resize((1400, round(1400 * im.height / im.width)), Image.LANCZOS), quality=86)
# the scan pictures (Mac's Gemini pictures, Dec 4, 2026): CT chest slice and MRI head, shown on the radiology screen
scan = lambda f: b64(Image.open(f).convert('RGB').resize((720, 720), Image.LANCZOS), quality=88)
SCANS = {'chest': scan('hospital-art/new/ct-scan.jpg'), 'head': scan('hospital-art/new/mri-scan.jpg')}
# the operating room tools (Mac's Gemini sheet, Dec 4, 2026): cut off the white, turned to lie the way they are held, tip = where they touch
def or_tool(cell, rot, tip, glob):
    sh = Image.open('hospital-art/new/or-tools.jpg').convert('RGB'); W, H = sh.size
    c = sh.crop((cell[0] * W // 2, cell[1] * H // 2, (cell[0] + 1) * W // 2, (cell[1] + 1) * H // 2)); w, h = c.size; px = c.load()
    bg = lambda p: min(p) > 246
    m = Image.new('L', c.size, 255); mp = m.load(); st = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while st:
        x, y = st.pop()
        if not (0 <= x < w and 0 <= y < h) or mp[x, y] == 0 or not bg(px[x, y]): continue
        mp[x, y] = 0; st += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    if glob:   # white showing through closed loops (the strap, the thread, the finger rings)
        for y in range(h):
            for x in range(w):
                if bg(px[x, y]): mp[x, y] = 0
    t = c.convert('RGBA'); t.putalpha(m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)))
    t = defringe(t, 3).rotate(rot, Image.BICUBIC, expand=True); t = t.crop(t.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    t.thumbnail((480, 480), Image.LANCZOS); return t, tip
ORT = {'mask': or_tool((0, 0), 0, (.48, .52), True), 'swab': or_tool((1, 0), 133, (.92, .5), False),
       'stitches': or_tool((0, 1), -139, (.97, .5), True), 'bandage': or_tool((1, 1), 0, (.5, .5), False)}
OR_PICS = {k: {'img': b64(t, quality=90), 'aspect': round(t.height / t.width, 3), 'tip': tip} for k, (t, tip) in ORT.items()}
for k, (t, _) in ORT.items(): t.save(f'hospital-art/new/or-{k}.png')
jpg = lambda p: 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
block = ('// HOSPITAL_ROOMS start (made by tools/hospital_rooms.py)\n'
         f"const HOSP_DOOR = {json.dumps(DOOR)}, HOSP_DOOR_GLOW = '{door_glow}';\n"
         f"const HOSP_LOGO = '{logo}';\n"
         f"const HOSP_BOARD = {json.dumps(BOARD)}, HOSP_BOARD_GLOW = '{board_glow}';\n"
         f"const HOSP_EXTRA = {json.dumps(extra())};\n"
         f"const HOSP_CLIPBOARD = '{b64(clipboard(), quality=92)}';\n"
         f"const HOSP_DOCTOR = '{b64(doc, quality=92)}';\n"
         f"const HOSP_SURGEON = '{b64(Image.open('hospital-art/surgeon-doll.webp'), quality=92)}';\n"   # surgeon card, made by tools/surgeon_card.py (Mac, Dec 4, 2026)
         f"const HOSP_XRAY = {{ w: {XB[2] - XB[0]}, h: {XB[3] - XB[1]}, film: '{small(xr)}', cells: {json.dumps(cells)} }};\n"
         f"const HOSP_PATIENTS = {json.dumps([{'room': jpg(p), 'ear': b64(ear_for(sk), quality=90), 'earSize': list(ear_for(sk).size), 'arm': small(arm_for(sk))} for p, sk in PATIENTS])};\n"
         f"const HOSP_TOOLS = {json.dumps(out)};\n"
         f"const HOSP_LOBBY = '{jpg('images/hospital-lobby.jpg')}', HOSP_LOBBY_OPEN = '{jpg('images/hospital-lobby-open.jpg')}';\n"
         f"const HOSP_HALL = '{jpg('images/hospital-hallway.jpg')}', HOSP_HALL_DOORS = {json.dumps(HALL)};\n"
         f"const HOSP_OR_ROOMS = {json.dumps([jpg('images/hospital-or.jpg')])}, HOSP_SINK = {json.dumps(SINK)};\n"
         f"const HOSP_SCANS = {json.dumps(SCANS)};\n"
         f"const HOSP_OR_PICS = {json.dumps(OR_PICS)};\n"
         f"const HOSP_RAD = '{jpg('images/hospital-radiology.jpg')}', HOSP_MRI = {json.dumps(MRI)}, HOSP_CT = {json.dumps(CT)};\n"
         f"const HOSP_EXAM = HOSP_PATIENTS[0].room;\n"
         '// HOSPITAL_ROOMS end\n')
t = open('index.html').read()
if '// HOSPITAL_ROOMS start' in t:
    t = re.sub(r'// HOSPITAL_ROOMS start.*?// HOSPITAL_ROOMS end\n', lambda m: block, t, flags=re.S)
else:
    t = t.replace('const ROOMS = {', block + 'const ROOMS = {', 1)
open('index.html', 'w').write(t); print('hospital rooms embedded,', len(block) // 1024, 'KB, door', DOOR)
