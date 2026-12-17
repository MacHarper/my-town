"""Make each pet's game pictures from its Gemini poses: the green collar becomes the pet's collar color, and the
front-facing poses get a bone-shaped tag with the pet's name hanging from the collar.
python3 vet-clinic/pet_art.py [pet ids]   (run from the My Game folder). Writes vet-clinic/art/pets/<id>-<pose>.webp.
Add a pet to PETS below (same id as in game-parts.txt), with its cut-out poses in vet-clinic/art/."""
import colorsys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = "/System/Library/Fonts/Supplemental/Verdana Bold.ttf"
PETS = {
    "ralphie": {"name": "Ralphie", "collar": (58, 122, 200), "tag": (244, 187, 76),
                "poses": {"sit": "dachshund-sit.webp", "eat": "ralphie-eat.webp", "bath": "ralphie-bath.webp", "done": "ralphie-done.webp"},
                "front": ["sit", "bath", "done"]},
    "bella": {"name": "Bella", "collar": (138, 82, 196), "tag": (244, 187, 76),
              "poses": {"sit": "bella-sit.webp", "eat": "bella-eat.webp", "bath": "bella-bath.webp", "done": "bella-done.webp"},
              "front": ["sit", "bath", "done"]},
    "zuzu": {"name": "Zuzu", "collar": (224, 69, 123), "tag": (244, 187, 76),
             "poses": {"sit": "zuzu-sit.webp", "eat": "zuzu-eat.webp", "bath": "zuzu-bath.webp", "done": "zuzu-done.webp"},
             "front": ["sit", "bath", "done"]},
    "spud": {"name": "Spud", "collar": (128, 28, 52), "tag": (244, 187, 76),
             "poses": {"sit": "spud-sit.webp", "eat": "spud-eat.webp", "bath": "spud-bath.webp", "done": "spud-done.webp"},
             "front": ["sit", "bath", "done"]},    "milly": {"name": "Milly", "collar": (240, 112, 92), "tag": (244, 187, 76),
              "poses": {"sit": "milly-sit.webp", "eat": "milly-eat.webp", "bath": "milly-bath.webp", "done": "milly-done.webp"},
              "front": ["sit", "bath", "done"]},
    "suzy": {"name": "Suzy", "collar": (196, 38, 150), "tag": (244, 187, 76),   # magenta collar
             "poses": {"sit": "suzy-sit.webp", "eat": "suzy-eat.webp", "bath": "suzy-bath.webp", "done": "suzy-done.webp"},
             "front": ["sit", "bath", "done"]},
    "willow": {"name": "Willow", "collar": (92, 178, 232), "tag": (244, 187, 76),   # sky blue collar (cut with a stricter white: her chest is nearly white)
               "poses": {"sit": "willow-sit.webp", "eat": "willow-eat.webp", "bath": "willow-bath.webp", "done": "willow-done.webp"},
               "front": ["sit", "bath", "done"]},
    # cats: groom instead of bath, a play pose, and a curled-up sleeping picture for the cat crate (no tag on that one)
    "luna": {"name": "Luna", "collar": (92, 44, 128), "tag": (244, 187, 76),
             "poses": {"sit": "luna-sit.webp", "eat": "luna-eat.webp", "groom": "luna-groom.webp", "play": "luna-play.webp",
                       "done": "luna-done.webp", "sleep": "luna-sleep.webp", "play2": "luna-play2.webp"},
             "front": ["sit", "groom", "play", "done"]},
    # playdown: the same turned-to-the-side play picture with both front paws down, for the paw-down moments when she swats
    "peaches": {"name": "Peaches", "collar": (0, 160, 158), "tag": (244, 187, 76),   # teal collar
                "poses": {"sit": "peaches-sit.webp", "eat": "peaches-eat.webp", "groom": "peaches-groom.webp", "play": "peaches-play.webp",
                          "playdown": "peaches-playdown.webp", "done": "peaches-done.webp", "sleep": "peaches-sleep.webp", "play2": "peaches-play2.webp"},
                "front": ["sit", "groom", "play", "playdown", "done"]},
    "felix": {"name": "Felix", "collar": (210, 38, 44), "tag": (244, 187, 76),   # red collar (his stripes were softened to Luna's brown)
              "poses": {"sit": "felix-sit.webp", "eat": "felix-eat.webp", "groom": "felix-groom.webp", "play": "felix-play.webp",
                        "done": "felix-done.webp", "sleep": "felix-sleep.webp", "play2": "felix-play2.webp"},
              "front": ["sit", "groom", "play", "done"]},
    "tucker": {"name": "Tucker", "collar": (245, 132, 20), "tag": (244, 187, 76),   # orange collar (sit = done picture with the groom picture's closed smile)
               "poses": {"sit": "tucker-sit.webp", "eat": "tucker-eat.webp", "groom": "tucker-groom.webp", "play": "tucker-play.webp",
                         "done": "tucker-done.webp", "sleep": "tucker-sleep.webp", "play2": "tucker-play2.webp"},
               "front": ["sit", "groom", "play", "done"]},
    "roxy": {"name": "Roxy", "collar": (250, 196, 40), "tag": (244, 187, 76),   # sunny yellow collar (sit picture's inner ears toned gray-brown to match her other poses)
             "poses": {"sit": "roxy-sit.webp", "eat": "roxy-eat.webp", "bath": "roxy-bath.webp", "done": "roxy-done.webp"},
             "front": ["sit", "bath", "done"]},
    "griffin": {"name": "Griffin", "collar": (176, 140, 220), "tag": (244, 187, 76),   # lavender collar
                "poses": {"sit": "griffin-sit.webp", "eat": "griffin-eat.webp", "bath": "griffin-bath.webp", "done": "griffin-done.webp"},
                "front": ["sit", "bath", "done"]},
    "finn": {"name": "Finn", "collar": (110, 200, 40), "tag": (244, 187, 76),   # lime collar (fur lightened so his eyes show; originals in art/finn-original)
             "poses": {"sit": "finn-sit.webp", "eat": "finn-eat.webp", "groom": "finn-groom.webp", "play": "finn-play.webp",
                       "done": "finn-done.webp", "sleep": "finn-sleep.webp", "play2": "finn-play2.webp"},
             "front": ["sit", "groom", "play", "done"]},
    "miso": {"name": "Miso", "collar": (40, 62, 130), "tag": (244, 187, 76),   # navy collar (cut with a stricter white: his chest is nearly white)
             "poses": {"sit": "miso-sit.webp", "eat": "miso-eat.webp", "groom": "miso-groom.webp", "play": "miso-play.webp",
                       "done": "miso-done.webp", "sleep": "miso-sleep.webp", "play2": "miso-play2.webp"},
             "front": ["sit", "groom", "play", "done"]},
    "jax": {"name": "Jax", "collar": (70, 205, 160), "tag": (244, 187, 76),   # mint collar (cut with a stricter white; done picture flipped so his tail is on the right; sleep ears toned gray)
            "poses": {"sit": "jax-sit.webp", "eat": "jax-eat.webp", "groom": "jax-groom.webp", "play": "jax-play.webp",
                      "done": "jax-done.webp", "sleep": "jax-sleep.webp", "play2": "jax-play2.webp"},
            "front": ["sit", "groom", "play", "done"]},
    "finley": {"name": "Finley", "collar": (40, 130, 70), "tag": (244, 187, 76),   # forest green collar (Scottish Fold)
               "poses": {"sit": "finley-sit.webp", "eat": "finley-eat.webp", "groom": "finley-groom.webp", "play": "finley-play.webp",
                         "done": "finley-done.webp", "sleep": "finley-sleep.webp", "play2": "finley-play2.webp"},
               "front": ["sit", "groom", "play", "done"]},
}

