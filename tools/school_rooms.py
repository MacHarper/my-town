"""The School's rooms (Mac, Dec 18, 2026): the hallway you walk into, the Science Lab, Engineering Lab, Music Room and Art Room, from Mac's pictures in school-art/.
Writes pictures and glows between the SCHOOL_ROOMS markers in index.html, and school-art/logo.png + items/logo-school.webp (the apple and book sign).
Pictures already in the game stay exactly as they are (some were touched up after); name the ones to make again: NEW=MUSIC,LOGO python3 tools/school_rooms.py (Dec 22, 2026)
python3 tools/school_rooms.py   then python3 tools/sharpen_pictures.py (it leaves these alone: they are already 3740 wide)   (add preview.png to only look at the outlines)"""
import base64, io, json, os, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
TOP = 4   # the 2000 x 1125 pictures lose 4 rows at the top and 5 at the bottom, like every room
def load(f, h): return Image.open(f'school-art/{f}.jpg').convert('RGB').resize((2000, h), Image.LANCZOS)
ROOMS = {k: load(f, 1125).crop((0, TOP, 2000, TOP + 1116)) for k, f in (('HALL', 'hallway'), ('SCIENCE', 'science'), ('MUSIC', 'music'), ('ART', 'art'), ('HOMEROOM', 'homeroom'), ('BOARD', 'homeroom-board'))}
ROOMS['ENGINEERING'] = load('engineering', 1012)   # Mac's whole wide picture
# outlines traced in the 2000-wide pictures; [room, outline, things in front (the glow hides behind them)]
SHAPES = {
  'science': ['HALL', [(97, 681), (103, 681), (144, 683), (144, 673), (380, 669), (380, 678), (458, 675), (461, 676), (461, 918), (457, 919), (369, 910), (362, 909), (157, 941), (157, 943), (105, 970), (97, 971)], []],
  'music': ['HALL', [(579, 670), (586, 671), (613, 673), (613, 664), (784, 661), (784, 669), (838, 666), (843, 667), (843, 858), (838, 858), (776, 850), (768, 850), (625, 873), (625, 875), (587, 893), (579, 892)], []],
  'engineering': ['HALL', [(1134, 519), (1139, 519), (1198, 522), (1198, 515), (1395, 506), (1398, 507), (1398, 513), (1434, 505), (1441, 506), (1441, 733), (1435, 733), (1384, 723), (1215, 715), (1140, 719), (1134, 719)],
                  [[(1380, 764), (1447, 662), (1466, 662), (1466, 674), (1450, 674), (1398, 764)]]],
  'art': ['HALL', [(1734, 355), (1740, 355), (1776, 367), (1776, 362), (1934, 347), (1938, 350), (1950, 337), (1957, 336), (1957, 568), (1734, 570)],
          [[(1660, 487), (1681, 485), (2000, 467), (2000, 479), (1681, 496), (1660, 510)], [(1660, 568), (2000, 563), (2000, 620), (1660, 620)]]],
  'homeroom': ['HALL', [(1688, 698), (1897, 703), (1900, 704), (1900, 1005), (1886, 1003), (1708, 977), (1701, 977), (1688, 973)], []],
  'scienceDoor': ['SCIENCE', [(86, 298), (88, 291), (95, 288), (103, 288), (130, 308), (130, 168), (132, 163), (138, 160), (306, 260), (311, 265), (313, 273), (313, 384), (430, 404), (430, 780), (314, 816), (277, 814), (157, 893), (157, 903), (104, 976), (86, 975)], []],
  'labTable': ['SCIENCE', [(771, 665), (775, 656), (782, 654), (1146, 650), (1365, 733), (1370, 737), (1370, 746), (1366, 749), (743, 768), (736, 764), (734, 753), (737, 747)], []],
  'engineeringDoor': ['ENGINEERING', [(1286, 482), (1287, 476), (1291, 471), (1297, 470), (1526, 463), (1533, 464), (1538, 468), (1541, 475), (1541, 711), (1525, 711), (1409, 701), (1286, 691)],
                      [[(1250, 669), (1286, 672), (1361, 680), (1361, 688), (1350, 691), (1350, 730), (1250, 730)]]],   # Mac's flatter lab (Dec 18, 2026); the table stands in front
  'engTable': ['ENGINEERING', [(673, 739), (860, 710), (888, 709), (919, 703), (929, 681), (980, 674), (973, 696), (1038, 687), (1071, 680), (1078, 662), (1119, 656), (1114, 669), (1160, 661), (1355, 678), (1360, 681), (1360, 688), (1356, 693), (1192, 731), (938, 795), (924, 796), (795, 773), (676, 751)], []],
  'robots': ['ENGINEERING', [(1400, 827), (1410, 820), (1615, 736), (1627, 733), (2000, 761), (2000, 958), (1852, 941), (1632, 911), (1400, 880)], []],   # the robot course (Mac, Dec 22, 2026)
  'robotCourse': ['ROBOTS', [(448, 273), (1560, 273), (1580, 279), (1922, 650), (1930, 668), (1930, 826), (1918, 841), (72, 841), (71, 668), (78, 652), (425, 279)], []],   # the course in its close-up (Dec 22, 2026)
  'piano': ['MUSIC', [(1680, 583), (1765, 581), (1949, 599), (1949, 609), (1945, 609), (1945, 997), (1934, 1004), (1918, 1004), (1912, 997), (1786, 999), (1776, 992), (1776, 969), (1784, 967), (1784, 953), (1694, 889), (1635, 888), (1635, 860), (1643, 820), (1639, 763), (1633, 753), (1618, 747), (1618, 713), (1625, 707), (1657, 705), (1668, 702), (1684, 670), (1677, 660), (1679, 657), (1686, 658), (1686, 592), (1680, 590)],
            [[(1532, 805), (1543, 803), (1622, 803), (1683, 842), (1683, 858), (1679, 862), (1679, 975), (1532, 975)]]],   # the bench stands in front
  'easel': ['ART', [(800, 594), (805, 567), (813, 565), (823, 571), (818, 585), (840, 586), (851, 512), (859, 510), (869, 515), (861, 586), (871, 590), (870, 595), (881, 596), (881, 570), (890, 565), (900, 571), (900, 597), (918, 597), (925, 603), (908, 737), (955, 979), (949, 983), (935, 979), (907, 838), (889, 837), (880, 1051), (872, 1055), (856, 1049), (861, 965), (750, 939), (735, 1011), (725, 1015), (717, 1010), (754, 818), (724, 811), (725, 801), (736, 801), (767, 593)],
            [[(773, 823), (811, 829), (796, 929), (755, 919)], [(828, 833), (866, 839), (861, 943), (817, 934)]]],   # the left easel (Mac, Dec 20, 2026): the open places between its legs don't glow
  'board': ['HOMEROOM', [(757, 402), (760, 400), (1298, 400), (1301, 402), (1301, 629), (1308, 631), (1310, 634), (1310, 638), (1307, 641), (750, 641), (747, 638), (747, 632), (757, 628)], []],   # the homeroom's chalkboard and its ledge (Mac, Dec 22, 2026)
  'artDoor': ['ART', [(1560, 357), (1866, 232), (1877, 233), (1877, 1057), (1867, 1056), (1844, 1042), (1844, 1027), (1592, 885), (1574, 887), (1560, 879)], []],
}
# the guitar and the drum set (Mac, Dec 22, 2026): too many thin parts to trace by hand, so they are picked out by their colors in Mac's own big picture
def picked(box, keep, seeds=()):   # box and seeds in the 2720-wide picture; seeds: drum skins, filled in out to their rims
    im = Image.open('school-art/music.jpg').convert('RGB').crop(box); m = Image.new('L', im.size); p, q = im.load(), m.load()
    for y in range(im.height):
        for x in range(im.width):
            if keep(*p[x, y], x + box[0], y + box[1]): q[x, y] = 255
    m = m.filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(7))
    for x, y in seeds:
        before = m.histogram()[255]; ImageDraw.floodfill(m, (x - box[0], y - box[1]), 255); assert m.histogram()[255] - before < 45000, ('leaks', x, y)
    s = 2000 / 2720; at = (round(box[0] * s), round(box[1] * s)); m = m.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0)
    b = m.getbbox(); return [at[0] + b[0], at[1] + b[1] - TOP, b[2] - b[0], b[3] - b[1]], m.crop(b)
