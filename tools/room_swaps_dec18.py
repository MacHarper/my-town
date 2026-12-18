"""Mac's flatter room pictures (Dec 18, 2026): Hair Salon, hospital hallway, restaurant kitchen, Rec Center courts. Same rooms, so every glow stays.
Puts them in index.html (and the salon in dress-up.html) straight from Mac's full-size pictures at 3740 wide, and saves the 2000-wide copies the room builders use.
python3 tools/room_swaps_dec18.py <folder with salon.jpg hall.jpg kitchen.jpg courts.jpg>"""
import base64, io, json, re, sys
from PIL import Image, ImageFilter
sys.path.insert(0, 'tools'); from basketball_color_fn import recolor
D = sys.argv[1]; L = Image.LANCZOS
src = {k: Image.open(f'{D}/{k}.jpg').convert('RGB') for k in ('salon', 'hall', 'kitchen', 'courts')}
def crop(im, top, bottom): k = im.height / 1125; return im.crop((0, round(top * k), im.width, round(bottom * k)))
src['courts'].resize((2000, 1117), L).save('rec-center-art/old versions/courts-before-ball-color.jpg', quality=95)
k = src['courts'].width / 2000
B = [(36, 714, 222, 852), (382, 757, 18), (340, 815, 21), (373, 989, 34), (690, 600, 790, 668), (870, 645, 1000, 740), (1090, 448, 1175, 525), (1505, 630, 1560, 675)]   # the balls: #ed802f
recolor(src['courts'], [tuple(round(v * k) for v in b) for b in B], (226, 100, 50))
room = {'salon': src['salon'], 'hall': crop(src['hall'], 4, 1120), 'kitchen': crop(src['kitchen'], 5, 1121), 'courts': src['courts']}   # salon and courts: the whole picture, like before
for k, f in (('salon', 'images/salon-room.jpg'), ('hall', 'images/hospital-hallway.jpg'), ('kitchen', 'images/restaurant-kitchen.jpg'), ('courts', 'rec-center-art/courts.jpg')):
    room[k].resize((2000, 1116), L).save(f, quality=93)
def url(im, w, h, q=88):
    u = im.resize((w, h), L).filter(ImageFilter.UnsharpMask(radius=1.4, percent=70, threshold=2)); b = io.BytesIO(); u.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
def one(pat, rep, t):
    t, n = re.subn(pat, rep, t); assert n == 1, (pat[:40], n); return t
s = open('index.html').read()
for c, k in (('HOSP_HALL', 'hall'), ('REST_KITCHEN', 'kitchen'), ('REC_COURTS', 'courts')):
    s = one(r"(const %s = ')[^']*'" % c, lambda m, k=k: m.group(1) + url(room[k], 3740, 2087) + "'", s)
s = one(r"(name: 'Hair Salon', view: \[2000, 1116\], img: ')[^']*'", lambda m: m.group(1) + url(room['salon'], 3740, 2087) + "'", s)
# the hallway is a hair bigger than the old one: its three doors' boxes move with it
H = {'or': [194, 273, 248, 661], 'rad': [692, 359, 226, 418], 'exam': [1609, 303, 220, 669]}
m = re.search(r'HOSP_HALL_DOORS = (\{.*?\}\});?', s); d = json.loads(m.group(1))
for k in H: d[k]['box'] = H[k]
s = s[:m.start(1)] + json.dumps(d) + s[m.end(1):]
open('index.html', 'w').write(s)
d = open('dress-up/dress-up.html').read()
d = one(r'(<img id="salonRoom" alt="" src=")[^"]*"', lambda m: m.group(1) + url(room['salon'], 2200, 1228) + '"', d)
S, q = 2.6, src['salon'].width / 1318; cx, cy = round(659 - 450 / S), round(305 - 360 / S)   # the close-up behind your doll: mirror and chair back (tools/salon_room.py)
c = src['salon'].crop(tuple(round(v * q) for v in (cx, cy, round(cx + 900 / S), round(cy + 1000 / S))))
pic = url(c, 1485, 1650)
d = one(r'(<svg id="salonBack"[^>]*><image href=")[^"]*"', lambda m: m.group(1) + pic + '"', d)
open('dress-up/dress-up.html', 'w').write(d); print('swapped')
