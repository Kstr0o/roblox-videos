# Catalogue: what the engine has

Contents: 1. Characters · 2. Expressions · 3. Gestures (clips) · 4. Sets · 5. Looks · 6. Effects · 7. Sound · 8. Camera recipes

Units are studs (an avatar is 5.2 tall). Colours are `#rrggbb`.

## 1. Characters (`cast.json`)
```json
{
  "pip": { "skin": "#d9a27a",
           "hair": { "style": "bun", "color": "#2a6f6a" },
           "outfit": { "torso": { "kind": "plain", "color": "#f2c230" },
                       "sleeves": { "color": "#f2c230", "length": 1, "cuff": "#2b3a67" },
                       "legs": { "color": "#2b3a67", "length": 1, "shoes": "#141826" } } }
}
```
Keys are lowercase names you choose; shots refer to them.

**Ready-made library cast (10/12)**: `data/cast_biblioteca.json` has 14 characters for everyday stories, none of them dressed like Pip (the narrator): `mia` (long brown hair, pink tee: the crush), `leo` (orange hoodie: the crush, boy), `rex` (gold crown, white suit: the rich kid), `brock` (red cap, black varsity: the bully), `teacher` (grey bob, green coat), `mom` (ponytail, blue stripes), `dad` (red plaid), `lily` (blonde pigtails, mint tee, shorts: little sister), `max` (afro, green hoodie: best friend), `principal` (bald, dark suit, blue tie), `doctor` (white coat), `officer` (navy cap and coat), `grandpa` (bald, brown cardigan), `stranger` (black beanie and hoodie: the mystery). Copy the ones a video needs into its own `cast.json` (change colours if two would clash).

**Costumes (10/12, second batch)**: `data/cast_disfraces.json` has 16 people in costume, for Halloween parties, costume parties, school plays and trick-or-treating. They are humans dressed up, not real monsters: the real monsters are the giants in section 6 (`stalker` and the rest), which are not human and stand two to four times taller than a person. The 16: `zombie` (green skin, torn shirt), `vampire` (cape, high red collar), `werewolf` (fur, wolf ears, tail), `skeleton` (ribs on black), `mummy` (bandages), `witch` (pointed hat, green skin), `ghost` (floats, see-through, no legs), `alien` (antennae, almond eyes), `robot` (metal body, chest panel, visor eyes), `frank` (flat-top head, stitches), `imp` (horns, tail and bat wings), `pirate` (pirate hat, vest), `astronaut` (spacesuit and helmet), `wizard` (starry robe, hood), `reaper` (black hood and cape), `batKid` (bat wings, a kid in costume). Their faces are in section 2 (`zombieGroan`, `vampireGrin` and the rest). A Halloween episode can also dress the everyday cast in these costumes.

