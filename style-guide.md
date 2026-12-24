# My Town style guide

Claude's rules for keeping every screen of My Town looking like one game. Set Nov 19, 2026. The Dress Up doll and clothing set the look: soft, flat, friendly, with no thick outlines.

**How activities work** (dragging tools, how much rubbing finishes a step, timing, pacing, Thanks and money cards, sounds): see [activity-rules.md](activity-rules.md). The Vet Clinic is the standard for every building (Mac, Nov 25, 2026).

## The look in one line
Soft children's illustration with flat, bright colors (soft, not faded), rounded shapes, no outer outlines, and depth from soft shadows a little darker than the color they sit on. Pictures are matte, with no shine, glow or 3D look (buttons have their own thin light line: see Buttons).

## Shapes and icons (small button icons and effects only)
Items, tools, machines and scenes are always Mac's own pictures, never drawn (activity-rules.md section 10).
- Filled shapes only. No outline around the outside of anything: the edge is just the color meeting the background.
- Two tones per part: the main color, plus one soft shadow shape about 12% darker on the lower or inner side. One small lighter spot at most, for a highlight.
- Inside detail lines (seams, doors, pockets) are the part's color about 20% darker, thin, with rounded ends. Never black, gray or brown unless that is the part's color.
- Corners and ends are rounded. Icons read at 40 px and have no words.
- On colored buttons (like the tabs and dice), small icons are one color (white or the text color) so they stay easy to read.

## Colors (one small set, Nov 23, 2026)
Use only these. If a new thing needs a color, pick from this list instead of adding a new hue.
- **Ink:** plum `#4a3b5c` for all words (titles, directions, labels on light backgrounds); soft plum `#6b5a80` for less important words.
- **Surfaces:** white `#ffffff`, cream `#fffaf5`, lavender tint `#f3edf8`, pink tint `#ffe8f0`.
- **Five button colors**, each with a pressed edge about 20% darker:
  - Berry pink `#e0457b` / `#b8336a`: going back to town, the Boutique.
  - Leaf green `#5fae7a` / `#468a5e`: go, done, success, and the Vet Clinic.
  - Sky blue `#4a9be0` / `#3479b8`: undo, next page, water, a boy.
  - Sunny yellow `#ffc94d` / `#d9a531`: the dice, stars and sparkles (icons on yellow are plum or white).
  - Charcoal gray `#5f5a6b` / `#46424f`: clear, close, back inside a panel.
- **Purple `#7b5cd6`** is only for the chosen tab in Dress Up (not for buttons).
- **Town map** (Mac, Dec 18, 2026): a building's name sign is a pill in the building's own button color (the Hair Salon's is its building's purple `#9a48b0`, edge `#77348a`) with a darker bottom edge, a light top line and white words, always drawn on top of everything. Sidewalks come in two kinds only: a straight slanted one from the door (the Restaurant) or a driveway that sweeps to the ring's corner (the Waste Center). The School's starts at the end of its own walkway, goes under the bus and down to the ring's rounded corner. Cars follow a planned pattern and never stop (tools/car_pattern.js). Toolbar buttons match the name signs: flat color, a faint light line along the top (`--shine`) and a solid darker bottom edge, no slanted glare and no blurry shadow (Mac, Dec 18, 2026).
- **Building colors** stay the same everywhere (map, room walls, buttons): Hair Salon pink, Department Store coral, cream and brick red like its building outside (`#c85c50`, edge `#a24539`); its room has coral side walls, a cream back wall, soft green alcoves like the building's bushes, and brick red signs (tools/dept_warm.py; Mac, Dec 16, 2026), Vet Clinic mint walls with a green roof. A building's own color is used only for its buttons and title; a button that goes to a building wears that building's own color and logo (activity-rules.md section 11, Mac, Nov 29, 2026). The Boutique building was replaced by the Hair Salon (Nov 25, 2026); "the Boutique look" still means its picture style.
- **Cars and other moving things** use the five button colors plus cream and light sky `#a9d3f5`, never neon.
- **Greens (Nov 23, 2026): three, all taken from the Vet Clinic's own pictures.** Light mint `#bae5ca` (the wall; its pale version `#e5f4ea` for big card backgrounds), soft leaf `#5fae7a` with pressed edge `#468a5e` (every green button, arrow, border and title), and forest `#3e6e4b` (green words). No other greens in buttons, words or backgrounds. Clothing and pictures keep their own colors. Words that are not current or not important use soft plum, not gray-green.
- **Highlights:** yellow ring `#ffe970` (a bit more yellow than the old `#fff6b0`, with a 10% thicker outside line, so it shows on beige and white; Mac, Dec 6, 2026). Done things never light up again.
- **The town icon** is the same picture everywhere: a pink house and a sky blue house with a yellow roof (no green), straight on colored buttons with a soft shadow (no white badge, no sticker edge; Mac, Dec 7, 2026).

