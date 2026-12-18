"""Basketballs in #ed802f (Mac, Dec 6, 2026): turns the orange of the basketball game's ball and of the balls in the Rec Center courts room
(rec-center-art/courts.jpg, only inside the boxes around its balls) to #ed802f, keeping each ball's own light and shade.
python3 tools/basketball_color.py [preview.png]   (then python3 tools/rec_rooms.py, tools/sharpen_pictures.py and basketball/build.py)"""
import colorsys, os, sys
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, "tools"); from basketball_color_fn import recolor
ball = Image.open('basketball/old versions/ball-before-color.webp').convert('RGBA')
recolor(ball, [(0, 0, ball.width, ball.height)], (209, 105, 76)).save('basketball/art/ball.webp', quality=92)
c = Image.open('rec-center-art/old versions/courts-before-ball-color.jpg').convert('RGB')
B = [(36, 714, 222, 852), (382, 757, 18), (340, 815, 21), (373, 989, 34), (690, 600, 790, 668), (870, 645, 1000, 740), (1090, 448, 1175, 525), (1505, 630, 1560, 675)]   # the balls (picture pixels)
recolor(c, B, (226, 100, 50)).save('rec-center-art/courts.jpg', quality=95)
if len(sys.argv) > 1:
    sh = Image.new('RGB', (1200, 400), 'white'); sh.paste(ball.resize((200, 200)), (0, 0), ball.resize((200, 200)))
    for i, b in enumerate(B): t = c.crop(b if len(b) == 4 else (b[0] - 60, b[1] - 60, b[0] + 60, b[1] + 60)); t.thumbnail((180, 180)); sh.paste(t, (220 + (i % 5) * 190, (i // 5) * 200))
    sh.save(sys.argv[1])
print('basketballs recolored')
