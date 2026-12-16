# My Town activity rules

The Vet Clinic is the standard (Mac, Nov 25, 2026). Every activity in every building (Hair Salon, Department Store, new buildings) works the same way, with the same timing, so brushing, washing or drying feels the same everywhere. These numbers are read from `vet-clinic/vet-clinic.html`; when you build or change an activity, copy them. Looks (colors, buttons, panels, arrows, pop-up messages) are in [style-guide.md](style-guide.md).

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
- **Only highlight what you need to begin** (Mac, Nov 29, 2026): a building lights up a thing only when the player must use it to start (the Vet Clinic's crates, the Hospital's doors, the current tool). Rooms where you can pick anything (the Play Center, the Department Store) light nothing until you point at it; then only that thing glows.
- In a town room, only the things you can use right now get a glow. Things that aren't built yet (the Vet Clinic room's food, sink and tub) never light up; only the crates do. The current task's spot glows steadily. When it's time to pick a pet, a bobbing arrow points at the crates instead. While you hover one thing, only that thing lights up.
- Once a spot is done or in use, its glow goes away.

## 9. Opening a building (Mac, Nov 26, 2026)
Every building opens the same way, the Vet Clinic way:
1. The task bar is always there: full width across the top, with the building's logo, its name and the divider. **The task bar always shows the building, never the game** (Mac, Dec 4, 2026): a game inside a building (the Go-Kart Track, Crane Game, Air Hockey, the puzzles and 4 in a Row at the Play Center) shows that building's logo and name ("Play Center"), so tapping it goes back to the building's main room. The game's own name goes on its cards, not the task bar. Tapping the logo goes back to the building's first room (the room you walk into from the town), from anywhere in that building, its rooms and its games (Mac, Nov 29, 2026).
2. The room picture sits under it in the framed game-screen layout.
3. A pop-up meets you: the career card (career doll, name and a few words), or a welcome card with the building's logo when there is no career doll yet (the Hair Salon).
4. Closing it leaves a short line and a bobbing arrow pointing at the one thing to tap, which has an outline glow.
- **The building button brings you back with no pop-up** (Mac, Dec 6, 2026): going back to the first room with the building's logo in the task bar never shows the welcome card or career card again (the Rec Center's "Welcome to the Rec Center" card shows only when you walk in from the town). The room, its line and its arrow show as usual. In town rooms the logo calls `showRoom(home, false, true)`; a game's logo sets `sessionStorage` `myTown.noCard` before it goes to `index.html#room`, and the town skips the card when it sees it. Every new game copies this.
- No loading or "getting dressed up" screen between a room and its activity.

- **Task bar and step pills look like the Vet Clinic's** (Mac, Dec 6, 2026). Main tasks in the task bar: the building's logo and name, a divider, then pills joined by dots (`.task` + `.trail`), each with its picture in a white circle; the current one is sunny yellow, bigger and raised; done ones are white with a green check. Steps inside a job's pop-up (the bath's Soap, Rinse, Dry, Brush; the operating room's Heart clip, Mask) use the same pills a little smaller, with their pictures, side by side with no dots. Never plain word pills or a typed check mark.

