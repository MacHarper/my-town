"""Cut a new cat's poses off their white background and size them like the other cats.
python3 vet-clinic/cut_cat.py <id>   (run from the My Game folder). Reads vet-clinic/art/<id>-<pose>.jpg for
sit, eat, groom, play, done and sleep; writes vet-clinic/art/<id>-<pose>.webp, each fitted into its pose's size,
centered and standing on the bottom edge. (Play 2 is cut by play2_art.py.) Then run pet_art.py <id>."""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SIZES = {"sit": (443, 560), "eat": (647, 440), "groom": (464, 580), "play": (464, 580), "done": (452, 560), "sleep": (498, 400)}

def cut_white(rgb, thr=240):
    W, H = rgb.size
    c = rgb.point(lambda v: 255 if v > thr else 0).split()
    m = ImageChops.multiply(ImageChops.multiply(c[0], c[1]), c[2])
    for x, y in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1), (W // 2, 0), (W // 2, H - 1), (0, H // 2), (W - 1, H // 2)]:
        if m.getpixel((x, y)) == 255: ImageDraw.floodfill(m, (x, y), 128)
    a = ImageChops.invert(m.point(lambda v: 255 if v == 128 else 0))
    a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = rgb.convert("RGBA"); out.putalpha(a)
    return out.crop(a.point(lambda v: 255 if v > 20 else 0).getbbox())

cid = sys.argv[1]
for pose, (W, H) in SIZES.items():
    im = cut_white(Image.open("vet-clinic/art/%s-%s.jpg" % (cid, pose)).convert("RGB"))
    k = min(W / im.size[0], H / im.size[1]); im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
    can = Image.new("RGBA", (W, H), (0, 0, 0, 0)); can.alpha_composite(im, ((W - im.size[0]) // 2, H - im.size[1]))
    can.save("vet-clinic/art/%s-%s.webp" % (cid, pose), quality=92); print(cid, pose, im.size)
