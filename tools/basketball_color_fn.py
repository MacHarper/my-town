"""The ball recolor used by basketball_color.py and room_swaps_dec18.py."""
import colorsys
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
