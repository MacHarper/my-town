"""Crane game (Play Center). First run makes crane-game/crane-game.html from the Candy Puzzle's shell (task bar, cards, frame);
later runs only swap in game.js and the pictures. python3 crane-game/build.py"""
import base64, io, json, os, re
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = 'crane-game/crane-game.html'
A = 'play-center-art/crane/'
def url(im, w=None, q=86):
    if w and im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
art, size, top = {}, {}, {}
art['machine'] = url(Image.open(A + 'machine-game.png'), 1000)
art['joystick'] = url(Image.open(A + 'joystick.png'))
art['clawOpen'] = url(Image.open(A + 'claw-open-game.png'), 320)
art['clawClosed'] = url(Image.open(A + 'claw-closed-game.png'), 240)
for n in ['bear', 'bunny', 'puppy', 'potato', 'yellow', 'pink', 'mint', 'blue']:
    im = Image.open(A + f'plush-{n}.png'); size['plush-' + n] = list(im.size); art['plush-' + n] = url(im, 260)
    a = im.getchannel('A'); W0, H0 = im.size   # the top of the toy across 40 columns (part of its height; 1 where it is empty) so the claw's shadow lands on its head
    top['plush-' + n] = [next((round(y / H0, 3) for y in range(H0) if a.getpixel((min(W0 - 1, int((i + .5) * W0 / 40)), y)) > 128), 1) for i in range(40)]
    im.thumbnail((256, 256), Image.LANCZOS); c = Image.new('RGBA', (256, 256)); c.alpha_composite(im, ((256 - im.width) // 2, (256 - im.height) // 2))
    c.save(f'items/plush-{n}.webp', quality=88)   # the backpack picture
art_js = 'const ART = {\n' + ''.join(f"  {json.dumps(k) if '-' in k else k}: '{v}',\n" for k, v in art.items()) + '};\n'
game = open('crane-game/game.js').read().replace('const SIZE = {};', 'const SIZE = ' + json.dumps(size) + ';').replace('const TOP = {};', 'const TOP = ' + json.dumps(top) + ';')
if not os.path.exists(OUT):
    s = open('candy-puzzle/candy-puzzle.html').read()
    s = s.replace('Candy Puzzle', 'Crane Game').replace("'candyPuzzle'", "'craneGame'").replace('"candyPuzzle"', '"craneGame"')
    s = s.replace("{ id: 'puzzle-candy', name: 'Crane Game'", "{ id: 'puzzle-candy', name: 'Candy Puzzle'")
    s = s.replace('<h3 class="ad-title" id="hiTitle">Build the puzzle!</h3>', '<h3 class="ad-title" id="hiTitle">Win a toy!</h3>')
    s = s.replace('<p class="ad-text">Drag the pieces into the box. Pieces snap together when they fit.</p>', '<p class="ad-text">Push the joystick to move the claw. Press the red button to grab a toy. Each try is $1.</p>')
    s = s.replace('<p class="ad-text">You put the whole puzzle together.</p>', '<p class="ad-text">It is in your backpack.</p>')
    pass
    css = """  /* crane game */
  .joy { cursor: grab; } .joy:active { cursor: grabbing; }
  .btn { cursor: pointer; }
  .btn.press { animation: btnPress .3s ease-out; transform-origin: 1140px 818px; transform-box: view-box; }
  @keyframes btnPress { 40% { transform: scale(.92); } }
  .fly { position: fixed; z-index: 50; pointer-events: none; object-fit: contain; transition: transform .76s cubic-bezier(.5, 0, .3, 1), opacity .76s ease-in; }
"""
    s = s.replace('  .piece { cursor: grab; }\n', css + '  .piece { cursor: grab; }\n', 1)
    i = s.index('// ---------- The puzzle ----------'); j = s.index('// ---------- the frame:')
    s = s[:i] + '// @@GAME@@\n' + s[j:]
    s = s.replace("$('bldgLogo').innerHTML = `<img src=\"${ART.box}\" alt=\"Crane Game box\">`;\n$('hiPic').src = $('adPic').src = ART.box;",
                  "$('bldgLogo').innerHTML = `<img src=\"${ART['plush-bear']}\" alt=\"\">`;\n$('hiPic').src = ART.machine;")
    s = s.replace('newGame();\nopenOverlay($(\'hello\'));', "newGame();\nrequestAnimationFrame(tick);\nopenOverlay($('hello'));")
    os.makedirs('crane-game/old versions', exist_ok=True)
else:
    s = open(OUT).read()
i = s.index('const ART = {'); j = s.index('};\n', i) + 3
s = s[:i] + art_js + s[j:]
s = re.sub(r'// @@GAME@@\n.*?(?=// ---------- the frame:)', lambda m: '// @@GAME@@\n' + game + '\n', s, flags=re.S) if '// @@GAME@@' in s else s
open(OUT, 'w').write(s); print('made', OUT, len(s) // 1000, 'KB')