## 10. Things in rooms look real (Mac, Nov 26, 2026)
Every one of these came from Mac. Run `python3 tools/rules_check.py <game file>` before publishing any game change; it catches the ones a script can see.
- **Glows go behind things in front** (Mac, Dec 7, 2026; a game rule for every room): a glow traces the real edge of the window, door or thing, never bending around furniture. Where furniture (a plant, sofa, chair, desk, water cooler) stands in front, the glow is hidden there, as if it passes behind, and picks up again where the edge shows. Rec Center: `OCCLUDE` in tools/rec_rooms.py (picked out by colors, or traced by hand); new room builders do the same.
- **Glows** are only the outline glow (the salon chair's thin line made from the thing's own picture, `glowF`; `#ffe970` with a 10% thicker outside line since Dec 6, 2026: glow pictures wear it through the `glowPlus` filter). Never draw a glow by hand: no yellow rings, rectangles or polygons over parts of a picture. A glow lines up exactly with the thing because it comes from the thing itself.
- **No faces on things** (Mac, Dec 15, 2026; a game rule): the dolls have no faces, so nothing new gets one: no eyes or smiles on worms, food, toys or tools. Say so in every Gemini prompt.
- **Nothing floats.** Things stand on a floor, counter or shelf with their bottom on it; a box on the floor has its shadow right under its bottom corners.
- **Real sizes.** Things next to each other keep their real sizes compared to each other (an apple is small, a cereal box is tall), and each wears a small label near it (white pill, dark edge).
- **Into a container means inside it.** Food put in a box goes down inside, behind the box's front, with only its top showing. It never sits on top of the box.
- **No taps that do nothing.** When a step's goal is reached it finishes by itself (the box shuts by itself when everything is in). Never ask for taps that just move a picture along.
- **Sizes change smoothly** (Mac, Dec 6, 2026): a thing never jumps from small to big or big to small. When it is carried to a spot where it is drawn at another size (the heart clip onto the ear, the mask onto the face, the patch onto the heart), it shrinks or grows little by little as it gets closer, so it is already the right size when it snaps on; let go and it flies back, growing back to its own size on the way. The same goes for anything that turns.
- **Farther away is smaller.** A thing carried away from you (the box to the truck) gets smaller as it goes, and ends sitting where it belongs at the right size (inside the truck, on its floor).
- **Only the thing moves.** Never move the whole screen or a copied piece of the room picture. Don't add moves that don't fit the picture (closing a truck whose doors are open in the picture).
- **Plain words for what you do:** "Tape the box closed", "Put frosting on the cake". Never "rub" unless you really rub (washing, drying).
- **Filling:** a bowl's food reaches close to its edge; the scoop sits exactly in the cup's opening.
- **Heat and light stay inside their shape** (the oven's glow stays in the window glass).
- **Pieces on a plate** (cupcakes, muffins) stand side by side on the plate's flat top, in rows from the back, never stacked like a tower. A whole cake shows as the whole cake as soon as it is lifted out of its pan (Mac, Nov 26).
- **Baked food** comes out the shape of its pan (a round pan makes a round cake, not a muffin top); the plate is a little bigger than the food, and both fit the counter. Finished food stays on the counter (it is not moved onto shelves).
- **Toppings show up:** frosting is a color you can see on the food, piped like real icing, squirting from the bag's tip. A bowl of toppings tips over as you use it and empties as they go on.
- **Special places in My Closet** (Mac, Dec 7, 2026): a thing with its own place instead of the shelf (a skateboard leans beside the shelf; new kinds get `spot` in the toolbar item and a place in `SPOTS` in dress-up.html) follows the shelf rules: real size, sits on the floor with a soft shadow, tap for the Backpack pop-up, drag onto the backpack. **Skateboards have three places on every closet screen** (Mac, Dec 14, 2026): beside the bookshelf, then two right of the wardrobe. The first place is always used first; after that boards move freely between the three (two swap). If the first place empties, another board moves into it. The shelf arrow's next screen has three more places. When all three are used, a new one swaps and the old one goes back into the backpack.
- **Going into the backpack** (Mac, Dec 14 and 15, 2026): a thing you buy or win flies there where you can see it: it lifts up bigger, travels over and shrinks into the backpack, which bounces with sparkles as it lands. A thing you **drag** there yourself is only helped along: near the backpack it slides from your hand straight in, in one quick smooth move, getting a little smaller on the way, like tools snapping on at the Vet Clinic. It never grows, lifts up or pauses first. It never just disappears.
- **Things you own look owned in every store** (Mac, Dec 14, 2026; a game rule for every item sold, now and later): as soon as you have something, its card turns faded with the green Yours in place of the price, and it can't be bought again. Clothes are the exception because they come in colors: the card keeps its price while there is a color you don't have, and in the pop-up each color or version you own is faded with a green check and can't be picked. When you own every color, the card is faded with Yours too. Something used up (food you ate) can be bought again.
- **A full shelf moves on by itself** (Mac, Dec 14, 2026): hold a thing from the backpack over a full closet shelf and after a moment the blue arrow presses itself and the next shelf slides in, ready to drop it.
- **The rug helps with the backpack** (Mac, Dec 14, 2026): drag a thing off the closet shelf (or a board from its place) onto the rug and it flies the rest of the way into the backpack by itself, no need to reach the button. With a full backpack it stays in your hand, and letting go says so and sends it back.
- **Vehicles in My Closet** (Mac, Dec 14, 2026): a wagon, bike, go kart or bumper car never goes in the backpack; once bought it stands in the closet by itself, each in its one place (`RIDES` in dress-up.html), never moved. Back to front: go kart, bike, wagon, bumper car, all in front of whatever is in the skateboard places. First closet screen only.
- **My Closet sits above the toolbar** (Mac, Dec 14, 2026): the whole room shows on every screen, nothing hidden behind the toolbar; the plain wall and floor go on past the picture's sides.
- **Trash** (Mac, Dec 15, 2026; a game rule): the toolbar's trash button throws away things you don't want, from any screen: drag a thing from the backpack onto it. Your games are dragged from their cards at the Play Center, and vehicles from My Closet (`tbCarry`). A tap on the trash only opens the backpack and a finger shows how. A pop-up always asks first, with only the thing's picture, its name, "Are you sure you want to throw it away?" and OK; the X closes it and keeps the thing. Once it is in the trash it is gone for good, with no money back, as if you never had it: the stores sell it again, and a trophy turns gray and can be won again. A toy you give to a dog or cat follows the same rule. Clothes, hair and anything in Dress Up can never be trashed. Food you can eat shows its Eat pop-up instead. Things on the closet shelf go into the backpack first. New kinds of items follow this by themselves (`tbAskTrash` in tools/toolbar.html).
- **Banana peels** (Mac, Dec 16, 2026; a game rule): eating a banana leaves a banana peel in the same place (the same backpack space or closet shelf place). The peel goes in the trash, and it is the one thing the trash takes with no pop-up. You can have more than one peel.
- **Prizes from jobs** (Mac, Dec 16, 2026): recycling always ends with one free thing, picked like a game show from the 3 things the machine made; mostly small or silly things (`MAKES`), and about 7% of the time something good from the stores (`GREAT`), which then works like something you bought. Compost gives you the fruit or vegetable the plant grows (a banana is 15% more likely than any other); flowers give nothing until Mac's flower pictures come. Things you win have no price, so no store sells them.
- **A moving belt keeps moving** (Mac, Dec 16, 2026): it waits only for the first two things, to show how. Recycling you miss comes around again.
- **One color, no color picker** (Mac, Dec 15, 2026): Pick a color shows only when there is more than one color to pick (My Closet's Zip-Up).
- **Use backpack things where you are:** when a game can use a backpack thing right now (a cat toy for a cat, a dog toy for a dog at the Vet Clinic), you drag it out of the backpack onto the spot, with no pop-up. Tapping it only says how ("Drag the Ball Tower to Luna."). The pop-up that says where to use a thing shows only where it can't be used. Games do this with `tbCanUse(id)` and `tbUseItem(id, x, y)` (tools/toolbar.html) (Mac, Nov 26, 2026).

## 11. Buttons (Mac, Nov 29, 2026)
- **Same padding on every button.** More words make the button bigger; the space around the words never shrinks (no words touching the edges).
- **A button that takes you to another building** shows that building's logo and wears that building's button color (Go to the Department Store is the store's blue-gray `#6d87aa` with its basket logo; Play at Play Center and Back to Play Center are the Play Center's blue `#4a9be0` with its logo, `items/logo-play-center.webp`). A logo on a button is only a picture: it is not its own button and has no shadow of its own.
- **A logo on a button sits straight on the button, with no white box** (Mac, Dec 3, 2026; the white badge from Nov 29 is gone): it wears one even 2 px white sticker edge (the standard for every button logo, set once in the toolbar) that follows its own shape, plus a soft shadow, so it never blends into the button's color. The Back to town icon has only the soft shadow, no sticker edge (Dec 7, 2026). On a button it is only a picture and does nothing by itself. All games get this from the toolbar (`img.bl-logo`); task bar logos are not changed.
- **Buttons stack, never side by side** (Mac, Dec 7, 2026; a game rule): two or more buttons together (Play again and Back to ..., Play now and Save in backpack) go one above the other, centered, 10 px apart, each as wide as its own words (same 30 px side padding). One shared rule in `tools/toolbar.html` does it for every `.ad-btns` and `.tp-btns` group; a new group of buttons uses one of those classes.
- **A logo on its own** (a building logo in the task bar) has the same raised depth and shadow as a button and presses in when you tap it.
- **The toolbar always works**: it sits above every pop-up's dim (z-index 58), everywhere in the game. Only the opening tutorial and the first dress up keep it faded.

- **Buttons look like the buildings** (Mac, Dec 15, 2026): crisp and flat, never puffy or clay: solid color, a thin light top edge like the roof trim, a thin darker bottom (`--b3d`) and squarer 10 px corners (`--br`), both set once at the top of `tools/toolbar.html`. After adding a new button run `python3 tools/buttons_3d.py`, then `python3 tools/sync_toolbar.py`.
- **Arrows don't touch furniture** (Mac, Dec 14, 2026): a room's arrow sits in the open wall with a little space on both sides.
- **Never draw a picture** (Mac, Dec 15, 2026; a game rule): every item, tool, machine and scene is one of Mac's pictures. List what an activity needs before building it, and ask Mac for anything missing with a ready-to-paste Gemini prompt. Use the whole picture Mac uploads, as it is. Simple effects (water drops, stars, glows, belt lines) are still made by the game.

## 12. Scoreboards (Mac, Dec 6, 2026)
- **First to N in the middle:** a game that ends when someone reaches a score shows "First to N" (or "First to" over the number when the board is small) in the middle center of the scoreboard, level with the score numbers, in a rounded box. Its colors fit the board (a dark box with white words on a light board, a light box with dark words on a dark board).
- **Colors say who is who:** no YOU or COMPUTER words on a scoreboard. You are red, the computer is blue, the same colors as your pieces in the game.

## 13. Health (Mac, Dec 16, 2026; a game rule)
The **health button** in the toolbar opens My health: the meter, the last 5 foods, the last 5 activities, a round badge and the rating word, like a credit score. Code: `ACTS`, `foodScore`, `actScore` and `tbHealthOf` in `tools/toolbar.html`. Saved in `myTown.v1` as `health` (`foods`, `acts`, newest last).

**What the player sees**
- A half circle in red, yellow and green with a pointer. It has nine hidden sections and the pointer follows the real score; it is never random. The button's small meter moves too.
- Nine ratings, each with its own badge: red: Very Bad, Bad, Not Great; yellow: Not Bad, Okay, Good; green: Very Good, Great, Excellent. The word wears its color.
- **Never show a number**, or how much any food or activity is worth. Players find out by trying things.
- Five white rounded boxes in a row for foods (the food's picture), five below for activities (a picture of the thing: soccer ball, basketball, paddle, mallet...), newest first; empty boxes until used.
- In the red or yellow, one short idea for whatever holds the rating back most ("Eat a fruit or vegetable to be healthier!"). It has no label. Nothing in the green.

**What counts:** only the 5 foods and 5 activities shown; anything older no longer matters.

**Foods**
- The best diet is at least 3 fruits and vegetables with both kinds (2 and 1, or 1 and 2), plus at least 1 healthy restaurant meal. The fifth food can be a dessert or another fruit or vegetable: same rating.
- Only fruits and vegetables rates lower than a balanced diet. Different ones rate higher than repeats (strawberry, banana, broccoli beats two bananas and broccoli). Two different vegetables and a fruit equals two different fruits and a vegetable.
- Only cafe sweets is the worst. All desserts count the same, except the muffin (not as bad) and the chocolate cake (the worst). Five cakes is below five cupcakes, which is below four cupcakes and a muffin. Cake and cookie is worse than cookie and cupcake; muffin and cupcake beats cupcake and brownie; muffin and cake equals cupcake and brownie.
- A chocolate cake in a balanced diet takes away 1 rating.
- **Restaurant meals (to come):** Mac says which are healthy, just OK or not healthy. Set `diet: 'meal-healthy'`, `'meal-ok'` or `'meal-unhealthy'` on the toolbar item. One unhealthy meal takes nothing away. Every new food needs a `diet`.

**Activities**
- Exercise: soccer, basketball, ping pong, air hockey, packing food at the cafe, go-karts.
- Neutral: jobs and careers, board games and puzzles, the crane game, shopping, the Hair Salon. They never take away.
- At least 2 of the 5 should be exercise. One is better than none; two different ones beat the same one twice. A third helps a little, and only when the diet is a bit off.
- The same activity again and again is one activity until something else is done in between (basketball, cooking, basketball is three). Two jobs in the same building are two activities. Anything bought at the Department Store is "Shopping".
- **Every new job or game** gets a line in `ACTS` (with `fit: 1` if it is exercise) and a picture (`items/act-<id>.webp`). Jobs are found by their money words; a game with no money calls `tbActivity(id)` when a round ends.

**The hidden math:** score = 1 + food (0 to 5.6) + activities (0 to 2.4) + third exercise (0.5), never over 9. The rating is the whole number: 1 Very Bad (1.0 to 1.9), 2 Bad, 3 Not Great, 4 Not Bad, 5 Okay, 6 Good, 7 Very Good, 8 Great, 9 Excellent (exactly 9).
- Food: 3 different fruits and vegetables with both kinds 3.8 (0.9 off for each missing, 0.35 off for each repeat, 0.4 off for only one kind); a healthy meal 1.8, an OK meal 0.9. Sweets: dessert 1, muffin 0.5, cake 1.5; the first 1 is free, then they take away.
- Activities: one exercise 1.2, the same one twice 1.8, two different 2.4.
- **New players** (fewer than 5 foods): the same math on what they have eaten, mixed with a middle score that fades out with each food. They start at Not Bad.

**Pictures** (Mac, Dec 16, 2026): the nine badges are `items/health-1.webp` (Very Bad) to `items/health-9.webp` (Excellent): two thumbs down, thumbs down, heart almost empty, heart half full, sideways thumb, heart almost full, thumbs up, star, crown. The meter, pointer, button meter and trash can are cut from Mac's sheets in `images/health/` by `tools/cut_health.py`.