| Part | Options |
|---|---|
| `hair.style` | `sidePart`, `bob`, `long`, `ponytail`, `tufts`, `bun`, `curly`, `spikyTop`, `bald`, `beanie`, `rainHat` (a domed hat with a wide brim), `cap` (baseball cap), `pigtails`, `afro`, `crown` (gold crown over short dark hair; `color` = the crown); costumes (10/12): `witchHat`, `wolfEars`, `horns`, `antennae`, `mummyWrap` (bandaged head), `flatTop` (Frankenstein's flat head with stitches), `slickBack` (vampire), `hood` (deep hood: wizard, reaper), `spaceHelmet` (glass dome), `pirateHat` (`color` is the hair or hat colour) |
| `torso.kind` | `plain` {color} · `stripes` {color, color2, bands} · `plaid` {color, color2} · `varsity` {color, strip, trim}: an open jacket over a shirt, `strip` is the shirt colour · `coat` {color, trim}: a buttoned, belted coat with collar and pockets, `trim` = buttons and buckle · `suit` {color, shirt, tie}: jacket with lapels over a shirt and tie · `hoodie` {color, trim}: hood edge, drawstrings (`trim`) and a front pocket · costumes (10/12): `vampire` {color, shirt, collar} · `ribs` {color, bone} · `bandage` {color, color2} · `torn` {color, skin}: holes showing skin · `fur` {color, color2} · `robe` {color, trim}: stars and a rope belt · `robot` {color, light}: rivets and a lit chest panel · `spacesuit` {color, trim} · `pirate` {color, shirt, belt} |
| `extras` | list of `cape`, `tail`, `wings` (bat wings), `ghost` (hides the legs, adds a wavy hem, floats 0.7 above the ground and turns the whole avatar see-through); `extraColor` = their colour |
| `sleeves` | `color`; `length` 0 to 1 (0.4 = short sleeves, rest is skin); `cuff` = a striped cuff colour. Omit for sleeves matching the torso |
| `legs` | `color`; `length` below 1 = shorts; `shoes` |

Design notes: avatars are flat-coloured and matte, with no hands, neck, elbows or knees. Identity comes from outfit colour and hair shape, because the faces are too simple to tell people apart. Give the main character a colour nobody else wears, and check it against both the day and night looks (warm night light turns yellow to orange).

## 2. Expressions (`faces`)
Faces are flat drawings that swap instantly, with soft shading on the head (under the hair, at the sides, under the chin), blush and an eye highlight. Swap on the word that motivates the change.

On top of the expression, per actor:
- `"talk": true` (every word of the shot) or `[firstWord, lastWord]`: the mouth opens and closes with each spoken word, with a small nod. Give it to whoever is saying the line on screen. It leaves screaming and gritted mouths alone.
- blinking is automatic (three frames every 2.5 to 4 seconds, each character on their own rhythm); `"blink": false` turns it off.
- `"look": [x, y]`: where the pupils point, about -0.05 to 0.05 (`[0, -0.05]` = up, `[-0.05, 0]` = to the viewer's left).
No actor should keep one expression for more than about a second: add a second `faces` entry half-way through any longer shot.

| Name | Looks like | Use for |
|---|---|---|
| `neutralTalk` | round eyes, small open mouth | default while narrating |
| `bigHappy` | round eyes, big open grin | delight |
| `laugh` | eyes shut in wavy lines, big grin | laughing |
| `happyArcs` | eyes as upward arcs, small smile | content, background characters |
| `dotSmile` | small dot eyes, wide smile | gentle, parental |
| `smug` | half-closed eyes, one raised brow, smirk | "here's the weird part", self-aware jokes |
| `angryTalk` | slanted brows, open mouth | stating a rule |
| `angryFrown` | slanted brows, frown | disapproval |
| `grittedAngry` | slanted lids and brows, bared teeth | rage, effort |
| `hollowShock` | solid black eyes with a white dot, tight mouth | dread, the bad news |
| `scream` | huge round whites, tiny pupils, huge open mouth with teeth | fear and pain only |
| `roar` | slanted lids, the same huge mouth | attacking, throwing, pushing with everything |
| `whoop` | big shiny eyes, the same huge mouth | cheering, a goal |
| `worried` | brows up in the middle, small frown, eyes aside | unease |
| `nervous` | worried brows, zig-zag mouth | the cliffhanger |
| `disgust` | eyes as outward chevrons, tiny mouth | "gross" |
| `deadpan` | eyes as flat lines, small wavy mouth | flat punchline |
| `blank` | round eyes, tiny dash mouth | stunned |
| `eyesClosedTalk`, `mouthSmall` | in-between talking faces | alternate with `neutralTalk` every 3 to 4 frames for a talking effect |
| `inLove` | red heart eyes, smile, blushing cheeks | the crush appears |
| `starStruck` | yellow star eyes, big grin | amazed, "they're famous" |
| `crying` | eyes with tear streams, worried brows, open sob | sad turn, heartbreak |
| `dizzy` | spiral eyes, wavy mouth | after a hit, confusion |
| `puppyEyes` | huge shiny eyes, worried brows, small "o" | begging, "please" |
| `awkward` | forced smile with a sweat drop | caught out, cringe |
| `blushing` | eyes as arcs, zig-zag mouth, red cheeks | shy, embarrassed |
| `knockedOut` | X eyes, small "o" | fainted, game over |
| `tongueOut` | eyes as arcs, tongue out | silly, teasing |
| `evilGrin` | half-closed eyes, angry brows, wide grin | the villain's plan |
| `zombieGroan`, `zombieGrowl` | dead uneven eyes, stitched mouth / snarl | zombies (blinks) |
| `vampireGrin`, `vampireHiss` | almond eyes, a grin with fangs / open hiss | vampires |
| `skullGrin` | empty sockets and a nose hole, a row of teeth | skeletons |
| `alienStare`, `alienTalk` | big black almond eyes, tiny mouth / open | aliens |
| `robotIdle`, `robotAlarm` | a visor bar, a speaker grille / red visor | robots |
| `wolfSnarl`, `wolfHowl` | slit eyes, bared fangs / round open mouth | werewolves |
| `ghostBoo`, `ghostSad` | hollow eyes, big round "O" / sad | ghosts |
| `mummyMoan` | dark slits, open moan | mummies |
| `witchCackle` | narrow eyes, wide grin | witches |

Costume faces leave out the blush and nose shading (`bare`), and the stitched, jaw, grille and snarl mouths stay closed when `talk` is on, like the screaming mouth.

Preview: `npx tsx scripts/sheet-props.ts projects/<name> sheet.faces` then render `FaceSheet`.

## 3. Gestures (`clips`)
Poses snap into place in 2 to 4 frames and then hold. Start one on a word.

| Clip | What it does |
|---|---|
| `rest` | arms down |
| `shrugOut` | both arms out to the sides with a small overshoot, then held |
| `handUpQuick` | right arm snaps up and forward |
| `pointUp` | right arm up high for about 15 frames, then down |
| `armsUp` | both arms up, held (panic, cheering) |
| `wave` | right arm up and waving for two cycles, then down |
| `reachForward` | right arm held forward and down |
| `presentPlate` | right arm lifts slowly to horizontal |
| `castForward` | right arm swings forward, body leans back slightly (throwing an effect) |
| `castUpBoth` | both arms up and slightly out |
| `cheerLoop` | looping arms-up cheer with a small bounce |
| `walk` | looping walk in place (leg angles are estimates) |
| `runLeaning` | looping run in place, body leaning forward, arms back |
| `armsCrossed` | arms folded across the chest | unimpressed, "no" |
| `facepalm` | right hand to the forehead, head down | "seriously?" |
| `thinking` | right hand at the chin, head tilted | plotting, wondering |
| `shyBehind` | arms behind the back, head down and aside | shy (pair with `blushing`) |
| `sadSlump` | head and shoulders drop slowly | bad news (pair with `crying`) |
| `hugOpen` | both arms out to the front and sides | "come here!" |
| `hug` | both arms forward and closing | a hug (stand the two characters 2 studs apart, facing) |
| `pointYou` | right arm straight at the camera | "YOU" |
| `pointSide` | right arm straight out to the side, head turned the other way | "that one" |
| `cryHands` | both hands over the face, head down | sobbing |
| `cower` | both arms up in front of the face, leaning back | fear, about to be hit |
| `jumpJoy` | crouch, jump with arms up, land (21 frames) | celebration |
| `danceLoop` | looping dance: arms swap up and down, bounce, head sway | party, victory |
| `clapLoop` | looping clap with arms forward | applause |
| `sit` | legs straight forward, arms slightly forward | on a seat 1.5 high: the library chairs, benches, sofas and desks are built to it |
| `sitFloor` | the same, lowered onto the ground | sitting on the floor or grass |

New rig channel (10/12): `L.`/`R.shoulderYaw` swings a raised arm toward the body's centre line (+) so arms can cross or reach the face; it does nothing to a hanging arm.

**Held props** (actor field `prop`, colour in `propColor`): `phone`, `gift`, `flowers`, `letter` (envelope with a heart seal), `cash`. They hang from the end of the right arm: carried at the side with the arm down, held out with `reachForward`, `presentPlate` or `pointYou`.

`walk` and `runLeaning` are leg and arm cycles. To make the character really travel, give the actor `"to": [x, z]` (walk there over the whole shot) or `"path": [{ "u" | "f" | "word", "pos": [x, z] }]`. The steps then follow the distance covered (natural speeds: walk about 0.23 studs per frame, run about 0.46), and the character faces the way they go unless `yaw` is given. Move the camera with them (same change of position and target), and keep crowds out of their lane. Preview all clips: render `ClipSheet`.

## 4. Sets
| Set id | What it is | Good for | Looks it has been tuned with |
|---|---|---|---|
| `tabletPlaza` | gravel yard in front of a long dark rock wall; a pale town with domes beyond; a tall sign board and a fire bowl on the wall | talking shots, the "rule" moment | `DAY_COOL` |
| `fireStreet` | cobbled street, a row of slate-stone houses with red roofs on the left, raised pavement, flaming fire bowls along the kerb | town life, crowds, dusk and night | `DAY_SUN` |
| `waterStreet` | the same street in pale plaster with blue-grey roofs, no fire bowls | the rival town | untuned |
| `kitchen` | brick room with a tile band, window, plank table and plastic chairs; open toward the camera | home, family scenes | `INTERIOR_NEUTRAL` with brighter fill (see below) |
| `nightField` | bare straw-strewn ground with a row of houses on the horizon | the big event, battles, crowds at night | `NIGHT_EMBER` |
| `aerialKingdoms` | bird's-eye map: a canal between a blue-roofed town (left) and a red-roofed town (right), plains, landmarks, smoke | the opening establishing shot | `DAY_SUN` |
| `fireCourtyard` | castle courtyard in dark red stone: high wall with a barred gate and battlements, corner towers, red carpet, red banners, torches | ceremonies, crowds, announcements | seen under `FIRE_WARM` only; not scored |
| `waterCourtyard` | the same courtyard in pale stone with teal carpet and banners, no torches | the rival town's ceremonies | seen under `PEACH_HIGHKEY` only; not scored |
| `volcano` | a huge ridged cone with glowing cracks over a plain, small houses at its foot; can erupt | the looming threat, the final image | seen under `DAY_SUN` and `NIGHT_EMBER`; not scored |
| `classroom` | blackboard, clock and posters on the back wall, windows on the left, rows of desks with blue chairs either side of a centre aisle, teacher's desk | school stories, the test, the new kid | `INTERIOR_BRIGHT` |
| `schoolHallway` | long corridor of blue lockers with classroom doors, red-and-white checker floor, ceiling lights, a window at the end | crush meetings, bullies, rumours | `INTERIOR_BRIGHT` |
| `cafeteria` | long tables with benches, a serving counter with food trays and a menu board, a vending machine | lunch-table drama | `INTERIOR_BRIGHT` |
| `bedroom` | bed, nightstand lamp, desk with a lit computer, poster, rug, wardrobe, window | home, secrets at night, gaming | `INTERIOR_BRIGHT` |
| `livingRoom` | sofa and coffee table on a rug (left), TV on the right wall, bookshelf, window, plants, floor lamp | family scenes | `INTERIOR_BRIGHT` |
| `gym` | wooden court with lines, a hoop on the back wall, bleachers on the right, banners | sport, tryouts, the big game | `INTERIOR_BRIGHT` |
| `hospitalRoom` | bed with rails, heart monitor with a green trace, drip stand, curtain, visitor chair | accidents, emotional scenes | `INTERIOR_BRIGHT` |
| `shop` | aisles of coloured products, lit fridges along the back wall, a red counter with a till | errands, the job, "can't afford it" | `INTERIOR_BRIGHT` |
| `mansionHall` | black-and-white marble, columns, a grand staircase with a red carpet, gold chandelier, paintings | rich vs poor | `INTERIOR_BRIGHT` |
| `suburbStreet` | a road with lane marks, pavements, picket fences, coloured houses both sides, trees, parked cars, lamp posts | going home, neighbours, chases | `DAY_SUN`, `GOLDEN_HOUR`, `NIGHT_BLUE` |
| `park` | grass, a path to a round fountain, trees, benches, lamp posts, swings and a slide on the right | dates, friends, picnics | `DAY_SUN`, `GOLDEN_HOUR` |
| `beach` | sand, a sea that reaches the horizon, palm trees, umbrellas with towels, a lifeguard tower, a ball | holidays, the summer crush | `GOLDEN_HOUR`, `DAY_SUN` |
| `schoolFront` | a big brick-coloured school with windows, steps, a sign band and flag, a yard with a hoop, a yellow school bus | first day, after school | `DAY_SUN` |
| `forest` | a clearing ringed by pines, rocks, a log, a tent and a ring of stones (`"campfire": true` lights it) | camping, getting lost, scary stories | `NIGHT_BLUE`, `DAY_COOL` |
| `rooftop` | a concrete roof with a parapet, air units, a water tank, fairy lights, a lit city skyline below | night talks, the confession | `NIGHT_BLUE` |
| `hauntedHall` | dusty purple hall: crooked portraits, furniture under sheets, stairs with a missing step, a window to the night, lit candles | haunted house, sleepovers, dares | `NIGHT_BLUE` |
| `graveyard` | dark grass, tombstones and crosses, a fresh mound, a crypt, dead trees, an iron fence with a gate at the back, a big moon | Halloween, zombies, ghost stories | `NIGHT_BLUE` |
| `cave` | horseshoe of boulders under a rock ceiling, stalactites and stalagmites, glowing cyan and purple crystals, torches, an underground pool | treasure, getting lost, monsters | `NIGHT_BLUE` |
| `madLab` | tiled floor, a growth tube with something inside, a tesla coil, bubbling flasks of glowing liquid, monitors on the back wall, cables | experiments, robots, "it's alive" | `NIGHT_BLUE`, `INTERIOR_BRIGHT` |
| `dungeon` | stone blocks, two barred cells on the back wall, a chain, a barrel and a stool, torches | prison, escape, the villain's lair | `NIGHT_BLUE` |
| `spaceship` | grey bridge with a big front window onto stars and an orange planet, consoles with screens and buttons, the captain's chair at the back | space trips, aliens | `INTERIOR_BRIGHT`, `NIGHT_BLUE` |
| `snowVillage` | snow ground, three coloured houses with white roofs, snowy pines, a snowman | Christmas, winter holidays | `DAY_COOL`, `NIGHT_BLUE` |
| `desert` | sand dunes, a pyramid, cacti, rocks, bleached bones by the path | mummies, treasure, thirst | `DAY_SUN`, `GOLDEN_HOUR` |
| `pirateDeck` | ship deck in planks, a mast with a sail and a black flag, the wheel at the back, cannons, barrels, a treasure chest, the sea around | pirates, treasure, storms | `DAY_SUN`, `GOLDEN_HOUR` |
| `throneRoom` | castle hall in grey stone: a red carpet up to a dais with a gold throne, blue banners, torches | kings and queens, the royal kid | `INTERIOR_BRIGHT`, `NIGHT_BLUE` |

Useful `setParams`:
- `fireStreet` / `waterStreet`: `{ "flames": false }` puts the bowls out; `houses`: `{ "lit": 0 to 1 }` fraction of lit windows, `"sides": ["left", "right"]`, `"rightX"`, `"rightZ0"` for a far row, `"height"`, `"wall"`, `"roofColor"`; `ground`: `{ "stone", "stoneDark", "gap" }`; `"bowls": null` removes them. The kerb is at x = -9.5, houses start at x = -17, bowls stand at x = -7.6 every 16 studs from z = -4. The open street is x > -9.5.
- `kitchen`: `"chairs": []` (or a list of `{x, z, yaw}`), `"table": null` or `{x, z, yaw, length, width, height}`, `window`: `{z, width, y0, y1}`, wall and floor colours. Room: x from -15 to 15, back wall at z = -11, window in the left wall. Stand actors around (-4, -3) and put the camera near (9, 4.5, 2.5).
- `nightField`: `houses`: `{ "z", "count", "lit", "wall", "roof", "height" }`, `ground`: `{ "dark", "light" }`.
- `tabletPlaza`: the wall is at z = -29; stand actors near the origin and put the camera on +Z.
- `fireCourtyard` / `waterCourtyard`: the wall is at z = -22 (`wallZ`), 20 high, 70 wide; the carpet runs along x = 0 toward the camera. Stand actors near the origin, crowds either side of the carpet. `"carpet": null` removes it; `"torches": false`; colours: `stone`, `stoneDark`, `floor`, `banner`, `emblem`, `roof`. Use `"shadow": { "focus": [0, 0, -8], "extent": 50 }`.
- `volcano`: the cone's base centre is 260 studs away (`distance`), 170 high. `"erupt": true` adds a fire column, flying embers, lava bombs and dark smoke; `"lavaGlow"` (1.6; use 3 at night) brightens the cracks; `"houses": null` removes the houses or `{ "lit": 0 to 1 }` lights their windows. Put the camera near the origin looking up at about [0, 60, -240]; an actor at the origin with `yaw: 180` is seen from behind, looking at it. Use `"shadow": { "focus": [0, 0, -200], "extent": 260 }` by day.
- `aerialKingdoms`: camera about 180 studs up looking down the canal (-Z); use `"shadow": { "focus": [0, 0, -600], "extent": 700 }`. No actors (they would be invisible at that height).
- Library sets (10/12, `src/engine/sets/interiors.ts`, `exteriors.ts`, built from `kit.ts`): rooms are open toward +Z with the back wall at z = -depth/2 (classroom -12, hallway -35, cafeteria -13, bedroom -10, living room -11, gym -20, hospital -10, shop -15, mansion -17). Stand actors near the origin and start from camera [0, 6, 15] looking at [0, 3.8, -4] (fov 60 shows the room; 42 for medium shots); bigger rooms (gym, mansion) from about 24 back. Use `"shadow": { "focus": [0, 0, -4], "extent": 40 }`. Every colour in the `*_DEFAULTS` objects can be changed from `setParams` (for example `bedroom`: `{ "wall": "#f2c8d8", "blanket": "#3a6ab8" }`; `classroom`: `{ "rows": 2, "cols": 2 }`; `suburbStreet`: `{ "lamps": true }` at night; `forest`: `{ "campfire": true, "tent": false }`; `beach`: `{ "tower": false }`; `schoolFront`: `{ "bus": false }`; `rooftop`: `{ "fairyLights": false, "litShare": 0.7 }`). Seats (chairs, benches, sofas, desks) are 1.5 high for the `sit` clip: in the classroom a chair is 2 studs in front of each desk at x = -10.5, -5.5, 5.5, 10.5 and z = -2.5, 2.5, 7.5; park benches at (-6, 4) facing +X, (6, -6) facing -X and (-6, -14) facing +X.
- Monster and adventure sets (10/12, `src/engine/sets/worlds.ts`): same rules (actors near the origin, camera [0, 6, 15] to [0, 6.5, 17] looking at [0, 3.5 to 4, -4], fov 60, `"shadow": { "focus": [0, 0, -4], "extent": 40 }`). The pirate wheel stands at z = -26, the spaceship captain's chair at (-9, 60) behind the camera's usual spot (turn the camera to see it), the graveyard gate at z = -28. Switches in setParams: `hauntedHall` `{ "candles": false }`, `graveyard` `{ "moon": false }`, `cave` `{ "pool": false, "torches": false }`, `dungeon` and `throneRoom` `{ "torches": false }`, `snowVillage` `{ "snowman": false }`, `desert` `{ "pyramid": false }`; every colour in the `*_DEFAULTS` objects can be changed too (`cave`: `{ "crystal": "#ff6ad0" }`, `madLab`: `{ "liquid": "#ff8a3a" }`). Pair the dark sets with the creatures in section 6.

## 5. Looks
| Look | Mood | Status |
|---|---|---|
| `DAY_COOL` | soft cool daylight, pale sky, light haze | calibrated |
| `DAY_SUN` | hard warm sun, blue sky with clouds, thin haze | calibrated (add `"fog": {"color": "#c4d2ec", "density": 0.0028}` for street-level haze) |
| `NIGHT_EMBER` | maroon night sky, warm light from the camera side, strong glow on fire | calibrated |
| `DUSK_MAGENTA` | pink-violet dusk | starting values; reads about right |
| `RAIN_OVERCAST` | grey, shadowless, dense fog; add the `rain` effect | starting values; reads about right |
| `FIRE_WARM` | warm orange day | starting values; too bright |
| `PEACH_HIGHKEY` | pale warm daylight, soft | retuned once; colour balance matches the reference, still darker than it |
| `INTERIOR_BRIGHT` | indoor daylight with the brighter fill below baked in (10/12) | checked on the library rooms only |
| `NIGHT_BLUE` | cool blue night, glowing windows and fairy lights (10/12) | checked on `rooftop`, `forest` only |
| `GOLDEN_HOUR` | low warm sun from the side, peach sky (10/12) | checked on `beach` only |
| `INTERIOR_NEUTRAL` | indoor daylight | starting values; too dark as is. Use this override: `"lookOverrides": { "lights": { "hemi": { "sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.9 }, "key": { "color": "#fff0dc", "intensity": 1.8, "from": [0.5, 0.8, 0.7], "shadow": true } } }` |

| `DAY_BLUE` | saturated blue sky, white clouds, hard warm sun, pale blue haze far away (21/12): the default outdoor look | checked on `suburbStreet`, `beach`, `schoolFront`, `park` |
| `PAST_GRAY` | a memory or a legend: almost no colour, soft vignette (21/12) | checked on `classroom` |
| `SKY_RED` | blood-red sky with heavy clouds for the climax, the set still readable (21/12) | checked on `suburbStreet` |
| `BLACKOUT_RED` | the lights go out: near black with red light low from the front (21/12) | checked on `suburbStreet` close-ups |
The arc that suits this style: bright day for the set-up, dusk for the turn, night for the big event. The 21/12 references add: most of the video by day (`DAY_BLUE`), and the twist changes the light (`SKY_RED`, `BLACKOUT_RED`, `PAST_GRAY`). `scripts/luz_check.py` checks it.
A `lookOverrides` group replaces the whole group. `lights` = `{ hemi: {sky, ground, intensity}, key: {color, intensity, from: [x, y, z], shadow} }` where `from` is the direction the light comes from; put it on the camera's side or faces go dark. `fog` = `{color, density}`. `post.bloom` = `{strength, radius, threshold}`.

Game-style cards over the picture (21/12): `"hud": [{ "word": i, "title": "system", "value": "level 28,821", "color": "#5CFF8A", "value2": "limit: 10,000", "color2": "#FF4A3A", "seconds": 1.6 }]` at the top level of story.json (`hud()` in `historia_kit.py`). Drawn above the picture in the upper third, like the captions never shaken.

## 6. Effects (`vfx`)
All positions are in studs.

| Type | Main parameters (defaults) | Notes |
|---|---|---|
| `embers` | `count` (450), `box` [w, h, d] (60, 30, 60), `centre` [x, y, z], `size` (0.34), `gain` (2.2), `rise`, `wind` | rising sparks. Use `size` 0.15 when they are far from the camera, 0.34 when some drift close to the lens |
| `flame` | `pos`, `size` (1.2), `light` (9) | a fire: torch, bowl, hand |
| `jet` | `from`, `dir`, `length` (10), `start` (local frame it ignites) | flame thrown from a hand; pair with the `castForward` clip and start it about 10 frames after the clip |
| `fireballs` | `count` (6), `from`, `velocity` per frame, `spread`, `size` (3.2), `every` (frames between launches) | glowing balls with trails crossing the sky; keep them 40+ studs from the camera |
| `rain` | `count` (3200), `box`, `centre`, `length`, `opacity` | streaks, different every frame; keep the box a few studs in front of the camera, not around it |
| `steam` | `pos`, `count`, `spread`, `rise`, `size`, `color`, `opacity` | slow rising puffs (also smoke) |
| `cloud` | `pos` [x, y, z], `size` (3.0 = pillow over one head at y 7.3; 15 = barn-sized at y 11.5), `dark` 0 to 1, `rain` (0 = none, 0.5, 1.2 = heavy), `appear`, `pour`, `vanish` (local frames), `glow` (0.22 at night) | a personal rain cloud: pops in at `appear`, rains under itself, pours hard from `pour`, shrinks away from `vanish`. To show it with a face clear of the caption: camera target y 4.1, distance 12.5 |
| any effect | `"follow": <index of an actor in the shot>`, `"lag": frames`: the effect travels with that actor, trailing by `lag` frames (a cloud over a walker: lag 6 to 8) |
| `props` | `items`: list of `{ shape: "box" or "cyl", pos (centre), size [w, h, d] or [radius, height], color, rotX, rotY, rotZ, glow, text, textColor, textSize, trim }` (`text` on a box paints a sign on its front face, lines split by "\n"), `move`: `[{ f, pos, rot }]` carries the whole group between local frames (build the items around the origin; 22/12: a paper plane, a rolling rock) | plain matte blocks for things the sets lack: a well, a boat, a cart, a dish on a table, something held out. They read as toys; keep them small in frame or in the background |
| `spider` | `pos` (on the ground), `size` (1 = about 4 studs across the legs), `yaw` degrees (0 faces +Z), `walk` studs per frame forward (0), `color`, `eyes` | a giant spider whose eight legs step in turn; with `walk` it advances |
| `slime` | `pos`, `size` (1), `color` (green), `hop` (true) | a jelly blob with eyes that squashes and hops on the spot |
| `bats` | `count` (8), `radius` (6), `centre` ([0, 8, -4]), `size` (1), `color` | bats flapping in loose circles around `centre`; keep them above head height |
| `eyes` | `count` (6), `box` [w, h, d] ([20, 4, 4]), `centre` ([0, 3, -15]), `color` (yellow) | pairs of glowing eyes in the dark that blink at their own times: something is watching (bushes, cave, under the bed) |
| `water` | `pos`, `size` [w, length], `deep`, `light`, `line`, `lineAmount`, `foam`, `glint`, `glintGain` | a flat water surface with drifting ripple lines. Day defaults are milky turquoise; night: `"deep": "#0f4a34", "light": "#2f8a58", "line": "#9fe0b8", "lineAmount": 0.38` |

**Giant monsters (10/12).** Real monsters are NOT people: they are not built from the avatar, and they stand two to three times taller than a person (an avatar is 5.2 studs). Every giant is a `vfx` entry, and all but `shade` take the same parameters:
- `pos` [x, y, z] or [x, z] (feet on the ground), or `path` [{f, pos: [x, z]}] to walk it like an actor (the steps follow the distance covered);
- `yaw` degrees (0 faces +Z; with a `path` it faces where it walks), or `turns` [{f, yaw}] to turn on the spot;
- `acts` [{f, v}]: what it does from frame `f` on (default `idle`), blended over 8 frames. One act holds until the next;
- `size` (1 = the height below), `color`, `eyes` (glow colour). Each one adds its own soft contact shadow.

| Type | Size (size 1) | Acts | Own parameters | Notes |
|---|---|---|---|---|
| `stalker` | 11.5 tall, thin | `idle`, `roar`, `swipe`, `reach`, `tilt` (creepy head tilt), `crouch` | | purple (#463a5e), arms down to the knees, three long claws, wide jagged grin. The approved one: the user's favourite look |
| `golem` | 14 tall, 12 wide | `idle`, `roar`, `slam` (fists on the ground, dust ring), `punch` | `glow` (crack colour, orange) | stone blocks with glowing cracks and core |
| `strider` | body 12.5 up, legs 14 across | `idle`, `lower` (bends down to look at someone), `shriek`, `stomp` | | small body on four very long legs; feet stay planted while it walks (stride 7.5) |
| `brute` | 13 tall, 10 wide | `idle`, `roar`, `smash`, `grab`, `laugh` | `look` [x, y] where the eye looks (-1..1), `cloth` | one-eyed ogre with horns, tusks and a belly |
| `yeti` | 12 tall | `idle`, `roar`, `chest` (pounds its chest), `smash`, `grab` | `face` | white fur, blue face, icy eyes; goes with `snowVillage` |
| `hound` | 7.5 at the shoulder, 15 long | `idle`, `growl`, `howl`, `bark`, `pounce` (leaps 7 studs forward) | | four-legged beast that trots; bigger than a car |
| `treant` | 16.5 tall | `idle`, `roar`, `slam`, `grab` | `leaves` (crown colour) | walking tree with a face in the bark; goes with `forest` |
| `floater` | eye 5 across, 9 up | `idle` (looks round, blinks), `stare`, `blink`, `angry`, `beam` (laser from the pupil) | `eyes` = iris, `beam` = laser colour, `aim` (0.4: how far down the laser points, in radians; 0.4 hits a person 11 studs in front) | floating eyeball with lids, horns and tentacles |
| `worm` | 17 out of the ground | `hidden`, `rise` (bursts out, 36 frames), `idle`, `roar` (open mouth bent towards where it faces), `strike` (lunge), `dive` | | comes out of a hole with rubble; start with `hidden` and `rise` at f 2 |
| `tentacles` | 14 tall | `hidden`, `rise`, `idle`, `slam` (rear back, crash forward), `grab` (tips curl), `sink` | `count` (4), `spread` (5), `suckers` | a fan of tentacles in front of `pos`, out of water or ground; goes with `pirateDeck` and `beach` |
| `dragon` | head 11 up, 28 long, wings 22 across | `idle`, `roar` (wings open), `fire` (breath forward), `flap`, `fly` (rises 7 and hovers; land with another act) | `belly` | four legs, long neck and tail, bat wings |
| `shade` | 12 tall each | (none: they sway and blink) | only its own: `pos`, `count` (1, up to 400), `area` [x0, z0, x1, z1], `walk` studs per frame, `yaw`, `size`, `color`, `eyes` | pitch-black shadow people with two glowing eyes; one, or a horde |

How to film a giant: put the camera low (y 3 to 6) and look up at its chest (target y 7 to 10), 20 to 30 studs away, with a person in the foreground for scale; `fov` 50 to 55. Set the shot's `shadow.extent` to 30 or more so its shadow is drawn. A person in front should stand to one side of the frame, never between the lens and the monster's face. The 16 costumed people in `data/cast_disfraces.json` are the opposite: humans dressed up for a party, never the monster of a story.

## 7. Sound
| What | How |
|---|---|
| A low hit on a cut | `"sound": "hit"` on the shot. Use on reveals and impacts, about one cut in three |
| A whoosh on a cut | `"sound": "whoosh"` on the shot |
| A sound word (shown, not spoken) | `soundWords` at the top of `story.json`; a shot can start on it with `cueSound` |

| A recorded sound on an event | `"sfx": [{ "type": "pop", "word": 11 }]` on the shot (or `"at"`: local frame). The file is `sfx/pop.wav` |
| A background layer for a shot | `"sfx": [{ "type": "rain_light", "dur": "shot", "gain": -9 }]`: looped for the shot, in step with the video's clock so it runs on unbroken across cuts |

| A riser that ends on a cut | `"sfx": [{ "type": "riser", "at": 0, "lead": 1.84 }]` on the shot AFTER the build: `lead` starts the sound that many seconds early, so a riser as long as its lead peaks on the cut |

**`sfx/usage.md` is the guide to the library**: every sound, its length, what it is and where the user wants it. The user's own pack: `pop_soft_in`, `pop_soft`, `pop_b`, `pop_c`, `bell_pop`, `click`, `whoosh_air`, `whoosh_quick`, `whoosh_short`, `riser` (1.84 s), `riser_burst` (2.31 s), `riser_fear` (7.15 s), `transition`, `camera_shutter`, `clock_tick`, `loading_soft`, `loading_anim`, `money`. Alternate the pops and the whooshes; never the same one twice running.

The hit and whoosh are synthesised. Recordings come from `scripts/sfx_fetch.py` (public-domain clips found through the Openverse API; each one is listed in `sfx/credits.json`). The library in `sfx/` is shared by all videos in the studio, so fetch a sound once. Useful set: `pop`, `drip`, `splash`, `thunder`, `hiss`, `rain_light`, `rain_heavy`, `fire`, `crowd_panic`, `crowd_cheer`. Default levels: events peak a little under the voice; layers sit 16 dB under it; `gain` shifts that in dB. Everything stops with the voice at the last spoken word.

## 8. Camera recipes

- **Aerial opening (21/12):** `drone(x, z)` in `historia_kit.py`: from 38 up and 50 back, looking over the set (higher only on big sets such as `aerialKingdoms`: the small sets end in a fog band), it dives onto a medium shot of the hero by frame 42 (1.4 s), then creeps in.
- **Close-ups and medium shots (23/12):** `close()` and `med()` in `historia_kit.py` take turns between a three-quarter view, a low angle, a tight detail, a slow arc and a high angle, always turning towards the side of `side`. `plano="tres_cuartos" | "contrapicado" | "detalle" | "arco" | "picado" | "front"` picks one ("front" = the flat framing used until 22/12: for a sign or a prop that must be read head-on).
- **Two people talking:** `hombro(a, b, side)`, over the shoulder of the one at `a` looking at the one at `b` (5 or more apart, facing each other). **Showing a place:** `grua(x, z)`, from the ground up and over the subject.
- **Focus:** the engine keeps the person nearest to the camera's aim sharp and softens what lies far behind; there is nothing to set.

Every recipe is two or three keys. `H` = the subject's head position, about [x, 4.3, z] for a standing avatar.

| Move | Keys | Use for |
|---|---|---|
| Creep-in (the default) | same target; position moves 8 to 15 % closer over the shot, `linear` | almost every shot |
| Medium shot | camera 10 to 13 studs from the subject, height 4 to 4.5, target at chest (y 3.6 to 4) | narrator |
| Close-up | camera 5 to 7 studs away, target at y 4.3 | reactions, punchlines |
| Wide | camera 25 to 35 studs away, height 7 to 10 | groups, places |
| Pull-back reveal | start close, end 3 to 7 times further and higher at `u` 0.45 with `easeOutQuad`, then a slow drift to `u` 1 | revealing a place or a crowd |
| Whip-in | first key at `f: -1` with the target 6 to 10 studs to one side; second key at `f: 4` on the subject with `easeOutCubic`; then a creep to `u: 1` | arriving on a new subject fast |
| Whip-out | add a key at `u: 0.93` holding the framing, then a last key at `u: 1.07` with the target swung 8 to 10 studs sideways, `easeInQuart` (the shot ends mid-swing) | leaving fast (pair with a whip-in on the next shot) |
| Orbit | same target, position rotated 15 to 25 degrees around it, `easeInQuad` | interior dialogue |
| Impact shake | `{ "f0": N, "f1": N+10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75 }` | something hits |
| Rumble | `{ "f0": N, "f1": N+50, "ampDeg": [0.04, 0.5], "mode": "alt", "bursts": 2 }` | explosions overhead |
| Dread tremble | `{ "f0": N, "f1": N+25, "ampDeg": [0.25, 0.35], "mode": "random" }` | the last shot |

Measured framings that work: a **close-up** needs target y 4.6 to 4.8 and distance 7.5 to 8.5 (closer or lower fills the frame with torso and crops the head); a **medium** is target y 3.9 to 4.1 at 11.5 to 12.5. Keep night `flame` sizes at 3 or less, or they bloom into white discs.

Framing rule: the caption baseline is at 71 % of the frame height. Aim the camera so faces sit between 30 % and 45 % from the top; in two-person shots keep the centre clear.

## 9. Power-academy style (14/12, opt-in)

Nothing here changes existing projects; a character or shot only gets it when it asks. Worked example: `projects/bell-zero` (`make_story.py`).

| Where | Option | What it does |
|---|---|---|
| `cast.json` character | `"style": "anime"`, `"eyeColor"`, `"lashes": true`, `"mustache": "#hex"` | bigger rounded-square head, anime eyes with a coloured iris and highlights, blush; every expression keeps working |
| `cast.json` hair | `blockSpiky`, `blockLong`, `blockSwept` | chunky block hair made for the square head |
| `cast.json` torso | `{ "kind": "uniform", "color", "trim" }` | academy jacket: collar, buttons, star crest, hem stripes |
| shot actor | `"badge": "F"`, `"badgeColor"` | round rank badge on the right arm |
| shot actor | `"band": "F \| 0"` or `[{ "f" or "word", "text" }]`, `"bandColor"` | glowing wrist band on the left arm whose text changes on a frame or word |
| shot actor | `"glow": [{ "f" or "word", "v" }]`, `"glowColor"` | the character lights up (0 to 1) |
| shot crowd | `"slope": [yFront, yBack]`, `"shirts": [...]` | crowd seated on a stand; fixed shirt colours |
| set | `arena` | night duel arena: sand, circle, stands, banners, tower, floodlights |
| vfx | `magicCircle`, `bolt`, `aura`, `burst`, `flash`, `bell` | rune circle (flat or upright), lightning, light pillars with sparks, impact burst, white screen flash, the ranking bell (rings and splits). Options are listed above each one in `src/engine/vfx/academy.ts` |
| vfx (21/12) | `runes`, `obelisk`, `portal` | a block of runes on a wall (or the floor with `tilt: 0`) carved dark that wake one by one (`wake`, `order: "random"`); a carved stone needle whose runes climb to a glowing tip; an upright portal: carved stone ring whose runes light from the bottom up, a rune circle, then a swirl that opens (`open`, `grow`) with sparks pulled in. Options above each one in `src/engine/vfx/runes.ts`; helpers `runes()`, `obelisk()`, `portal()` in `scripts/historia_kit.py` |
| clips | `showBand`, `knockback`, `shakeHands` | raise the wrist band, get thrown back, trembling hands |
| `story.json` | `"captionStyle": "gold"` | one UPPERCASE yellow word with a violet outline; keywords in white |

Story recipe that goes with it (channels that grew with this style): rule and wound in the first sentence, a rival with a huge number, a hidden power the viewer can read as a number that climbs, one family line, the hero can win and does not hit back, pay off every plant, end on the strangest image. Close-ups in this style: target y 4.0 so the face stays above the caption.

Render cost (measured 15/12): a camera `shake` turns on motion blur for every frame it covers, and a blurred frame is drawn 8 times. A 70-frame rumble made one shot 3.5 times slower than the rest of the episode. When a shake lasts more than a few frames, set the shot's `motionBlur` to the first 5 frames of each hit (`[[f0, f0 + 5]]`): the picture still shakes, only the smear goes. `projects/bell-zero/make_story.py` does it in `S()`.

## 10. Layered energy (23/12)

What makes a power scene look expensive is not one effect but several at once, in one colour, lighting the ground and the body. Options are listed above each effect in `src/engine/vfx/energy.ts`; helpers in `scripts/historia_kit.py`.

| vfx | Helper | What it does |
|---|---|---|
| `power` | `poder(x, z, color, [(f, 1), (f, 2), (f, 3)])` | flames that rise round the body, streaks, sparks, floating rocks, floor ring and light on the face; each level adds more and throws a burst |
| `stream` | `estela([[x, y, z], ...], color, start, dur)` | a ribbon of thin strands with sparks that flies along a path and into something |
| `shockwave` | `onda(x, z, color, at, size)` | impact: rings, flying rocks, glowing cracks, sparks and a flash of light |
| `beam` | `haz(x, z, color, start)` | a column of light from the sky |
| `motes` | `chispas(color)`, `polvo(color)` | sparks or dust floating in the air of any shot |
| `backlight` | `contraluz(color)` | coloured rim light from behind, whatever the camera does |
| `spirit` | `espiritu("golem", x, z, color, appear)` | any giant of the library made of living energy; it rises out of the ground |

Recipe: `look_=noche_de_poder(color)` + `contraluz` + `chispas` in every power shot; `poder` goes up a level on each number; `onda` lands with `SHAKE_HIT` and the `motionBlur` that `S()` sets. `beam` and `power` read best against a dark sky; by day keep `poder` for the peak only. Keep `stream` paths at 3 studs or more from the camera.

## 11. Winter town, characters of light and shadow, full-body acting (23/12)

Full example: `projects/sun-under-bed/make_story.py` (72 shots, helpers `sol`, `gente`, `night`, `ks`, `shake`, `w` at the top; copy them).

**Sets** (looks `WINTER_NIGHT`, `WINTER_DAWN`, `NIGHT_ROOM`): `winterStreet` (street of cottages with lamps; `dark` 0 to 1 = windows out, `lampsOut` = how many lamps are off), `winterGarden` (one house seen from its garden, front wall at z -7.5, fence at z 22), `winterRoofs` (actors stand on a flat snowy roof, more roofs behind for crowds), `winterRoom` (attic bedroom: gap under the bed at x -1.6..6.6, y 0..1.9, z -7.4..-2.4; window at x -6.2, y 3.4..9.2, z -8; `lamp: false`, `sky`).
Every wall, roof and floor uses `surface(kind, color, {zoom})` from `sets/kit.ts`: `rock`, `brick`, `cobble`, `plank`, `shingle`, `snow`, `metal`... with relief. Use it in new sets instead of flat colours.

**Effects** (options above each one in `src/engine/vfx/night.ts`): keys take `f`, or `word` + `plus`, or `u` (0 to 1 of the shot).

| vfx | What it does |
|---|---|
| `littleSun` | a ball of light with a face that hops, squashes, talks, grows and shrinks. `light` on snow: 2 to 6 (more burns the snow white); indoors 14 to 30 |
| `longNight` | a giant window into a starry night with antlers, hands and a mouth; `keys` move body, head, eyes, arms. By day give it `haze` with the colour of the sky |
| `nightHand` | only its hand, close to the camera (`pinch` 0 to 1) |
| `shades` | a crowd of shadow creatures with lit eyes; `sink: [f0, f1]` sinks them, reversed makes them rise |
| `lampLights`, `morning`, `nightClouds`, `inhale`, `snowfall`, `snowJump` | lamps that go out one by one, dawn sweeping the scene, clouds round a giant, air pulled into a mouth, snow, snow thrown off the roofs |

**Clips that act with the whole body**: `throwUp`, `lookUnder` (hands and knees), `startle`, `freezing`, `yell`, `heroStance`, `lookUpAwe`, `shield`, `bangDoor`, `oneClap` (hands meet at frame 9), `clapHard`, `ovation`, `laughHard`, `carry` (put it after `walk` in the list). They wind up, hit and settle, so give them 20 frames or more.
**A bare number in `clips` is a WORD of the script, not a frame**: `("throwUp", 0)` starts at word 0, so by shot 23 it ended long ago and the actor stands frozen. Use `at_frame(n)` for frame n of the shot, `W("...")` for a word, a negative number for "already doing it".

**Crowds**: people keep their distance and differ in height; `y` puts them on a flat roof.
**Music** (`meta.json`): `momentos` is a list of turns; `vuelve` brings the music back after `silencio`.

Framing rules learnt here: the caption sits at 68 % of the height, so faces and small characters stay above it; a big glow never crosses a face; before the full render, watch a strip of frames per shot (every 7 to 9 frames), because a middle frame hides frozen gestures.

## 12. Elemental powers, a falling moon, a sky giant (24/12)

Full example: `projects/moon-catch/make_story.py` (44 shots; helpers `tiro`, `luna`, `gigante`, `grieta`, `trozos`, `salva`, `fila` at the top).

**Sets**: `seaTown` (look `SEA_NIGHT`: square on a cliff, low wall at z -26, open sea and sky beyond, villas at x -22 and 22, `moon: None` to draw your own, `bunting: False` when the camera looks up) and `throwYard` (look `YARD_MORNING`: a target on the ground at 0, 0 and on the scarred wall behind it, a school with flags at z 34 facing it; put the throwers at z 15 to 17).

**Effects** (options above each one in `src/engine/vfx/moon.ts`):

| vfx | What it does |
|---|---|
| `elemental` | a throw of `fire`, `ice`, `bolt`, `water`, `wind` or `stone`: grows in the hand (`charge`), flies, bursts or is `caught`. By day keep `halo` at its default; more than that burns the shot white |
| `bigMoon` | the moon as a thing: `keys` move it, `heat` sets it on fire as it falls, `crack` fills its underside with coloured light, `stamp` leaves the giant's shape on it. Seen from below give it a `sun` with y under 0, or its craters vanish |
| `skyGiant` | a giant made of night sky with a crown of cloud, two hands that point, pinch and grab, and a drawn face (`faces`: bored grin laugh smirk puzzled shock gritted pick). `legs: true` only when he leaves the ground |
| `comet`, `crack`, `bits` | fire, ice and lightning wound round a path; the ground splitting; pieces that fly off |

**On the actor**: `arms=[{"f": 0, "v": 0.8, "up": 0.1}, ...]` lights the arms from the hands up (`v` 0 to 1.25, `up` 0 to 1). More than 1.25 washes the face out.
**Clips**: `catchBoth`, `catchLeft`, `catchRight` (contact at frame 3), `pitch` (leaves the hand at frame 12), `holdUp`, `heave` (leaves at frame 16), `lookHands`.

Staging learnt here: something huge over a small hero is read from far away and low (camera 40 to 60 studs back); a throw needs two shots, the wind-up from the front and the flight from behind; a vertical frame has no room for a side view of a throw, film it from behind the throwers. An info card never sits over the thing that matters: move it to the word before or after. A long camera shake stays at 0.6 or less; stronger ones only for the first frames of a hit. Light that burns a face white is worse than no light: lower `halo`, `light` and the arms' `v` until the eyes read.

## 13. A living mountain, sleep, a village in autumn (24/12)

Full example: `projects/yawn-power/make_story.py` (48 shots; helpers `monte`, `buho`, `bostezo`, `fuego`, `volador`, `zetas`, `cristal`, `gente`, `ventanas`, `mano` at the top).

**Sets**: `valleyTown` (looks `VALLEY_NIGHT`, `VALLEY_NIGHT_BACK` when the camera looks toward +Z, `VALLEY_DAY`, `VALLEY_DAWN`; round square with a fountain at 0, 0, the street leaves toward -Z; `y`, `z` move the whole town, `pip: "hole"` leaves a hole where his house was), `valleyField` (`VALLEY_DAY`: a lane with flags every ten feet and the school), `valleyRoom` (`VALLEY_NIGHT`, `VALLEY_DUSK` for the balcony seen from outside; glass doors `open` 0 to 1), `napBus`, `napParty` (`INSIDE_WARM`), `napCinema` (`CINEMA_DARK`; `front: 3` puts a row of seat backs before the shoes).

**Effects** (options above each one in `src/engine/vfx/mountain.ts` and `nap.ts`):

| vfx | What it does |
|---|---|
| `mountain` | a mountain with a face: 100 tall, `keys` move eyes, lids, brows, mouth, jaw, nose, breath; faces in `MOUNTAIN_FACES`; two stone hands (`L`, `R`) |
| `ridgeRing` | its body curled round a town; `heldHouse` a house torn from the ground, with a balcony and people who move with it; `skyPuffs` clouds that can be swallowed; `snore` Zs and a nose bubble |
| `owl` | a round talking owl with spectacles that dozes, falls, opens its wings |
| `yawnWave` | rings of soft breath with stars, for any power that makes no noise |
| `fireBreath` | a long flame between two points; `cover` (0.55) makes it read by day |
| `glassBurst` | windows that explode; the pane stays broken in its frame |
| `flyer` | any character of the cast in the air, with its trail |
| `eyePool`, `feathers`, `flameHat`, `lamp` | a pool under an eye, loose feathers, Vega's hat on its own, a light where the shot needs it |

**Faces**: `yawnStart`, `yawnBig`, `yawnEnd`, `fightYawn`, `drowsy`, `asleep`, `asleepSmile`, `drooling`. `deadpan` has its eyes shut: for a hero who looks at something use `blank`.
**Clips**: `yawnStretch`, `yawnAt`, `holdYawn`, `dozeStand`, `sleepSitL`, `sleepSitR`, `sleepTable`, `dropBack`, `dropFront`, `dropLeft`, `dropRight`, `climbUp`, `knockSoft`. `pointYou` seen from the front is only a big hand: use `armsCrossed`.
**Crowds**: `sit`, `asleep`, `drop: {f: [a, b], from: [x, z]}` (they fall asleep in a wave), moods `yawning` and `asleep`.
**Sounds of our own** (`scripts/sfx_sintesis.py`, no credit needed): `extra/yawn`, `bigyawn`, `snore`, `roar`, `rumble`, `glass`.

## 14. Five worlds from 24/12: weather, bad luck, floating, a gate that talks

Options are written above each piece in its file. All of it is in layers and pure functions of (frame, seed), so it can be reused in any story. New stories get their own set and design; take the pieces, not the whole world.

| Files (`src/engine/...`) | Sets | Effects |
|---|---|---|
| `sets/river.ts`, `vfx/weather.ts` (story `rain-on-me`) | `riverTown`, `rainRoom` | `cloudPal` (a cloud with a face), `fireGiant`, `waterShot`, `steamBurst`, `miniSun`, `twister`, `rainbow`, `risingDrops`, `puddles`, `riverWater` |
| `sets/luckcity.ts`, `vfx/luck.ts` (`bad-luck-long`) | `luckCity`, `luckStadium`, `bowlingHall` | `taker`, `luckProp`, `smash`, `giftOrb`, `boltRain` |
| `sets/float.ts`, `vfx/float.ts` (`rocks-backpack`) | `danceHall`, `floatHall`, `dentist`, `floatClass`, `skyTown`, `moveStreet` | `floatProp` (backpack, boots, rocks, pigeon, ladder, bunch), `popRise` |
| `sets/gateTown.ts`, `vfx/gate.ts` (`polite-gate`) | `gateTown` (`feast`, `lamps`, `flags`, `noWall`) | `gatePal` (town gate or, with `small`, a house door), `stoneGiant`, `wolfPack`, `fatCat`, `lostBalls`, `kiteFlock`, `plateHop`, `bigKey` |

- **Something that talks and is not a person** (`cloudPal`, `gatePal`, `floatProp` pigeon): give the words as `talkWords: [first, one after the last]`; the build turns them into frames. `talk` alone is for frames.
- **A giant** needs something of known size in the same shot (a person, a gate) and a camera near the ground that tilts up. Keep it out of the picture until its moment: a bank of `skyPuffs` over the wall hides one 44 tall.
- **`glassBurst` on a ceiling or a skylight:** `hole: false`, or the dark broken pane is seen from the other side.
- **`look_` replaces whole blocks:** when it changes `post`, write all of `toneMapping`, `exposure`, `bloom`, `ao` and `grade`, or the render stops. `RAIN_OVERCAST` alone is grey and foggy; `polite-gate` shows a storm that keeps its colour (`TORMENTA`).  A `sky` without `gradientHeight`, `hazeHeight` and the `cloud…` fields comes out as two flat bands with a hard edge (29/12).
- **Sounds of our own:** `extra/quack` and `extra/creak` (made by code, no licence needed).

## 15. Three worlds from 29/12: footprints a day early, houses that lean, chairs that grow

Same rule as section 14: options above each piece in its file, pure functions of (frame, seed), take the pieces and not the whole world.

| Files (`src/engine/...`) | Sets | Effects |
|---|---|---|
| `sets/footTown.ts`, `vfx/footprints.ts` (story `early-footprints`) | `footStreet`, `footBridge`, `jailCell` | `footTrail` (glowing prints that appear, light up or are pressed in), `snailPal`, `oldBridge` (planks fall in order), `frogBoots`, `pickleJar`, `lunchBox`, `cellDoor` |
| `sets/leanTown.ts`, `vfx/lean.ts` (`leaning-house`) | `leanStreet`, `leanRoom`, `leanRock`, `empty` (sky only) | `leanHouse` (leans, gets up, walks, bends its knees, forty ropes), `fishBowl` (the water stays level), `boatHut`, `bigSea`, `longBeard`, `bathTub`, `redBoat`, `resbala`, `flatCar`, `shears`, `sledge`, `coils`, `houseFoot` |
| `sets/chairSchool.ts`, `vfx/chair.ts` (`tall-chair`) | `chairYard`, `chairHall` (a ruler of 50 feet on the wall), `basementHall`, `chairGym` | `tallChair` (with or without a face), `basementBeast` (fur, 27 tall, holds a building), `cafeBox`, `forkRack`, `lockDoor`, `cookies`, `bunnyEars`, `bentLamp`, `pairEyes` |

`vfx/pals.ts` has the shared pieces for something that talks and is not a person: eyes with lids and a look, blinking, a mouth that follows its words.

- **`lift` on an actor:** `lift: [{ f, y, pitch, roll }]` raises somebody off the ground and tips them (riding on a back, a chair, a boat, a walking house). Keys are frames of the shot. Compute them from the keys of whatever carries them: helpers `en_casa` (`leaning-house`) and `en_silla` (`tall-chair`) in their `make_story.py`.
- **Riding on somebody's back:** `a_cuestas` in `early-footprints`. No `sit` (the shoes come out of the chest of who carries) and, seen from the front, no `hug` (the arms cover the face): `rest` or `cheerLoop`, 2.5 up and 0.95 behind.
- **`camera.rollTo`:** the roll goes from `roll` to `rollTo` during the shot. A room built straight and filmed with a roll is a leaning house; give the same number to whatever stays level (`level` in `fishBowl`, `lean` in `leanRoom`).
- **`rain` has `near`:** no streaks closer to the camera than that.
- **`follow` moves an effect by what the actor has moved**, so the effect's own `pos` has to include where the actor starts. `lookDown` is the clip for looking at one's feet (`lookUnder` crouches).
