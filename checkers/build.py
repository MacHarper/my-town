"""Checkers (Mac, Dec 20, 2026). Makes checkers/checkers.html from 4 in a Row's shell (task bar, cards, frame, toolbar) the first time;
later runs only swap in game.js and the pictures. python3 checkers/build.py   (pictures: checkers/cut_art.py)"""
import base64, os, re
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = 'checkers/checkers.html'; GAME, END = '// ---------- The game ----------\n', 'function openOverlay(o)'
d = lambda f: 'data:image/webp;base64,' + base64.b64encode(open('checkers/art/' + f + '.webp', 'rb').read()).decode()
art = 'const ART = {\n' + ''.join(f"  {k}: '{d(f)}',\n" for k, f in [('box', 'box'), ('board', 'board'), ('red', 'red'), ('black', 'black'), ('redKing', 'red-king'), ('blackKing', 'black-king')]) + '};\n'
def sub(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:60]); return s.replace(a, b)
if os.path.exists(OUT): s = open(OUT).read()
else:
    s = open('four-in-a-row/four-in-a-row.html').read(); i = s.index('<!-- ===== toolbar'); j = s.index('<!-- ===== end toolbar')
    head, bar, s = s[:i], s[i:j], s[j:]
    name = lambda t: t.replace('4 in a Row', 'Checkers').replace('fourInARow', 'checkers').replace('Nov 26, 2026', 'Dec 20, 2026')
    head, s = name(head), name(s)
    a = head.index('  /* trays: tools never faded'); b = head.index('  /* the guide: one short line')
    head = head[:a] + """  /* pieces: the ones you can move glow (made from the piece's own picture); a faint copy waits where a piece can go */
  .ck { pointer-events: none; }
  .ck image { transition: filter .2s; }
  .ck.can image { filter: drop-shadow(0 0 3px #ffe970) drop-shadow(0 0 3px #ffe970) drop-shadow(0 0 7px #ffe970); }
  .ck.crown image { animation: crown .6s cubic-bezier(.3, 1.6, .5, 1); transform-box: fill-box; transform-origin: center; }
  @keyframes crown { 0% { transform: scale(1); } 40% { transform: scale(1.3); } 100% { transform: scale(1); } }
  .ghost { opacity: .5; pointer-events: none; filter: drop-shadow(0 0 4px #ffe970) drop-shadow(0 0 6px #ffe970); animation: ghost .8s ease-in-out infinite alternate; }
  @keyframes ghost { from { opacity: .35; } to { opacity: .6; } }
  #room { cursor: pointer; }
  @media (prefers-reduced-motion: reduce) { .ghost, .ck.crown image { animation: none; } }
""" + head[b:]
    head = sub(head, '</style>\n</head>', """  /* the directions shrink with the board, so on a phone they stay under it and never cover a piece or your goal (Mac, Dec 20, 2026) */
  .play { container-type: inline-size; }
  .guide { bottom: .6cqw; padding: .7cqw 2cqw; font-size: clamp(9px, 2cqw, 22px); border-radius: 1.6cqw; }
</style>\n</head>""")
    s = sub(s, 'Get 4 in a row!', 'Play checkers!')
    s = sub(s, 'Drag your red pieces into the board. Get 4 in a row before the computer does.', 'You are red. Jump over a black piece to take it. Take them all to win!')
    s = sub(s, "trays.you.classList.remove('on'); arrow.style.display = 'none';\n", 'glow();   // nothing glows until you press Let\'s play\n')
    s = head + bar + s
i = s.index('const ART = {'); j = s.index('};\n', i) + 3; s = s[:i] + art + s[j:]
i = s.index(GAME); j = s.index(END, i); s = s[:i] + open('checkers/game.js').read() + s[j:]
open(OUT, 'w').write(s); print('made', OUT, len(s) // 1000, 'KB')
