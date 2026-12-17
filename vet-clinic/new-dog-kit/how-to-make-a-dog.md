# Making a new dog for the Vet Clinic

Pictures in this folder to upload to Gemini:
- `1-style-boutique.jpg`: the art style
- `2-pose-sit.jpg`, `3-pose-eat.jpg`, `4-pose-bath.jpg`, `5-pose-done.jpg`: Ralphie's four poses (poses only)
- plus one real photo of the new breed you find yourself (save it as the dog's breed picture)

**Ralphie's pose pictures show only the pose, never the body.** Every prompt has a body line that says what makes the breed look like itself, so each dog keeps its own legs, ears, tail and fur.

**New Gemini chat for each dog. All four poses in that same chat.** Fill in the [brackets] first, or send Claude the breed photo and it will fill in the colors and markings with hex codes.

## Prompt 1: sitting (main picture)
Upload in this order: `1-style-boutique.jpg`, `2-pose-sit.jpg`, the breed photo.

```
Image 1 is the art style. Image 2 shows the pose and size. Image 3 is the breed.
Image 2 is a dachshund: only use it for which way the dog faces, where it sits on the picture, how much of the picture it fills, and the plain green collar. Do not copy its short legs, long body, ears or tail. Use image 3 for the breed's body shape, leg length, ears, tail, fur and colors. Do not copy any outlines, words or background from images 2 or 3.

Draw one cute [breed], sitting and facing forward like the dog in image 2, filling the picture about as much. It must clearly look like a [breed], not a dachshund. It should look made by the same artist on the same day as image 1.

Style: no dark outlines; edges are one soft color meeting another. Soft, rounded, puffy shapes like soft clay. Flat matte colors, bright but soft, never faded, with gentle soft shading. The same low level of detail as image 1.

The dog:
- body: [what makes this breed look like itself: leg length, body shape, ears, tail, fur length and texture]
- colors: [main color] about #XXXXXX and [second color] about #XXXXXX, warm, never blue or gray
- markings: [where each color goes, one short list]
- eyes: small, solid, very dark brown round eyes, each with one tiny white shine dot; no colored iris, no gray rim, no second shine; cheerful, not sad
- face: round soft head, small nose, little closed smile
- a plain collar in bright pure green (#00C853), a simple band all the way around the neck with nothing on it: no tag, no buckle, no pattern; that green is used nowhere else

Square picture, the whole dog in the picture, nothing cut off. Plain white background, no ground, no shadow. Crisp clean edges. No words, letters, numbers or logos. Do not draw a bowl, food, treats, toys, a tub, bubbles or people.
```

## Prompts 2 to 4 (same chat, one at a time)
Upload the pose picture with each one. Copy the colors, markings and eyes lines from Prompt 1 word for word.

**Eating** (upload `3-pose-eat.jpg`):
```
Image 1 is a dachshund and shows the pose only; do not copy its short legs, long body, ears or tail. Draw the same dog, same size, standing in a side view like image 1, head down to bowl height as if eating from a bowl on the floor.
Keep exactly the same:
- body: [same line as Prompt 1]
- colors: [same line as Prompt 1]
- markings: [same line as Prompt 1]
- eyes: [same line as Prompt 1]
- the plain bright green collar, a clear band all the way around the neck, no tag
Do not draw the bowl, food or anything else. Crisp clean edges. Plain white background, no shadow. Square picture, nothing cut off.
```

**Bath** (upload `4-pose-bath.jpg`):
```
Image 1 is a dachshund and shows the pose only; do not copy its short legs, long body, ears or tail. Draw the same dog, same picture size, sitting and facing forward exactly like the first sitting picture, with its paws in the same place. Eyes closed in a happy smile. Fur smooth, a little flatter and shinier, with two or three small wet tufts on the head and a few small water drops around it.
Keep exactly the same:
- body: [same line as Prompt 1]
- colors: [same line as Prompt 1]
- markings: [same line as Prompt 1]
- the plain bright green collar, a clear band all the way around the neck, no tag
Do not draw a tub, bubbles, soap or a towel. Crisp clean edges. Plain white background, no shadow.
```

**All done** (upload `5-pose-done.jpg`):
```
Image 1 is a dachshund and shows the pose only; do not copy its short legs, long body, ears or tail. Draw the same dog, same picture size, sitting and facing forward exactly like the first sitting picture, with its paws in the same place. Clean and fluffy, with a big open happy smile and a little pink tongue showing.
Keep exactly the same:
- body: [same line as Prompt 1]
- colors: [same line as Prompt 1]
- markings: [same line as Prompt 1]
- eyes: [same line as Prompt 1]
- the plain bright green collar, a clear band all the way around the neck, no tag
Crisp clean edges. Plain white background, no shadow.
```

## Then bring to Claude
The four pictures, plus for the dog's card: its name, boy or girl, breed, one thing it loves, its weight in pounds (the game still uses the weight for the scale and how much food; it just isn't on the card), and the collar color you want. Claude reviews first, then adds only what you pick.
