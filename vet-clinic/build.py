"""Rebuild vet-clinic/vet-clinic.html from the game starter, the game's code (vet-clinic/game-parts.txt) and its pictures.
python3 vet-clinic/build.py   (run from the My Game folder). The parts file has @@CSS@@, @@HEADER@@, @@HTML@@ and @@JS@@ sections."""
import base64, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
T = "tools/"
page = open(T + "game-starter.html").read()
toolbar = open(T + "toolbar.html").read().replace('data-root="ROOT_HERE"', 'data-root="../"')
loading = open(T + "loading.html").read().replace('Getting ready...', 'Getting the pets ready...')
for k, v in {'TITLE': 'Vet Clinic', 'BUILDING': 'vet', 'BUILDING_NAME': 'Vet Clinic', 'COLOR': '#5fae7a', 'SAVEKEY': 'vetClinic',
             'LOADING': loading, 'TOOLBAR': toolbar}.items():
    page = page.replace('{{%s}}' % k, v)
parts = open("vet-clinic/game-parts.txt").read()
g = lambda a, b: parts.split(a)[1].split(b)[0]
css, hdr, html, js = g("@@CSS@@", "@@HEADER@@"), g("@@HEADER@@", "@@HTML@@"), g("@@HTML@@", "@@JS@@"), parts.split("@@JS@@")[1]
page = page.replace("</style>", css + "</style>", 1)
i = page.index("<h2>Vet Clinic</h2>") + len("<h2>Vet Clinic</h2>"); page = page[:i] + "\n" + hdr.rstrip("\n") + page[i:]
a = page.index('  <div class="play" id="play">'); b = page.index("</div>", a) + 6; page = page[:a] + html.strip("\n") + page[b:]
d = lambda f, m: "data:%s;base64,%s" % (m, base64.b64encode(open(f, "rb").read()).decode())
A = "vet-clinic/art/"
ART = {"room": ("images/vet-room.jpg", "image/jpeg"), "dachshundSit": (A + "pets/ralphie-sit.webp", "image/webp"),
       "ralphieEat": (A + "pets/ralphie-eat.webp", "image/webp"), "ralphieBath": (A + "pets/ralphie-bath.webp", "image/webp"),
       "ralphieDone": (A + "pets/ralphie-done.webp", "image/webp"), "cup": (A + "cup.webp", "image/webp"),
       "bowlFood": (A + "bowl-food.webp", "image/webp"), "bowlWater": (A + "bowl-water.webp", "image/webp"),
       "soap": (A + "soap.webp", "image/webp"), "towel": (A + "towel.webp", "image/webp"), "brush": (A + "brush.webp", "image/webp"),
       "bellaSit": (A + "pets/bella-sit.webp", "image/webp"), "bellaEat": (A + "pets/bella-eat.webp", "image/webp"),
       "bellaBath": (A + "pets/bella-bath.webp", "image/webp"), "bellaDone": (A + "pets/bella-done.webp", "image/webp"),
       "vetLogo": (A + "vet-logo.webp", "image/webp"), "zuzuSit": (A + "pets/zuzu-sit.webp", "image/webp"), "zuzuEat": (A + "pets/zuzu-eat.webp", "image/webp"),
       "zuzuBath": (A + "pets/zuzu-bath.webp", "image/webp"), "zuzuDone": (A + "pets/zuzu-done.webp", "image/webp"),
       "spudSit": (A + "pets/spud-sit.webp", "image/webp"), "spudEat": (A + "pets/spud-eat.webp", "image/webp"),
       "spudBath": (A + "pets/spud-bath.webp", "image/webp"), "spudDone": (A + "pets/spud-done.webp", "image/webp"),
       "millySit": (A + "pets/milly-sit.webp", "image/webp"), "millyEat": (A + "pets/milly-eat.webp", "image/webp"),
       "millyBath": (A + "pets/milly-bath.webp", "image/webp"), "millyDone": (A + "pets/milly-done.webp", "image/webp"),
       "suzySit": (A + "pets/suzy-sit.webp", "image/webp"), "suzyEat": (A + "pets/suzy-eat.webp", "image/webp"),
       "suzyBath": (A + "pets/suzy-bath.webp", "image/webp"), "suzyDone": (A + "pets/suzy-done.webp", "image/webp"),
       "willowSit": (A + "pets/willow-sit.webp", "image/webp"), "willowEat": (A + "pets/willow-eat.webp", "image/webp"),
       "willowBath": (A + "pets/willow-bath.webp", "image/webp"), "willowDone": (A + "pets/willow-done.webp", "image/webp"),
       "lunaSit": (A + "pets/luna-sit.webp", "image/webp"), "lunaEat": (A + "pets/luna-eat.webp", "image/webp"),
       "lunaGroom": (A + "pets/luna-groom.webp", "image/webp"), "lunaPlay": (A + "pets/luna-play.webp", "image/webp"),
       "lunaDone": (A + "pets/luna-done.webp", "image/webp"), "lunaSleep": (A + "pets/luna-sleep.webp", "image/webp"),
       "peachesSit": (A + "pets/peaches-sit.webp", "image/webp"), "peachesEat": (A + "pets/peaches-eat.webp", "image/webp"),
       "peachesGroom": (A + "pets/peaches-groom.webp", "image/webp"), "peachesPlay": (A + "pets/peaches-play.webp", "image/webp"),
       "peachesPlayDown": (A + "pets/peaches-playdown.webp", "image/webp"), "peachesDone": (A + "pets/peaches-done.webp", "image/webp"),
       "peachesSleep": (A + "pets/peaches-sleep.webp", "image/webp"),
       "felixSit": (A + "pets/felix-sit.webp", "image/webp"), "felixEat": (A + "pets/felix-eat.webp", "image/webp"),
       "felixGroom": (A + "pets/felix-groom.webp", "image/webp"), "felixPlay": (A + "pets/felix-play.webp", "image/webp"),
       "felixDone": (A + "pets/felix-done.webp", "image/webp"), "felixSleep": (A + "pets/felix-sleep.webp", "image/webp"),
       "tuckerSit": (A + "pets/tucker-sit.webp", "image/webp"), "tuckerEat": (A + "pets/tucker-eat.webp", "image/webp"),
       "tuckerGroom": (A + "pets/tucker-groom.webp", "image/webp"), "tuckerPlay": (A + "pets/tucker-play.webp", "image/webp"),
       "tuckerDone": (A + "pets/tucker-done.webp", "image/webp"), "tuckerSleep": (A + "pets/tucker-sleep.webp", "image/webp"),
       "finnSit": (A + "pets/finn-sit.webp", "image/webp"), "finnEat": (A + "pets/finn-eat.webp", "image/webp"),
       "finnGroom": (A + "pets/finn-groom.webp", "image/webp"), "finnPlay": (A + "pets/finn-play.webp", "image/webp"),
       "finnDone": (A + "pets/finn-done.webp", "image/webp"), "finnSleep": (A + "pets/finn-sleep.webp", "image/webp"),
       "roxySit": (A + "pets/roxy-sit.webp", "image/webp"), "roxyEat": (A + "pets/roxy-eat.webp", "image/webp"), "roxyBath": (A + "pets/roxy-bath.webp", "image/webp"), "roxyDone": (A + "pets/roxy-done.webp", "image/webp"),
       "misoSit": (A + "pets/miso-sit.webp", "image/webp"), "misoEat": (A + "pets/miso-eat.webp", "image/webp"), "misoGroom": (A + "pets/miso-groom.webp", "image/webp"), "misoPlay": (A + "pets/miso-play.webp", "image/webp"), "misoDone": (A + "pets/miso-done.webp", "image/webp"), "misoSleep": (A + "pets/miso-sleep.webp", "image/webp"),
       "griffinSit": (A + "pets/griffin-sit.webp", "image/webp"), "griffinEat": (A + "pets/griffin-eat.webp", "image/webp"), "griffinBath": (A + "pets/griffin-bath.webp", "image/webp"), "griffinDone": (A + "pets/griffin-done.webp", "image/webp"),
       "jaxSit": (A + "pets/jax-sit.webp", "image/webp"), "jaxEat": (A + "pets/jax-eat.webp", "image/webp"), "jaxGroom": (A + "pets/jax-groom.webp", "image/webp"), "jaxPlay": (A + "pets/jax-play.webp", "image/webp"), "jaxDone": (A + "pets/jax-done.webp", "image/webp"), "jaxSleep": (A + "pets/jax-sleep.webp", "image/webp")}
