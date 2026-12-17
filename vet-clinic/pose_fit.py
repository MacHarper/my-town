"""Line up a pet's poses with its sitting picture, so it doesn't slide sideways or grow and shrink when it changes pose.
python3 vet-clinic/pose_fit.py <pet ids>   (run from the My Game folder, after pet_art.py has made art/pets/<id>-<pose>.webp)
Prints one FIT line per pose to paste into const FIT in vet-clinic.html, and saves pose-check.png (each pose drawn
over the blue sitting picture, the way the game places it: no blue edges showing means it lines up).
Peaches' turned-to-the-side play pictures use her own playFit instead.
The measuring: the pose's outline is slid and resized over the sitting outline until they overlap the most."""
import os, sys
from PIL import Image, ImageDraw
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = "vet-clinic/art/pets/"
SIT_W, SIT_H = 443, 560

def mask(im, w, h):
    return [1 if v > 128 else 0 for v in im.resize((w, h)).split()[3].getdata()]

def score(S, SW, SH, M, pw, ph, dx, dy):
    inter = uni = 0
    for y in range(SH):
        py = y - dy; row = 0 <= py < ph; base = y * SW
        for x in range(SW):
            a = S[base + x]; px = x - dx
            b = M[py * pw + px] if row and 0 <= px < pw else 0
            inter += a & b; uni += a | b
    return inter / uni

def fit_at(R, sit, im, scales, guess, span):
    SW, SH = round(SIT_W / R), round(SIT_H / R); S = mask(sit, SW, SH); best = (-1,)
    for s in scales:
        pw, ph = round(im.width * s / R), round(im.height * s / R); M = mask(im, pw, ph)
        gx, gy = (round((SW - pw) / 2), SH - ph) if guess is None else (round(guess[0] / R), round(guess[1] / R))
        for dy in range(gy - span, gy + span + 1):
            for dx in range(gx - span, gx + span + 1):
                v = score(S, SW, SH, M, pw, ph, dx, dy)
                if v > best[0]: best = (v, s, dx * R, dy * R)
    return best

def fit(sit, im):
    v, s, x, y = fit_at(8, sit, im, [.7 + i * .05 for i in range(14)], None, 8)
    v, s, x, y = fit_at(4, sit, im, [s + i * .01 for i in range(-4, 5)], (x, y), 3)
    return [round(x), round(y), round(im.width * s), round(im.height * s)], v

cells = []
for pet in sys.argv[1:]:
    sit = Image.open(P + pet + "-sit.webp").convert("RGBA")
    for pose, key in (("bath", "Bath"), ("groom", "Groom"), ("done", "Done"), ("play", "Play"), ("playdown", "PlayDown")):
        f = P + pet + "-" + pose + ".webp"
        if not os.path.exists(f): continue
        im = Image.open(f).convert("RGBA"); box, v = fit(sit, im)
        print(f'"{pet}{key}": {box},   # overlap {v:.2f}' + ("  <- low, look at the sheet" if v < .85 else ""))
        k = .3; c = Image.new("RGBA", (200, 200), "white"); ox, oy = 100 - SIT_W * k / 2, 190 - SIT_H * k
        t = Image.new("RGBA", sit.size, (40, 110, 230, 140)); t.putalpha(sit.split()[3].point(lambda a: a // 2))
        c.alpha_composite(t.resize((round(SIT_W * k), round(SIT_H * k))), (round(ox), round(oy)))
        p2 = im.resize((round(box[2] * k), round(box[3] * k))); p2.putalpha(p2.split()[3].point(lambda a: a * 3 // 5))
        c.alpha_composite(p2, (round(ox + box[0] * k), round(oy + box[1] * k)))
        ImageDraw.Draw(c).text((4, 4), pet + " " + pose, fill="red"); cells.append(c)
if cells:
    sheet = Image.new("RGB", (200 * min(6, len(cells)), 200 * ((len(cells) + 5) // 6)), "white")
    for i, c in enumerate(cells): sheet.paste(c.convert("RGB"), (i % 6 * 200, i // 6 * 200))
    sheet.save("vet-clinic/pose-check.png"); print("saved vet-clinic/pose-check.png")
