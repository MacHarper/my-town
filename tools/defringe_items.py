"""Take the thin white outline off item pictures (Mac, Dec 7, 2026: things on the closet shelf had white edges).
Pixels near the picture's edge that are lighter than the color just inside them get that inside color (only ever darker).
Backs up each picture to items/old versions/ first. python3 tools/defringe_items.py items/plush-bear.webp ..."""
import sys, os, shutil
from PIL import Image, ImageFilter

RING, INNER = 4, 6   # source pixels: the ring that gets fixed, and how far in the true color is read


def defringe(path):
    im = Image.open(path).convert('RGBA'); w, h = im.size
    a = im.getchannel('A'); solid = a.point(lambda v: 255 if v > 128 else 0)
    inner = solid.filter(ImageFilter.MinFilter(INNER * 2 + 1))
    # the average inside color near each pixel: blur(color * inside) / blur(inside)
    rgb = im.convert('RGB'); blank = Image.new('RGB', im.size)
    masked = Image.composite(rgb, blank, inner)
    R = 2 * (RING + INNER)
    bc = masked.filter(ImageFilter.BoxBlur(R)).getdata(); bm = inner.filter(ImageFilter.BoxBlur(R)).getdata()
    px = list(im.getdata()); inn = inner.getdata(); out = []; n = 0
    for i, (r, g, b, al) in enumerate(px):
        m = bm[i]
        if al == 0 or inn[i] or m < 8: out.append((r, g, b, al)); continue
        fr, fg, fb = (c * 255 / m for c in bc[i])
        if r + g + b > fr + fg + fb + 30:   # lighter than inside: it's the white outline
            out.append((min(r, round(fr)), min(g, round(fg)), min(b, round(fb)), al)); n += 1
        else: out.append((r, g, b, al))
    im.putdata(out)
    return im, n


if __name__ == '__main__':
    for p in sys.argv[1:]:
        d = os.path.join(os.path.dirname(p), 'old versions'); os.makedirs(d, exist_ok=True)
        bk = os.path.join(d, os.path.basename(p).replace('.webp', '-before-defringe.webp'))
        if not os.path.exists(bk): shutil.copy(p, bk)
        im, n = defringe(bk)
        im.save(p, 'WEBP', quality=92, method=6); print(os.path.basename(p), n)
