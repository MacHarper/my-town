"""The Hospital hallway's three door signs redrawn facing you, for My health's activities (Mac, Dec 17, 2026): the green exam room
sign, the red operating room sign and the blue radiology sign. Copied from hospital-art/new/hallway.jpg.
Writes items/act-checkup.webp, items/act-surgery.webp, items/act-scan.webp.   python3 tools/hospital_signs.py"""
from PIL import Image, ImageDraw
N, S = 480, 4
K = N * S / 100
def sign(name, rim, light, dark, draw):
    im = Image.new('RGBA', (N * S, N * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = lambda *a: [v * K for v in a]
    def circ(x, y, r, f): d.ellipse(p(x - r, y - r, x + r, y + r), fill=f)
    for r, f in ((49, dark), (47.5, light), (45.5, rim), (39, dark), (37.5, '#c3c8cd'), (36, '#f4f6f8')): circ(50, 50, r, f)
    def line(pts, w, c):
        d.line([v * K for q in pts for v in q], fill=c, width=round(w * K), joint='curve')
        for x, y in pts: circ(x, y, w / 2, c)
    def box(x0, y0, x1, y1, c, r=1): d.rounded_rectangle(p(x0, y0, x1, y1), r * K, fill=c)
    def arc(x, y, rx, ry, a, b, w, c): d.arc(p(x - rx, y - ry, x + rx, y + ry), a, b, fill=c, width=round(w * K))
    def poly(pts, c): d.polygon([v * K for q in pts for v in q], fill=c)
    draw(line, box, arc, poly, circ, d, p)
    im.resize((N, N), Image.LANCZOS).save(f'items/act-{name}.webp', 'WEBP', quality=92, method=6)

def curve(pts, n=14):   # a smooth line through the points
    q = [pts[0]] + pts + [pts[-1]]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            s = i / n; out.append(tuple(.5 * (2*b[k] + (c[k]-a[k])*s + (2*a[k]-5*b[k]+4*c[k]-d[k])*s*s + (3*b[k]-a[k]-3*c[k]+d[k])*s**3) for k in (0, 1)))
    return out + [pts[-1]]

def checkup(line, box, arc, poly, circ, d, p):
    c = '#2b8a4d'
    line([(37, 21.5), (34, 22), (33.5, 27)], 2, c); line([(49, 21.5), (52, 22), (52.5, 27)], 2, c)   # the ear pieces
    line(curve([(33.5, 27), (35, 33), (39, 38), (43, 40), (47, 38), (51, 33), (52.5, 27)]), 2.4, c)
    line(curve([(43, 40), (43.5, 46), (47, 50.5), (53, 52), (59, 50), (62, 45), (62.5, 40)]), 2.2, c)          # the tube
    circ(62.5, 36, 5, c); circ(62.5, 36, 3, '#f4f6f8'); circ(62.5, 36, 1.7, c)
    line([(25, 45), (38, 57), (73, 57)], 4.2, c); line([(22.5, 50), (36, 63), (74, 63)], 3.6, c)         # the exam bed
    box(46, 65, 59, 72, c, .6); box(34, 72.5, 71, 76, c, 1.2)
    for x in (37.5, 67.5): box(x - 1.5, 76.5, x + 1.5, 80.5, c, 1.4)

def surgery(line, box, arc, poly, circ, d, p):
    c = '#2f5068'
    line([(64, 18.5), (53, 22.5), (50, 27)], 3.6, c)                      # the arm of the lamp
    d.pieslice(p(33, 25.5, 67, 49.5), 180, 360, fill=c)                    # its top
    d.ellipse(p(32, 31, 68, 50), fill='#f4f6f8'); d.ellipse(p(33, 32.5, 67, 50.5), fill=c)
    for x, y in ((43, 38), (56, 37.5), (40.5, 43.5), (59, 43), (50, 46)): d.ellipse(p(x - 3.5, y - 2.1, x + 3.5, y + 2.1), fill='#f4f6f8')
    line([(41, 54), (38, 61)], 1.6, c); line([(50, 54.5), (50, 62)], 1.6, c); line([(59, 54), (62, 61)], 1.6, c)
    box(25, 65, 75, 69, c, 1.4); box(40, 70, 60, 73, c, 1); box(45, 73, 55, 79, c, .3); box(39, 78.5, 61, 81.5, c, 1.2)

def scan(line, box, arc, poly, circ, d, p):
    c = '#2f4f6b'; w = '#f4f6f8'
    d.pieslice(p(25, 24, 75, 74), 180, 360, fill=c); d.rectangle(p(25, 48.5, 75, 66), fill=c)   # the scanner
    circ(50, 48, 16.5, w); circ(50, 48, 14.5, c); circ(50, 48, 13, w)
    box(44, 27.5, 56, 30.2, w, 1.3)
    for x in (30, 70): box(x - 1.6, 43, x + 1.6, 51, w, 1.2)
    poly([(39, 50), (61, 50), (70, 69), (30, 69)], w); poly([(41, 51.5), (59, 51.5), (66.5, 65), (33.5, 65)], c)   # the bed sliding in
    box(32, 66.5, 68, 70, c, .8); box(37.5, 71.5, 62.5, 78, c, .8)

sign('checkup', '#3c9a5c', '#72bf72', '#2a6e48', checkup)
sign('surgery', '#d9604f', '#ee8c76', '#a8443a', surgery)
sign('scan', '#4a7fcb', '#78a5e0', '#345f9f', scan)
print('3 signs')