def is_collar(p):
    r, g, b, a = p
    if a < 128: return False
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return 95 <= h * 360 <= 170 and s > .4 and v > .3

def recolor_collar(im, color):
    px = im.load(); W, H = im.size; pts = []
    vals = sorted(sum(px[x, y][:3]) for y in range(H) for x in range(W) if is_collar(px[x, y]))
    if not vals: return im, None
    base = vals[len(vals) // 2] / 3
    for y in range(H):
        for x in range(W):
            p = px[x, y]
            if is_collar(p):
                k = (sum(p[:3]) / 3) / base   # keep the collar's own light and shade
                px[x, y] = tuple(max(0, min(255, round(c * k))) for c in color) + (p[3],)
                pts.append((x, y))
    return im, pts

def bone(draw, cx, top, w, color):
    """A bone tag hanging from a small ring, `w` wide, its ring at (cx, top)."""
    h = w * .52; r = h * .3; y0 = top + w * .06
    ring = w * .09
    draw.ellipse([cx - ring, top - ring * .4, cx + ring, top + ring * 1.6], outline=color, width=max(2, round(w * .045)))
    body = [cx - w * .36, y0 + h * .28, cx + w * .36, y0 + h * .72]
    draw.rounded_rectangle(body, radius=h * .18, fill=color)
    for sx in (-1, 1):
        for sy in (-1, 1):
            draw.ellipse([cx + sx * w * .36 - r, y0 + h * (.5 + sy * .2) - r, cx + sx * w * .36 + r, y0 + h * (.5 + sy * .2) + r], fill=color)
    return y0 + h * .5, w * .62   # middle of the bone and room for the name

def add_tag(im, pts, name, color):
    xs = [p[0] for p in pts]; cx = (min(xs) + max(xs)) / 2
    mid = [p for p in pts if abs(p[0] - cx) < 4]
    bottom = max(p[1] for p in mid) if mid else max(p[1] for p in pts)
    w = (max(xs) - min(xs)) * .42
    big = Image.new("RGBA", (im.width * 4, im.height * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(big)   # drawn 4x, then shrunk, for soft edges
    ty, room = bone(d, cx * 4, (bottom - 15) * 4, w * 4, color + (255,))
    size = int(w * 4 * .26)
    while size > 6:
        f = ImageFont.truetype(FONT, size)
        if d.textlength(name, font=f) <= room * 4 / 4 * 1.0: break
        size -= 1
    d.text((cx * 4, ty), name, font=f, fill=(107, 67, 41, 255), anchor="mm")
    im.alpha_composite(big.resize(im.size, Image.LANCZOS))
    return im

os.makedirs("vet-clinic/art/pets", exist_ok=True)
import sys
for pid, P in PETS.items():
    if len(sys.argv) > 1 and pid not in sys.argv[1:]: continue   # python3 vet-clinic/pet_art.py zuzu  makes only that pet
    for pose, f in P["poses"].items():
        im = Image.open("vet-clinic/art/" + f).convert("RGBA")
        im, pts = recolor_collar(im, P["collar"])
        if pts and pose in P["front"]: im = add_tag(im, pts, P["name"], P["tag"])
        im.save("vet-clinic/art/pets/%s-%s.webp" % (pid, pose), quality=90)
        print(pid, pose, im.size, "collar pixels:", len(pts or []))
