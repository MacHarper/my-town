"""Air Hockey (Play Center, Mac Dec 3, 2026). Makes air-hockey/air-hockey.html from the Crane Game's shell (task bar, cards, frame, toolbar)
the first time; later runs only swap in game.js and the pictures. python3 air-hockey/build.py
Pictures: air-hockey/art/*.webp (cut by air-hockey/cut_art.py from Mac's pictures in play-center-art/air-hockey/)."""
import base64, os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = 'air-hockey/air-hockey.html'
d = lambda f: 'data:image/webp;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
art = {'table': d('air-hockey/art/table.webp'), 'malletRed': d('air-hockey/art/mallet-red.webp'), 'malletBlue': d('air-hockey/art/mallet-blue.webp'),
       'puck': d('air-hockey/art/puck.webp'), 'scoreboard': d('air-hockey/art/scoreboard.webp')}
art_js = 'const ART = {\n' + ''.join(f"  {k}: '{v}',\n" for k, v in art.items()) + '};\n'
game = open('air-hockey/game.js').read()
s = open(OUT).read() if os.path.exists(OUT) else ''
if '// @@GAME@@' not in s:
    s = open('crane-game/crane-game.html').read()
    s = s.replace('Crane Game', 'Air Hockey').replace("'craneGame'", "'airHockey'").replace('"craneGame"', '"airHockey"')
    s = s.replace('<h3 class="ad-title" id="hiTitle">Win a toy!</h3>', '<h3 class="ad-title" id="hiTitle">Play air hockey!</h3>')
    s = s.replace('<p class="ad-text">Push the joystick to move the claw. Press the red button to grab a toy. Each try is $1.</p>',
                  '<p class="ad-text">You are red. Move your paddle to hit the puck into the blue goal. First to score 3 wins!</p>')
    s = s.replace('<p class="ad-text">It is in your backpack.</p>', '<p class="ad-text" id="adText"></p>')
    css = """  /* air hockey (Mac, Dec 3, 2026) */
  #room { touch-action: none; cursor: none; }
  .flash { opacity: 0; transform-box: fill-box; transform-origin: center; pointer-events: none; }
  .flash.show { animation: ahFlash 1.15s ease-out; }
  @keyframes ahFlash { 0% { opacity: 0; transform: scale(.6); } 18% { opacity: 1; transform: scale(1.08); } 30% { transform: scale(1); } 75% { opacity: 1; } 100% { opacity: 0; } }
  #room text.pop { transform-box: fill-box; transform-origin: center; animation: ahPop .5s cubic-bezier(.3, 1.6, .5, 1); }
  @keyframes ahPop { 40% { transform: scale(1.4); } }
  @media (prefers-reduced-motion: reduce) { .flash.show, #room text.pop { animation-duration: .01s; } .flash.show { opacity: 1; } }
"""
    s = s.replace('  /* crane game */\n', css + '  /* crane game */\n', 1)
    s = s.replace("$('bldgLogo').innerHTML = `<img src=\"${ART['plush-bear']}\" alt=\"\">`;\n$('hiPic').src = ART.machine;",
                  "$('bldgLogo').innerHTML = `<img src=\"${ART.malletRed}\" alt=\"\">`;\n$('hiPic').src = ART.table;")
    s = s.replace('Setting up the game...', 'Getting the table ready...')
i = s.index('const ART = {'); j = s.index('};\n', i) + 3
s = s[:i] + art_js + s[j:]
s = re.sub(r'// @@GAME@@\n.*?(?=// ---------- the frame:)', lambda m: '// @@GAME@@\n' + game + '\n', s, flags=re.S)
open(OUT, 'w').write(s); print('made', OUT, len(s) // 1000, 'KB')
