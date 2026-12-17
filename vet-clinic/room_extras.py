"""Make the town's vet room picture and its crate pets.
- images/vet-room-town.jpg: the clean room (images/vet-room.jpg) with the two bowls on the cabinet shelves under the food bin.
  The crates are empty in the picture: the town puts two random dogs and two random cats in them each time you walk in.
- In index.html: the vet room's picture, and VET_CRATES (small pictures of every dog sitting and every cat asleep, and where they go).
Run from anywhere: python3 vet-clinic/room_extras.py   (again after adding a pet).
The game draws the same things in code (EXTRAS and CRATES in game-parts.txt), with the same numbers."""
from PIL import Image
import base64, io, json, os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# same numbers as EXTRAS in vet-clinic/game-parts.txt (room picture is 1984 x 1116)
DOG_SLOTS = [dict(cx=362, bottom=692, h=165, bedFront="M266 684 L314 694 L362 698 L410 694 L457 684 L457 712 L266 712 Z"),   # the blue bed (h: a 11 to 20 lb dog)
             dict(cx=630, bottom=695, h=165, bedFront="M534 687 L582 697 L630 701 L678 697 L725 687 L725 715 L534 715 Z")]   # the red bed
CAT_SLOTS = [dict(cx=372, bottom=428, w=140, bedFront="M298 417 Q372 431 446 417 L446 442 L298 442 Z"),
             dict(cx=628, bottom=430, w=140, bedFront="M556 419 Q628 433 700 419 L700 444 L556 444 Z")]
SIZES = [(10, .72), (20, .82), (40, .92), (10 ** 9, 1)]   # the food chart's size groups
BOWLS = [("bowl-food", 1115, 596, 110), ("bowl-water", 1115, 696, 110)]

room = Image.open("images/vet-room.jpg").convert("RGBA"); out = room.copy()
for name, cx, bottom, bw in BOWLS:
    b = Image.open("vet-clinic/art/%s.webp" % name).convert("RGBA")
    bh = round(b.height * bw / b.width); b = b.resize((bw, bh), Image.LANCZOS)
    out.alpha_composite(b, (cx - bw // 2, bottom - bh))
buf = io.BytesIO(); out.convert("RGB").save(buf, "JPEG", quality=85, optimize=True)
open("images/vet-room-town.jpg", "wb").write(buf.getvalue()); room_url = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

def small(path, w, h):   # a small, sharp copy for the town (twice the size it is drawn)
    im = Image.open(path).convert("RGBA").resize((w * 2, h * 2), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "WEBP", quality=85); return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

parts = open("vet-clinic/game-parts.txt").read()
pets = parts[parts.index("const PETS = {"):parts.index("};", parts.index("const PETS = {"))]
dogs_txt, cats_txt = pets.split("  cat: [")
dogs, cats = [], []
for pid, wt in re.findall(r"id: '(\w+)'.*?weight: (\d+)", dogs_txt, re.S):
    k = next(k for up, k in SIZES if int(wt) <= up); h = round(DOG_SLOTS[0]["h"] * k / .82); w = round(h * 443 / 560)
    dogs.append(dict(id=pid, h=h, src=small("vet-clinic/art/pets/%s-sit.webp" % pid, w, h)))
for pid in re.findall(r"id: '(\w+)'", cats_txt):
    f = "vet-clinic/art/pets/%s-sleep.webp" % pid
    if os.path.exists(f): cats.append(dict(id=pid, src=small(f, 140, 112)))
crates = dict(dogSlots=DOG_SLOTS, catSlots=CAT_SLOTS, dogs=dogs, cats=cats)

page = open("index.html").read()
a = page.index("const ROOMS = {"); v = page.index("  vet: {", a); i = page.index("img: '", v) + 6; j = page.index("'", i)
assert "Vet Clinic" in page[v:i]   # (never the Boutique room: BLDG_IMG above uses the same keys)
page = page[:i] + room_url + page[j:]
START, END = "// VET_CRATES start (made by vet-clinic/room_extras.py)\n", "// VET_CRATES end\n"
block = START + "const VET_CRATES = " + json.dumps(crates) + ";\n" + END
if START in page: page = page[:page.index(START)] + block + page[page.index(END) + len(END):]
else: page = page.replace("const ROOMS = {", block + "const ROOMS = {", 1)
open("index.html", "w").write(page)
print("saved images/vet-room-town.jpg; index.html crates:", [d["id"] for d in dogs], [c["id"] for c in cats])