def wood(r, g, b, x, y): return max(r, g, b) < 150 or (y > 700 and (max(r, g, b) - min(r, g, b)) / max(r, g, b) > .42)
def kitpart(r, g, b, x, y):
    if x > 755 and y < 905: return False   # the window
    hi, lo = max(r, g, b), min(r, g, b); s = (hi - lo) / hi if hi else 0
    return hi < 95 or (r > 110 and g < r * .33) or (s < .13 and 100 < hi < 215) or (s > .45 and r > 150 and g > r * .68 and b < 140)
SHAPES['guitar'] = ['MUSIC', lambda: picked((1200, 632, 1332, 916), wood), []]
SHAPES['drums'] = ['MUSIC', lambda: picked((206, 838, 806, 1262), kitpart, [(604, 1130), (502, 1016), (618, 1002), (364, 1006), (422, 1006), (676, 993)]), []]
def glow(room, pts, front):
    if callable(pts):
        box, core = pts(); m = Image.new('L', (box[2] + 32, box[3] + 32), 0); m.paste(core, (16, 16)); inner, outer = m.filter(ImageFilter.MaxFilter(7)), m.filter(ImageFilter.MaxFilter(17))
        a = ImageChops.lighter(ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82)), inner.point(lambda v: 50 if v > 128 else 0))
        im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return box, im
    dy = 0 if room in ('ENGINEERING', 'ROBOTS') else TOP; pts = [(x, y - dy) for x, y in pts]; xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    box = [min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)]; at = lambda q, oy=0: [(x - box[0] + 16, y - oy - box[1] + 16) for x, y in q]
    m = Image.new('L', (box[2] + 32, box[3] + 32), 0); ImageDraw.Draw(m).polygon(at(pts), fill=255)
    inner, outer = m.filter(ImageFilter.MaxFilter(7)), m.filter(ImageFilter.MaxFilter(19))
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(ring, inner.point(lambda v: 50 if v > 128 else 0))
    for f in front: ImageDraw.Draw(a).polygon(at(f, dy), fill=0)
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return box, im
G = {k: glow(*v) for k, v in SHAPES.items()}
# the logo: the round apple and book sign in the hallway, straightened to a circle
h = Image.open('school-art/hallway.jpg').convert('RGB'); s = h.width / 2000; K = 4
# only the cream middle, leveled (the sign is seen at an angle), inside one even ring in the sign's own teal
sc = 240 * K * .86 / 163; cx, cy = 1293, 290.5
face = h.transform((240 * K, 240 * K), Image.AFFINE, (s * 143 / 163 / sc, 0, (cx - 120 * K * 143 / 163 / sc) * s, -.095 * s / sc, s / sc, (cy - 120 * K / sc + .095 * 120 * K / sc) * s), Image.BICUBIC).convert('RGBA')
disc = Image.new('L', face.size, 0); ImageDraw.Draw(disc).ellipse([240 * K * .085] * 2 + [240 * K * .915] * 2, fill=255)
logo = Image.new('RGBA', face.size, (71, 170, 187, 0)); ring = Image.new('L', face.size, 0); ImageDraw.Draw(ring).ellipse([8, 8, face.width - 9, face.height - 9], fill=255)
logo.putalpha(ring); logo.paste(face, (0, 0), disc); logo = logo.resize((240, 240), Image.LANCZOS)
if len(sys.argv) > 1:
    out = Image.new('RGB', (2000, 2232), 'white')
    for i, k in enumerate(('HALL', 'SCIENCE', 'MUSIC', 'ART')):
        r = ROOMS[k].convert('RGBA')
        for n, v in SHAPES.items():
            if v[0] != k: continue
            (x, y, _, _), g = G[n]; g = g.copy(); g.putalpha(g.getchannel('A').point(lambda v: min(255, int(v * 1.6)))); r.alpha_composite(g, (max(0, x - 16), max(0, y - 16)))
        if k == 'HALL': out.paste(r.convert('RGB'), (0, 0))
        else: r = r.convert('RGB').resize((660, 330 if k == 'ENGINEERING' else 368)); out.paste(r.resize((r.width, r.height)), ((i - 1) * 668, 1130))
    out.paste(logo, (20, 1560), logo); out.crop((0, 0, 2000, 1820)).save(sys.argv[1]); sys.exit()
