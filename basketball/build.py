"""Basketball (Rec Center courts, Mac Dec 6, 2026). Makes basketball/basketball.html from Soccer's shell (task bar, cards, frame, toolbar)
the first time; later runs only swap in game.js and the pictures. python3 basketball/build.py
Pictures: basketball/art/court.jpg (Mac's hoop), ball.webp, net.webp and scoreboard.webp (cut by basketball/cut_art.py)."""
import base64, os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = 'basketball/basketball.html'
d = lambda f, t='webp': f'data:image/{t};base64,' + base64.b64encode(open(f, 'rb').read()).decode()
art = {'court': d('basketball/art/court.jpg', 'jpeg'), 'ball': d('basketball/art/ball.webp'), 'net': d('basketball/art/net.webp'), 'board': d('basketball/art/scoreboard.webp')}
art_js = 'const ART = {\n' + ''.join(f"  {k}: '{v}',\n" for k, v in art.items()) + '};\n'
game = open('basketball/game.js').read()
s = open(OUT).read() if os.path.exists(OUT) else ''
if '// @@GAME@@' not in s:
    s = open('soccer/soccer.html').read()
    rep = [('<title>Soccer</title>', '<title>Basketball</title>'), ('<h2>Soccer</h2>', '<h2>Basketball</h2>'),
           ('<div class="ad-career">Soccer</div>', '<div class="ad-career">Basketball</div>'), ('aria-label="Soccer"', 'aria-label="Basketball"'),
           ("['soccer']", "['basketball']"), ('myTown.v1 -> "soccer"', 'myTown.v1 -> "basketball"'),
           ('<h3 class="ad-title" id="hiTitle">Kick a goal!</h3>', '<h3 class="ad-title" id="hiTitle">Shoot hoops!</h3>'),
           ('<p class="ad-text">Flick the ball at the target in the goal. A harder flick kicks it higher. You get 5 kicks!</p>',
            '<p class="ad-text">Flick the ball up at the hoop. A harder flick throws it farther. Each basket is 3 points. The clock starts on your first shot: you have 30 seconds!</p>'),
           ('Back to the field</button>', 'Back to the courts</button>'),
           ('Pumping up the ball...', 'Pumping up the basketball...'), ('/* soccer (Mac, Dec 6, 2026) */', '/* basketball (Mac, Dec 6, 2026) */')]
    for a, b in rep:
        if a not in s: print('not found:', a[:60])
        s = s.replace(a, b)
i = s.index('const ART = {'); j = s.index('};\n', i) + 3
s = s[:i] + art_js + s[j:]
s = re.sub(r'// @@GAME@@\n.*?(?=// ---------- the frame:)', lambda m: '// @@GAME@@\n' + game + '\n', s, flags=re.S)
open(OUT, 'w').write(s); print('made', OUT, len(s) // 1000, 'KB')
