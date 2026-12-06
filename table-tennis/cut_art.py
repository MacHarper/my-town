"""Table Tennis pictures (Mac, Dec 6, 2026), cut from Mac's pictures in table-tennis/art/:
table-src.jpg -> table.webp (the whole table off its white) and net.webp (only the net's dark posts, mesh and white top, laid over a ball behind it);
paddles-angles-src.jpg -> paddle-red.webp (the front-view red paddle) and paddle-blue.webp (the same paddle with a blue face, the computer's);
paddles-src.jpg -> ball.webp; scoreboard-src.jpg -> scoreboard.webp; the Rec Center lobby, blurred -> back.jpg (the room behind the table).
python3 table-tennis/cut_art.py [preview.png]"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = 'table-tennis/art/'

def off_white(im, lo=8, hi=40):   # alpha from how far a pixel is from the white background
    im = im.convert('RGB'); a = Image.new('L', im.size); ap = a.load(); px = im.load(); w, h = im.size
    for j in range(h):
        for i in range(w):
            r, g, b = px[i, j]; d = 255 - min(r, g, b) + max(0, b - r - 6) // 2
            ap[i, j] = max(0, min(255, (d - lo) * 255 // (hi - lo)))
    a = a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    out = im.convert('RGBA'); out.putalpha(a); return out

TABLE = (0, 990, 1830, 2000)   # the table in table-src.jpg (top surface: far edge y 998, x 415-1403; near edge y 1634, x 12-1808)
def table():
    return off_white(Image.open(A + 'table-src.jpg').crop(TABLE), 6, 30)

NETBOX = (150, 1055, 1665, 1270)
def net():
    src = Image.open(A + 'table-src.jpg').convert('RGB').crop(NETBOX); px = src.load(); w, h = src.size
    a = Image.new('L', (w, h)); ap = a.load()
    tape = [j for j in range(h) if (lambda p: min(p) > 205 and max(p) - min(p) < 30)(px[700, j])]
    t0, t1 = (min(tape), max(tape)) if tape else (0, -1)
    for j in range(h):
        for i in range(w):
            r, g, b = px[i, j]; lum = (r + g + b) / 3
            if b > g - 4 and b > r + 10: ap[i, j] = max(0, min(255, round((200 - lum) * 255 / 90)))   # navy posts and mesh
            elif t0 <= j <= t1 and 12 < i < w - 12: ap[i, j] = 255          # the white top of the net, post to post
    out = src.convert('RGBA'); out.putalpha(a); return out, (t0, t1)

def paddle_red():
    src = Image.open(A + 'paddles-angles-src.jpg').crop((150, 70, 570, 700))
    out = off_white(src, 6, 30); return out.crop(out.getbbox())
def blue(im):   # the red face turned to the blue of Mac's blue paddle; the wood stays
    im = im.copy(); px = im.load(); w, h = im.size
    for j in range(h):
        for i in range(w):
            r, g, b, a = px[i, j]; k = max(0, min(1, (r - max(g, b) - 60) / 70))   # how red it is
            if k: px[i, j] = (round(r * (1 - k) + r * .26 * k), round(g * (1 - k) + r * .49 * k), round(b * (1 - k) + r * .78 * k), a)
    return im
def ball():
    sh = Image.open(A + 'paddles-src.jpg').convert('RGB').crop((1215, 450, 1465, 700)); px = sh.load(); w, h = sh.size
    pts = [(i, j) for j in range(h) for i in range(w) if min(px[i, j]) < 238 or px[i, j][2] - px[i, j][0] > 6]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    S = 4; m = Image.new('L', (w * S, h * S)); ImageDraw.Draw(m).ellipse(((x0 + .5) * S, (y0 + .5) * S, (x1 + .5) * S, (y1 + .5) * S), fill=255)
    out = sh.convert('RGBA'); out.putalpha(m.resize((w, h), Image.LANCZOS))
    return out.crop((x0, y0, x1 + 1, y1 + 1)).resize((160, 160), Image.LANCZOS)
def scoreboard():
    src = Image.open(A + 'scoreboard-src.jpg').convert('RGB'); w, h = src.size
    edge = src.crop((262, 300, 310, 1260)).transpose(Image.FLIP_LEFT_RIGHT); src.paste(edge, (1710, 300))   # the right edge has a smudge: use the left edge, turned around
    out = off_white(src, 10, 40); bb = out.getbbox()
    m = Image.new('L', (w, h)); d = ImageDraw.Draw(m)   # only the board and its two hangers: the smudge off its right edge stays out
    d.rounded_rectangle((268, 275, 1752, 1285), 60, fill=255); d.rectangle((440, 205, 510, 290), fill=255); d.rectangle((1495, 205, 1565, 290), fill=255)
    from PIL import ImageChops
    out.putalpha(ImageChops.multiply(out.getchannel('A'), m)); return out.crop(out.getbbox())
def back():
    im = Image.open('rec-center-art/lobby.jpg').convert('RGB').resize((2000, 1116)).filter(ImageFilter.GaussianBlur(14))
    return Image.blend(im, Image.new('RGB', im.size, (250, 246, 240)), .35)

t, (n, tape), r, b, s = table(), net(), paddle_red(), ball(), scoreboard()
pb = blue(r)
t.save(A + 'table.webp', quality=90); n.save(A + 'net.webp', lossless=True)
r.save(A + 'paddle-red.webp', quality=92); pb.save(A + 'paddle-blue.webp', quality=92)
b.save(A + 'ball.webp', quality=92); s.save(A + 'scoreboard.webp', quality=90); back().save(A + 'back.jpg', quality=82)
print('table', t.size, 'net', n.size, 'tape rows', tape, 'paddle', r.size, 'ball', b.size, 'board', s.size, s.getbbox())
if len(sys.argv) > 1:
    sheet = Image.new('RGB', (1500, 900), (120, 170, 120))
    sheet.paste(t.resize((t.width // 3, t.height // 3)), (0, 0), t.resize((t.width // 3, t.height // 3)))
    nn = n.resize((n.width // 2, n.height // 2)); sheet.paste(nn, (0, 400), nn)
    for k, im in enumerate((r, pb)): q = im.resize((im.width // 2, im.height // 2)); sheet.paste(q, (650 + k * 230, 0), q)
    sheet.paste(b, (1150, 20), b)
    q = s.resize((s.width // 3, s.height // 3)); sheet.paste(q, (800, 400), q); sheet.save(sys.argv[1])
