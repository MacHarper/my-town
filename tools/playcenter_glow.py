"""Play Center room outline glows (Mac, Nov 29, 2026): the games bookcase and the game table, traced from images/play-center-room.jpg.
Same glow as the cafe and salon chair (community-cafe/tools/cafe_rooms.py glow()). Writes const PC_GLOW into index.html.
python3 tools/playcenter_glow.py [preview.png]"""
import base64, io, json, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

SHAPES = {   # spot box (x, y, w, h) and the outline(s) in room coordinates; the table, its chairs and the games bookcase light up as one thing (Mac, Nov 29)
  'crane': ((0, 360, 275, 680), [   # the crane game machine at the left (Mac, Nov 29, 2026)
    [(0, 368), (95, 364), (236, 388), (238, 772), (268, 796), (268, 850), (240, 866), (240, 1004), (100, 1030), (0, 1026)]]),
  'games': ((1080, 596, 545, 248), [
    [(1093, 648), (1128, 650), (1137, 655), (1168, 640), (1170, 608), (1222, 606), (1228, 640), (1350, 645), (1360, 635), (1372, 628), (1398, 632),
     (1402, 700), (1402, 768), (1385, 775), (1352, 810), (1305, 820), (1280, 800), (1212, 805), (1185, 795), (1135, 802), (1100, 782), (1093, 700)],
    [(1479, 655), (1530, 660), (1611, 676), (1613, 833), (1595, 836), (1479, 782)]]),
}
def mask(box, pts):
    x, y, w, h = box; m = Image.new('L', (w + 32, h + 32), 0)
    for poly in pts: ImageDraw.Draw(m).polygon([(px - x + 16, py - y + 16) for px, py in poly], fill=255)
    return m
def glow(m):
    inner = m.filter(ImageFilter.MaxFilter(11)); outer = m.filter(ImageFilter.MaxFilter(23))
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(ring, inner.point(lambda v: 63 if v > 128 else 0))
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return im
def url(im):
    b = io.BytesIO(); im.save(b, 'WEBP', lossless=True); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

pics = {k: glow(mask(b, p)) for k, (b, p) in SHAPES.items()}
if len(sys.argv) > 1:   # preview: both glows (made strong) over the room
    room = Image.open('images/play-center-room.jpg').convert('RGBA')
    for k, (b, p) in SHAPES.items():
        g = pics[k]; g.putalpha(g.getchannel('A').point(lambda v: min(255, v * 3))); room.alpha_composite(g, (b[0] - 16, b[1] - 16))
    room.crop((1080, 590, 1660, 880)).convert('RGB').save(sys.argv[1]); sys.exit()
s = open('index.html').read(); line = 'const PC_GLOW = ' + json.dumps({k: url(v) for k, v in pics.items()}) + ';'
s = re.sub(r'const PC_GLOW = .*;', lambda m: line, s) if 'const PC_GLOW = ' in s else s.replace('const CAFE_GLOW = ', line + '\nconst CAFE_GLOW = ', 1)
open('index.html', 'w').write(s); print('PC_GLOW written')
