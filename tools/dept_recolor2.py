"""Department Store room, clean version (Mac, Nov 26: the first recolor left boxes around the toys).
Recolors the whole picture with dept_recolor.py's rules (no keep-boxes), then puts back only the toys, cut by their own outlines.
python3 tools/dept_recolor2.py <Gemini original> <out.jpg>"""
import sys, os, colorsys, subprocess
from PIL import Image, ImageFilter, ImageDraw, ImageChops
src, out = sys.argv[1], sys.argv[2]
code = open(os.path.join(os.path.dirname(__file__), 'dept_recolor.py')).read()
code = code.replace("for i in range(4): KEEP.append((SHELVES[i][0], 400, SHELVES[i][1], 506))", "KEEP_BOXES = list(KEEP); [KEEP_BOXES.append((SHELVES[i][0], 400, SHELVES[i][1], 506)) for i in range(4)]; KEEP = []")
code = code.replace("im.save(sys.argv[2], quality=90); print('saved', im.size)", "")
g = {'__name__': 'x'}; sys.argv = ['x', src, out]; exec(code, g)
A, KEEP_BOXES = g['im'], g['KEEP_BOXES']
O = Image.open(src).convert('RGB').resize((2000, 1125), Image.LANCZOS).crop((0, 4, 2000, 1120)); op = O.load()
W, H = O.size; m = Image.new('L', (W, H), 0); mp = m.load(); Y0 = 4
for a, b0, c, d in KEEP_BOXES:
    for yy in range(b0, d):
        y = yy - Y0
        if not 0 <= y < H: continue
        for x in range(a, c):
            r, gg, b = op[x, y]; h, s, v = colorsys.rgb_to_hsv(r / 255, gg / 255, b / 255); h *= 360
            toy = s > .64 or (b > r + 20 and v > .55) or (v < .33 and s < .35) or (s < .12 and .45 < v < .9) or not (5 <= h <= 48 or 200 <= h <= 260)
            if toy: mp[x, y] = 255
# whole shapes: close small gaps, fill holes inside each toy, drop specks, soft 1 px edge
m = m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7)); mp = m.load()
f = Image.new('L', (W + 2, H + 2), 0); f.paste(m, (1, 1)); ImageDraw.floodfill(f, (0, 0), 128)
holes = f.crop((1, 1, W + 1, H + 1)).point(lambda v: 255 if v == 0 else 0); hp = holes.load(); seen = set()
for y in range(H):   # fill only small holes (inside a toy), never the open space inside a rack or a bike frame
    for x in range(W):
        if hp[x, y] != 255 or (x, y) in seen: continue
        stack, comp = [(x, y)], []; seen.add((x, y))
        while stack:
            cx, cy = stack.pop(); comp.append((cx, cy))
            for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if 0 <= nx < W and 0 <= ny < H and hp[nx, ny] == 255 and (nx, ny) not in seen: seen.add((nx, ny)); stack.append((nx, ny))
        if len(comp) <= 900:
            for q in comp: mp[q] = 255
# the teddy bear and the wooden hangers are close to the wall's color: find the wall around them by filling in from the edges; the rest is the toy
for (a, b0, c, d) in [(482, 404, 568, 506)]:
    crop = O.crop((a, b0 - Y0, c, d - Y0)); cw, ch = crop.size
    for sx, sy in [(0, 0), (cw - 1, 0), (0, ch - 1), (cw - 1, ch - 1), (cw // 2, 0), (0, ch // 2), (cw - 1, ch // 2)]:
        if crop.getpixel((sx, sy)) != (0, 255, 0): ImageDraw.floodfill(crop, (sx, sy), (0, 255, 0), thresh=48)
    cp = crop.load()
    for y in range(ch):
        for x in range(cw):
            if cp[x, y] != (0, 255, 0): mp[a + x, b0 - Y0 + y] = 255
for yy in range(556, 600):   # the hangers' band: wood hangers and the rack are darker than the wall between them
    for x in range(1640, 1925):
        r, gg, b = op[x, yy - Y0]; v = max(r, gg, b) / 255
        mp[x, yy - Y0] = 255 if v < .86 or min(r, gg, b) > 150 and max(r, gg, b) - min(r, gg, b) < 40 else 0
m = m.filter(ImageFilter.MaxFilter(1))
m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
Image.composite(O, A, m).save(out, quality=90); m.save(out + '.mask.png'); print('saved', out)

# The live picture had one more color step (floor, signs, ceiling) that this script doesn't have. Match it: learn the colors from the
# live picture outside the toy boxes, use them inside the boxes, and blend the boxes in softly so no edge shows.
if len(sys.argv) > 1 and os.path.exists('images/department-room.jpg.bak-live'):
    LIVE = Image.open('images/department-room.jpg.bak-live').convert('RGB'); lp = LIVE.load()
    R = Image.open(out).convert('RGB'); rp = R.load(); Ap = A.load(); mm = m.load()
    inbox = lambda x, yy: any(a - 20 <= x < c + 20 and b0 - 20 <= yy < d + 20 for a, b0, c, d in KEEP_BOXES)
    acc = {}
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            if inbox(x, y + Y0): continue
            k = tuple(v // 6 for v in Ap[x, y]); s_ = acc.setdefault(k, [0, 0, 0, 0]); l = lp[x, y]
            s_[0] += l[0]; s_[1] += l[1]; s_[2] += l[2]; s_[3] += 1
    lut = {k: tuple(v[i] // v[3] for i in range(3)) for k, v in acc.items()}
    def near_lut(c):
        k = tuple(v // 6 for v in c)
        if k in lut: return lut[k]
        for dd in (1, 2):
            best = [lut[q] for q in ((k[0] + i, k[1] + j, k[2] + l) for i in range(-dd, dd + 1) for j in range(-dd, dd + 1) for l in range(-dd, dd + 1)) if q in lut]
            if best: return tuple(sum(b[i] for b in best) // len(best) for i in range(3))
        return c
    boxm = Image.new('L', (W, H), 0); bd = ImageDraw.Draw(boxm)
    for a, b0, c, d in KEEP_BOXES: bd.rectangle([a - 12, b0 - Y0 - 12, c + 12, d - Y0 + 12], fill=255)
    boxm = boxm.filter(ImageFilter.GaussianBlur(8)); bp = boxm.load()
    FIN = LIVE.copy(); fp = FIN.load()
    for y in range(H):
        for x in range(W):
            t = bp[x, y] / 255
            if t <= 0: continue
            bg = near_lut(Ap[x, y]); o_ = op[x, y]; k_ = mm[x, y] / 255
            want = tuple(round(o_[i] * k_ + bg[i] * (1 - k_)) for i in range(3))
            fp[x, y] = tuple(round(want[i] * t + fp[x, y][i] * (1 - t)) for i in range(3))
    FIN.save(out, quality=90); print('matched to the live colors', out)
