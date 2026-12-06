"""Soccer goalie (Mac, Dec 6, 2026): cuts the 9 poses off the white of Mac's sheet soccer/art/goalie-sheet.jpg into soccer/art/goalie-<n>.webp
(numbered left to right, top to bottom, 1-9) and writes soccer/art/goalie.json: each pose's size and a 32 x 32 grid of where the goalie is
solid, so the game knows when the ball touches him.   python3 soccer/cut_goalie.py [preview.png]"""
import json, os, sys
from PIL import Image, ImageFilter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = Image.open('soccer/art/goalie-sheet.jpg').convert('RGB'); W, H = src.size
# how far each pixel is from white: the goalie is solid, the paper is see-through (a soft edge for the light gray rims)
gray = src.convert('L'); px = src.load()
alpha = Image.new('L', (W, H)); ap = alpha.load()
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]; d = 255 - min(r, g, b) + (max(r, g, b) - min(r, g, b))
        ap[x, y] = max(0, min(255, (d - 14) * 255 // 40))
# find the 9 goalies: blobs on a small copy of the mask
S = 8; sm = alpha.resize((W // S, H // S)).filter(ImageFilter.MaxFilter(5)); sw, sh = sm.size; sp = sm.load()
seen = set(); blobs = []; lab = {}
for y in range(sh):
    for x in range(sw):
        if sp[x, y] > 40 and (x, y) not in seen:
            st = [(x, y)]; seen.add((x, y)); box = [x, y, x, y]; n = 0
            while st:
                cx, cy = st.pop(); n += 1; box = [min(box[0], cx), min(box[1], cy), max(box[2], cx), max(box[3], cy)]
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < sw and 0 <= ny < sh and (nx, ny) not in seen and sp[nx, ny] > 40: seen.add((nx, ny)); st.append((nx, ny))
            if n > 200: blobs.append(box + [len(blobs) + 1])
            for q in list(seen):
                if q not in lab: lab[q] = len(blobs) if n > 200 else 0
blobs.sort(key=lambda b: (round((b[1] + b[3]) / 2 / (sh / 3) - .5), b[0]))
assert len(blobs) == 9, len(blobs)
info = []
for i, b in enumerate(blobs, 1):
    own = Image.new('L', (sw, sh)); op = own.load()   # only this goalie's own pixels (another one's glove or shoe can reach into its box)
    for (x, y), v in lab.items():
        if v == b[4]: op[x, y] = 255
    own = own.filter(ImageFilter.MaxFilter(3)).resize((W, H)); al = Image.composite(alpha, Image.new('L', (W, H)), own)
    box = (max(0, b[0] * S - 4), max(0, b[1] * S - 4), min(W, b[2] * S + 12), min(H, b[3] * S + 12))
    bb = al.crop(box).getbbox(); box = (box[0] + bb[0], box[1] + bb[1], box[0] + bb[2], box[1] + bb[3])
    im = src.crop(box).convert('RGBA'); im.putalpha(al.crop(box))
    k = 360 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(f'soccer/art/goalie-{i}.webp', quality=90)
    g = im.getchannel('A').resize((32, 32), Image.BOX); solid = ''.join('1' if v > 110 else '0' for v in g.getdata())
    info.append({'w': box[2] - box[0], 'h': box[3] - box[1], 'box': box, 'grid': solid})
json.dump(info, open('soccer/art/goalie.json', 'w'))
print([(i + 1, d['w'], d['h']) for i, d in enumerate(info)])
if len(sys.argv) > 1:
    sheet = Image.new('RGB', (1000, 380), (90, 150, 80))
    for i in range(9): p = Image.open(f'soccer/art/goalie-{i + 1}.webp'); p.thumbnail((105, 300)); sheet.paste(p, (5 + i * 110, 40), p)
    sheet.save(sys.argv[1])
