# My Town activity rules

The Vet Clinic is the standard (Mac, Nov 25, 2026). Every activity in every building (Hair Salon, Department Store, new buildings) works the same way, with the same timing, so brushing, washing or drying feels the same everywhere. These numbers are read from `vet-clinic/vet-clinic.html`; when you build or change an activity, copy them. Looks (colors, buttons, panels, arrows, pop-up messages) are in [style-guide.md](style-guide.md).

## Where to find things
- 1: Screen layout
- 2: Tools: drag them in to use them
- 3: How much rubbing finishes a step
- 4: Pacing between steps
- 5: Thanks card and money
- 6: Messages and words
- 7: Sounds
- 8: Glows in the room
- 9: Opening a building (also the task bar, steps and careers)
- 10: Things in rooms look real (also pictures, glows, food, My Closet, backpack, buying, trash)
- 11: Buttons
- 12: Scoreboards
- 13: Health
- 14: Opening tutorial
- 15: My money
- 16: Music Room instruments
- 17: Arrow keys and arcade machines
- 18: Trophies

New rules go under the heading they belong to. Section numbers never change, because the tools and notes point to them. When a new rule replaces an old one, fix the old line in the same edit.

## 1. Screen layout
- **Task bar on top**, full width, edge to edge: logo badge, place name, a thin divider, then the step pills joined by dotted trails. Done steps are white with a green check. The current step is a sunny yellow pill (`#ffc94d`, darker edge `0 4px 0 #d9a531`), bigger than the rest, and tapping it starts it. Later steps are pale lavender (`#f3edf8`). A new current step pops in with `popSoft .45s`.
- **Directions always sit at the bottom center of the screen** (Mac, Nov 29, 2026; the only exception is a side-box layout like the Hair Salon, style-guide.md), in every room and game, never beside or on top of the tools or things to use (that clutters them). An arrow may still point at the thing to use.
- **The toolbar is one bar across the bottom** (Mac, Dec 3, 2026): Back to town sits at its far left (it always says Back to town and always goes to the town map; only the logo goes back to the building's first room), so no row above the game; the buttons go in this order: trash, health, money, trophies, careers, backpack, doll (Mac, Dec 16, 2026); the game frame fills the space between the task bar and the toolbar. Pop-up words from the top sit just under the task bar, never over it, and words at the bottom are never covered by the toolbar.
- **Frames stop above the toolbar** (Mac, Dec 1, 2026, from the iPad check): the room or game frame ends above the toolbar and its doll button, so the toolbar never covers the room, its directions or a pop-up. `tbRoom` and `tbW` in each game's frame fit do this (phones on their side keep the full size).
- **One guide line** says what to do next. In a room it sits at the bottom center (white-cream box, bold, 18 px corners). In a pop-up, the pop-up's own line replaces it, so words never show in two places. Tapping the wrong thing bounces the guide line (`nudge .45s`, scale 1.12) instead of showing a second message.
- **Activity pop-up** (the bath): title at the top, then a row of step pills that starts at the left, then the stage, then the words line at the bottom. **No close (X) button on a task pop-up** (Mac, Nov and Dec 6, 2026): once a job starts it is finished, not closed; only Back to town or the building's logo leaves it (the Vet Clinic, the x-ray, the operating room and radiology).
- **The thing you care for sits in the middle of the stage. The tools sit outside it, in a tool area** (the bath's column on the left, or the panel beside the frame). A tool never starts on top of the pet, doll or hair.

## 2. Tools: drag them in to use them
- Only the tool for the current step can be picked up. It wears a glow ring, and the other tools have none.
- Glow ring: a rounded box or circle, fill `rgba(255,233,112,.18)`, stroke `#ffe970`, 13 to 15.4 thick (Dec 6, 2026: a bit more yellow, 10% thicker), 40-unit corners. It shows fully on the current tool, at 75% on hover, and goes away (0) while the tool is held.
- Tools are never faded (Mac, Nov 26, 2026). Tools already used simply have no highlight and can't be picked up.
- Press on the tool and drag it into the frame. It is carried over the pet (drawn on top) and it is the tool that does the work: wherever it passes, that part gets done. A mouse or finger alone never rubs.
- Let go anywhere and the tool goes straight back to its place in the tool area. The shower goes back on its hook.
- The shower sprays down and to the left of its head. Water lands 120 units below-left of the head (direction -0.6, 0.8) and reaches 70 units.
- A brush turns its bristles toward the pet while you move it.
- Close enough counts: a drop works within about 45 units of the target. Never stop the player partway through a drag.

### Tools work the same everywhere (Mac, Nov 26, 2026; the Vet Clinic's cat and dog food are the model)
- **Labeled:** every tool wears a name tag above its place: a pill in the tool's own color with its name in white ("1 cup", "½ cup", "Tbsp", "tsp", "Whisk", "Oven mitt"). The recipe or list shows each amount in the same color as its tool. Things that are hard to tell apart (flour, sugar, milk) wear a label: white pill, dark edge, dark bold word, like the Vet Clinic's "Food".
- **Only what's needed:** only the tools this job uses are out; a tool for a later step comes out when that step starts. The same goes for anything else on screen: no card or reminder stays up once it isn't needed (the oven number shows only in the dial pop-up) (Mac, Nov 26).
- **Name tags side by side:** a row of tools has its name tags at one height, side by side, never overlapping or staggered. Spread the tools (and widen their area) so each tag sits centered above its own tool (Mac, Nov 26).
- **It stays in your hand:** a tool never snaps back while you hold it, after filling or after pouring. Only letting go sends it back to its place.
- **Filling:** a cup or spoon fills as soon as it touches what it's filling (a jar's lid opens and closes), while you keep holding it. The scoop sits inside the cup's opening.
- **Pouring:** when a full tool (cup, spoon, bowl) is held above what it pours into (never down on it or below its rim), it turns and pours by itself: it turns nearly upside down so its opening faces down over the target, dry food falls straight down as lots of small grains and milk or batter as one smooth stream, then it turns back upright, still in your hand. It never pours sideways or backwards, and never crosses over to the far side of what it pours into (a bowl pouring into a pan stays on its own side and tips toward it). What it pours into fills up as you go (a bowl's level rises). Batter pours as a thick stream and the pan fills where it lands: cup by cup, spot by spot, or one pool spreading across the pan, before it shows the full pan (Mac, Nov 26). The full method is in the game-design skill, Pouring.
- **Stirring:** pick up the whisk or spoon and it flips over, tip down; dip it in the bowl (the tip goes into the food, behind the bowl's front) and stir. Like the cat food: every bit of stirring counts (about 4 times round) and it finishes by itself. No line may show across the bowl where the front is drawn over the whisk. Once it is in the bowl it stays down in the food wherever you move (like the cat food spoon), so you stir round and round; it leans toward the side it is on.
- **Everything turns naturally:** pouring batter into a pan, food into a bowl, anything poured tips and pours; nothing just disappears into something else.
- **Pouring into a pan** happens in the counter close-up pop-up, like Mix; food set down in a room sits on the surface (its bottom on the counter or shelf top, never over the front edge).
- **The oven** opens when you bring the pan or the oven mitt to it and closes after. The pan slides onto the rack (seen from the side). When it's baked, the oven mitt comes out (not before): bring it to the oven, it takes hold of the pan, and you carry the pan out; let go and it snaps onto the counter (Mac, Nov 26).
- **Numbers to pick** (an oven temperature): once the pan is in, the oven dial opens big in a pop-up by itself with an up and a down arrow; tap the arrows until the number matches the recipe, then it closes by itself (Mac, Nov 26).

## 3. How much rubbing finishes a step
- The thing being cared for is split into a **7 × 8 grid of cells** over its picture. A cell counts only where the picture is solid (alpha over 200). In the tub, only the top 75% counts, because the bottom is behind the tub.
- A hand tool (soap, towel, brush) finishes the cells within **46 units** of the pointer. That's about one cell width, since the pet is about 300 units wide. The shower reaches **70 units**.
- **A step is done at 40% of the cells** (`RUB_DONE = .4`) **and at least 2 seconds of use** (Mac, Dec 1, 2026; was 70% and 3 s, which forced you to keep going). It never stops you: you keep going until you let go, and then the step counts as done. If you let go before 2 seconds with the step looking done, it finishes when the 2 seconds are up. Snipping nails is done with every glowing spot, or half of them after 2 seconds. Each step starts over with fresh cells.
- What you see while rubbing:
  - Soap leaves a little cluster of uneven white bubbles on each cell, and the stinky lines fade as you go.
  - Rinsing fades each cell's bubbles out over 0.4 s.
  - The towel leaves a green puff (`#bae5ca`) and the brush a yellow puff (`#fff6b0`). Each puff floats up and fades in 0.5 s.
- What happens when a step is done:
  - After rinsing, the pet shows its wet picture. After drying, it's back to normal.
- **Steps match what you see** (Mac, Nov 26, 2026, Hair Salon wash): soap keeps adding bubbles while you rub; rinsing is done when no bubbles are left or 40% is rinsed (the last bubbles then wash away); the towel keeps leaving puffs and the wet look fades as you dry (dry at 40%). At least 2 seconds (Dec 1, 2026).

## 4. Pacing between steps
- **Keep going or move on, your choice** (Mac, Nov 29 and Dec 1, 2026). When a step is done you are never moved on: the tool stays lit and still works, and the words say to pick up the next tool. You may also pick up the next tool once you have used the current one for 2 seconds; that counts the step as done. **The last step** (drying hair at the salon, the dog's brush, the cat's nails, the last topping, the tape) **has no Done button**: once it is done (2 seconds and looks done), it finishes by itself about 0.7 s after you let go of the tool. Picking the tool back up in that moment keeps going.
- **No step moves on by itself.** When a step is done, the next step's pill blinks (`blink 1.1s`: opacity 1 to .4 and back), and the next tool's ring lights up. The player keeps rubbing as long as they like, then picks up the next tool (or taps the blinking pill) to move on.
- **Interactions never force you to stop or keep going** (Mac, Nov 26 and Dec 1, 2026). Every step lasts at least 2 seconds and keeps going while you hold the tool; it ends when you let go.
- **All done in the pop-up:** every pill is checked and the words say "[Name] is all clean.". The pet shows its happy picture and one burst of 8 yellow stars (`#ffd34d`) flies out once over 0.8 s. **1.6 s later** the pop-up closes.
- Moving the pet: 0.6 s onto the scale and 0.75 s into the tub. The bath pop-up opens 1.15 s after you send the pet in. A quick tap gets a reply in 0.25 to 0.6 s. Water and food tasks finish about 2.3 s after they start.
- After the last task: 0.7 to 0.9 s, then the Thanks card.

## 5. Thanks card and money
- **This is the standard for every payout in every game (Mac, Nov 26, 2026)**: the Vet Clinic thanks card. Copy it exactly, changing only the career, its color and the "help more" words.
- The card's bottom sits just above the tallest pet's head (`#allDone`: `align-items: safe flex-end; padding-bottom: 28.4%`), the same in every game (Mac, Nov 26).
- When the job is done, one card shows the career person from the career card (in their outfit, on a lavender `#f3edf8` panel). Above the thanks, the **career name** sits in a soft pill in the career's color ("Veterinarian"). It says **"Thanks for your help!"** in big green (`#5fae7a`) letters, with a short line about what you did.
- A spinning dollar bill shows "+$10". **1.4 s** after the card opens, **6 bills** fly from it into the money button in the toolbar, **0.11 s** apart, each taking **0.76 s**, with a rising tick sound as each one lands. Then the money is added.
- Only once all the money is in do the buttons fade in (0.35 s): **a help-more button** in the career's color ("Care for another pet") and **"Back to town"** (pink `#e0457b`).
- **Bigger, roomier, over a clear room** (Mac, Nov 29, 2026): the card is up to 780 px wide with 34 px by 42 px padding, 30 px between the doll and the words, a 310 px doll with more lavender around it, and bigger words (title up to 46 px). While it is up, everything the job put on the screen goes away: charts, tool name tags, pop-outs and the direction line. Only the room, the patient or pet, and the card show. When there is no pet to show under it (the Hospital), the card sits in the middle of the room, clear of the task bar.
- Shops (the Hair Salon) take money only at their Pay step. Trying things is free.
- **A game that costs money starts with a Buy button** (Mac, Dec 4, 2026): the green Buy button with the money card picture and the price ("Buy $5"), like the Department Store's, so a child who can't read yet knows they are spending money. Never "Let's play" or "Play again" on a game that charges; the money is taken when Buy is tapped, and each new try comes back to the Buy button (the Crane Game).

## 6. Messages and words
- **Only directions a new player needs** (Mac, Nov 26, 2026). Write a direction only when someone who has never played wouldn't know what to do ("Tape the box closed."). Skip anything the screen already makes clear (glowing food and a list next to a box) and never tell the player to do what the game does for them (the list checks itself).
- **Show, don't tell** (Mac, Dec 6, 2026): players may not read yet, so a direction that a guided animation can show is shown, not written. When a game starts, a finger (white glove, dark outline: `tools/swipe_hint.js`) shows the move on the real thing (Soccer and Basketball: it presses the ball and flicks it up toward the goal or hoop, over and over, until the first flick), and the start card shows the same finger on its picture. Words stay only for what a picture can't show (5 kicks, 30 seconds, 3 points). A move done wrong brings the finger back instead of words.
- **One guided hand for everything** (Mac, Dec 16, 2026; a game rule): every guided move, in every game now and later, is the same white glove finger that presses, swipes and leaves a fading trail (`tbGuide` in tools/toolbar.html; `tools/swipe_hint.js` is the same motion in Soccer, Basketball and recycling). No glowing mitts, boxes or other hands.
- **The hand waits until a player seems unsure** (Mac, Dec 16, 2026; a game rule): where the next thing already glows, the hand shows only after at least 2 taps in the room or on the thing that get nowhere (`tbUnsure(area, hint)`), then repeats the move until the next press. Every activity registers its hints (what to drag, and where to). A pet or person is never outlined with a box.
- **Read to me** (Mac, Dec 24, 2026; a game rule): every directions line, however short ("Pick a room.", "Put soap on your hands."), every card of a tutorial, every whole sentence of 3 words or more, and all body text longer than 5 words has the speaker button: a white speaker in a yellow circle, about as tall as the words, just to the left of the first word, raised and pressing in like every button. Tap to read, tap again to stop, tap again to go on from the same word; it stays pressed in and blinks softly while it reads. It comes by itself in every game, on pages and in pictures, and reads the words showing now (the toolbar finds the words, also when they change), so never add one by hand. Not on titles, name tags or the words of a button. Directions go in the `.guide` line (in a town room: `guide: { text }`); a directions line with another name is added to `RD_DIR` in `tools/toolbar.html`. A sentence over a few lines in a picture goes in `<g data-say="the whole sentence">` so it gets one button and is read whole.
- **Space beside the words** (Mac, Dec 24, 2026; a game rule): the words and the speaker never touch or come close to the edge of their box. The same white space on the left (before the speaker) and the right (after the last word): 1.3 letter heights, never under 14 px, on phones and computers. The toolbar does this for every directions line, message and bubble, and measures the real words to size a box in a picture; never guess a box's width from the number of letters alone. A line too long for the screen wraps, never runs off it.
- **No sound words** (Mac, Nov 29, 2026): never write noises like "Gulp gulp", "Lub dub" or "Thump thump" anywhere in a game. Show it instead (a beating heart, a number going up).
- **Tools snap on** (Mac, Nov 29, 2026, Hospital): when a tool is brought onto the patient (or pet), it snaps to the right spot by itself, so you can't hold it to the wrong part.
- **No timing bars** (Mac, Dec 5, 2026): never make the player watch a bar fill to count time; that isn't fun. A tool that goes on is done when it goes on (the heart clip, the mask, the patch), or the player finishes the job with their own hands (gloves are pulled down over each hand; soap squirts onto each palm; hands are moved under the faucet to rinse). In the Hospital exam room the stethoscope slides around the chest to find the heart (it beats bigger the closer you get), the thermometer reads as soon as it goes in, and the otoscope's light is moved all around the ear (40% and 2 s, ends on let go).
- Short words, emerging readers. Use the pet's name ("Wash Bella."); Hospital patients have no name (Mac, Nov 29, 2026).
- Toast messages stay up at least 4.5 s (`tbReadMs`: 1.8 s plus 0.09 s per letter). Never a quick flash.
- "Not yet": two soft falling notes (330 then 262 Hz, sine) plus a toast that says what to do first.

## 7. Sounds
- Short Web Audio tones only.
- Good things play rising notes: give a toy C-E-G-C (523, 659, 784, 1047). Get paid uses the same rising notes, plus one high tick per bill.
- Rubbing, rinsing and drying make no sound, so the bath stays calm. Snipping nails clicks three times.
- Every sound goes through the toolbar's `tbBeep`, so the toolbar's sound setting works.

## 8. Glows in the room
- Room glows always follow each item's real outline (a traced glow picture, like the Vet Clinic sink), never a rectangle around the area (Mac, Nov 26, 2026).
- **Only highlight what you need to begin** (Mac, Nov 29, 2026): a building lights up a thing only when the player must use it to start (the Vet Clinic's crates, the Hospital's doors, the current tool). Rooms where you can pick anything (the Arcade, the Department Store) light nothing until you point at it; then only that thing glows.
- In a town room, only the things you can use right now get a glow. Things that aren't built yet (the Vet Clinic room's food, sink and tub) never light up; only the crates do. The current task's spot glows steadily. When it's time to pick a pet, a bobbing arrow points at the crates instead. While you hover one thing, only that thing lights up.
- Once a spot is done or in use, its glow goes away.

## 9. Opening a building (Mac, Nov 26, 2026)
Every building opens the same way, the Vet Clinic way:
1. The task bar is always there: full width across the top, with the building's logo, its name and the divider. **The task bar always shows the building, never the game** (Mac, Dec 4, 2026): a game inside a building (the Go-Kart Track, Crane Game, Air Hockey, the puzzles and 4 in a Row at the Arcade) shows that building's logo and name ("Arcade"), so tapping it goes back to the building's main room. The game's own name goes on its cards, not the task bar. Tapping the logo goes back to the building's first room (the room you walk into from the town), from anywhere in that building, its rooms and its games (Mac, Nov 29, 2026). **The building button always works** (Mac, Dec 16, 2026): it is never faded or blocked, not by a career card, not in the middle of a job (radiology, the x-ray, the operating room), not under any pop-up. One tap closes whatever is open and goes back to the building's main room. The toolbar does this for every game: it puts a bright copy of the button over any dim. A new pop-up only has to close itself when the logo is tapped. **The gear and full screen buttons never cover the steps** (Mac, Dec 16, 2026): when the task bar is full, those two buttons shrink first, then the steps shrink to fit.
2. The room picture sits under it in the framed game-screen layout.
3. A pop-up meets you: the career card (career doll, name and a few words), or a welcome card with the building's logo when there is no career doll yet (the Hair Salon).
4. Closing it leaves a short line and a bobbing arrow pointing at the one thing to tap, which has an outline glow.
- **The building button brings you back with no pop-up** (Mac, Dec 6, 2026): going back to the first room with the building's logo in the task bar never shows the welcome card or career card again (the Rec Center's "Welcome to the Rec Center" card shows only when you walk in from the town). The room, its line and its arrow show as usual. In town rooms the logo calls `showRoom(home, false, true)`; a game's logo sets `sessionStorage` `myTown.noCard` before it goes to `index.html#room`, and the town skips the card when it sees it. Every new game copies this.
- No loading or "getting dressed up" screen between a room and its activity.

### Task bar and steps
- **Task bar and step pills look like the Vet Clinic's** (Mac, Dec 6, 2026). Main tasks in the task bar: the building's logo and name, a divider, then pills joined by dots (`.task` + `.trail`), each with its picture in a white circle; the current one is sunny yellow, bigger and raised; done ones are white with a green check. Steps inside a job's pop-up (the bath's Soap, Rinse, Dry, Brush; the operating room's Heart clip, Mask) use the same pills a little smaller, with their pictures, side by side with no dots. Never plain word pills or a typed check mark.

### Careers
- **Careers** (Mac, Dec 18, 2026; game rules, also for every new career, outfit and room with a person in it):
  - **Names:** the **career dashboard** is the Careers pop-up from the toolbar. The **career cards** are the "Meet a ..." pop-ups in the buildings.
  - **The career dashboard is a checklist:** tapping a career there does nothing. All its names are the same size and fit on one line.
  - **Careers with a job:** the check and the outfit come only when you finish that career's own job and reach the screen where they pay you. Helping with part of it earns nothing. Seeing the career card earns nothing.
  - **Careers with no job** (Barista, Host / Hostess, Waiter / Waitress): find the person around town and tap them. That earns the check and the outfit.
  - **Only the right job counts:** the Hospital shows the Doctor's card when you walk in, but the Doctor is earned only in the exam room. Helping the surgeon in the operating room earns the Surgeon, not the Doctor. Baking earns the Baker; packing food boxes does not.
  - **What you get:** when the career is checked off, its outfit and shoes go into My Closet, with no message (only the first career has a tutorial, section 14). Never a hat, mask or gloves.
  - **Shoe names:** shoes in a color you can only get from a career are named for that career (Doctor Style Sneakers, Veterinarian Style Sneakers, Surgeon Foam Sandals, Sanitation Worker Rain Boots), so a player can put the whole outfit back together. Shoes everyone starts with keep their names.
  - **Never sold:** the Department Store never sells anything a career doll wears, in that color. The same item in other colors is fine (Style Sneakers yes, Doctor Style Sneakers no). One exception: Work Boots are sold (Mac, Dec 25, 2026). "Choose an outfit" never shows them either.
  - **New people in rooms:** Mac says when a person is in a room and whether they go on the career dashboard. Don't add one without asking.
  - **Every "Meet a ..." career is on the dashboard** (Mac, Dec 18, 2026), even when its job is not built yet: it shows unchecked (`done: /^$a/`) until you can finish its job. `tools/rules_check.py index.html` finds any that are missing.
  - **In the code** (tools/toolbar.html): each career gets a `CAREERS` line (`done` matches only its own job's pay words; `meet: 1` for no job) and a `UNIFORMS` line (its set leaves the store by itself). In dress-up.html, its special shoes get the career's name and `career: true`.

## 10. Things in rooms look real (Mac, Nov 26, 2026)
Every one of these came from Mac. Run `python3 tools/rules_check.py <game file>` before publishing any game change; it catches the ones a script can see.

### Pictures and glows
- **Never draw a picture** (Mac, Dec 15, 2026; a game rule): every item, tool, machine and scene is one of Mac's pictures. List what an activity needs before building it, and ask Mac for anything missing with a ready-to-paste Gemini prompt. Use the whole picture Mac uploads, as it is. Simple effects (water drops, stars, glows, belt lines) are still made by the game.
- **Glows go behind things in front** (Mac, Dec 7, 2026; a game rule for every room): a glow traces the real edge of the window, door or thing, never bending around furniture. Where furniture (a plant, sofa, chair, desk, water cooler) stands in front, the glow is hidden there, as if it passes behind, and picks up again where the edge shows. Rec Center: `OCCLUDE` in tools/rec_rooms.py (picked out by colors, or traced by hand); new room builders do the same.
- **Glows** are only the outline glow (the salon chair's thin line made from the thing's own picture, `glowF`; `#ffe970` with a 10% thicker outside line since Dec 6, 2026: glow pictures wear it through the `glowPlus` filter). Never draw a glow by hand: no yellow rings, rectangles or polygons over parts of a picture. A glow lines up exactly with the thing because it comes from the thing itself.
- **No faces on things** (Mac, Dec 15, 2026; a game rule): the dolls have no faces, so nothing new gets one: no eyes or smiles on worms, food, toys or tools. Say so in every Gemini prompt.
- **Heat and light stay inside their shape** (the oven's glow stays in the window glass).
- **Arrows don't touch furniture** (Mac, Dec 14, 2026): a room's arrow sits in the open wall with a little space on both sides.

### Sizes, places and moving
- **Nothing floats.** Things stand on a floor, counter or shelf with their bottom on it; a box on the floor has its shadow right under its bottom corners.
- **Real sizes.** Things next to each other keep their real sizes compared to each other (an apple is small, a cereal box is tall), and each wears a small label near it (white pill, dark edge).
- **Into a container means inside it.** Food put in a box goes down inside, behind the box's front, with only its top showing. It never sits on top of the box.
- **Sizes change smoothly** (Mac, Dec 6, 2026): a thing never jumps from small to big or big to small. When it is carried to a spot where it is drawn at another size (the heart clip onto the ear, the mask onto the face, the patch onto the heart), it shrinks or grows little by little as it gets closer, so it is already the right size when it snaps on; let go and it flies back, growing back to its own size on the way. The same goes for anything that turns.
- **Farther away is smaller.** A thing carried away from you (the box to the truck) gets smaller as it goes, and ends sitting where it belongs at the right size (inside the truck, on its floor).
- **Only the thing moves.** Never move the whole screen or a copied piece of the room picture. Don't add moves that don't fit the picture (closing a truck whose doors are open in the picture).
- **No taps that do nothing.** When a step's goal is reached it finishes by itself (the box shuts by itself when everything is in). Never ask for taps that just move a picture along.
- **Plain words for what you do:** "Tape the box closed", "Put frosting on the cake". Never "rub" unless you really rub (washing, drying).
- **A moving belt keeps moving** (Mac, Dec 16, 2026): it waits only for the first two things, to show how. Recycling you miss comes around again.

### Food and baking
- **Food is its real size next to the kitchen** (Mac, Dec 18, 2026): when it would be too small to use, move the view in on that part of the room, but not too close (the chef sees the griddle, the oven and both counters at once; Mac, Dec 18, 2026), with a crisp picture made by `tools/crisp_zooms.py`; never make the food huge. Stacked food touches, with no space between the pieces.
- **Filling:** a bowl's food reaches close to its edge; the scoop sits exactly in the cup's opening.
- **Baked food** comes out the shape of its pan (a round pan makes a round cake, not a muffin top); the plate is a little bigger than the food, and both fit the counter. Finished food stays on the counter (it is not moved onto shelves).
- **Pieces on a plate** (cupcakes, muffins) stand side by side on the plate's flat top, in rows from the back, never stacked like a tower. A whole cake shows as the whole cake as soon as it is lifted out of its pan (Mac, Nov 26).
- **Three at a time** (Mac, Dec 16, 2026): taking many things out of a pan takes a handful in one move (3 cupcakes, muffins, cookies or brownies; cinnamon rolls in 2 moves), and each handful lands as its own row or layer on the plate: cupcakes, muffins and rolls in rows, cookies and brownies stacked in layers. A topping belongs to its piece, so a piece on top covers it.
- **Toppings show up:** frosting is a color you can see on the food, piped like real icing, squirting from the bag's tip. A bowl of toppings tips over as you use it and empties as they go on.

### My Closet and the backpack
- **My Closet sits above the toolbar** (Mac, Dec 14, 2026): the whole room shows on every screen, nothing hidden behind the toolbar; the plain wall and floor go on past the picture's sides.
- **Special places in My Closet** (Mac, Dec 7, 2026): a thing with its own place instead of the shelf (a skateboard leans beside the shelf; new kinds get `spot` in the toolbar item and a place in `SPOTS` in dress-up.html) follows the shelf rules: real size, sits on the floor with a soft shadow, tap for the Backpack pop-up, drag onto the backpack. **Skateboards have three places on every closet screen** (Mac, Dec 14, 2026): beside the bookshelf, then two right of the wardrobe. The first place is always used first; after that boards move freely between the three (two swap). If the first place empties, another board moves into it. The shelf arrow's next screen has three more places. When all three are used, a new one swaps and the old one goes back into the backpack.
- **Lying down on a shelf** (Mac, Dec 16, 2026): a long thing that can't stand by itself (spoon, whisk, banana, carrot, corn, eggplant, strawberry) lies on its flattest side on the closet shelf, never on its tip. New ones get an angle in `LAY` in dress-up.html, and their `SIZE` is the height lying down.
- **A full shelf moves on by itself** (Mac, Dec 14, 2026): hold a thing from the backpack over a full closet shelf and after a moment the blue arrow presses itself and the next shelf slides in, ready to drop it.
- **Vehicles in My Closet** (Mac, Dec 14, 2026): a wagon, bike, go kart or bumper car never goes in the backpack; once bought it stands in the closet by itself, each in its one place (`RIDES` in dress-up.html), never moved. Back to front: go kart, bike, wagon, bumper car, all in front of whatever is in the skateboard places. First closet screen only.
- **Paintings in My Closet** (Mac, Dec 20, 2026): a painting kept from the Art Room hangs in its frame on the closet wall, each of the three pictures in its own place (`WALL` in dress-up.html). A new version of the same picture takes the old one's place. First closet screen only.
- **Going into the backpack** (Mac, Dec 14 and 15, 2026): a thing you buy or win flies there where you can see it: it lifts up bigger, travels over and shrinks into the backpack, which bounces with sparkles as it lands. A thing you **drag** there yourself is only helped along: near the backpack it slides from your hand straight in, in one quick smooth move, getting a little smaller on the way, like tools snapping on at the Vet Clinic. It never grows, lifts up or pauses first. It never just disappears.
- **The rug helps with the backpack** (Mac, Dec 14, 2026): drag a thing off the closet shelf (or a board from its place) onto the rug and it flies the rest of the way into the backpack by itself, no need to reach the button. With a full backpack it stays in your hand, and letting go says so and sends it back.
- **Backpack taps** (Mac, Dec 17, 2026): tapping a thing in the backpack opens its pop-up in My Closet too, the same as in town (eat food, play a game). Dragging it out still puts it on the shelf.
- **Use backpack things where you are:** when a game can use a backpack thing right now (a cat toy for a cat, a dog toy for a dog at the Vet Clinic), you drag it out of the backpack onto the spot, with no pop-up. Tapping it only says how ("Drag the Ball Tower to Luna."). The pop-up that says where to use a thing shows only where it can't be used. Games do this with `tbCanUse(id)` and `tbUseItem(id, x, y)` (tools/toolbar.html) (Mac, Nov 26, 2026).

### Buying, prizes and trash
- **Things you own look owned in every store** (Mac, Dec 14, 2026; a game rule for every item sold, now and later): as soon as you have something, its card turns faded with the green Yours in place of the price, and it can't be bought again. Clothes too: all the colors of one item share one card in the Department Store (3 color dots, the item's plain name), and buying it once gives you every color for the one price. The pop-up shows all the colors; tapping one only shows it bigger. Each graphic tee is still its own item (Mac, Dec 25, 2026). Buying every color at once is for Mac's testing; she plans to go back to buying one color at a time later, only when she says so. Something used up (food you ate) can be bought again.
- **One color, no color picker** (Mac, Dec 15, 2026): Pick a color shows only when there is more than one color to pick (My Closet's Zip-Up).
- **Food you buy asks first** (Mac, Dec 22, 2026; a game rule): buying food at the cafe or restaurant asks if you want to eat it now or put it in your backpack (`tbAskEat` in tools/toolbar.html). It isn't in the backpack until you pick, so you can still eat with a full one.
- **Prizes from jobs** (Mac, Dec 16, 2026): recycling always ends with one free thing, picked like a game show from the 3 things the machine made; mostly everyday things (`MAKES`, Mac's pictures of Dec 17, 2026), shown as only what the old plastic, cans or paper became (plant pots without plants, an egg carton without eggs, a drink tray without cups; the metal bottle is named Metal Water Bottle and the plastic one Plastic Water Bottle), and about 7% of the time something good from the stores (`GREAT`; every thing must be something that material could really make: puzzles from paper, 4 in a Row from plastic, shown as the plastic board, not its box), which then works like something you bought. Compost gives you the fruit or vegetable the plant grows (90% of the time; a banana is 15% more likely than any other); 10% of the time it is one of Mac's 5 potted plants (the leafy plant and 4 flowers), which you keep too. Things you win have no price, so no store sells them.
- **No Community Cafe items in the Waste and Recycling Center** (Mac, Dec 16, 2026): their colors don't match it. Not to sort, not as prizes. Use only Mac's center pictures (`waste-center/art/items/`), head-on ones wherever things stand facing you; ask Mac for a picture when one is missing.
- **Trash** (Mac, Dec 15, 2026; a game rule): the toolbar's trash button throws away things you don't want, from any screen: drag a thing from the backpack onto it. Your games are dragged from their cards at the Arcade, and vehicles and paintings from My Closet (`tbCarry`; paintings Mac, Dec 22, 2026). A tap on the trash only opens the backpack and a finger shows how. A pop-up always asks first, with only the thing's picture, its name, "Are you sure you want to throw it away?" and OK; the X closes it and keeps the thing. Once it is in the trash it is gone for good, with no money back, as if you never had it: the stores sell it again, and a trophy turns gray and can be won again. A toy you give to a dog or cat follows the same rule. Clothes, hair and anything in Dress Up can never be trashed. Food you can eat shows its Eat pop-up instead. Things on the closet shelf go into the backpack first. New kinds of items follow this by themselves (`tbAskTrash` in tools/toolbar.html).
- **Banana peels** (Mac, Dec 16, 2026; a game rule): eating a banana leaves a banana peel in the same place (the same backpack space or closet shelf place). The peel goes in the trash, and it is the one thing the trash takes with no pop-up. You can have more than one peel.

## 11. Buttons (Mac, Nov 29, 2026)

### Every button
- **Buttons look like the buildings** (Mac, Dec 15, 2026): crisp and flat, never puffy or clay: solid color, a thin light top edge like the roof trim, a thin darker bottom (`--b3d`) and squarer 10 px corners (`--br`), both set once at the top of `tools/toolbar.html`. After adding a new button run `python3 tools/buttons_3d.py`, then `python3 tools/sync_toolbar.py`.
- **The shine is the rule for every button** (Mac, Dec 18, 2026): flat color, one faint light line along the top (`var(--shine)`), and a solid darker edge at the bottom, like the name signs on the town map. Every colored button in every game has it, also while the mouse is over it. `python3 tools/buttons_3d.py` then `python3 tools/sync_toolbar.py` puts it on after any new button or build.
- **Same padding on every button.** More words make the button bigger; the space around the words never shrinks (no words touching the edges).
- **Buttons stack, never side by side** (Mac, Dec 7, 2026; a game rule): two or more buttons together (Play again and Back to ..., Play now and Save in backpack) go one above the other, centered, 10 px apart, each as wide as its own words (same 30 px side padding). One shared rule in `tools/toolbar.html` does it for every `.ad-btns` and `.tp-btns` group; a new group of buttons uses one of those classes.
- **The X is always on top** (Mac, Dec 22, 2026): a pop-up's title, picture or light never covers its X. Test it by tapping it, not by calling its code.
- **The toolbar always works**: it sits above every pop-up's dim (z-index 58), everywhere in the game. Only the opening tutorial and the first dress up keep it faded.
- **White buttons in the top bar** (the building button, the gear, full screen) have the toolbar buttons' shine too (Mac, Dec 18, 2026): a very light lilac-white face with a white line along the top (`var(--shinew)`; the shine is always lighter than the button, never a darker line), and a rim and solid bottom edge in one soft color (`var(--w3d)`), no blurry shadow. Never stack a border, an edge and a shadow in different colors; it looks like sheets of paper.

### Logos and buttons to other buildings
- **A button that takes you to another building** shows that building's logo and wears that building's button color (Go to the Department Store is the store's brick red `#c85c50`, edge `#a24539`, with its shopping bag logo (Mac, Dec 16, 2026); Play at Arcade and Back to Arcade are the Arcade's blue `#4a9be0` with its logo, `items/logo-play-center.webp`). A logo on a button is only a picture: it is not its own button and has no shadow of its own.
- **A logo on a button sits straight on the button, with no white box** (Mac, Dec 3, 2026; the white badge from Nov 29 is gone): it wears one even 2 px white sticker edge (the standard for every button logo, set once in the toolbar) that follows its own shape, plus a soft shadow, so it never blends into the button's color. The Back to town icon has only the soft shadow, no sticker edge (Dec 7, 2026). On a button it is only a picture and does nothing by itself. All games get this from the toolbar (`img.bl-logo`); task bar logos are not changed.
- **A logo on its own** (a building logo in the task bar) has the same raised depth and shadow as a button and presses in when you tap it.
- **Every building logo picture is cut to its own shape** (Mac, Dec 18, 2026): see-through all around, never a white square. `tools/rules_check.py` checks every `items/logo-*.webp`.

## 12. Scoreboards (Mac, Dec 6, 2026)
- **First to N in the middle:** a game that ends when someone reaches a score shows "First to N" (or "First to" over the number when the board is small) in the middle center of the scoreboard, level with the score numbers, in a rounded box. Its colors fit the board (a dark box with white words on a light board, a light box with dark words on a dark board).
- **Colors say who is who:** no YOU or COMPUTER words on a scoreboard. You are red, the computer is blue, the same colors as your pieces in the game.

## 13. Health (Mac, Dec 16, 2026; a game rule)
The **health button** in the toolbar opens My health: the meter, the last 5 foods, the last 5 activities, a round badge and the rating word, like a credit score. Code: `ACTS`, `foodScore`, `actScore` and `tbHealthOf` in `tools/toolbar.html`. Saved in `myTown.v1` as `health` (`foods`, `acts`, newest last).

**What the player sees**
- A half circle in red, yellow and green with a pointer. It has nine hidden sections and the pointer follows the real score; it is never random. The button's small meter moves too.
- Nine ratings, each with its own badge: red: Very Bad, Bad, Not Great; yellow: Not Bad, OK, Good (always written OK, never Okay: Mac, Dec 17, 2026); green: Very Good, Great, Excellent. The word wears its color.
- **Never show a number**, or how much any food or activity is worth. Players find out by trying things.
- Five white rounded boxes in a row for foods (the food's picture), five below for activities (a picture of the thing: soccer ball, basketball, paddle, mallet...), newest first; empty boxes until used.
- In the red or yellow, one short idea for whatever holds the rating back most ("Eat a fruit or vegetable to be healthier!"). It has no label. Nothing in the green.

**Hospital activities** (Mac, Dec 17, 2026) show the hallway's door signs, redrawn facing you by `tools/hospital_signs.py`: green exam sign (checkup), red operating sign (operation), blue scanner sign (`scan`, when a radiology scan is done).

**The health button's first time** (Mac, Dec 17, 2026): the health button stays out of the toolbar until the player eats something. After the first food's pop-up closes, the button pops in with sparkles, a glow, the yellow arrow and the hand pressing it. Tapping it opens My health with a short tutorial: a sideways arrow at the foods row ("These are the foods you eat."), one at the activities row ("These are the things you do."), then one card on getting healthier, very generally. From the moment it appears until it is tapped, nothing else on the screen can be clicked (Mac, Dec 17, 2026). My health then stays open, with no X and no clicking out, until the tutorial is finished (Mac, Dec 20, 2026). Saved as `healthOn` and `healthTut`. On a phone, with no room beside the rows, the arrow points up from just under the row.

**What counts:** only the 5 foods and 5 activities shown; anything older no longer matters.

**Foods**
- The best diet is at least 3 fruits and vegetables with both kinds (2 and 1, or 1 and 2), plus at least 1 healthy restaurant meal. The fifth food can be a dessert or another fruit or vegetable: same rating.
- Only fruits and vegetables rates lower than a balanced diet. Different ones rate higher than repeats (strawberry, banana, broccoli beats two bananas and broccoli). Two different vegetables and a fruit equals two different fruits and a vegetable.
- Only cafe sweets is the worst. All desserts count the same, except the muffin (not as bad) and the chocolate cake (the worst). Five cakes is below five cupcakes, which is below four cupcakes and a muffin. Cake and cookie is worse than cookie and cupcake; muffin and cupcake beats cupcake and brownie; muffin and cake equals cupcake and brownie.
- A chocolate cake in a balanced diet takes away 1 rating.
- **Restaurant meals** (Mac, Dec 17, 2026): healthy: grilled salmon, chicken salad, tofu stir-fry; OK: chicken burrito, spaghetti, turkey burger; unhealthy: bacon cheeseburger, chicken tenders, pepperoni pizza. Cheesecake, the slice of chocolate cake and ice cream count like the cafe's cupcake and cookie (`dessert`). Set `diet: 'meal-healthy'`, `'meal-ok'` or `'meal-unhealthy'` on the toolbar item. One unhealthy meal takes nothing away. Every new food needs a `diet`.

**Activities**
- Exercise: soccer, basketball, ping pong, air hockey, packing food at the cafe, go-karts.
- Neutral: jobs and careers, board games and puzzles, the crane game, shopping, the Hair Salon. They never take away.
- At least 2 of the 5 should be exercise. One is better than none; two different ones beat the same one twice. A third helps a little, and only when the diet is a bit off.
- The same activity again and again is one activity until something else is done in between (basketball, cooking, basketball is three). Two jobs in the same building are two activities. Anything bought at the Department Store is "Shopping".
- **Every new job or game** gets a line in `ACTS` (with `fit: 1` if it is exercise) and a picture (`items/act-<id>.webp`). Jobs are found by their money words; a game with no money calls `tbActivity(id)` when a round ends.

**The hidden math:** score = 1 + food (0 to 5.6) + activities (0 to 2.4) + third exercise (0.5), never over 9. The rating is the whole number: 1 Very Bad (1.0 to 1.9), 2 Bad, 3 Not Great, 4 Not Bad, 5 OK, 6 Good, 7 Very Good, 8 Great, 9 Excellent (exactly 9).
- Food: 3 different fruits and vegetables with both kinds 3.8 (0.9 off for each missing, 0.35 off for each repeat, 0.4 off for only one kind); a healthy meal 1.8, an OK meal 0.9. Sweets: dessert 1, muffin 0.5, cake 1.5; the first 1 is free, then they take away.
- Activities: one exercise 1.2, the same one twice 1.8, two different 2.4.
- **New players** (fewer than 5 foods): the same math on what they have eaten, mixed with a middle score that fades out with each food. They start at Not Bad.

**Pictures** (Mac, Dec 16, 2026): the nine badges are `items/health-1.webp` (Very Bad) to `items/health-9.webp` (Excellent): two thumbs down, thumbs down, heart almost empty, heart half full, sideways thumb, heart almost full, thumbs up, star, crown. The meter, pointer, button meter and trash can are cut from Mac's sheets in `images/health/` by `tools/cut_health.py`.

## 14. Opening tutorial (Mac, Dec 17, 2026; a game rule)
- **Toolbar order:** the tutorial's toolbar cards go in the order of the toolbar buttons, left to right. If the toolbar changes, the tutorial changes with it: index.html sorts the cards by where each card's button sits in `#tb` (a card that isn't about a button, like the Department Store card, rides with the one it follows via `at`). A new toolbar button that needs teaching gets its own card, put in by its button.
- **Real buttons:** every button the tutorial shows is a copy of the real toolbar button, with its icon and color (never an empty square). Check every tutorial card after any toolbar change.
- **No trash can in the tutorial** (Mac, Dec 18, 2026): the trash button appears once the game starts.
- **Demos match the game** (Mac, Dec 18, 2026): a tutorial animation copies the game's own (the flying bills, the store's shirts, colors and Buy button).
- **Back to town** (Mac, Dec 24, 2026): the card just before getting dressed shows the real Back to town button, lit at the toolbar's far left, and the mouse tapping it in a building.
- **The first career** (Mac, Dec 24, 2026): after the first career you finish, a short tutorial shows its outfit going into your closet, then you tap Careers, its check pops on, the page rolls past the other careers and says to find them all.
- **The first trophy** (Mac, Dec 24, 2026): after Yay!, you tap the lit Trophies button and see the trophy in color, then it lands in its real place on your closet shelf. Both show once, never in the middle of a game (`ftStart` in tools/toolbar.html). A new career needs its outfit picture as `items/first-<outfit>.webp`.
- **Don't give away goals:** the Trophies card only shows tapping the button and the screen of trophies not won yet (gray). The Careers card shows a few roomy career cards, not every one squeezed in.

## 15. My money (Mac, Dec 17, 2026; a game rule)
- The **money button** opens My money, a pop-up like My health (`#tbMon` in `tools/toolbar.html`). It is a simple budget for 2nd and 3rd graders, as one math sentence: Started with + Earned - Spent = Left. It always adds up.
- **Where I spent it:** Food (cafe and restaurant), Shopping (Department Store), Arcade, Hair, each with its picture, its amount and a bar (its share of everything spent). **My list** is every line of money in and out, newest at the bottom.
- A new place that takes money goes in `where` in `renderMoney`. Mac may add more here later.

## 16. Music Room instruments (Mac, Dec 18, 2026; a game rule)
The piano (`school/school.html#piano`) is the model. Guitar and drums (Dec 22, 2026) copy it, each with its own trophy and master trophy (Guitar Star and Master Guitarist, Drum Star and Master Drummer); trumpet and violin come next.
- Guitar: press the 7 boxes of the neck, C to B. Drums: Mac's whole picture on the right and the music on the left; the notes wear the drum's letter (B, S, T, F, H, C) and every drum has its name on it.
- Tap the instrument in the Music Room: the screen goes to the instrument up close, then a split pop-up opens. The top half is the music (staff, notes with their letters on them, the four beat numbers); the bottom half is what you play.
- **Two parts, no "Try" part.** **Copy**: the music rolls to the gold line and stops. The game plays the note, the note and the right key glow together, and it waits as long as the player needs. A wrong key only plays its sound. **Song**: the very same notes, still glowing, rolling by to the metronome after a count of 1, 2, 3, 4.
- Very guided: the guided hand shows the first notes, and comes back when the player waits.
- Songs are short: 3 or 4 measures, old tunes that belong to everyone.
- **Pay**: playing the song all the way through (at least 60% of the notes) pays $10. Fewer: a kind "Good try!" and the song starts again, never a loss.
- **Trophy**: one per instrument, for playing a song on the beat (at least 80% of the notes). The piano has a second one, Master Pianist, for playing every song in the list on the beat (Mac, Dec 20, 2026).
- **Play again** opens the instrument again right away, the same as tapping it in the Music Room, not the room (Mac, Dec 20, 2026).
- **Already own that trophy? The next time they open that instrument the song is a little harder**, and it moves up again after each song played on the beat. Songs go from easy to hard in `SONGS`; the place in the list is saved per instrument (the piano: school save, `piano`).

## 17. Arrow keys and arcade machines (Mac, Dec 18, 2026; a game rule)
- **Arrow keys on the screen** come from `tools/keypad.js` (arcade machines and go-karts). On a computer they sit together at the bottom right. On a tablet or phone, up and right are at the bottom right and left is at the bottom left. Left handed (Settings, Arrow keys; saved as `hand`): up moves beside the left key. Right handed unless changed. Go-karts have no down key; arcade machines do, and it stays with the up key.
- **The toolbar is away** while you play an arcade machine or drive a kart.
- **Arcade machines**: the front of only the machine you tapped, a zoom into its screen, a black screen with pixel words, $5 a game, Back to Arcade. The buttons are the same as in every other game (Mac, Dec 18, 2026): the green Buy button with the money card and the Arcade's blue Back to Arcade with its logo, never pixel buttons. Games there are our own, with their own names and pictures, never copies of famous games. Their names are not shown in the room.
- **The Back to town icon** keeps its own shape (never squeezed into a square).

## 18. Trophies (Mac, Dec 22, 2026; a game rule)
- **Every trophy base is the same brown**: the Hockey Champ base (front `#934917`, shaded side `#813b14`, top and rim `#b86123`). Only the color matches; each base keeps its own shape, and the trophy on top is never recolored.
- Every new trophy: after cutting its picture, add its line to `BASES` in `tools/trophy_bases.py` and run it with the trophy's id. Say these colors in the Gemini prompt too.
- **Not won yet** (Mac, Dec 22, 2026): tapping a trophy shows its gray shape at the left, an arrow, and the thing you play to win it at the right, then how to win it and the Go to button.
- **Won**: no picture at the right and no arrow. Only the trophy, in the middle and bigger, with gold light turning behind it, a shine going across it and stars twinkling around it (`wonBox` and `glitter` in `tools/toolbar.html`). The New trophy! pop-up glitters the same way.
- **Won: say what you did, and no button** (Mac, Dec 22, 2026; a game rule): under a trophy you won are only the words for how you won it, in past tense ("You played a piano song on the beat."). No "You won it!" and no Go to button; the X closes it. The New trophy! pop-up uses the same past tense words. Every new trophy in `TROPHIES` gets both: `how` ("Win a game of Checkers.") and `did` ("You won a game of Checkers.").
- **How to win it is one short, direct sentence** that starts with what you do: "Score a goal in soccer." "Win a game of air hockey 3 to 0." Say "in one game" when it has to happen in one game. No "get ahead", "then" or two-part directions.
