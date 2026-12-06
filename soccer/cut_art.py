"""Soccer game pictures (Mac, Dec 6, 2026): cuts soccer/art/ball.webp (the FRONT ball from Mac's sheet soccer/art/ball-sheet.jpg, off its green)
and soccer/art/net.webp (only the white posts and net of the goal in soccer/art/field-goal.jpg, laid over a ball that is inside the goal).
Also writes items/logo-rec-center.webp for the Back to Rec Center button.   python3 soccer/cut_art.py [preview.png]"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NET = (850, 505, 1160, 650)   # the bigger goal in Mac's new field picture (Dec 6, 2026: posts 860-1146, crossbar top 515, goal line 640)

def ball():
    sh = Image.open('soccer/art/ball-sheet.jpg').convert('RGB').crop((100, 40, 570, 455)); px = sh.load(); w, h = sh.size
    green = lambda i, j: px[i, j][1] > px[i, j][0] + 35 and px[i, j][1] > px[i, j][2] + 35
    def run(j):   # the ball's own width on row j: from its left edge to the first green after it (the dotted arrow beside it stays out)
        x0 = next(i for i in range(w) if not green(i, j)); x1 = x0
        while x1 < w - 1 and not green(x1 + 1, j): x1 += 1
        return x0, x1
    widest = max((run(j) for j in range(150, 300)), key=lambda r: r[1] - r[0]); x0, x1 = widest
    cx = (x0 + x1) / 2; r = (x1 - x0) / 2; y0 = next(j for j in range(h) if not green(round(cx), j)); cy = y0 + r   # round: the bottom is lost in its shadow
    S = 4; m = Image.new('L', (w * S, h * S), 0); ImageDraw.Draw(m).ellipse(((cx - r + 1) * S, (cy - r + 1) * S, (cx + r - 1) * S, (cy + r - 1) * S), fill=255)
    out = sh.convert('RGBA'); out.putalpha(m.resize((w, h), Image.LANCZOS))
    return out.crop((round(cx - r), round(cy - r), round(cx + r), round(cy + r))).resize((300, 300), Image.LANCZOS)

def net():
    src = Image.open('soccer/art/field-goal2.jpg').convert('RGB').crop(NET); px = src.load(); w, h = src.size
    a = Image.new('L', (w, h), 0); ap = a.load()
    for j in range(h):
        for i in range(w):
            r, g, b = px[i, j]; lo, hi = min(r, g, b), max(r, g, b)
            post = i < 866 - NET[0] or i > 1140 - NET[0]
            ap[i, j] = max(0, min(255, round((lo - 190) * 255 / 45))) if hi - lo < 30 and (j < 636 - NET[1] or post) else 0   # the goal line painted on the grass stays under the ball
    out = src.convert('RGBA'); out.putalpha(a); return out

b, n = ball(), net()
Image.open('soccer/art/field-goal2.jpg').crop((830, 495, 1180, 660)).save('soccer/art/goal.webp', quality=90)   # the task bar's goal picture
b.save('soccer/art/ball.webp', quality=92); n.save('soccer/art/net.webp', lossless=True)
import importlib.util   # the Rec Center logo, the same one the town uses (tools/rec_rooms.py)
src = open('tools/rec_rooms.py').read(); src = src[:src.index('pics = {')]
ns = {}; exec(src, ns); ns['logo']().resize((120, 120), Image.LANCZOS).save('items/logo-rec-center.webp', quality=92)
if len(sys.argv) > 1:
    sheet = Image.new('RGB', (900, 330), (60, 140, 60)); sheet.paste(b, (10, 10), b)
    big = n.resize((n.width * 2, n.height * 2)); sheet.paste(big, (330, 10), big)
    lg = Image.open('items/logo-rec-center.webp'); sheet.paste(lg, (330, 230), lg); sheet.save(sys.argv[1])
print('ball, net, logo saved')
