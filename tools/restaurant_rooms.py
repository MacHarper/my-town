"""The Restaurant (Mac, Dec 17, 2026): its room (restaurant-art/room-source.jpg), outline glows traced from the picture, logo and building picture,
and the cafe's glass case glow. Writes between the RESTAURANT_ROOM markers in index.html.
Run tools/sharpen_pictures.py after this.   python3 tools/restaurant_rooms.py [preview.png]"""
import base64, io, json, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
WAITRESS = [(801, 518), (806, 508), (815, 502), (828, 499), (842, 500), (853, 506), (860, 517), (861, 531), (869, 531), (875, 537), (877, 545), (873, 553), (865, 557), (861, 559),
            (872, 565), (880, 576), (886, 596), (888, 610), (886, 619), (881, 622), (889, 623), (894, 630), (892, 636), (892, 641), (888, 642), (883, 634), (888, 660), (885, 682), (880, 705), (879, 724),
            (886, 760), (862, 758), (855, 740), (851, 703), (849, 703), (845, 730), (841, 764), (820, 769), (820, 699), (814, 695), (818, 670), (824, 626), (808, 621), (796, 625), (788, 619), (775, 615),
            (768, 610), (770, 605), (784, 603), (785, 597), (795, 593), (807, 598), (812, 586), (818, 570), (826, 564), (814, 553), (808, 541), (801, 531)]
HOST = [(1652, 500), (1654, 488), (1661, 477), (1671, 470), (1681, 462), (1697, 458), (1714, 460), (1729, 467), (1740, 480), (1746, 492), (1747, 506), (1743, 522), (1736, 534), (1723, 548), (1722, 553),
        (1728, 559), (1750, 568), (1758, 576), (1764, 590), (1770, 610), (1772, 634), (1771, 650), (1762, 659), (1742, 666), (1718, 673), (1710, 676), (1708, 681), (1669, 695), (1612, 689), (1606, 687), (1552, 682),
        (1562, 676), (1590, 671), (1587, 665), (1593, 655), (1610, 648), (1622, 637), (1637, 626), (1641, 612), (1648, 588), (1655, 575), (1664, 568), (1680, 561), (1668, 552), (1662, 538), (1660, 519), (1655, 512)]
MENU = [(1808, 594), (1814, 593), (1822, 591), (1850, 592), (1870, 596), (1895, 594), (1923, 596), (1936, 599), (1938, 602), (1929, 646), (1937, 686), (1919, 683), (1916, 692), (1890, 692), (1884, 695), (1805, 688), (1806, 683), (1787, 681), (1788, 676)]
CASE = [(1068, 930), (1080, 840), (1096, 762), (1110, 710), (1121, 680), (1217, 658), (1507, 700), (1519, 702), (1519, 948), (1374, 1028)]   # the cafe's glass case
REST, KITCHEN, CAFE = 'images/restaurant-room.jpg', 'images/restaurant-kitchen.jpg', 'images/cafe-front-room.jpg'
SHAPES = {
  'window': (REST, [(701, 383), (1030, 383), (1030, 540), (1037, 541), (1037, 549), (1028, 557), (685, 557), (685, 547), (701, 541)], [WAITRESS, [(700, 600), (702, 566), (712, 554), (730, 552), (748, 556), (757, 570), (763, 600)]]),   # the waitress and the guest stand in front
  'door': (REST, [(1120, 339), (1375, 339), (1375, 764), (1339, 764), (1120, 768)], [[(1258, 800), (1273, 739), (1420, 752), (1440, 800)]]),   # the menu board stands in front
  'waitress': (REST, WAITRESS, []), 'host': (REST, HOST, []), 'menu': (REST, MENU, []),
  'case': (CAFE, CASE, []),
  'kWindow': (KITCHEN, [(154, 205), (163, 203), (534, 342), (534, 654), (573, 655), (573, 675), (236, 764), (154, 756)], []),   # the kitchen's window and doorway back to the tables
  'kDoor': (KITCHEN, [(0, 147), (85, 177), (85, 1116), (0, 1116)], []),
}
def glow(m):
    inner = m.filter(ImageFilter.MaxFilter(11)); outer = m.filter(ImageFilter.MaxFilter(23))
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(ring, inner.point(lambda v: 63 if v > 128 else 0))
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return im
def poly(size, off, pts):
    K = 4; m = Image.new('L', (size[0] * K, size[1] * K), 0); ImageDraw.Draw(m).polygon([((x - off[0]) * K, (y - off[1]) * K) for x, y in pts], fill=255)
    return m.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 127 else 0).resize(size, Image.LANCZOS)
