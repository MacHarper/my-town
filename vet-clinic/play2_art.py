"""Cut each cat's "play 2" picture (crouched, playing with a toy) off its white background.
python3 vet-clinic/play2_art.py   (run from the My Game folder). Reads vet-clinic/art/<cat>-play2.jpg,
writes vet-clinic/art/<cat>-play2.webp; then pet_art.py recolors the collar into art/pets/.
All cats are drawn at the same scale (the 2000px square picture becomes 600px), so they stay the same size.
Finn: his fur is toned from brown to the same soft black as his other poses (eyes, ears, nose and collar left alone).
Holes (the white gap inside a curled tail) are cut too: any pure-white patch of 300+ pixels not joined to the border.
Tucker: his tail tip was cream; it is toned to his taupe fur to match his other poses (his back paw stays light)."""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = "vet-clinic/art/"
CATS = {"finn": 238, "luna": 238, "peaches": 244, "miso": 246, "jax": 246, "tucker": 238, "felix": 238, "finley": 240}   # white cut level (stricter for pale fur)

def tucker_tail(im):
    px = im.load(); cx, cy = 1350, 1440   # his back paw (left alone)
    for y in range(1280, 1590):
        for x in range(1370, 1760):
            r, g, b = px[x, y]
            if min(r, g, b) > 240 or (x - cx) ** 2 + (y - cy) ** 2 < 64 ** 2: continue
            lum = (r + g + b) / 3; w = max(0, min(1, (lum - 160) / 25))
            if w: px[x, y] = tuple(round(v * (1 - w + w * k)) for v, k in zip((r, g, b), (.72, .69, .67)))
    return im

def finn_black(im):
    import colorsys
    px = im.load(); W, H = im.size
    for y in range(H):
        for x in range(W):
            r, g, b = px[x, y]
            h, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if 60 < h * 360 < 200: continue   # the green collar
            w = max(0, min(1, (0.6 - v) / 0.1))
            if not w: continue
            L = .299 * r + .587 * g + .114 * b
            t = (L * 55 / 54.6, L * 54 / 54.6, L * 61 / 54.6)
            px[x, y] = tuple(round(min(255, c * (1 - w) + n * w)) for c, n in zip((r, g, b), t))
    return im

def holes(m, rgb):
    """Pure-white patches not joined to the border (the gap inside a curled tail)."""
    W, H = m.size; px = m.load(); src = rgb.load(); seen = set(); cut = []
    for y in range(H):
        for x in range(W):
            if px[x, y] != 255 or (x, y) in seen: continue
            st = [(x, y)]; seen.add((x, y)); comp = []
            while st:
                a, b = st.pop(); comp.append((a, b))
                for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if 0 <= q[0] < W and 0 <= q[1] < H and q not in seen and px[q] == 255: seen.add(q); st.append(q)
            if len(comp) >= 300:
                mean = sum(min(src[q]) for q in comp) / len(comp)
                print("   white patch", len(comp), "px, whiteness", round(mean))
                if mean >= 250: cut += comp
    for q in cut: px[q] = 128

def cut_white(rgb, thr):
    W, H = rgb.size
    c = rgb.point(lambda v: 255 if v > thr else 0).split()
    m = ImageChops.multiply(ImageChops.multiply(c[0], c[1]), c[2])
    for x, y in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1), (W // 2, 0), (W // 2, H - 1), (0, H // 2), (W - 1, H // 2)]:
        if m.getpixel((x, y)) == 255: ImageDraw.floodfill(m, (x, y), 128)
    holes(m, rgb)
    a = ImageChops.invert(m.point(lambda v: 255 if v == 128 else 0))
    a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = rgb.convert("RGBA"); out.putalpha(a)
    return out.crop(a.point(lambda v: 255 if v > 20 else 0).getbbox())

for cat, thr in CATS.items():
    im = Image.open(A + cat + "-play2.jpg").convert("RGB")
    if cat == "tucker": im = tucker_tail(im)
    im = im.resize((600, 600), Image.LANCZOS)
    if cat == "finn": im = finn_black(im)
    out = cut_white(im, thr)
    out.save(A + cat + "-play2.webp", quality=92); print(cat, out.size)
