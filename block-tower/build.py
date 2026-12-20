"""Block Tower (Mac, Dec 20, 2026). Makes block-tower/block-tower.html from Checkers' shell (task bar, cards, frame, toolbar) the first time;
later runs only swap in game.js and the pictures. python3 block-tower/build.py   (pictures: block-tower/cut_art.py)"""
import base64, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = 'block-tower/block-tower.html'; GAME, END = '// ---------- The game ----------\n', 'function openOverlay(o)'
d = lambda f: 'data:image/webp;base64,' + base64.b64encode(open('block-tower/art/' + f + '.webp', 'rb').read()).decode()
art = 'const ART = {\n' + ''.join(f"  {k}: '{d(f)}',\n" for k, f in [('box', 'box'), ('a', 'block-a'), ('b', 'block-b')]) + '};\n'
def sub(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:60]); return s.replace(a, b)
if os.path.exists(OUT): s = open(OUT).read()
else:
    s = open('checkers/checkers.html').read(); i = s.index('<!-- ===== toolbar'); j = s.index('<!-- ===== end toolbar')
    head, bar, s = s[:i], s[i:j], s[j:]; g = s.index(GAME); e = s.index(END, g); s = s[:g] + GAME + s[e:]
    name = lambda t: t.replace("['checkers']", "['blockTower']").replace('"checkers"', '"blockTower"').replace('Checkers', 'Block Tower')
    head, s = name(head), name(s)
    a = head.index('  /* pieces: the ones you can move glow'); b = head.index('  #room { cursor: pointer; }')
    head = head[:a] + """  /* blocks: the one you point at or hold glows (made from the block's own picture); faint copies wait on top where it can go */
  .bk { pointer-events: none; }
  .bk.can image { filter: drop-shadow(0 0 4px #ffe970) drop-shadow(0 0 8px #ffe970); }
  .bk.up image { filter: drop-shadow(0 0 5px #ffe970) drop-shadow(0 14px 12px rgba(90, 60, 40, .3)); }
  .ghost { opacity: .5; pointer-events: none; filter: drop-shadow(0 0 6px #ffe970) drop-shadow(0 0 10px #ffe970); animation: ghost .8s ease-in-out infinite alternate; }
  @keyframes ghost { from { opacity: .3; } to { opacity: .6; } }
""" + head[b:]
    head = sub(head, '.ghost, .ck.crown image', '.ghost')
    head = sub(head, '#room { cursor: pointer; }', '#room { cursor: pointer; touch-action: none; }')
    s = sub(s, 'Play checkers!', "Don't let it fall!")
    s = sub(s, 'You are red. Jump over a black piece to take it. Take them all to win!', 'Pull out a block and put it on top.')
    s = sub(s, "turn = null; setTasks(); say('');\nglow();   // nothing glows until you press Let's play\n", "turn = null; setTasks(); say('');\n")
    s = head + bar + s
i = s.index('const ART = {'); j = s.index('};\n', i) + 3; s = s[:i] + art + s[j:]
i = s.index(GAME); j = s.index(END, i); s = s[:i] + open('block-tower/game.js').read() + '\n' + s[j:].lstrip('\n')
open(OUT, 'w').write(s); print('made', OUT, len(s) // 1000, 'KB')
