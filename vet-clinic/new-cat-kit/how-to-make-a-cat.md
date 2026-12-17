# Making a new cat for the Vet Clinic

Pictures in this folder to upload to Gemini:
- `1-style-boutique.jpg`: the art style
- `2-pose-sit.jpg`, `3-pose-eat.jpg`, `4-pose-groom.jpg`, `5-pose-done.jpg`: where the cat sits on the picture and how much of it it fills (they show Luna, the first cat)
- plus one real photo of the cat's breed or look that you find yourself (save it as the cat's breed picture)

**The pose pictures are only for the pose and size, never the body.** Every prompt has a body line, so each cat keeps its own ears, tail, fur and face.

**Every cat is the same size in the game** (cats aren't weighed), so every cat should fill the picture about the same amount.

**Always download each picture from Gemini (tap it, then the download button). Screenshots bring in Gemini's buttons and words.**

**New Gemini chat for each cat. All five poses in that same chat.** Fill in the [brackets] first, or send Claude the breed photo and it will fill in the colors and markings with hex codes.

## Prompt 1: sitting (main picture)
Upload in this order: `1-style-boutique.jpg`, `2-pose-sit.jpg`, the breed photo.

```
Image 1 is the art style. Image 2 shows the pose and size. Image 3 is the breed.
Image 2 is another cat (Luna): only use it for which way the cat faces, where it sits on the picture, how much of the picture it fills, and the plain green collar. Do not copy her colors, stripes, face or markings. Use image 3 for the cat's body, ears, tail, fur and colors. Do not copy any outlines, words or background from images 2 or 3.

Draw one cute [breed or look] cat, sitting upright and facing forward like the cat in image 2, front paws together in front, tail curled around beside the paws, filling the picture about as much. It must clearly look like a cat. It should look made by the same artist on the same day as image 1.

Style: no dark outlines; edges are one soft color meeting another. Soft, rounded, puffy shapes like soft clay. Flat matte colors, bright but soft, never faded, with gentle soft shading. The same low level of detail as image 1.

The cat:
- body: [what makes this cat look like itself: fur length and texture, ear size and shape, tail shape, face shape]
- colors: [main color] about #XXXXXX and [second color] about #XXXXXX, warm, never blue or gray; any stripes or dark patches are a soft warm medium brown (about #8A5A3B), never near-black
- markings: [where each color goes, one short list]
- eyes: small, solid, very dark brown round eyes, each with one tiny white shine dot; no colored iris, no gray rim, no second shine; cheerful, not sad
- face: round soft cat face, pointed ears, a small pink triangle nose, a little closed smile; no whiskers
- a plain collar in bright pure green (#00C853), a simple band all the way around the neck with nothing on it: no tag, no buckle, no bell, no pattern; that green is used nowhere else

Square picture, the whole cat in the picture, nothing cut off. Plain white background, no ground, no shadow. Crisp clean edges. No words, letters, numbers or logos. Do not draw a bowl, food, toys, a feather, a brush, people or other animals.
```

## Prompts 2 to 5 (same chat, one at a time)
Upload the pose picture named with each one. Copy the body, colors, markings and eyes lines from Prompt 1 word for word.

**Eating** (upload `3-pose-eat.jpg`):
```
Image 1 is another cat (Luna) and shows the pose only; do not copy her colors, stripes, face or markings. Draw the same cat, same size, crouched low in a side view like image 1, head down to bowl height as if eating from a bowl on the floor, tail out behind.
Keep exactly the same:
- body: [same line as Prompt 1]
- colors: [same line as Prompt 1]
- markings: [same line as Prompt 1]
- eyes: [same line as Prompt 1]
- the plain bright green collar, a clear band all the way around the neck, no tag
Do not draw the bowl, food or anything else. No whiskers. Crisp clean edges. Plain white background, no shadow. Square picture, nothing cut off.
```

**Groom** (upload `4-pose-groom.jpg`):
```
Image 1 is another cat (Luna) and shows the pose only; do not copy her colors, stripes, face or markings. Draw the same cat, same picture size, sitting and facing forward exactly like the first sitting picture, with its paws in the same place. Eyes closed in a happy, content smile, as if just brushed. Fur extra fluffy, soft and shiny.
Keep exactly the same:
- body: [same line as Prompt 1]
- colors: [same line as Prompt 1]
- markings: [same line as Prompt 1]
- the plain bright green collar, a clear band all the way around the neck, no tag
Do not draw a brush, clippers or anything else. No whiskers. Crisp clean edges. Plain white background, no shadow.
```

**Play** (upload the cat's own **sitting picture** from Prompt 1, downloaded):
```
Image 1 is this same cat sitting. Draw the same cat, same size and same place on the picture as image 1, sitting and facing straight forward, playing: ONE front paw reaching up high above its head as if batting at a toy, and the OTHER front paw resting on the ground between its back feet. Looking up with a big happy open smile. Back feet and tail in the same place as image 1.
The cat has exactly four legs: two front legs and two back legs. Only one front leg is raised. Draw nothing that could look like an extra arm or leg; the stripes on the body stay flat on the side of the body.
Keep exactly the same:
- body: [same line as Prompt 1]
- colors: [same line as Prompt 1]
- markings: [same line as Prompt 1]
- eyes: [same line as Prompt 1]
- the plain bright green collar, a clear band all the way around the neck, no tag
Do not draw the toy, a feather, a wand or anything else. No whiskers. Crisp clean edges. Plain white background, no shadow. Square picture, nothing cut off, the raised paw too.
```
If the play picture still has an extra leg, start a **new chat**: upload `1-style-boutique.jpg` and the cat's sitting picture, say "Image 1 is the art style. Image 2 is the cat to draw: copy it exactly.", then paste the play prompt above. Asking for fixes in the same chat tends to keep the mistake.

**All done** (upload `5-pose-done.jpg`):
```
Image 1 is another cat (Luna) and shows the pose only; do not copy her colors, stripes, face or markings. Draw the same cat, same picture size, sitting and facing forward exactly like the first sitting picture, with its paws in the same place. Clean and fluffy, with a big open happy smile and a little pink tongue showing.
Keep exactly the same:
- body: [same line as Prompt 1]
- colors: [same line as Prompt 1]
- markings: [same line as Prompt 1]
- eyes: [same line as Prompt 1]
- the plain bright green collar, a clear band all the way around the neck, no tag
No whiskers. Crisp clean edges. Plain white background, no shadow.
```

## Then bring to Claude
The five pictures (downloaded), plus the cat's name and boy or girl. Claude picks the collar color and one thing it loves if you don't, and makes any fixes the pictures need for the game (for example softening stripes that are too dark). No weight: cats aren't weighed. Claude reviews first, then adds only what you pick.

## For Claude: adding a cat
- Cut out each pose and size it like the dogs: sit 443 x 560, eat 647 x 440 (flipped to face left), groom 464 x 580, play 464 x 580, done 452 x 560. Save as `vet-clinic/art/<id>-<pose>.webp`.
- `pet_art.py`: add the cat with poses `sit, eat, groom, play, done` and front `["sit", "groom", "play", "done"]`, then `python3 vet-clinic/pet_art.py <id>`.
- `build.py`: add `<id>Sit, <id>Eat, <id>Groom, <id>Play, <id>Done` to ART.
- `game-parts.txt`: add a line to `PETS.cat`: `{ id, name, art: '<id>Sit', eat: '<id>Eat', bath: '<id>Groom', play: '<id>Play', done: '<id>Done', boy, breed, loves, nose }` (no weight; `bath` is the groom pose). Rebuild and check the cat sits in the cat tree's bed, and its front paws line up with the two glowing nail spots.
