"""Mac's second set of flatter rooms (Dec 18, 2026): Rec Center lobby, Arcade, Waste and Recycling Center, School's Art Room, Engineering Lab and Science Lab (and the lab table behind the Science Lab job).
Same rooms, so the glows stay; the Engineering Lab is drawn a little closer, so its door glow is traced again (tools/school_rooms.py). The basketball court is basketball/art/court.jpg.
python3 tools/room_swaps2_dec18.py "<Game Objects/Interiors folder>"      (straight from the full-size pictures, 3740 wide in the game)"""
import base64, io, json, re, sys
from PIL import Image, ImageChops, ImageFilter, ImageStat
sys.path.insert(0, 'tools'); D = sys.argv[1]; L = Image.LANCZOS
load = lambda f: Image.open(f'{D}/{f}.jpeg').convert('RGB')
lobby, arcade, waste, art, eng, sci = map(load, ('Rec Center Interior More Flat', 'Play Center Interior', 'Waste and Recycling Interior', 'Art Room', 'Engineering Lab', 'Science Lab'))
def crop(im, top, bottom): k = im.height / 1125; return im.crop((0, round(top * k), im.width, round(bottom * k)))
def url(im, w, h, q=88):
    u = im.resize((w, h), L).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2)); b = io.BytesIO(); u.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
def one(pat, rep, t):
    t, n = re.subn(pat, rep, t); assert n == 1, (pat[:40], n); return t
# the copies the room builders use
old_sci = Image.open('old versions/2026-12-18-flat-rooms/school-science.jpg').convert('RGB')
lobby.resize((2000, 1116), L).save('rec-center-art/lobby.jpg', quality=93); arcade.resize((2000, 1116), L).save('images/play-center-room.jpg', quality=93); waste.save('waste-center/art/room.jpg', quality=93)
for k, im in (('art', art), ('engineering', eng), ('science', sci)): im.save(f'school-art/{k}.jpg', quality=93)
EH = 1012   # the Engineering Lab's height at 2000 wide
s = open('index.html').read()
for c, im, h in (('REC_LOBBY', lobby, 2087), ('WASTE_ROOM', crop(waste, 5, 1121), 2087), ('SCHOOL_ART', crop(art, 4, 1120), 2087), ('SCHOOL_SCIENCE', crop(sci, 4, 1120), 2087), ('SCHOOL_ENGINEERING', eng, round(1.87 * EH))):
    s = one(r"(const %s = ')[^']*'" % c, lambda m, im=im, h=h: m.group(1) + url(im, 3740, h) + "'", s)
s = one(r"(name: 'Arcade', view: \[2000, 1116\], img: ')[^']*'", lambda m: m.group(1) + url(arcade, 3740, 2087) + "'", s)
s = one(r"view: \[2000, 1000\], img: SCHOOL_ENGINEERING", f"view: [2000, {EH}], img: SCHOOL_ENGINEERING", s)
open('index.html', 'w').write(s); print('rooms in', len(s) // 1024, 'KB')
# the Engineering Lab's door glow, traced again
src = open('tools/school_rooms.py').read(); ns = {}; sys.argv = ['x']; exec(src.split('# the logo: the round apple')[0], ns); box, g = ns['G']['engineeringDoor']
s = open('index.html').read(); m = re.search(r'const SCHOOL_GLOW = (\{.*?\});\n', s); G = json.loads(m.group(1)); b = io.BytesIO(); g.save(b, 'WEBP', lossless=True)
G['engineeringDoor'] = {'box': box, 'shape': 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()}; s = s[:m.start(1)] + json.dumps(G) + s[m.end(1):]; open('index.html', 'w').write(s); print('door', box)
# table tennis: the same lobby, blurred, behind the table (like table-tennis/cut_art.py)
b = lobby.resize((2000, 1116)).filter(ImageFilter.GaussianBlur(14)); Image.blend(b, Image.new('RGB', b.size, (250, 246, 240)), .35).save('table-tennis/art/back.jpg', quality=82)
# the Science Lab job: the counter behind the table is the flatter lab's (cut at 520, 428, 800 wide in the 2000-wide picture)
t = Image.open('school/art/lab-table.jpg').convert('RGB'); k = sci.width / 2000; H = 940
c = sci.resize((3400, H), L, box=(520 * k, 428 * k, 1320 * k, (428 + H * 800 / 3400) * k)).filter(ImageFilter.UnsharpMask(radius=1.6, percent=70, threshold=2))
t.paste(c, (0, 0)); t.save('school/art/lab-table.jpg', quality=93); print('lab table')
