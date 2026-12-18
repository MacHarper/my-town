"""Crisp, smooth-edged item pictures (Mac, Dec 18, 2026: the new items looked blurry or glitchy).
crisp(im, k): an already cut picture k times bigger: edges inside stay sharp (a sharpen that can never leave a halo), the outline is one smooth line, and no white page color is left along it.
cut_page(im, k, ...): the same, straight from a white page."""
from PIL import Image, ImageChops, ImageDraw, ImageFilter
L = Image.LANCZOS

def sharp(rgb, k, clean=False):   # bigger, then sharpened, but never lighter or darker than what is right around: no halos (clean: an old speckled jpg)
    big = rgb.filter(ImageFilter.MedianFilter(3)).resize((round(rgb.width * k), round(rgb.height * k)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k * .3)) if clean else rgb.resize((round(rgb.width * k), round(rgb.height * k)), L)
    n = max(3, int(k * 1.5) * 2 + 1)
    lo, hi = big.filter(ImageFilter.MinFilter(n)), big.filter(ImageFilter.MaxFilter(n))
    for _ in range(2): big = ImageChops.darker(hi, ImageChops.lighter(lo, big.filter(ImageFilter.UnsharpMask(k * 1.1, 130, 5 if clean else 2))))
    return big.filter(ImageFilter.GaussianBlur(.35 * k / 2))

def bleed(rgb, core, r):   # the color just inside the outline runs out over it
    out = rgb.copy(); out.paste(Image.new('RGB', rgb.size), (0, 0), ImageChops.invert(core)); done = core.copy()
    for q in (r, r * 2, r * 4):
        b, w = Image.composite(out, Image.new('RGB', rgb.size), done).filter(ImageFilter.BoxBlur(q)), done.filter(ImageFilter.BoxBlur(q))
        new = ImageChops.darker(ImageChops.invert(done), w.point(lambda v: 255 if v > 6 else 0))
        bd, wd, nd = b.getdata(), w.getdata(), new.getdata()
        f = Image.new('RGB', rgb.size); f.putdata([tuple(min(255, c * 255 // v) for c in p) if n else (0, 0, 0) for p, v, n in zip(bd, wd, nd)])
        out.paste(f, (0, 0), new); done = ImageChops.lighter(done, new)
    return out

def smooth(mask, r, t=128, soft=40):   # one smooth line where the mask's edge was
    return mask.filter(ImageFilter.GaussianBlur(r)).point(lambda v: max(0, min(255, round((v - t) * 255 / soft + 128))))

def crisp(im, k, fringe=2):
    im = im.convert('RGBA'); p = 8; o = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p)); o.paste(im, (p, p))
    a = o.getchannel('A'); core = a.point(lambda v: 255 if v > 235 else 0)
    for _ in range(fringe): core = core.filter(ImageFilter.MinFilter(3))
    rgb = o.convert('RGB'); fill = bleed(rgb, core, 3)
    # along the outline: only what is lighter than the color inside (leftover white page) is replaced
    keep = [c if i or f == (0, 0, 0) or sum(c) <= sum(f) + 24 and v > 200 else f for c, f, i, v in zip(rgb.getdata(), fill.getdata(), core.getdata(), a.getdata())]
    rgb.putdata(keep); out = sharp(rgb, k)
    A = a.resize(out.size, Image.BICUBIC); s = smooth(A, .7 * k, 122, 110 / k + 30)
    out.putalpha(s); q = round(p * k); w, h = round(im.width * k), round(im.height * k)
    return out.crop((q, q, q + w, q + h))

def cut_page(cell, k, page=230, holes=0, r=None):
    """cut off its white page at k times the size. page: how white the page is (246 for pale things); holes: white gaps inside bigger than this many pixels go too."""
    soft = cell.filter(ImageFilter.MedianFilter(3)).resize((round(cell.width * k), round(cell.height * k)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k * .5))
    a, b, c = soft.split(); low = ImageChops.darker(ImageChops.darker(a, b), c); pg = Image.new('L', (low.width + 2, low.height + 2), 255); pg.paste(low.point(lambda v: 255 if v >= page else 0), (1, 1))
    ImageDraw.floodfill(pg, (0, 0), 128)
    if holes:
        p = pg.load()
        for y in range(2, pg.height, 4):
            for x in range(2, pg.width, 4):
                if p[x, y] == 255:
                    n = pg.histogram()[128]; ImageDraw.floodfill(pg, (x, y), 128)
                    if pg.histogram()[128] - n < holes: ImageDraw.floodfill(pg, (x, y), 0)
    fg = pg.crop((1, 1, low.width + 1, low.height + 1)).point(lambda v: 0 if v == 128 else 255)
    for _ in range(round(k * .75) + 1): fg = fg.filter(ImageFilter.MinFilter(3))
    al = smooth(fg, r or k * 1.2, 128, 60); core = fg.filter(ImageFilter.MinFilter(2 * round(k) + 1)); out = bleed(sharp(cell, k, True), core, 4); out.putalpha(al)
    return out.crop(al.point(lambda v: 255 if v > 20 else 0).getbbox())
