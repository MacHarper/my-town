"""The operating room's second tool sheet and the doctor's hands (Mac's Gemini pictures, Dec 4, 2026):
cut off the white and embed them in index.html between OR_TOOLS2 start/end as HOSP_OR_PICS2.
hospital-art/new/or-tools-2.jpg (3 x 2: soap pump, brush, gloves / heart clip, tweezers, dish), hospital-art/new/doctor-hands.jpg.
python3 tools/or_tools2.py"""
import base64, io, json, re
from PIL import Image, ImageFilter, ImageChops, ImageMath

def b64(im, **kw):
    b = io.BytesIO(); im.save(b, 'WEBP', **kw); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

def defringe(t, shrink=3):   # same as tools/hospital_rooms.py: no light rim around a cut-out
    a = t.getchannel('A'); solid = a.point(lambda v: 255 if v > 200 else 0).filter(ImageFilter.MinFilter(shrink))
    den = solid.filter(ImageFilter.BoxBlur(6)); chans = []
    for c in t.convert('RGB').split():
        num = ImageChops.multiply(c, solid).filter(ImageFilter.BoxBlur(6))
        f = ImageMath.unsafe_eval("convert(min(n * 255 / max(d, 1), 255), 'L')", n=num, d=den)
        chans.append(Image.composite(c, f, solid))
    out = Image.merge('RGB', chans)
    out.putalpha(ImageChops.darker(a, solid.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.7)))); return out

def cut(c, glob, ox=0, oy=0, tip=None, size=480):
    """c: the cell; glob also clears white inside closed loops; tip in sheet pixels -> share of the cut picture"""
    w, h = c.size; px = c.load(); bg = lambda p: min(p) > 244
    m = Image.new('L', c.size, 255); mp = m.load(); st = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while st:
        x, y = st.pop()
        if not (0 <= x < w and 0 <= y < h) or mp[x, y] == 0 or not bg(px[x, y]): continue
        mp[x, y] = 0; st += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    if glob:
        for y in range(h):
            for x in range(w):
                if bg(px[x, y]): mp[x, y] = 0
    t = c.convert('RGBA'); t.putalpha(m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)))
    t = defringe(t, 3); box = t.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox(); t = t.crop(box)
    tp = [round((tip[0] - ox - box[0]) / t.width, 3), round((tip[1] - oy - box[1]) / t.height, 3)] if tip else [.5, .5]
    t.thumbnail((size, size), Image.LANCZOS); return t, tp

sh = Image.open('hospital-art/new/or-tools-2.jpg').convert('RGB'); W, H = sh.size
def tool(col, row, glob, tip):
    x0, y0 = col * W // 3, row * H // 2
    return cut(sh.crop((x0, y0, (col + 1) * W // 3, (row + 1) * H // 2)), glob, x0, y0, tip)
T = {'pump': tool(0, 0, False, (208, 140)), 'brush': tool(1, 0, True, (1000, 470)), 'gloves': tool(2, 0, True, (1670, 350)),
     'clip': tool(0, 1, False, (95, 1040)), 'tweezers': tool(1, 1, False, (750, 1000)), 'dish': tool(2, 1, False, None)}
hands, _ = cut(Image.open('hospital-art/new/doctor-hands.jpg').convert('RGB'), True, size=700)
# the same hands in light blue gloves: the hands' light and shade mapped onto the glove blues
lum = hands.convert('L'); lo, hi = (127, 181, 222), (190, 224, 246)
g = Image.merge('RGB', [lum.point(lambda v, a=a, b=b: round(a + (b - a) * max(0, min(1, (v - 150) / 95)))) for a, b in zip(lo, hi)])
g.putalpha(hands.getchannel('A'))
OUT = {k: {'img': b64(t, quality=90), 'aspect': round(t.height / t.width, 3), 'tip': tp} for k, (t, tp) in T.items()}
OUT['hands'] = {'img': b64(hands, quality=90), 'aspect': round(hands.height / hands.width, 3)}
OUT['gloved'] = {'img': b64(g, quality=90), 'aspect': OUT['hands']['aspect']}
for k, (t, _) in T.items(): t.save(f'hospital-art/new/or-{k}.png')
hands.save('hospital-art/new/or-hands.png'); g.save('hospital-art/new/or-gloved.png')
# the close-up pictures for the pop-ups (Mac's Gemini pictures, Dec 5, 2026): sharp, not the room picture zoomed in
# the patient (or-patient-close.jpg, 2000 x 1357) cropped to the head, IV and monitor; the sink (or-sink-close.jpg, 2000 x 1792)
# cropped so the little faucet sits over the middle, where the hands go. Each crop is 700 x 480 in shape (the pop-up's box).
pc = Image.open('hospital-art/new/or-patient-close.jpg').convert('RGB').crop((200, 230, 1400, 1053))
sc = Image.open('hospital-art/new/or-sink-close.jpg').convert('RGB').crop((72, 500, 1472, 1460))
def jb(im):
    b = io.BytesIO(); im.save(b, 'JPEG', quality=88); return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
OUT['close'] = {'patient': jb(pc), 'sink': jb(sc)}
# the hands' outline (white) for keeping the foam on the hands, and the spots on the hands (share of the picture) for counting
ha = hands.getchannel('A'); sil = Image.new('RGBA', hands.size, (255, 255, 255, 0)); sil.putalpha(ha)
OUT['handsMask'] = b64(sil.resize((350, round(350 * hands.height / hands.width)), Image.LANCZOS), lossless=True)
N = 24; cells = []
for j in range(N):
    for i in range(N):
        x, y = (i + .5) * hands.width / N, (j + .5) * hands.height / N
        if ha.getpixel((int(x), int(y))) > 200 and y < hands.height * .93: cells.append([round(x / hands.width, 3), round(y / hands.height, 3)])
OUT['handCells'] = cells
block = '// OR_TOOLS2 start (made by tools/or_tools2.py)\n' + f'const HOSP_OR_PICS2 = {json.dumps(OUT)};\n' + '// OR_TOOLS2 end\n'
s = open('index.html').read()
if '// OR_TOOLS2 start' in s: s = re.sub(r'// OR_TOOLS2 start.*?// OR_TOOLS2 end\n', lambda m: block, s, flags=re.S)
else: s = s.replace('// HOSPITAL_ROOMS end\n', '// HOSPITAL_ROOMS end\n' + block, 1)
open('index.html', 'w').write(s)
print('embedded', len(block) // 1024, 'KB; hand cells', len(cells))