for c in ["finley"]:   # cats added later: every pose
    for pose in ["sit", "eat", "groom", "play", "done", "sleep"]:
        ART[c + pose.capitalize()] = (A + "pets/%s-%s.webp" % (c, pose), "image/webp")
for c in ["luna", "peaches", "felix", "tucker", "finn", "miso", "jax", "finley"]:   # cats: "play 2", crouched playing with a toy (made by play2_art.py)
    ART[c + "Play2"] = (A + "pets/%s-play2.webp" % c, "image/webp")
ART["wandStick"] = (A + "wand-stick.webp", "image/webp"); ART["wandFeathers"] = (A + "wand-feathers.webp", "image/webp")   # Mac's feather wand (vet-clinic/wand_art.py)
for k, n in {"foodBin": "bin", "foodBinSmall": "bin-small", "foodLid": "lid", "foodCan": "can", "spoonTbsp": "spoon-tbsp", "spoonTsp": "spoon-tsp", "kibble": "kibble", "ball": "ball",
             "loadDry": "load-dry", "loadWet": "load-wet", "pileDry": "pile-dry", "pileWet": "pile-wet", "pileMix": "pile-mix",
             "biscuits": "biscuits", "biscuit": "biscuit", "biscuitsGlow": "biscuits-glow"}.items():   # Mac's pet food pictures (vet-clinic/food_art.py, Dec 21, 2026)
    ART[k] = (A + "food/%s.webp" % n, "image/webp")
