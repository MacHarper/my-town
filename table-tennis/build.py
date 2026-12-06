"""Table Tennis (Rec Center lobby's ping-pong table, Mac Dec 6, 2026). Makes table-tennis/table-tennis.html from Soccer's shell (task bar, cards, frame, toolbar)
the first time; later runs only swap in game.js and the pictures. python3 table-tennis/build.py
Pictures: table-tennis/art/ (cut by table-tennis/cut_art.py from Mac's pictures)."""
import base64, os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = 'table-tennis/table-tennis.html'; A = 'table-tennis/art/'
d = lambda f, t='webp': f'data:image/{t};base64,' + base64.b64encode(open(A + f, 'rb').read()).decode()
art = {'back': d('back.jpg', 'jpeg'), 'table': d('table.webp'), 'net': d('net.webp'), 'ball': d('ball.webp'), 'paddleRed': d('paddle-red.webp'),
       'paddleBlue': d('paddle-blue.webp'), 'board': d('scoreboard.webp')}
art_js = 'const ART = {\n' + ''.join(f"  {k}: '{v}',\n" for k, v in art.items()) + '};\n'
game = open('table-tennis/game.js').read()
s = open(OUT).read() if os.path.exists(OUT) else ''
if '// @@GAME@@' not in s:
    s = open('soccer/soccer.html').read()
    rep = [('<title>Soccer</title>', '<title>Table Tennis</title>'), ('<h2>Soccer</h2>', '<h2>Table Tennis</h2>'),
           ('<div class="ad-career">Soccer</div>', '<div class="ad-career">Table Tennis</div>'), ('aria-label="Soccer"', 'aria-label="Table Tennis"'),
           ("'soccer'", "'tableTennis'"), ('"soccer"', '"tableTennis"'),
           ('<h3 class="ad-title" id="hiTitle">Kick a goal!</h3>', '<h3 class="ad-title" id="hiTitle">Play table tennis!</h3>'),
           ('<p class="ad-text">Flick the ball with your finger toward the net. A harder flick kicks it higher. You get 5 kicks!</p>',
            '<p class="ad-text">Move your red paddle in front of the ball to hit it back over the net. First to 5 points wins!</p>'),
           ('alt="">Back to the field', 'alt="">Back to Rec Center'),
           ('#room { touch-action: none; cursor: grab; }', '#room { touch-action: none; cursor: none; }'),
           ("$('hiPic').src = ART.ball;", "$('hiPic').src = ART.paddleRed;"),
           ('Pumping up the ball...', 'Setting up the table...'), ('/* soccer (Mac, Dec 6, 2026) */', '/* table tennis (Mac, Dec 6, 2026) */'),
           ('/* ---------- Soccer ---------- */', '/* ---------- Table Tennis ---------- */')]
    for a, b in rep:
        if a not in s: print('not found:', a[:60])
        s = s.replace(a, b)
i = s.index('const ART = {'); j = s.index('};\n', i) + 3
s = s[:i] + art_js + s[j:]
s = re.sub(r'// @@GAME@@\n.*?(?=// ---------- the frame:)', lambda m: '// @@GAME@@\n' + game + '\n', s, flags=re.S)
open(OUT, 'w').write(s); print('made', OUT, len(s) // 1000, 'KB')
