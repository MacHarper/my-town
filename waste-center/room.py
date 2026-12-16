"""The Waste and Recycling Center's room in the town (Mac, Dec 15, 2026): writes WASTE_ROOM, WASTE_LOGO and WASTE_GLOW between the WASTE_ROOM markers in index.html.
python3 waste-center/room.py   then python3 tools/sharpen_pictures.py   (add preview.png to only look at the outlines)"""
import base64, io, json, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
room = Image.open('waste-center/art/room.jpg').convert('RGB'); room = room.resize((2000, 1125), Image.LANCZOS).crop((0, 5, 2000, 1121))
# outlines in the source picture (y is 5 more than in the room)
SHAPES = {
  'recycle': [(27, 882), (50, 866), (58, 858), (92, 858), (98, 862), (120, 864), (134, 860), (142, 874), (128, 862), (112, 846), (132, 840), (148, 838), (170, 832), (186, 832), (190, 840), (212, 838), (220, 844), (206, 822), (216, 806), (246, 804), (252, 808), (268, 804), (291, 810), (290, 820), (305, 824), (303, 842), (297, 850), (294, 955), (250, 971), (233, 964), (229, 992), (182, 1010), (158, 1004), (152, 1038), (106, 1054), (70, 1050), (48, 1052), (34, 1036), (36, 1020), (49, 1012), (36, 902), (27, 894)],
  'trash': [(962, 564), (1038, 564), (1038, 598), (1052, 599), (1052, 612), (1049, 617), (1039, 643), (1053, 650), (1053, 689), (1067, 689), (1071, 697), (1071, 727), (1077, 729), (1077, 763), (1130, 763), (1144, 787), (1139, 792), (1136, 854), (1157, 854), (1170, 883), (1170, 891), (1165, 895), (1163, 970), (1161, 979), (1155, 981), (1149, 976), (1147, 969), (1115, 969), (1113, 978), (1108, 981), (1103, 976), (1103, 965), (1091, 953), (1088, 897), (1085, 887), (1084, 913), (1076, 927), (1076, 1000), (1080, 1006), (1077, 1011), (1062, 1011), (1057, 1005), (1060, 1000), (1060, 983), (957, 1020), (957, 1042), (962, 1048), (957, 1053), (942, 1053), (938, 1047), (942, 1041), (942, 1019), (819, 990), (819, 1007), (823, 1014), (817, 1019), (803, 1019), (799, 1013), (803, 1007), (803, 937), (791, 923), (789, 877), (803, 847), (842, 788), (831, 802), (831, 797), (824, 803), (825, 819), (812, 819), (813, 765), (742, 766), (742, 798), (734, 802), (730, 790), (716, 802), (720, 818), (706, 820), (708, 766), (496, 766), (496, 772), (482, 772), (460, 772), (444, 772), (444, 602), (452, 597), (528, 597), (536, 604), (536, 724), (700, 726), (790, 724), (850, 728), (912, 738), (914, 674), (944, 672), (948, 654), (962, 642), (947, 606), (950, 598), (964, 596)],
  'compost': [[(1214, 692), (1264, 689), (1284, 689), (1311, 692), (1331, 712), (1331, 781), (1236, 782), (1214, 764)], [(1367, 715), (1433, 698), (1480, 710), (1480, 719), (1501, 715), (1563, 732), (1563, 738), (1590, 747), (1590, 753), (1639, 764), (1639, 770), (1629, 779), (1625, 857), (1633, 867), (1631, 880), (1621, 885), (1612, 883), (1580, 887), (1555, 875), (1552, 861), (1537, 863), (1513, 851), (1512, 843), (1479, 844), (1426, 816), (1426, 805), (1410, 807), (1367, 783)]],
}
COUNTER = [(302, 806), (332, 775), (679, 775), (679, 890), (568, 984), (450, 984), (450, 900), (302, 900)]
def glow(pts, front=None):
    parts = pts if isinstance(pts[0], list) else [pts]; pts = [p for q in parts for p in q]   # a job can have more than one outline
    xs, ys = [p[0] for p in pts], [p[1] - 5 for p in pts]; box = [min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)]
    m = Image.new('L', (box[2] + 32, box[3] + 32), 0); d = ImageDraw.Draw(m)
    for q in parts: d.polygon([(x - box[0] + 16, y - 5 - box[1] + 16) for x, y in q], fill=255)
    inner, outer = m.filter(ImageFilter.MaxFilter(7)), m.filter(ImageFilter.MaxFilter(19))
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    a = ImageChops.lighter(ring, inner.point(lambda v: 50 if v > 128 else 0))
    if front: ImageDraw.Draw(a).polygon([(x - box[0] + 16, y - 5 - box[1] + 16) for x, y in front], fill=0)   # hidden where the counter is in front
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(a); return box, im
G = {k: glow(p, COUNTER if k == 'trash' else None) for k, p in SHAPES.items()}
if len(sys.argv) > 1:
    r = room.convert('RGBA')
    for (x, y, w, h), g in G.values(): g = g.copy(); g.putalpha(g.getchannel('A').point(lambda v: min(255, int(v * 1.6)))); r.alpha_composite(g, (max(0, x - 16), max(0, y - 16)))
    r.convert('RGB').crop((0, 560, 1700, 1116)).save(sys.argv[1]); sys.exit()
def url(im, fmt, **kw): b = io.BytesIO(); im.save(b, fmt, **kw); return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()
logo = Image.open('waste-center/art/logo.png')
logo.save('items/logo-waste-center.webp', quality=90)
block = '\n'.join(['// WASTE_ROOM start (made by waste-center/room.py)', f"const WASTE_ROOM = '{url(room, 'JPEG', quality=88, optimize=True, progressive=True)}';", f"const WASTE_LOGO = '{url(logo, 'WEBP', quality=90)}';",
  'const WASTE_GLOW = ' + json.dumps({k: {'box': b, 'shape': url(g, 'WEBP', lossless=True)} for k, (b, g) in G.items()}) + ';', '// WASTE_ROOM end'])
s = open('index.html').read()
if '// WASTE_ROOM start' in s: s = re.sub(r'// WASTE_ROOM start.*?// WASTE_ROOM end', lambda m: block, s, flags=re.S)
else: s = s.replace('const ROOMS = {', block + '\nconst ROOMS = {', 1)
open('index.html', 'w').write(s); print({k: b for k, (b, g) in G.items()})