def url(im, fmt, **kw): b = io.BytesIO(); im.save(b, fmt, **kw); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
NEW = os.environ.get('NEW', '').split(',')
if 'LOGO' in NEW: logo.save('school-art/logo.png'); logo.save('items/logo-school.webp', quality=92)
# the robot course's close-up (Mac, Dec 22, 2026): the course and the floor, the same shape as the lab's picture; the whole picture stays in school-art/engineering/
def robots(): im = Image.open('school-art/engineering/robot-course.jpg').convert('RGB'); return im.crop((0, 880, 1965, 880 + 994)).resize((3740, 1892), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.8, percent=80, threshold=2))
# the pictures the game shows: straight from Mac's originals at 3740 wide, never shrunk first (Mac, Dec 18, 2026: sharper)
def big(f, h):
    if f == 'hallway': return Image.open('school-art/hallway-crisp.jpg').crop((0, 9, 4400, 9 + 2455))   # the main room is crisper and bigger (tools/crisp_zooms.py hall; Mac, Dec 18, 2026)
    im = Image.open(f'school-art/{f}.jpg').convert('RGB'); k = im.width / 2000
    if h == 1125: im = im.crop((0, round(TOP * k), im.width, round((TOP + 1116) * k))); h = 1116
    return im.resize((3740, round(h * 1.87)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2))
