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
DOG_SLOTS = [dict(cx=368, bottom=787, h=132, bedFront="M270 752 L288 752 Q309 757 317 765 Q323 771 325 780 Q340 786 368 787 Q396 787 411 781 Q416 766 430 759 Q444 753 462 751 L462 811 L270 811 Z"),   # the blue bed (h: a 11 to 20 lb dog)
             dict(cx=633, bottom=787, h=132, bedFront="M530 752 L551 752 Q573 757 581 765 Q587 772 590 781 Q605 787 632 787 Q660 787 675 781 Q680 766 694 759 Q708 753 722 751 L722 811 L530 811 Z")]   # the red bed
CAT_SLOTS = [dict(cx=379, bottom=535, w=136, bedFront="M306 524 Q378 538 450 524 L450 549 L306 549 Z"),
             dict(cx=628, bottom=536, w=136, bedFront="M558 525 Q628 539 698 525 L698 549 L558 549 Z")]
SIZES = [(10, .72), (20, .82), (40, .92), (10 ** 9, 1)]   # the food chart's size groups
BOWLS = [("bowl-food", 1106, 699, 108), ("bowl-water", 1106, 799, 108)]

room = Image.open("images/vet-room.jpg").convert("RGBA"); out = room.copy(); Z = room.width / 1984   # (the picture is saved bigger than the 1984 numbers)
for name, cx, bottom, bw in BOWLS:
    b = Image.open("vet-clinic/art/%s.webp" % name).convert("RGBA")
    bh = b.height * bw / b.width; b = b.resize((round(bw * Z), round(bh * Z)), Image.LANCZOS)
    out.alpha_composite(b, (round((cx - bw / 2) * Z), round((bottom - bh) * Z)))
buf = io.BytesIO(); out.convert("RGB").save(buf, "JPEG", quality=90, optimize=True, progressive=True)
open("images/vet-room-town.jpg", "wb").write(buf.getvalue()); room_url = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

def small(path, w, h):   # a small, sharp copy for the town (three times the size it is drawn)
    im = Image.open(path).convert("RGBA").resize((w * 3, h * 3), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "WEBP", quality=90); return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

parts = open("vet-clinic/game-parts.txt").read()
pets = parts[parts.index("const PETS = {"):parts.index("};", parts.index("const PETS = {"))]
dogs_txt, cats_txt = pets.split("  cat: [")
dogs, cats = [], []
for pid, wt in re.findall(r"id: '(\w+)'.*?weight: (\d+)", dogs_txt, re.S):
    k = next(k for up, k in SIZES if int(wt) <= up); h = round(DOG_SLOTS[0]["h"] * k / .82 * (.9 if int(wt) <= 20 else 1)); w = round(h * 443 / 560)
    big = k == 1
    if big: h, w = 186, 147   # a dog over 40 lb fills its crate (BIG_DOG in game-parts.txt; Mac, Dec 18, 2026)
    if pid == 'suzy': h, w = 195, 154   # a touch bigger (crate: 1.05 in the game; Mac, Dec 20, 2026)
    dogs.append(dict(id=pid, h=h, down=11 if big else 0, src=small("vet-clinic/art/pets/%s-sit.webp" % pid, w, h)))
for pid in re.findall(r"id: '(\w+)'", cats_txt):
    f = "vet-clinic/art/pets/%s-sleep.webp" % pid
    if os.path.exists(f): cats.append(dict(id=pid, src=small(f, 136, 109)))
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
