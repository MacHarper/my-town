"""Tennis and Pickleball (Rec Center's tennis court, Mac Dec 24, 2026). Makes tennis/tennis.html from Table Tennis's shell (task bar, cards, frame, toolbar)
the first time; later runs only swap in game.js and the pictures. python3 tennis/build.py, then python3 tools/rooms_bigger.py tennis/tennis.html
Pictures: tennis/art/ (cut by tennis/cut_art.py from Mac's pictures)."""
import base64, os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = 'tennis/tennis.html'; A = 'tennis/art/'
d = lambda f, t='webp': f'data:image/{t};base64,' + base64.b64encode(open(A + f, 'rb').read()).decode()
art_js = 'const ART = {\n' + f"  board: '{d('scoreboard.webp')}',\n" + ''.join(
    f"  {g}: {{\n    court: '{d(f'court-{g}.jpg', 'jpeg')}',\n    net: '{d(f'net-{g}.webp')}',\n    racket: '{d(f'racket-{g}.webp')}',\n    blue: '{d(f'racket-{g}-blue.webp')}',\n    ball: '{d(f'ball-{g}.webp')}',\n  }},\n" for g in ('tennis', 'pickleball')) + '};\n'
game = open('tennis/game.js').read()
CSS = """  /* pick your racket (Mac, Dec 24, 2026): the ones you bought at the Department Store, on the first card */
  .gear { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; max-height: min(30vh, 210px); overflow-y: auto; padding: 5px; }
  .gear[hidden], .gear-say[hidden] { display: none; }
  .gear-say { margin: 0; font-size: clamp(16px, 2.6vw, 21px); color: #2b2340; }
  .gear-b { width: 72px; height: 88px; padding: 6px; border: none; border-radius: var(--br); background: #f3edf8; box-shadow: 0 4px 0 #d9cfe6; cursor: pointer; }
  .gear-b img { width: 100%; height: 100%; object-fit: contain; display: block; pointer-events: none; }
  .gear-b[aria-pressed="true"] { background: var(--shinepill), #ffc94d; box-shadow: 0 4px 0 #d9a531; }
"""
s = open(OUT).read() if os.path.exists(OUT) else ''
if '// @@GAME@@' not in s:
    s = open('table-tennis/table-tennis.html').read()
    rep = [('<title>Table Tennis</title>', '<title>Tennis</title>'), ('<h2>Table Tennis</h2>', '<h2 class="game-name">Tennis</h2>'),
           ('<div class="ad-career">Table Tennis</div>', '<div class="ad-career game-name">Tennis</div>'), ('aria-label="Table Tennis"', 'aria-label="Tennis"'),
           ("['tableTennis']", "['tennis']"), ('"tableTennis"', '"tennis"'),
           ('id="hiTitle">Play table tennis!</h3>', 'id="hiTitle">Play tennis!</h3>'),
           ('<p class="ad-text">Move your red paddle in front of the ball to hit it back over the net. First to 5 points wins!</p>',
            '<p class="ad-text" id="hiText"></p>\n          <p class="gear-say" id="gearSay" hidden></p>\n          <div class="gear" id="gear" hidden></div>'),
           ("$('hiPic').src = ART.paddleRed;\n", ''), ('Setting up the table...', 'Setting up the court...'),
           ('/* ---------- Table Tennis ---------- */\n  /* table tennis (Mac, Dec 6, 2026) */', '/* ---------- Tennis and Pickleball (Mac, Dec 24, 2026) ---------- */\n' + CSS)]
    for a, b in rep:
        if a not in s: print('not found:', a[:60])
        s = s.replace(a, b)
TOP = """  /* the directions line sits at the top beside the scoreboard: at the bottom it covered the ball just as you hit it (Mac, Dec 24, 2026) */
  .play .guide { left: 22%; right: 2%; top: 12px; bottom: auto; transform: none; width: fit-content; max-width: 76%; margin: 0 auto; box-sizing: border-box; pointer-events: none; }
"""
if TOP not in s: s = s.replace('  /* pick your racket (Mac', TOP + '  /* pick your racket (Mac', 1)
i = s.index('const ART = {'); j = s.index('\n};\n', i) + 4
s = s[:i] + art_js + s[j:]
s = re.sub(r'// @@GAME@@\n.*?(?=// ---------- the frame:)', lambda m: '// @@GAME@@\n' + game + '\n', s, flags=re.S)
open(OUT, 'w').write(s); print('made', OUT, len(s) // 1000, 'KB')
