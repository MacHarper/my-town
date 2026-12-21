"""Mac's 4 in a Row trophy (Dec 21, 2026) -> items/trophy-fr1.webp. python3 tools/cut_trophy_fr1.py"""
import sys; sys.path.insert(0, 'tools')
from PIL import Image
from crisp import cut_page
t = cut_page(Image.open('play-center-art/trophies/trophy-fr1.jpg').convert('RGB'), 1, 235, holes=14)   # the board's empty holes are see-through
t.thumbnail((480, 480), Image.LANCZOS); p = Image.new('RGBA', (t.width + 12, t.height + 12)); p.paste(t, (6, 6))
p.save('items/trophy-fr1.webp', quality=92, method=6); print(p.size)
