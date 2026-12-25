"""The cat wand for the Vet Clinic's Play step, from Mac's store picture (items/cat-feather-wand.webp, Dec 24, 2026): the stick, and the string,
bell and feathers as their own picture so they can swing. python3 vet-clinic/wand_art.py   (run from the My Game folder), then build.py."""
from PIL import Image, ImageDraw
im = Image.open('items/cat-feather-wand.webp').convert('RGBA')
m = Image.new('L', im.size, 0)
ImageDraw.Draw(m).polygon([(474, 62), (500, 62), (500, 215), (640, 330), (640, 607), (340, 607), (340, 400), (452, 225), (452, 170), (468, 100)], fill=255)   # the string, bell and feathers
clear = Image.new('RGBA', im.size, (0, 0, 0, 0))
Image.composite(im, clear, m).save('vet-clinic/art/wand-feathers.webp', 'WEBP', quality=92, method=6)
Image.composite(clear, im, m).save('vet-clinic/art/wand-stick.webp', 'WEBP', quality=92, method=6)