def url(im, **kw):
    b = io.BytesIO(); im.save(b, 'WEBP', **kw); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def logo():   # Mac's round fork and knife sign, from the building picture, with crisp edges
    s = Image.open('restaurant-art/building-source.jpg').convert('RGB').crop((1135, 406, 1257, 528)); K = 12; big = s.resize((s.width * K, s.height * K), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))
    white = big.split()[1].point(lambda v: 255 if v > 140 else 0); red = Image.merge('RGB', [Image.new('L', big.size, v) for v in (229, 33, 39)])
    red.paste((255, 255, 255), mask=white); cx, cy, r = (1195.5 - 1135) * K, (466.5 - 406) * K, 54.5 * K
    c = Image.new('L', big.size, 0); ImageDraw.Draw(c).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255); red.putalpha(c)
    return red.crop(tuple(round(v) for v in (cx - r, cy - r, cx + r, cy + r))).resize((240, 240), Image.LANCZOS)
out, prev = {}, {}
for k, (room, pts, front) in SHAPES.items():
    x0, y0, x1, y1 = min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts); box = [x0, y0, x1 - x0, y1 - y0]
    size, off = (box[2] + 32, box[3] + 32), (x0 - 16, y0 - 16); g = glow(poly(size, off, pts))
    for f in front: g.putalpha(ImageChops.multiply(g.getchannel('A'), ImageChops.invert(poly(size, off, f).filter(ImageFilter.MaxFilter(3)))))   # the glow goes behind what stands in front
    out[k] = {'box': box, 'img': url(g, lossless=True)}; prev[k] = (room, g, off)
L = logo()
if len(sys.argv) > 1:
    sh = Image.new('RGB', (2000, 3348), 'white')
    for i, room in enumerate((REST, CAFE, KITCHEN)):
        r = Image.open(room).convert('RGBA')
        for k, (rm, g, off) in prev.items():
            if rm == room: g = g.copy(); g.putalpha(g.getchannel('A').point(lambda v: min(255, v * 2))); r.alpha_composite(Image.merge('RGBA', [Image.new('L', g.size, v) for v in (255, 220, 0)] + [g.getchannel('A')]), (max(0, off[0]), off[1]))
        sh.paste(r.convert('RGB'), (0, i * 1116))
    sh.paste(L, (1740, 150), L); sh.save(sys.argv[1])
jpg = lambda p: 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
block = ('// RESTAURANT_ROOM start (made by tools/restaurant_rooms.py)\n' f"const REST_ROOM = '{jpg(REST)}';\nconst REST_KITCHEN = '{jpg(KITCHEN)}';\nconst REST_LOGO = '{url(L, quality=92)}';\nconst REST_GLOW = {json.dumps(out)};   // case: the Community Cafe's glass case\n" '// RESTAURANT_ROOM end\n')
t = open('index.html').read()
if '// RESTAURANT_ROOM start' in t: t = re.sub(r'// RESTAURANT_ROOM start.*?// RESTAURANT_ROOM end\n', lambda m: block, t, flags=re.S)
else: assert t.count('\nconst ROOMS = {') == 1; t = t.replace('\nconst ROOMS = {', '\n' + block + 'const ROOMS = {', 1)
b = "  restaurant: { src: 'data:image/png;base64,%s', aspect: 316 / 800, mid: 0.5, door: 0.592, scale: 1.03 },   // Mac's restaurant (Dec 17, 2026), cut by tools/cut_building.py\n" % base64.b64encode(open('images/restaurant-building.png', 'rb').read()).decode()
t = re.sub(r"  restaurant: \{ src: '[^\n]*\n", '', t, count=1) if "\n  restaurant: { src: '" in t else t
assert t.count('};\n\nconst PLACES = [') == 1; t = t.replace('};\n\nconst PLACES = [', b + '};\n\nconst PLACES = [', 1)
open('index.html', 'w').write(t); print({k: v['box'] for k, v in out.items()})
