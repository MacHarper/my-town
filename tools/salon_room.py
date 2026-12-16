"""Mac's Hair Salon room (Dec 16, 2026, images/salon-room-source.jpeg): puts the room and the chair's glow in index.html, and the same room and
the close-up behind your doll (mirror and chair) in dress-up/dress-up.html.
python3 tools/salon_room.py [preview.png]   then python3 tools/sharpen_pictures.py"""
import base64, io, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
src = Image.open('images/salon-room-source.jpeg').convert('RGB'); K = 2000 / src.width
room = src.resize((2000, 1117), Image.LANCZOS).crop((0, 0, 2000, 1116))
# the chair's outline in the source picture: back, armrests, seat, foot rest, base
CHAIR = [[(600, 390), (640, 386), (682, 386), (714, 389), (728, 396), (734, 408), (733, 453), (757, 453), (762, 458), (762, 469), (756, 474), (753, 500), (747, 522), (739, 531), (739, 541), (730, 550), (708, 556), (710, 566), (717, 570), (716, 577), (712, 579), (715, 606), (712, 613), (722, 615), (729, 622), (729, 631), (715, 639), (690, 644), (658, 646), (626, 644), (601, 639), (588, 631), (588, 620), (596, 614), (604, 612), (602, 606), (609, 556), (588, 550), (580, 541), (579, 531), (570, 524), (564, 505), (562, 475), (556, 471), (555, 458), (560, 453), (585, 452), (583, 410), (588, 398)]]
pts = [(round(x * K), round(y * K)) for x, y in CHAIR[0]]
xs, ys = [p[0] for p in pts], [p[1] for p in pts]; x0, y0, w, h = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
P = Image.new('L', (w + 32, h + 32), 0); ImageDraw.Draw(P).polygon([(x - x0 + 16, y - y0 + 16) for x, y in pts], fill=255)
c = room.crop((x0 - 16, y0 - 16, x0 + w + 16, y0 + h + 16)).filter(ImageFilter.GaussianBlur(1)); px, pp = c.load(), P.load()
m = Image.new('L', c.size, 0); q = m.load()   # only the chair's own colors (pinks, dark pink, light blue metal) inside that outline
for y in range(c.height):
    for x in range(c.width):
        r, g, b = px[x, y]
        if pp[x, y] and ((r - g > 30 and b > g + 8) or (r < 190 and b > 195 and b - r > 30)): q[x, y] = 255
m = m.filter(ImageFilter.MedianFilter(5)); ImageDraw.floodfill(m, (0, 0), 128); m = m.point(lambda v: 0 if v == 128 else 255)   # its gaps filled
inner, outer = m.filter(ImageFilter.MaxFilter(7)), m.filter(ImageFilter.MaxFilter(19))
a = ImageChops.lighter(ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82)), inner.point(lambda v: 50 if v > 128 else 0))
glow = Image.new('RGBA', m.size, (255, 246, 176, 0)); glow.putalpha(a)
# the close-up: mirror and chair back, 900 x 1000
S = 2.6; cx, cy = 659 - 450 / S, 305 - 360 / S
close = src.crop((round(cx), round(cy), round(cx + 900 / S), round(cy + 1000 / S))).resize((1350, 1500), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=3, percent=90, threshold=2))
if len(sys.argv) > 1:
    r = room.convert('RGBA'); g = glow.copy(); g.putalpha(a.point(lambda v: min(255, int(v * 1.6)))); r.alpha_composite(g, (x0 - 16, y0 - 16))
    p = Image.new('RGB', (1350, 700)); p.paste(r.convert('RGB').crop((700, 500, 1300, 1060)).resize((750, 700)), (0, 0)); p.paste(close.resize((600, 667)), (750, 0)); p.save(sys.argv[1]); sys.exit()
def url(im, fmt, **k): b = io.BytesIO(); im.save(b, fmt, **k); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
room.save('images/salon-room.jpg', quality=92); J = url(room, 'JPEG', quality=90, optimize=True, progressive=True)
s = open('index.html').read()
s, a1 = re.subn(r"(const SALON_CHAIR_GLOW = ')[^']*'", lambda q: q.group(1) + url(glow, 'WEBP', lossless=True) + "'", s)
i = s.index('const ROOMS = {'); s2, a2 = re.subn(r"(name: 'Hair Salon', view: \[2000, 1116\], img: ')[^']*'", lambda q: q.group(1) + J + "'", s[i:], count=1); s = s[:i] + s2
s, a3 = re.subn(r"(\{ id: 'chair', name: 'New hairstyle', )x: \d+, y: \d+, w: \d+, h: \d+", lambda q: q.group(1) + f'x: {x0}, y: {y0}, w: {w}, h: {h}', s)
open('index.html', 'w').write(s)
d = open('dress-up/dress-up.html').read()
d, b1 = re.subn(r'(<img id="salonRoom" alt="" src=")[^"]*"', lambda q: q.group(1) + J + '"', d)
d, b2 = re.subn(r'(<svg id="salonBack"[^>]*>).*?</svg>', lambda q: q.group(1) + f'<image href="{url(close, "JPEG", quality=88, optimize=True)}" width="900" height="1000" preserveAspectRatio="none"/></svg>', d, flags=re.S)
open('dress-up/dress-up.html', 'w').write(d); print('replaced', a1, a2, a3, b1, b2, 'chair', x0, y0, w, h)
