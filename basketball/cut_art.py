"""Basketball pictures (Mac, Dec 6, 2026): cuts the ball, the scoreboard and the hoop's front rim and net out of Mac's pictures.
python3 basketball/cut_art.py [preview.png]"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); A = 'basketball/art/'
# the ball: the top middle one of Mac's six (curved lines, so you can see it spin), cut round off its white background
src = Image.open(A + 'balls-source.jpg').convert('RGB'); px = src.load()
box = (760, 100, 1240, 590); pts = [(i, j) for j in range(box[1], box[3], 2) for i in range(box[0], box[2], 2) if px[i, j][0] - px[i, j][2] > 60]
x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts) + 2; y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts) + 2
S = 4; m = Image.new('L', ((x1 - x0) * S, (y1 - y0) * S), 0); ImageDraw.Draw(m).ellipse((S, S, (x1 - x0 - 1) * S, (y1 - y0 - 1) * S), fill=255)
ball = src.crop((x0, y0, x1, y1)).convert('RGBA'); ball.putalpha(m.resize(ball.size, Image.LANCZOS)); ball = ball.resize((240, 240), Image.LANCZOS)
if 'ball' in sys.argv: ball.save(A + 'ball.webp', quality=92)   # (then tools/basketball_color.py: the ball in the game is already #ed802f)
print('ball', (x0, y0, x1, y1))
# the scoreboard: the dark navy box off its white background (its own digits get covered by the game's)
sb = Image.open(A + 'scoreboard-source.webp').convert('RGB').crop((560, 318, 1440, 806)); sp = sb.load(); w, h = sb.size
a = Image.new('L', sb.size, 0); ap = a.load()
for j in range(h):
    for i in range(w):
        r, g, b = sp[i, j]; ap[i, j] = 255 if b > r + 25 and r < 120 else 0
for j in range(h):
    xs = [i for i in range(w) if ap[i, j]]
    for i in range(xs[0], xs[-1] + 1) if len(xs) > 40 else []: ap[i, j] = 255
a = a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8))
sb = sb.convert('RGBA'); sb.putalpha(a); bb = a.getbbox(); sb = sb.crop(bb); sb.save(A + 'scoreboard.webp', quality=92); print('scoreboard', sb.size, 'cut at', (560 + bb[0], 318 + bb[1]))
# the hoop's front: the near half of the orange rim and the white net, laid over a ball that drops through
# (Mac's flatter court, Dec 18, 2026, 2694 wide; the numbers here are in the game's 2000 x 1116). The top strings are white on the white board, so they are traced.
ct = Image.open(A + 'court.jpg').convert('RGB'); K = 3; X0, Y0, X1, Y1 = 940, 350, 1060, 444; q = ct.width / 2000
cp = ct.crop(tuple(round(v * q) for v in (X0, Y0, X1, Y1))).resize(((X1 - X0) * K, (Y1 - Y0) * K), Image.LANCZOS); w, h = cp.size; q = cp.load(); na = Image.new('L', cp.size, 0); nq = na.load()
L = cp.convert('L'); bg = L.filter(ImageFilter.MedianFilter(21)); lq, bq = L.load(), bg.load()
for j in range(h):
    for i in range(w):
        X, Y = X0 + i / K, Y0 + j / K; half = 52 - (Y - 350) * 24 / 88; r, g, b = q[i, j]
        nq[i, j] = max(0, min(255, (lq[i, j] - bq[i, j] - 14) * 7)) if Y >= 382 and abs(X - 999.5) < half and r - b < 60 else 0
d = ImageDraw.Draw(na)
for x0, y0, x1, y1 in ((950, 355, 972, 386), (960, 354, 972, 385), (976, 351, 986, 383), (999.5, 350, 999.5, 381), (1022, 351, 1012, 383), (1038, 354, 1026, 385), (1048, 355, 1026, 386)): d.line([(x0 - X0) * K, (y0 - Y0) * K, (x1 - X0) * K, (y1 - Y0) * K], fill=255, width=6)
na = na.filter(ImageFilter.GaussianBlur(.8))
net = Image.new('RGBA', cp.size, (252, 252, 252, 0)); net.putalpha(na); net.save(A + 'net.webp', lossless=True); print('net at', (X0, Y0, X1 - X0, Y1 - Y0))
if len(sys.argv) > 1 and sys.argv[1].endswith('png'):
    sh = Image.new('RGBA', (1000, 420), (40, 60, 40, 255)); sh.alpha_composite(ball.resize((200, 200)), (10, 10))
    sh.alpha_composite(sb.resize((sb.width * 2 // 5, sb.height * 2 // 5)), (230, 10)); sh.alpha_composite(net, (560, 10)); sh.save(sys.argv[1])
