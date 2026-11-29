"""Play Center room outline glows (Mac, Nov 29, 2026): the games bookcase and the game table, traced from images/play-center-room.jpg.
Same glow as the cafe and salon chair (community-cafe/tools/cafe_rooms.py glow()). Writes const PC_GLOW into index.html.
python3 tools/playcenter_glow.py [preview.png]"""
import base64, io, json, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops

SHAPES = {   # spot box (x, y, w, h) and outline points in room coordinates
  'shelf': ((1466, 638, 160, 218), [(1478, 652), (1500, 648), (1612, 654), (1614, 842), (1588, 849), (1488, 818), (1479, 800)]),
  'table': ((1122, 628, 276, 100), [(1137, 655), (1352, 641), (1385, 673), (1374, 690), (1300, 698), (1268, 712), (1150, 709), (1137, 690)]),
}
def mask(box, pts):
    x, y, w, h = box; m = Image.new('L', (w + 32, h + 32), 0)
    ImageDraw.Draw(m).polygon([(px - x + 16, py - y + 16) for px, py in pts], fill=255); return m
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
