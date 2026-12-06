"""Basketballs in #ed802f (Mac, Dec 6, 2026): turns the orange of the basketball game's ball and of the balls in the Rec Center courts room
(rec-center-art/courts.jpg, only inside the boxes around its balls) to #ed802f, keeping each ball's own light and shade.
python3 tools/basketball_color.py [preview.png]   (then python3 tools/rec_rooms.py, tools/sharpen_pictures.py and basketball/build.py)"""
import colorsys, os, sys
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TH, TS, TV = colorsys.rgb_to_hsv(0xed / 255, 0x80 / 255, 0x2f / 255)
def recolor(img, boxes, base):
    bh, bs, bv = colorsys.rgb_to_hsv(*[c / 255 for c in base]); px = img.load()
    for bx in boxes:   # a box (x0, y0, x1, y1), or a round ball (cx, cy, r) lying on the orange floor
        x0, y0, x1, y1 = bx if len(bx) == 4 else (bx[0] - bx[2], bx[1] - bx[2], bx[0] + bx[2], bx[1] + bx[2])
        for y in range(y0, y1):
            for x in range(x0, x1):
                if len(bx) == 3 and (x - bx[0]) ** 2 + (y - bx[1]) ** 2 > bx[2] ** 2: continue
                p = px[x, y]; h, s, v = colorsys.rgb_to_hsv(p[0] / 255, p[1] / 255, p[2] / 255)
                if not (h * 360 <= 24 or h * 360 >= 350) or s < .45 or v < .2: continue
                k = min(1, (s - .45) / .15)   # soft edge: pixels that are only a little orange change only a little
                nh = TH + (h - bh if h < .5 else h - 1 - bh) * .5; ns = min(1, s * TS / bs); nv = min(1, v * TV / bv)
                r, g, b = colorsys.hsv_to_rgb(nh % 1, ns, nv); q = (r * 255, g * 255, b * 255)
                px[x, y] = tuple(round(p[i] + (q[i] - p[i]) * k) for i in range(3)) + tuple(p[3:])
    return img
ball = Image.open('basketball/old versions/ball-before-color.webp').convert('RGBA')
recolor(ball, [(0, 0, ball.width, ball.height)], (209, 105, 76)).save('basketball/art/ball.webp', quality=92)
c = Image.open('rec-center-art/old versions/courts-before-ball-color.jpg').convert('RGB')
B = [(36, 714, 222, 852), (382, 757, 18), (340, 815, 21), (373, 989, 34), (690, 600, 790, 668), (870, 645, 1000, 740), (1090, 448, 1175, 525), (1505, 630, 1560, 675)]   # the balls (picture pixels)
recolor(c, B, (222, 109, 69)).save('rec-center-art/courts.jpg', quality=95)
if len(sys.argv) > 1:
    sh = Image.new('RGB', (1200, 400), 'white'); sh.paste(ball.resize((200, 200)), (0, 0), ball.resize((200, 200)))
    for i, b in enumerate(B): t = c.crop(b if len(b) == 4 else (b[0] - 60, b[1] - 60, b[0] + 60, b[1] + 60)); t.thumbnail((180, 180)); sh.paste(t, (220 + (i % 5) * 190, (i // 5) * 200))
    sh.save(sys.argv[1])
print('basketballs recolored')
