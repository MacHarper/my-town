"""Mac's Block Tower and Go-Kart trophies (Dec 22, 2026) -> items/trophy-bt1, gk1, gk2.webp. python3 tools/cut_trophies_dec22.py"""
import sys; sys.path.insert(0, 'tools')
from PIL import Image
from crisp import cut_page
for i in ('bt1', 'gk1', 'gk2'):
    t = cut_page(Image.open(f'play-center-art/trophies/trophy-{i}.jpg').convert('RGB'), 1, 235, holes=14)   # white gaps (between the columns) are see-through
    t.thumbnail((480, 480), Image.LANCZOS); p = Image.new('RGBA', (t.width + 12, t.height + 12)); p.paste(t, (6, 6))
    p.save(f'items/trophy-{i}.webp', quality=92, method=6); print(i, p.size)
