"""The piano's pictures, cut from Mac's (school-art/piano/, Dec 18, 2026). python3 school/piano_art.py, then python3 school/build.py
One white key and one black key (the game sets them side by side), the notes and the treble clef off their white page, the piano up close, the trophy and the keys shown beside it."""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
from PIL import Image, ImageChops
from crisp import cut_page
sys.argv = ['x', 'none']; src = open('tools/crisp_zooms.py').read().split('def table')[0]; exec(src)   # big(): crisp and bigger
A, O = 'school-art/piano/', 'school/art/piano/'; os.makedirs(O, exist_ok=True); L = Image.LANCZOS
def ungreen(im):   # off the green page: how green a pixel is = how much page is in it
    r, g, b = im.convert('RGB').split(); ex = ImageChops.subtract(g, ImageChops.lighter(r, b)); a = ex.point(lambda v: 255 - min(255, round(v * 255 / 190)) if v > 12 else 255)
    o = Image.merge('RGB', (r, ImageChops.darker(g, ImageChops.lighter(r, b)), b)); o.putalpha(a); return o
k = Image.open(A + 'keys-source.png').convert('RGB')
# the second white key: its front end, and its flat white carried up as far as the game shows
H, w = 402, 200; x0 = 383; key = Image.new('RGB', (w, H)); front = k.crop((x0, 570, x0 + w, 813)); row = k.crop((x0, 570, x0 + w, 571)).resize((w, H - front.height))
key.paste(row, (0, 0)); key.paste(front, (0, H - front.height)); key = ungreen(key); rgb = big(key.convert('RGB'), w * 2, H * 2); rgb.putalpha(key.getchannel('A').resize(rgb.size, L)); rgb.save(O + 'key-white.png')
# the first black key with its own soft shadow: the white under it is taken out
b = k.crop((298, 531 - 246, 454, 531)); b = big(b, b.width * 2, b.height * 2); px = b.load(); out = Image.new('RGBA', b.size); q = out.load()
for y in range(b.height):
    for x in range(b.width):
        p = px[x, y]; m = sum(p) / 3; a = 1 if m < 110 else max(0, (253 - m) / (253 - 30)); q[x, y] = (p if a == 1 else (24, 27, 33)) + (round(255 * a) if a > .02 else 0,)
for y in range(462, b.height):   # not the line between the white keys under it
    for x in range(156, 182): q[x, y] = q[150, y]
out.save(O + 'key-black.png')
# notes: black on white, so darkness is the see-through part
def ink(f, box, h, inside=False):
    g = Image.open(A + f).convert('L').crop(box); g = g.resize((round(g.width * h / g.height), h), L); o = Image.new('RGBA', g.size, (36, 30, 50, 255)); o.putalpha(g.point(lambda v: 255 - v)); return o
ink('notes-1.png', (1570, 1690, 2011, 2985), 900).save(O + 'note-quarter.png')
ink('notes-1.png', (1705, 170, 2122, 1495), 900).save(O + 'note-half.png')
ink('notes-2.png', (235, 390, 1265, 1115), 300).save(O + 'note-whole.png')
ink('notes-2.png', (160, 1400, 655, 2715), 900).save(O + 'clef.png')
c = Image.open(A + 'piano-close.png').convert('RGB'); big(c.crop((0, 4, 1672, 4 + 933)), 3740, 2087).save(O + 'piano-close.jpg', quality=93)
t = cut_page(Image.open(A + 'trophy-source.png').convert('RGB'), 1, 249); t.thumbnail((420, 420), L); p = Image.new('RGBA', (t.width + 12, t.height + 12)); p.paste(t, (6, 6)); p.save('items/trophy-pn1.webp', quality=92, method=6)
s = ungreen(k.crop((170, 66, 1604, 820))); s.thumbnail((520, 520), L); s.save('items/trophy-thing-piano.webp', quality=92, method=6)
# the Vet Clinic's logo for buttons: the cross alone, no white page around it (Mac, Dec 18, 2026)
v = Image.open('vet-clinic/art/vet-logo-original.png').convert('RGB'); from PIL import ImageDraw
bb = v.convert('L').point(lambda z: 255 if z < 215 else 0).getbbox(); v = v.crop((bb[0] + 1, bb[1] + 1, bb[2] - 1, bb[3] - 1))   # (the animals stay white)
m = v.convert('L').point(lambda z: 255 if z > 225 else 0); pad = m.copy()
for c in ((0, 0), (v.width - 1, 0), (v.width - 1, v.height - 1), (0, v.height - 1)):
    if pad.getpixel(c) == 255: ImageDraw.floodfill(pad, c, 100)
a = pad.point(lambda z: 0 if z == 100 else 255).filter(ImageFilter.GaussianBlur(1.6)).point(lambda z: max(0, min(255, (z - 130) * 3))); v.putalpha(a); v = v.crop(a.getbbox()); v.thumbnail((240, 240), L); v.save('items/logo-vet-clinic.webp', quality=92, method=6)
