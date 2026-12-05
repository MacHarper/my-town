"""Surgeon career card picture (Mac, Dec 4, 2026): Mac's Gemini surgeon drawn on the green doll (hospital-art/surgeon-gemini.jpg).
The green becomes the doll's skin (sampled from the Doctor card), the white background is removed, and it is sized like the Doctor card.
Writes hospital-art/surgeon-doll.webp. python3 tools/surgeon_card.py [preview.png]"""
import sys
from collections import Counter
from PIL import Image, ImageFilter

src = Image.open('hospital-art/surgeon-gemini.jpg').convert('RGB'); W, H = src.size; px = src.load()
doc = Image.open('hospital-art/doctor-doll.webp').convert('RGBA')
dp = doc.load(); DW, DH = doc.size; face = Counter(dp[x, y][:3] for x in range(int(DW * .40), int(DW * .60)) for y in range(int(DH * .13), int(DH * .24)) if dp[x, y][3] > 250)   # the face, at any card size
skin = max(face, key=face.get)
greens = Counter(px[x, y] for x in range(0, W, 3) for y in range(0, H, 3) if px[x, y][1] - max(px[x, y][0], px[x, y][2]) > 80)
gm = Counter(); [gm.update({(r // 8 * 8, g // 8 * 8, b // 8 * 8): n}) for (r, g, b), n in greens.items()]
G = max(gm, key=gm.get); gd = G[1] - max(G[0], G[2])
out = Image.new('RGB', (W, H)); op = out.load()
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]; a = max(0.0, min(1.0, (g - max(r, b)) / gd))
        op[x, y] = tuple(round(c + a * (s - k)) for c, s, k in zip((r, g, b), skin, G)) if a > 0 else (r, g, b)
# background: near-white pixels joined to the edge
bgm = Image.new('L', (W, H), 0); bp = bgm.load(); st = [(x, y) for x in range(W) for y in (0, H - 1)] + [(x, y) for y in range(H) for x in (0, W - 1)]
while st:
    x, y = st.pop()
    if not (0 <= x < W and 0 <= y < H) or bp[x, y]: continue
    r, g, b = op[x, y]
    if min(r, g, b) < 236 or max(r, g, b) - min(r, g, b) > 10: continue
    bp[x, y] = 255; st += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
alpha = bgm.point(lambda v: 255 - v).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
im = out.convert('RGBA'); im.putalpha(alpha); im = im.crop(alpha.point(lambda v: 255 if v > 40 else 0).getbbox())
TW, TH = doc.size; s = min(TW / im.width, TH / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
card = Image.new('RGBA', (TW, TH), (0, 0, 0, 0)); card.alpha_composite(im, ((TW - im.width) // 2, TH - im.height))
card.save('hospital-art/surgeon-doll.webp', 'WEBP', quality=92); print('skin', skin, 'green', G, 'size', card.size)
if len(sys.argv) > 1:
    p = Image.new('RGBA', (TW * 2 + 10, TH), 'white'); p.alpha_composite(doc, (0, 0)); p.alpha_composite(card, (TW + 10, 0)); p.convert('RGB').save(sys.argv[1])