# every pet pose (sit, bath, done) is measured across its paws, so the game can draw each pose the same size as sitting
from PIL import Image
def paws(f):
    a = Image.open(f).convert("RGBA").split()[3]; W, H = a.size
    b = a.crop((0, int(H * .94), W, H)).point(lambda v: 255 if v > 128 else 0).getbbox()
    return [b[2] - b[0], (b[0] + b[2]) / 2] + collar(f)
def collar(f):   # the middle of the collar band: the widest row of a color that is not fur (blue, purple, green, coral...)
    import colorsys
    im = Image.open(f).convert("RGBA"); W, H = im.size; px = im.load(); rows = {}
    for y in range(int(H * .6)):
        n = xs = 0
        for x in range(0, W, 2):
            r, g, bb, a = px[x, y]
            if a < 200: continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, bb / 255)
            if s > .35 and v > .3 and (90 < h * 360 < 352 or (h * 360 < 15 and s > .55 and v > .8) or (22 <= h * 360 < 45 and s > .85 and v > .85)): n += 1; xs += x   # (red, coral and orange collars too)
        if n: rows[y] = (n, xs / n)
    if not rows: return [W / 2, H * .45]
    m = max(v[0] for v in rows.values()); ys = [y for y, v in rows.items() if v[0] > .5 * m]
    return [round(sum(rows[y][1] for y in ys) / len(ys)), round(sum(ys) / len(ys))]
PAW = {k: paws(f) for k, (f, m) in ART.items() if "/pets/" in f and not f.endswith(("-eat.webp", "-sleep.webp", "-play2.webp"))}
for k, v in PAW.items(): print("  paws", k, v[0], "collar", v[2], v[3])
page = page.replace("const ART = {};", "const ART = {\n" + "".join("  %s: '%s',\n" % (k, d(*v)) for k, v in ART.items()) + "};", 1)
page = page.replace("// ---------- The game ----------\n", "// ---------- The game ----------\n" + js, 1)
page = page.replace("const PAWS = {};", "const PAWS = " + str(PAW).replace("'", '"') + ";", 1)
open("vet-clinic/vet-clinic.html", "w").write(page); print("vet-clinic.html", len(page) // 1024, "KB")
