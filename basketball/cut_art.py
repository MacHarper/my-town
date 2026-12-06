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
ball.save(A + 'ball.webp', quality=92); print('ball', (x0, y0, x1, y1))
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
ct = Image.open(A + 'court.jpg').convert('RGB'); X0, Y0, X1, Y1 = 925, 376, 1075, 505
cp = ct.crop((X0, Y0, X1, Y1)); q = cp.load(); w, h = cp.size; na = Image.new('L', cp.size, 0); nq = na.load()
# the strings are thin and brighter than what is right around them: keep what is much lighter than its neighborhood
L = cp.convert('L'); bg = L.filter(ImageFilter.MedianFilter(11)); lq, bq = L.load(), bg.load()
for j in range(h):
    for i in range(w):
        X, Y = X0 + i, Y0 + j; half = 67 - (Y - 390) * 34 / 105; r, g, b = q[i, j]
        d = lq[i, j] - bq[i, j]; ok = Y >= 391 and abs(X - 1000) < half and max(r, g, b) - min(r, g, b) < 90 and r - b < 70
        nq[i, j] = max(0, min(255, (d - 12) * 9)) if ok else 0
na = na.filter(ImageFilter.GaussianBlur(.4))
net = cp.convert('RGBA'); net.putalpha(na); net.save(A + 'net.webp', lossless=True); print('net at', (X0, Y0, X1 - X0, Y1 - Y0))
if len(sys.argv) > 1:
    sh = Image.new('RGBA', (1000, 420), (40, 60, 40, 255)); sh.alpha_composite(ball.resize((200, 200)), (10, 10))
    sh.alpha_composite(sb.resize((sb.width * 2 // 5, sb.height * 2 // 5)), (230, 10)); sh.alpha_composite(net.resize((w * 3, h * 3)), (560, 10)); sh.save(sys.argv[1])