ROOMS = {k: big(f, 1012 if k == 'ENGINEERING' else 1125) for k, f in (('HALL', 'hallway'), ('SCIENCE', 'science'), ('MUSIC', 'music'), ('ART', 'art'), ('ENGINEERING', 'engineering'), ('HOMEROOM', 'homeroom'), ('BOARD', 'homeroom-board'))}
ROOMS['ROBOTS'] = robots()
block = '\n'.join(['// SCHOOL_ROOMS start (made by tools/school_rooms.py)'] + [f"const SCHOOL_{k} = '{url(im, 'JPEG', quality=90, optimize=True, progressive=True)}';" for k, im in ROOMS.items()] +
  [f"const SCHOOL_LOGO = '{url(logo, 'WEBP', quality=92)}';", 'const SCHOOL_GLOW = ' + json.dumps({k: {'box': b, 'shape': url(g, 'WEBP', lossless=True)} for k, (b, g) in G.items()}) + ';', '// SCHOOL_ROOMS end'])
t = open('index.html').read()
for k in [*ROOMS, 'LOGO']:
    old = re.search(rf'^const SCHOOL_{k} = .*$', t, re.M)
    if old and k not in NEW: block = re.sub(rf'^const SCHOOL_{k} = .*$', lambda m: old.group(0), block, flags=re.M)
if '// SCHOOL_ROOMS start' in t: t = re.sub(r'// SCHOOL_ROOMS start.*?// SCHOOL_ROOMS end', lambda m: block, t, flags=re.S)
else: t = t.replace('const ROOMS = {', block + '\nconst ROOMS = {', 1)
open('index.html', 'w').write(t); print('school rooms', {k: b for k, (b, g) in G.items()}, len(block) // 1024, 'KB')
