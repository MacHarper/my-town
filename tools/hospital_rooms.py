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

# the doorway: both open doors and the frame between them
P = [(26, 55), (120, 40), (250, 28), (362, 20), (362, 445), (342, 475), (250, 475), (140, 432), (28, 435)]
P = [(1440 + x * 1.4, 260 + y * 1.4) for x, y in P]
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

# the x-ray light board on the back wall (tap it for the x-ray), its outline glow
BOARD = [655, 345, 316, 178]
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
PATIENTS = [('images/hospital-exam.jpg', (233, 156, 126)), ('images/hospital-exam-grandma.jpg', (232, 155, 129)), ('images/hospital-exam-kid2.jpg', (145, 88, 69))]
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
small = lambda im: b64(im.resize((1400, round(1400 * im.height / im.width)), Image.LANCZOS), quality=86)
jpg = lambda p: 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
block = ('// HOSPITAL_ROOMS start (made by tools/hospital_rooms.py)\n'
         f"const HOSP_DOOR = {json.dumps(DOOR)}, HOSP_DOOR_GLOW = '{door_glow}';\n"
         f"const HOSP_LOGO = '{logo}';\n"
         f"const HOSP_BOARD = {json.dumps(BOARD)}, HOSP_BOARD_GLOW = '{board_glow}';\n"
         f"const HOSP_EXTRA = {json.dumps(extra())};\n"
         f"const HOSP_CLIPBOARD = '{b64(clipboard(), quality=92)}';\n"
         f"const HOSP_DOCTOR = '{b64(doc, quality=92)}';\n"
         f"const HOSP_XRAY = {{ w: {XB[2] - XB[0]}, h: {XB[3] - XB[1]}, film: '{small(xr)}', cells: {json.dumps(cells)} }};\n"
         f"const HOSP_PATIENTS = {json.dumps([{'room': jpg(p), 'ear': b64(ear_for(sk), quality=90), 'earSize': list(ear_for(sk).size), 'arm': small(arm_for(sk))} for p, sk in PATIENTS])};\n"
         f"const HOSP_TOOLS = {json.dumps(out)};\n"
         f"const HOSP_LOBBY = '{jpg('images/hospital-lobby.jpg')}';\n"
         f"const HOSP_EXAM = HOSP_PATIENTS[0].room;\n"
         '// HOSPITAL_ROOMS end\n')
t = open('index.html').read()
if '// HOSPITAL_ROOMS start' in t:
    t = re.sub(r'// HOSPITAL_ROOMS start.*?// HOSPITAL_ROOMS end\n', lambda m: block, t, flags=re.S)
else:
    t = t.replace('const ROOMS = {', block + 'const ROOMS = {', 1)
open('index.html', 'w').write(t); print('hospital rooms embedded,', len(block) // 1024, 'KB, door', DOOR)
