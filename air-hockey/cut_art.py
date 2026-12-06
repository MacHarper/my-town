"""Cut Mac's air hockey pictures (Dec 3, 2026) into air-hockey/art/. python3 air-hockey/cut_art.py
Sources in play-center-art/air-hockey/: pieces-sheet.jpg (top row: red paddle, blue paddle, puck seen from above),
table-source.jpg (the table from above; its right half is rebuilt as a mirror of the clean left half), scoreboard-source.jpg."""
import os, json
from PIL import Image, ImageOps
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S, O = 'play-center-art/air-hockey/', 'air-hockey/art/'
def clear(im, tol=30):   # white background around the outside -> see-through (flood from the edges), soft edge
    im = im.convert('RGBA'); w, h = im.size; px = im.load(); seen = bytearray(w * h)
    st = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while st:
        x, y = st.pop()
        if not (0 <= x < w and 0 <= y < h) or seen[y * w + x]: continue
        seen[y * w + x] = 1; r, g, b, a = px[x, y]
        if min(r, g, b) < 255 - tol: continue
        px[x, y] = (r, g, b, 0); st += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    for y in range(h):   # edge pixels next to the cleared area: fade by how white they are
        for x in range(w):
            r, g, b, a = px[x, y]
            if a and any(0 <= x + dx < w and 0 <= y + dy < h and px[x + dx, y + dy][3] == 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                k = max(0, min(1, (min(r, g, b) - 170) / 80)); px[x, y] = (r, g, b, int(255 * (1 - k * .85)))
    return im.crop(im.getbbox())
info = {}
sheet = Image.open(S + 'pieces-sheet.jpg')
for name, box in [('mallet-red', (100, 110, 720, 730)), ('mallet-blue', (805, 110, 1425, 730)), ('puck', (1505, 265, 1900, 660))]:
    im = clear(sheet.crop(box)); im.thumbnail((240, 240), Image.LANCZOS); im.save(O + name + '.webp', quality=90); info[name] = im.size
t = Image.open(S + 'table-source.jpg').convert('RGB'); W, H = t.size
left = t.crop((0, 0, 1000, H)); t.paste(ImageOps.mirror(left), (1000, 0))   # the right half mirrors the left half (the center line is at 1000)
t = clear(t); box0 = Image.open(S + 'table-source.jpg').convert('RGBA')
info['tableCrop'] = t.size
t.save(O + 'table.webp', quality=88)
def fix_board(sb):   # Mac, Dec 6, 2026: the blue side's right edge was glitchy, so the right half mirrors the clean red left half and turns blue;
    # the drawn box at the top middle is painted out (the game draws its First to box in the middle, the scoreboard rule)
    sb = sb.copy(); w, h = sb.size; m = w // 2
    right = ImageOps.mirror(sb.crop((0, 0, m, h))); px = right.load(); RED, BLUE = (247, 95, 82), (64, 165, 216)
    for y in range(h):
        for x in range(8, right.width):   # leave the red center line alone (it is at the left edge of the mirrored half)
            r, g, b, a = px[x, y]; k = (r - g - 30) / (RED[0] - RED[1] - 30)
            if k > 0: k = min(1, k); px[x, y] = tuple(round(c + (bc - rc) * k) for c, rc, bc in zip((r, g, b), RED, BLUE)) + (a,)
    sb.paste(right, (m, 0)); px = sb.load()
    for y in range(84, 164):   # the old top box: the light panel and the center line, copied from the row just under it
        for x in range(354, 547): px[x, y] = px[x, 178]
    return sb
sb = clear(Image.open(S + 'scoreboard-source.jpg')); sb.thumbnail((900, 900), Image.LANCZOS); sb = fix_board(sb); sb.save(O + 'scoreboard.webp', quality=88); info['scoreboard'] = sb.size
print(json.dumps(info))
