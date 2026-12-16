"""The Waste and Recycling Center's room in the town (Mac, Dec 15, 2026): writes WASTE_ROOM, WASTE_LOGO and WASTE_GLOW between the WASTE_ROOM markers in index.html.
python3 waste-center/room.py   then python3 tools/sharpen_pictures.py   (add preview.png to only look at the outlines)"""
import base64, io, json, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
room = Image.open('waste-center/art/room.jpg').convert('RGB').crop((0, 5, 2000, 1121))
# outlines in the source picture (y is 5 more than in the room)
SHAPES = {
  'recycle': [(27, 882), (50, 866), (58, 858), (92, 858), (98, 862), (120, 864), (134, 860), (142, 874), (128, 862), (112, 846), (132, 840), (148, 838), (170, 832), (186, 832), (190, 840), (212, 838), (220, 844), (206, 822), (216, 806), (246, 804), (252, 808), (268, 804), (291, 810), (290, 820), (305, 824), (303, 842), (297, 850), (294, 955), (250, 971), (233, 964), (229, 992), (182, 1010), (158, 1004), (152, 1038), (106, 1054), (70, 1050), (48, 1052), (34, 1036), (36, 1020), (49, 1012), (36, 902), (27, 894)],
  'trash': [(861, 756), (876, 752), (942, 752), (941, 775), (953, 748), (1044, 748), (1060, 766), (1066, 763), (1132, 763), (1143, 780), (1138, 800), (1134, 854), (1164, 856), (1170, 884), (1164, 900), (1162, 972), (1156, 982), (1146, 968), (1116, 968), (1110, 983), (1100, 978), (1098, 966), (1092, 900), (1081, 893), (1078, 987), (1060, 988), (1056, 955), (947, 955), (946, 987), (931, 987), (932, 892), (921, 888), (918, 960), (906, 966), (900, 980), (832, 982), (824, 972), (815, 855), (812, 842), (824, 814), (866, 812)],
  'compost': [(1214, 694), (1240, 690), (1312, 690), (1331, 712), (1331, 768), (1372, 786), (1370, 712), (1430, 697), (1482, 711), (1482, 720), (1502, 715), (1563, 731), (1562, 739), (1590, 745), (1590, 755), (1638, 766), (1634, 780), (1624, 858), (1634, 872), (1622, 887), (1556, 884), (1548, 862), (1512, 845), (1500, 842), (1432, 806), (1418, 822), (1432, 852), (1426, 872), (1404, 878), (1388, 862), (1370, 852), (1338, 866), (1328, 822), (1278, 786), (1290, 780), (1322, 796), (1340, 794), (1330, 781), (1230, 782), (1216, 768)],
}
def glow(pts):
    xs, ys = [p[0] for p in pts], [p[1] - 5 for p in pts]; box = [min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)]
    m = Image.new('L', (box[2] + 32, box[3] + 32), 0); ImageDraw.Draw(m).polygon([(x - box[0] + 16, y - 5 - box[1] + 16) for x, y in pts], fill=255)
    inner, outer = m.filter(ImageFilter.MaxFilter(7)), m.filter(ImageFilter.MaxFilter(19))
    ring = ImageChops.subtract(outer, inner).filter(ImageFilter.GaussianBlur(1.3)).point(lambda v: round(v * .82))
    im = Image.new('RGBA', m.size, (255, 246, 176, 0)); im.putalpha(ImageChops.lighter(ring, inner.point(lambda v: 50 if v > 128 else 0))); return box, im
G = {k: glow(p) for k, p in SHAPES.items()}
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