## Words
- Easy words for Pre-K to 3rd grade, as few as possible: the checklist and highlights already say what to do.
- Periods, not exclamation points. Save "!" for celebrations ("Just right!", "Great job!", "All done!").
- Tasks are actions: Pick a pet, Weigh, Food, Bath, Treat (never a result like "16 lb").
- **Three kinds of text look different:**
  - Labels (names of places, like Dogs or Food): small white pill with a dark purple `#4a3b5c` edge, dark purple words (see Formatting standard).
  - Directions (what to do next): a soft cream bubble with no edge, a soft shadow, and plum words.
  - Buttons: a solid color with white words and a pressed edge (see Buttons).

## Formatting standard (Mac, Nov 26, 2026)
One look for these pieces in every game. The Vet Clinic and the Hair Salon are the examples; copy them exactly.
- **Words in pop-up cards:** the small top line (WELCOME TO THE, MEET A) or name pill, the title and the buttons are bold. Sentences that explain are not bold: dark `#2b2340`, 16-21 px, line height 1.45 (the Hair Salon welcome card, the Veterinarian card). Leave 16 px between the title, the words and the button (a little more above the button). Direction lines (the guide at the bottom, the bath's step line, toasts) stay bold.
- **Drag objects (tools):** shown at full color, never faded, sitting on the cream tool area `#fffaf6`. The tool you can use now has a soft rounded-rectangle highlight around it (the Vet bath's soap, the salon's brush).
- **Labels on things in a room:** white pill, dark purple `#4a3b5c` outline about 4 px, bold dark purple words (the Vet Clinic's "Water" label).
- **Standing directions** (what to do now): one white-cream box `#fffaf5`, bold dark purple words, rounded corners, **centered at the bottom** of the screen (the Vet Clinic's "Drag the water bowl to the sink.").
  - **Side-box layouts** (a stage on the left and a white side box on the right, like the Hair Salon): the directions line goes **inside the side box**, at its bottom, as a soft lavender pill (`#f3edf8`, no shadow, bold plum words), not at the bottom of the screen, because the box isn't centered (Mac, Nov 26, 2026). Leave out directions that only say to tap what's plainly there (no "Tap a color." or "Tap a style to try it on."). The side box's top lines up with the stage box's top.
- **Buildings:** every building screen has the full-width task bar (logo badge, name, divider, step pills), like the Vet Clinic.
- **Pop-out tasks** (the bath): title centered at the top, no close button (Mac, Dec 6, 2026), step pills starting at the left, tools in a column on the left, the pet or person in the middle, the directions line centered at the bottom.
- **Payment and closing:** the Vet Clinic thanks card: career doll on the left, career-name pill, "Thanks for your help!", the money, then the help-more button and pink "Back to town".
- **Career cards** (Mac, Nov 29, 2026): 15% bigger than before (up to 736 px wide, doll 345 px tall, title up to 58 px, words 24 px, button 64 px tall), with more faded purple (lavender `#f3edf8`) around the doll: 22 px padding on its sides and top. The Careers page in the toolbar shows the same dolls, names and words.
- **Thanks pop-outs:** bigger and roomier, over a clear room (activity-rules.md section 5).
- **Intro pop-ups:** with no career doll, the welcome card (building logo on lavender on the left, "WELCOME TO THE", the building name in its color, a short line, one button). When a career card exists it replaces the intro and looks like the Vet Clinic's "MEET A Veterinarian" card.
- **Highlights:** every highlight uses the same line width and the same yellow as the salon chair's glow (thin `#ffe970` line, 10% thicker since Dec 6, 2026 with a faint fill), following the object's outline in rooms.
- **First tap in a building:** the guide line with the yellow block arrow under it, pointing at the thing to tap (the salon's "Tap the chair for a new hairstyle.").
- **Showing how to move:** the white glove finger with a dark outline (`tools/swipe_hint.js`) that moves the way the player should (activity-rules.md section 6; Mac, Dec 6, 2026). It is the only guiding hand in every game (`tbGuide`; Mac, Dec 16, 2026).

## Arrows (Nov 25, 2026; updated Mac, Nov 29, 2026)
- Every arrow has depth, like the town's pick arrow: a thick rounded block arrow in one color, a copy about 20% darker just under it (7 units lower), and one small light streak on top. No flat line arrows.
- **Every arrow is the task bar's sunny yellow** `#ffc94d`, its darker copy `#d9a531`, the streak `#fff1c2` (Mac, Nov 29, 2026). In town rooms it is `ARROW_SVG` in index.html.
- **10% bigger** than before, then **5% bigger again** (Mac, Dec 1, 2026): town rooms scale .693, the Vet Clinic 1.155, the tutorial pointer 111 x 123 px, the puzzles 1.407, Crane Game 1.26, Four in a Row 1.428.
- **Centered over what it points at**, and high enough that at the very bottom of its bounce its tip is still clear of any label, tool name tag or glow (at least about 12 units). Never let a bouncing arrow touch or cover a label or highlight.
- An arrow can point any way (the tutorial's arrow from its card to the Department Store); it always bounces toward the thing and stops short of it.
- An arrow that points at something outside a card (like the toolbar) sits outside the card, right next to the thing, and bobs toward it.

## Pop-up messages (Nov 25, 2026)
- One look everywhere (the Vet Clinic's "Your backpack is empty" box): a white box at the top center, dark words `#2b2340`, bold Verdana, 14 px corners, soft shadow, no border. Long messages wrap.
- Words in a box (directions, messages, bubbles) have the same white space on the left and right: 1.3 letter heights, never under 14 px, and the speaker button counts as part of the words (Mac, Dec 24, 2026; activity-rules.md section 6).
- Players are learning to read: a message stays up at least 4.5 seconds, longer for long messages (`tbReadMs` in the toolbar: 1.8 s plus 0.09 s per letter). Never a quick flash. It sits just under the task bar, never over it.

## Dragging (Nov 23, 2026)
- Close enough counts: a drop works within about 45 room units of the target (more room below for things that sit on the floor).
- Things snap into place and the action starts as soon as they get there, without letting go (the water bowl filling at the sink is the model).
- A wrong drop slides back home. Never stop the player in the middle of a drag: a drag ends only when they let go (activity-rules.md section 4).

## Buttons (raised pop-outs)
- Crisp and flat like the town buildings (Mac, Dec 15, 2026), never puffy or clay: solid color, a thin light top edge like the roof trim, a thin darker bottom (`--b3d`) and slightly rounded 10 px corners (`--br`), no border line. Both are set once in tools/toolbar.html. Every button in every game uses this style (Dress Up's trash and All Done are the model).
- Raised: a solid bottom edge in the darker shade (`--b3d`) and one faint light line along the top (`--shine`; Mac, Dec 18, 2026; activity-rules.md section 11). Buttons in pop-ups also have a soft drop shadow `0 8px 18px rgba(74, 59, 92, .15)`; toolbar, top bar and town map buttons have no blurry shadow.
- Press: moves down 3 to 4 px and the edge shrinks to 1 px.
- Hover or focus: the icon lifts 2 to 3 px and tilts a little.
- At least 44 px tall and wide (48 or more for main buttons). Icons first; a word under an icon is fine for tabs.
- Off or not ready yet: faded to 35% with no edge, or a small lock badge.

## Panels and bars
- White or cream, 22 to 26 px corners, no border line, with a soft shadow `0 10px 30px rgba(120, 60, 120, .15)` and a faint lavender rim `0 0 0 2px #f3edf8`.
- Pop-ups grow from the button that opened them (a scale bounce). Toolbar pop-ups (backpack, Careers, Settings) close by tapping anywhere else; a task pop-up has no close and stays until its job is done (activity-rules.md section 1).
- **Settings** (Mac, Dec 16, 2026): the gear is not in the toolbar. It is its own button just left of the full screen button (top right), same size, white with the pink picture. Keep 118 px free at the top right on every screen.
- Task bars (Mac, Nov 25, 2026): always stretch all the way across the top, edge to edge, even with only a few steps. Never centered. Logo, name and divider sit at the left and the steps follow from the left; any space left over stays on the right. The Vet Clinic game after you pick a pet is the example. Back to town is at the far left of the toolbar at the bottom (Mac, Dec 3, 2026), not in the task bar. A town room with a task bar uses the same frame, size and spot as its game screen, so nothing moves when you go in. Every building's room has a task bar with its logo and name (Mac, Nov 26, 2026); see activity-rules.md, Opening a building.

## Motion
- Feedback is quick (0.2 to 0.6 s): a bounce in (`cubic-bezier(.3, 1.5, .5, 1)`), a squash when landing, a wiggle for "not yet", and sparkles in pink, purple, green, blue and yellow.
- Steady motion is gentle and in the scene, not on the buttons: cars, clouds, the fountain, swaying trees, sparkles on what you can tap.
- Characters in boxes stay still. Only the moment something new arrives gets motion (the sticker stamp).
- Always respect reduced motion.

## Screens
- The town map fills the whole screen, with no title bar or instruction text. Rooms and games sit in a frame between the task bar on top and the toolbar at the bottom.
- The toolbar is one bar across the whole bottom of every screen (Mac, Dec 3, 2026); frames stop above it so it never covers anything.
- Back to town sits at the toolbar's far left: the arrow, the town icon and the words "Back to town", and it always goes to the town map. On small screens only the arrow and icon show. Game end cards say Back to the building (Back to Arcade).
- Text is Verdana, bold for buttons, and kept to a minimum: icons first, for emerging readers.
- Pictures from Gemini: match the Boutique building (Mac, Nov 22, 2026): no dark outlines, soft clay-like rounded shapes, a thick soft roof, low detail. Check every new picture with the town-style-check skill before adding it. Everything Claude draws on top follows this guide.

## Sounds
Short Web Audio tones: rising notes for good things, two falling soft notes for "not yet".
