# City Driver - patch notes

Newest first. One section per published generation.

## generation 145 - 2027-01-01

Added
- The frame-locked-sfx skill in docs/skills/frame-locked-sfx: sfx_design.py finds the events in a clip, writes a beat sheet, synthesises one layered hit per beat, muxes without touching the picture, then measures every rendered transient back against the sheet in milliseconds and fails when one is late or missing
- Verified against a synthetic clip with flashes at 1.00, 2.50 and 4.00 s (found to the frame, delivered within 0.6 ms) and against the arachne walk loop (four beats, 0.8 ms worst drift on the muxed mp4)

Fixed
- Nothing in the page. This generation adds a build-time tool, so the published build is unchanged

Still broken
- The layers are synthesised placeholders that prove timing, not taste
- The analyser reads a cut between text cards as a hit: a 27 s promo clip with a card every second returned 35 beats, so it is for gameplay, not slideshows

## generation 144 - 2027-01-01

Added
- The arena reads its colours from one object: STYLE_CONTRACT in the page, with named roles for the stone, the wall courses, the podium, the recesses, the timber, the sand, the floor slabs and the two light colours. `?style=raw` switches it off, so a capture can show exactly what a style change did
- The reference-to-game skill in docs/skills/reference-to-game: intake and authority per modality, the style contract as code, the first-scene checkpoint, and the separate verdicts
- The build now logs a style line on every load: `style: locked, 8 material colours, 2 off-contract #ffffff #f9e5cb`

Fixed
- The crowd was ten random hues per instance, so the bowl held blue, magenta and teal figures inside a stone, timber and cloth palette; it now draws six roles (cloth mid, cloth cold, stone shadow, skin, timber dark, terracotta) across seven weighted slots, and the seeded layout is unchanged

Still broken
- One seating tint (#f9e5cb) is computed at runtime and no role names it, so the drift line still counts it as off-contract
- The sand is a photographic texture with grain; STYLE.md allows flat blocks and no photographic detail, and that conflict is still open
- The crowd is still stand-ins, not the real spectator set

## generation 143 - 2027-01-01

Added
- The Colosseum is the level: the 188 x 156 m building, its 48 m wall, the podium and the seating, built by the arena module with its own four CC0 texture sets, its own sand floor and its three bowl lights
- The crowd is in: 2000 instanced stand-ins on the seating, on by default
- The camera sits behind the shoulder in the bowl, 5.6 m out and 2.3 m up, and its arm stops at the podium ellipse

Fixed
- Spawned enemies were thrown back to the arena spawn every frame: the village walker loop was walking them too, with none of its fields, so it wrote NaN into their position and the guard reset them. Two grunts now stay where they are placed and both take 20 damage on one swing
- A green band of field showed between the sand and the seating because the terrain heightfield rose above the arena floor inside the building; the terrain now sits below the sand under the footprint
- Tone mapping was AgX and the midtones read as one flat band: the renderer is on ACES filmic now, exposure 1.0
- The sun shadow camera covered a 68 m box over a 188 m building, so the wall cast its shadow outside the frustum; the box is 210 m now
- The arena textures were pinned at anisotropy 8; every texture on a floor or a long wall now uses the renderer maximum

Still broken
- The seating materials are not final and the crowd is placeholder stand-ins, not the real spectator set
- The pale slabs on the sand are the module hypogeum trap doors in flat colour, not yet textured
- Contact timing is still the old Mint-clip percentages, not re-measured against the KayKit attack clip

## generation 142 - 2027-01-01

Added
- Four skeletons walk in through the gate: the first wave, one at a time up to two alive, 2.5 seconds apart, with the spawn point, the cap and the gap all passed in as parameters
- The sword now has something to hit. One swing took two grunts from 60 to 40 on the same frame, which is the arc the whole wave design rests on

Fixed
- The player spawned with his back to the gate, so a forward arc could never touch anything walking out of it - he now starts turned to face it
- Enemies stood a metre below the player on the plaza because they used the raw ground height; everything that stands on the floor now uses one ground function

Still broken
- The courtyard is still the arena: the Colosseum is built and not yet swapped in
- Contact timing is still the old Mint-clip percentages, not re-measured against the KayKit attack clip

## generation 141 - 2027-01-01

Fixed
- Pressing Play shows the arena on the first frame. The camera used to be parked on the title view and settle over the next few frames, so the first thing after Play could be a bare field of sky and paving - one frame on a fast machine, seconds on a slow one
- The sword does 20 damage, not 18. Every wave and every enemy HP in the design was derived from 20, so the 18 was a stale constant

Still broken
- Contact timing is still the old Mint-clip percentages, not re-measured against the KayKit attack clip

## generation 140 - 2027-01-01

Fixed
- The townsfolk are out of the yard while the wave loop is built: their weapons are skinned to the rig rather than being separate nodes, so hiding them was never going to work, and an empty arena is an honest arena

Still broken
- The crowd is gone. It comes back once the arena has enemies to watch instead of shoppers
- Contact timing is still the old Mint-clip percentages, not re-measured against the KayKit attack clip

## generation 139 - 2027-01-01

Added
- Every build stamps a short build id into the page, so a screenshot taken from a build can say which build it came from

Still broken
- Contact timing is still the old Mint-clip percentages, not re-measured against the KayKit attack clip

## generation 138 - 2027-01-01

Added
- The player carries a gold ring on the ground under his feet, and nothing else in the yard does
- Every townsperson is now one of the other Adventurers - Ranger, Rogue, Rogue_Hooded, Barbarian, Mage - and their weapons and shields are hidden, so the yard is unarmed

Fixed
- Two or three knights stood in the crowd beside the player, so "which one am I" was a guess - the Knight model is now the player only

Still broken
- The gold ring reads as a crescent from the standing camera: the half behind the player is hidden by his body, so it is a hint, not a spotlight
- Contact timing is still the old Mint-clip percentages, not re-measured against the KayKit attack clip

## generation 137 - 2027-01-01

Added
- The knight is KayKit's Knight from the Adventurers pack, with its animation set from the Character Animations pack on the same rig: Idle_A, Walking_A, Running_A and a melee attack, no retarget
- The whole cast is one family now: the player, the villagers and the buildings are all KayKit, so the player no longer looks like he wandered in from another game

Fixed
- The player was a realistic proportioned model standing among chibi villagers - the mismatch he named. It is gone, because the player is chibi too

Still broken
- Contact timing is not re-measured yet: the swing still uses the old Mint-clip percentages, which do not apply to the KayKit attack clip

## generation 136 - 2027-01-01

Added
- The gate is open on the north wall, the side the player faces from spawn: two towers, a lintel over a 9 m opening, and the wall runs closed either side of it
- The courtyard paving follows the ground closely enough that the ground no longer shows through it

Fixed
- The gate was built on the south wall while its towers and lintel sat on the north one, so the opening was walled over and the wall you look at had no way in
- The seam across the lower half of the frame and the stepped dark patches were the painted ground coming through the paving, which dipped between its own vertices

## generation 135 - 2027-01-01

Added
- Patch notes for every generation since 128 are on the page now, so the record matches the build

Fixed
- The progress page was four builds behind and described a game that no longer exists

## generation 134 - 2027-01-01

Added
- The knight is the 35-clip rig: sword, spear, two-handed, dodge, roll, hit reactions and deaths, all of them driving the fighter clock
- His base colour is decoded from a standalone image instead of being cut out of the model file, which is the route every future character takes

Fixed
- The knight rendered as a solid black silhouette: the texture inside the model file never came out usable, so the colour now comes from its own image

## generation 133 - 2027-01-01

Fixed
- The build tag is gone from the title screen
- The title plate reads The Ashen Yard from the one place the plate actually reads from, which is not the same file as the intro and the Controls

## generation 132 - 2027-01-01

Added
- The title screen sits at the top of the frame, so the name, Play and Settings are all on the first screen without scrolling

Fixed
- The game started below a tall file card on a phone; it is the first thing on the page now

Still broken
- On a phone the file is rendered at half the card width by the host, so the game sits in a column with white space beside it. Not something the game can fix

## generation 131 - 2027-01-01

Fixed
- The four plain plaster blocks with a roof dropped on them are gone
- The round compass and the minimap cluster are hidden

## generation 130 - 2027-01-01

Fixed
- Houses along the wall sat their roofs seven metres up on the heightfield; every house now stands on the courtyard floor

## generation 129 - 2027-01-01

Fixed
- The villagers read as people instead of flat colour: their atlas is decoded from the model bytes before the parse block, where it used to be scoped away

## generation 128 - 2027-01-01

Added
- The camera sits about 5 m up and 11 m back looking 13 degrees down: the wall, the roofs pressed against it and the open middle are in one frame instead of the frame being mostly floor
- The courtyard is paved wall to wall with cobbles drawn in the page, stones about half a metre across, so the paving reads as stone underfoot instead of a chessboard
- The clock starts at 13:00, so the sun is high and the yard is lit rather than half of it sitting in the wall shadow
- The minimap is the arena now: dark ground outside the wall, cobble inside it, the towers along the circuit, the castle and the gate marked in gold
- AgX tone mapping where the renderer has it, so the bright sky stops clipping the roofs to white

Fixed
- The minimap was still drawing the old village with The Square, Shops and Spawn Point on it
- The compass strip and the name tag sat across the middle of the frame; both are gone
- The errand and its strip across the screen are off

Still broken
- The villagers still read as flat colour: their texture atlas is packed inside the model and does not decode on the host. They are tinted per villager as a stopgap

## generation 127 - 2027-01-01

Added
- The arena: one 60 by 60 metre courtyard inside the wall, paved wall to wall, buildings pressed against the inside face on every side, the castle mass closing the south end and the gate the only way in
- Combat wired from the gameplay modules: left click swings, right click holds the guard, Q dodges, W A S D moves. The swing runs on the fighter clock, the hit resolves only inside the active window, and a landed hit freezes the world for 70 ms while the camera keeps running
- The villagers carry weapons and will close on you and swing

Fixed
- The courtyard floor was lawn showing through the joints of the paving, which at nine repeats read as green stripes painted across the ground

## generation 126 - 2027-01-01

Added
- A town wall: a closed stone circuit 3 m thick and 12.5 m to the walkway with crenellations along the top, square towers on a constant 28 m pitch, and a gate on the street with two taller towers
- A castle at the north-west corner as one mass, with four corner towers and a keep, the wall running into it
- Roofs packed against the inside of the wall on every side: pitched terracotta roofs in a continuous band, so the town reads as roofs and streets rather than a lawn
- The minimap draws the wall circuit, its towers and the castle from the same data the world is built from

Fixed
- Shadowed stone read dark and green: the hemisphere light was bouncing green off the ground onto every face the sun did not hit. The bounce is a neutral warm grey now and the sun still does the shaping
- The trees were 2 m shrubs beside a 12.5 m wall - the ring scaled them as if the model were 9 units tall when it is about 1.4 - and they stood in a row right up to the gate. They are 18-30 m now, cleared 60 m back from the gate, and never inside the walls

## generation 125 - 2027-01-01

Fixed
- Every model is textured on the live link again. The page runs inside a frame that refuses a data: image, so every atlas was silently failing and each model fell back to one flat colour - which is why the knight was a red silhouette and the town looked painted. The atlases are decoded from raw bytes now, which that frame cannot block

## generation 124 - 2027-01-01

Fixed
- The HP, MP, SP and XP bars are smaller: the block is 190 px wide instead of 250 and about a third shorter, with tighter spacing and the same frame and fill art, so the bottom left of the screen is the world again instead of four fat rows over it

## generation 123 - 2027-01-01

Added
- The street has a continuous frontage: twelve narrow buildings fill the gaps between the plots on both sides, so the houses stand shoulder to shoulder and the road runs down a corridor instead of across a lawn

## generation 122 - 2027-01-01

Added
- People on the street: ten villagers walk the length of the road and turn at the ends, from the adventurer set - barbarian, knight, mage, rogue and hooded rogue. They load after the first frame so the world does not wait for them, and they step at full rate within 25 m of you and a quarter of it further out

## generation 120 - 2027-01-01

Added
- One file. The whole game - engine, models, textures, audio and fonts - is inside a single .html that opens by double-clicking it, with the network off. Nothing is fetched at runtime
- Hold the right mouse button and drag to look around; the camera orbits where you point it

Fixed
- The red error screen: the audio pack used to be fetched as a data URL, and a refused fetch took the whole game down. The sound data is read straight out of the file now, and a sound that will not decode is just a missing sound
- The knight rendered as a flat dark silhouette when his texture failed to load. A textureless model is now lit and matte instead of black, so a missing image costs detail, not the model
- A and D were the wrong way round: the strafe direction was the camera right vector negated, so A went right and D went left. Both are correct now

## generation 119 - 2027-01-01

Fixed
- The objective is one strip at every size: under the compass bar on a wide frame, under the stat bars on a phone, cream text on the same dark band with a gold edge. The name plate is name and level again, at the height it had before the errand
- The objective no longer sits in the name plate at all. The plate is a fixed-height banner whose artwork ends above its own box, so a third line inside it hung off the parchment bottom roll however tall the banner was made
- On a phone the objective line used to cross the XP bar and the clock and could not be read; it now has the strip under the bars to itself
- The beacon is a solid translucent gold column 17 m tall with a bright spine and a gold ring on the ground. At 9 m and drawn additively it washed out against the sky, and at the mill it stood behind the building and could not be seen from the road

## generation 109 - 2027-01-01

Added
- A quest state machine and a walk-within-a-radius trigger, taken from the module the gameplay agent packaged. One throwaway errand runs end to end on them: walk to the well, carry a crate to the mill, get paid 12 coins
- The objective line and a gold beacon at the current target. No new panel and no new props: the line rides in the name plate that already exists, and the beacon is a column and a ring at the well and the mill that were already standing

## generation 108 - 2027-01-01

Fixed
- On a phone the game frame was 342 by 608 inside a 390 px page, boxed in by the page padding: it now runs full bleed at 390 by 844, which is the frame he will actually see
- The prop contact shadows were being laid four to seven metres above the props: they were placed from a sampled ground height that does not match the models, so they hung in the sky and every crate, barrel and rock read as shadowless. They now sit on the prop own base, measured from its bounding box
- The pickup shadows are measured the same way, so the chest and the potion sit in their shadows instead of beside them

## generation 105 - 2027-01-01

Fixed
- The sun shadow map is 2048 over a 90 m box instead of 1024 over 120 m, and the depth bias is a third of what it was with a normal bias on top: small props now throw a real shadow and the knight shadow starts at his feet again
- The pickup shadows are sized to the thing standing on them: the coin was wearing a 1.5 m shadow, which read as a hole in the road with nothing in it
- A taken pickup now takes its shadow with it instead of leaving a dark ellipse behind
- The crate, barrel and rock contact shadows are wider and sit further off the ground, and the debug line lists every spot they were laid on

## generation 100 - 2027-01-01

Fixed
- The prop contact shadows are stronger and wider, laid 9 cm clear of the ground so a slope cannot swallow them, and the debug line reports how many were laid (blobs) so the audit can check them without guessing from a picture

## generation 99 - 2027-01-01

Fixed
- The crates, barrels and rocks have contact shadows: the shadow map is 1024 over a 120 m frustum, so a prop under a metre threw nothing and the audit measured the grass at its base as identical either side. One merged decal under all of them, one draw call

## generation 98 - 2027-01-01

Added
- A thumb base at the lower left, visible at rest on a phone: drag from it to walk. Touch movement was there all along, but nothing on screen said so until a thumb was already dragging
- The square has an edge: a course of larger stones round the rim, and beyond it the paving is bitten away in irregular pieces so the outer stones stop at different distances and the stone thins into the grass instead of ending on a drawn line

Fixed
- The weather chip hung off the left edge on a phone; the dial keeps the time at the top right and the chip is hidden at that size
- The name plate is gone below 500 px: it said what the bars already say, over the middle of a 342 px frame
- The controls text on the file page tells him to drag his thumb in the lower left and tap the bag in the lower right, instead of listing keys

## generation 96 - 2027-01-01

Fixed
- The phone HUD is laid out for a 342 by 608 frame: the bars are a narrow column under the minimap instead of a wide block over the knight, the name plate is the parchment at a size the phone can hold, the bag button is clear of the hotbar, and the title wordmark fits its plate instead of running past both ends

## generation 95 - 2027-01-01

Fixed
- The 3632 px phone frame: the game set its own height from the window height, and the hosted page sizes its iframe to the height of the frame inside it, so the two grew each other. On a narrow screen the stylesheet ratio owns the height now and the page settles

## generation 94 - 2027-01-01

Fixed
- On a phone the game frame was measured in vh, and the hosted page sizes its iframe to the height of what is inside it, so the two chased each other up to a 3632 px tall frame with the game squashed into the top. The frame carries its own ratio now and the page settles at one height
- The title camera stands left of the street centre line, so the big tree is on the frame edge instead of taking a third of the picture

## generation 93 - 2027-01-01

Fixed
- The title backdrop now sits at eye height on the square looking down the street: paving in the foreground, houses either side, the tower ahead. It was parked on the ground plane, which filled the frame with grey road at a grazing angle
- The scrim is back at its original strength. The title looked grey because of that camera angle, not because the scrim was too dark

## generation 92 - 2027-01-01

Added
- The village square is paved: flagstones with joints you can see, a colour of its own for every stone, and a worn band down the middle where the street crosses it. It replaces the loose hex tiles, which read as debris over the grass and spilled onto the road

Fixed
- The camera sat 4.2 m behind the knight and 12 degrees down, which read top-down; it is 5.0 m behind and 6.5 degrees down now
- The title and pause scrim was greying the village out: it is lighter and no longer dims the canvas behind it

## generation 91 - 2027-01-01

Fixed
- The title backdrop was the default dark sky, not the 08:00 world: the palette was only applied once the village had streamed in, and the loop does not run while the title is up. It is applied when the village is ready and kept applied while paused
- The pause panel had a dark lip under its gold frame where the window background painted behind the art rounded corners

## generation 90 - 2027-01-01

Fixed
- The church tower tops out at 14 m instead of 19: the deeper stretch was turning its door into an orange band up the shaft. The tower keeps its own pointed spire, which is the cap

## generation 89 - 2027-01-01

Fixed
- The nave was buried: the church stretch set the object height outright instead of nudging it, and the church stands on ground metres above zero. It nudges now, so the nave and chancel stand where they belong
- The stone cap is out: it stuck out of the tower spire as a flat dark bar

## generation 88 - 2027-01-01

Fixed
- The church masses are stretched to the height their plots carry (tower 19 m, nave 10 m, chancel 6.5 m) instead of being fitted by footprint, which is why the tower was a house with a pyramid on it

## generation 87 - 2027-01-01

Fixed
- The stone base course under the church read as a grey terrace at a 22 m footprint, so it is out; the tower carries the stone with a smaller cap

## generation 86 - 2027-01-01

Added
- The church: a nave taller and longer than any house, a lower chancel, a stone cap on the tower and a stone base course under all three

Fixed
- The church read as the biggest house in the vale; it now has its own massing, built from the kit already in the build

## generation 85 - 2027-01-01

Fixed
- The haze closes at 200 m instead of 285, so the ground never reaches the sky as a line, and the wood sits closer and taller (three rings from 88 m, 15 to 24 m trees)

## generation 84 - 2027-01-01

Fixed
- The treeline ring is taller and thicker (three rings, 13 to 21 m trees) and the haze starts at 100 m and closes at 285, so the far field goes pale before the world edge

## generation 83 - 2027-01-01

Fixed
- Gen 82 did not boot: the fog constants were declared after the line that used them. They are literals now and the page comes up

## generation 82 - 2027-01-01

Added
- A short wide brick stack on every roof, in place of the kit flue
- A ring of dark trees at the far edge, three deep
- A ground skirt under the heightfield, so the world does not stop

Fixed
- The kit chimney (a tall thin grey cylinder with a dark cap on every roof) is dropped at load time and replaced by a masonry stack that samples a brick texel in the same atlas
- The horizon: the fog is linear with a start at 130 m, takes the sky colour of the hour, and the ground now runs past it, so the green disc no longer ends on a line against the sky

## generation 81 - 2027-01-01

Fixed
- Measured the kit chimney and tower stone out of the model atlases and pushed it toward the plaster range. It loaded clean, but on screen the stacks still read grey, so this build did not fix them

## generation 80 - 2027-01-01

Fixed
- The HUD is hidden behind the pause menu as well as the title

## generation 79 - 2027-01-01

Fixed
- Ambient is up to 1.05 and warmed, with the sun down to about 1.0: the shadow side of the village was going to near-black, which is what made the right of the road read as a different game

## generation 78 - 2027-01-01

Added
- A baked contact blob under every pickup, so a small prop sits in its own shadow instead of reading as floating

Fixed
- Every plot draws from the one warm plaster family: the church, the manor halls, the barns, the smithy and the mill included. The cold stone set and its tall dark chimneys are out of the build

## generation 77 - 2027-01-01

Fixed
- The village is one material family: the cold grey stone set with the tall dark chimneys is out, and the houses vary by roof colour and height instead
- The merge keys on the atlas image, so one sheet is one draw call again

## generation 76 - 2027-01-01

Added
- The ground is painted with a second green at two scales, so the field is not one flat tone

Fixed
- The village is merged one mesh per texture sheet instead of one for everything, which is what made the church a black block: it was sampling the houses’ atlas
- The palette now drives every merged sheet, so the church takes the same hour as the houses
- The 07:00 and 12:00 palette entries are a pale blue sky with a warm-white horizon and a warm sun, not a salmon dusk
- Pickups sit on the ground instead of a hair above it
- The compass is hairlines over a light strip, not a filled dark box
- The gear and fullscreen glyphs are gold on the iron socket instead of a grey square
- The map plate and the title now read the same name, The King’s Vale, from one string

## generation 75 - 2027-01-01

Added
- A pickup freezes the simulation for 70 ms, shakes the camera and plays a two-note chime

Fixed
- The HUD is hidden while the title screen is up

## generation 74 - 2027-01-01

Fixed
- The frame takes the hosting page’s chrome into account, so the game ends on the fold with no dead band and nothing to scroll for inside the page
- The title and pause scrims are lighter, so the village reads behind them instead of going black

## generation 73 - 2027-01-01

Fixed
- The title plate and the menu rows no longer collide at a 608 px frame: the column is centred as one unit

## generation 72 - 2027-01-01

Added
- Front screen: the kit title over a blurred still of the village, with Play, Settings and Continue
- Escape opens the kit pause menu (Resume, Settings, Controls, Quit) and the world stops simulating underneath it
- The three sliders on both screens drive the music, ambience and effects buses, and the values survive a reload
- Autosave every 20 seconds and on pause: Continue restores the position, the pack and the world clock

Fixed
- Ambience has its own bus level now instead of riding the effects slider

Still broken
- The title carries the working name The King’s Vale from the drop-in, which has not been approved yet

## generation 70 - 2027-01-01

Added
- The dial and the minimap ring are drawn to the kit look: dark brushed iron, a bright outer lip, sixty ticks and eight rivets
- The minimap ring is scaled so it lands on the rim of the disc instead of covering the map

## generation 69 - 2027-01-01

Added
- Hotbar: six 40 px iron sockets with slot numbers and a dark icon well, and the bag key is a 48 px socket at the end of the row instead of a text button
- Clock: a 100 px iron dial with the time inside it; the weather is its own torn parchment chip to the left of the dial
- Name plate: the kit parchment at 360x70, border-image slice 21 26 18 26 with fill, name 18 px on the parchment
- Minimap: iron ring art over the disc with a gold bezel on the rim
- Compass: a 340x30 metal strip with faded ends and a gold needle element
- Gear and fullscreen moved below the dial and drawn in the same iron socket as the bag key

Fixed
- The inventory panel no longer hangs below the game frame: the layer is pinned to the frame and the panel height fits it
- Bars sit at the kit pitch (250 wide, 32 tall, 7 gap) at bottom 44
- The name plate border was declared with no border-image, so the parchment never drew; it draws now

Still broken
- The kit did not include dial_iron_ring.png, so the dial and the minimap ring use a ring drawn to the kit look and inlined with the rest of the art

## generation 68 - 2027-01-01

Added
- The sky dome follows the camera at a 360 m radius, so the horizon never opens up at the edge of the world

Fixed
- The sky went black after the palette merge because the dome was centred on the origin

## generation 67 - 2027-01-01

Added
- The whole village now draws through one palette-driven vertex-lit material: hemisphere ambient, a wrapped sun with a squared terminator, baked AO in the vertex colours, exp2 fog and a palette tint
- The village geometry is merged into a single mesh at load, so 38 placed objects are one draw call
- The hour drives the palette: sun colour and intensity, ambient, fog colour and density and the sky dome all come from the same five numbers
- Fog colour equals the clear colour, far plane 400 m

Still broken
- Shadows are off for the village: the AO is baked, per the decision to spend the shadow budget nowhere

## generation 66 - 2027-01-01

Added
- The vale ambience loop plays on the ambient bus, looping seamlessly, and the three volume sliders drive master, music and effects
- Footsteps and landings are synthesised on the effects bus: a filtered noise step every stride, harder when sprinting, and a low thump on touchdown

Fixed
- The inventory screen is the 1.1.0 build with the phone detail sheet

Still broken
- The audio package holds six loops, not eight: peaks ambient and music never arrived, so nothing peaks-related is wired
- The vale has no music bed of its own, so the music bus is silent here; the region beds are inlined and ready for when the regions exist

## generation 65 - 2027-01-01

Added
- The bag is the approved HUD kit inventory screen: framed panel, parchment header, tabs, detail card with weight, value, stack and rarity, and an action chip
- It is fed the real item table and the pack's own icons; the bag button and the I key open it

Fixed
- The plain grid I invented is gone

Still broken
- Use and Equip on the chip report into the debug channel; nothing in the world consumes an item yet

## generation 64 - 2027-01-01

Added
- The church has its tower and chancel: the 19 m tower from the plan and the low east end, both built from kit models
- Buildings are limited by the plot height as well as its footprint, so a tower is tall and a barn is low
- A sun disc and halo in the sky, on the light's own azimuth, so the shadows have something to agree with

Fixed
- The five 0.93 m medievalpack trees at the wood's edge are 8 m now
- The movement module's self-test read process.argv at import, which blanked the page; guarded, and the corrected copy from main is in place

## generation 62 - 2027-01-01

Added
- Movement and camera now run on the drop-in module: one fixed 1/60 s simulation, coyote time, jump buffering, reversal forgiveness, landing momentum, trauma shake and a wall probe against the plots
- Jump is on the space bar

Fixed
- Camera smoothing is frame-rate corrected, so the camera behaves the same at 30 and at 144 fps
- Camera auto-centre is off while the player is steering, which stops a character holding back from walking in a circle

## generation 61 - 2027-01-01

Added
- Camera: 50 degree lens instead of 70, chase distance 6.4 m, height 2.1 m, so the street stops reading twice as long as it is
- Props are sized by what they are: barrel 0.9 m, crate 0.8 m, rock 0.8 m wide, fence 1.1 m tall and 6 m long, prop trees 9 m
- Shadow map is one 1024 bubble of 40 m that travels with the player, so the church, the manors and the mill cast shadows
- The inventory dims and blurs the world behind it

Fixed
- The hex plaza seats every tile on the ground under itself instead of one centre height, which removes the 0.27 m hover at the rim
- Pickups have a footprint the player is pushed out of, so the open chest cannot be stood inside

Still broken
- PROVISIONAL: item weight and value are a per-category estimate written for this build, not data from the pack and not a real economy. They sit in the item table as data and are flagged there.
- The bag is still the plain grid, not the HUD kit inventory screen; that swap is waiting on the kit markup

## generation 60 - 2027-01-01

Added
- Teleport can also be requested by setting the tpReq attribute on the page root, which works from outside the game

Fixed
- The teleport event from outside the game carried no payload, so nothing moved

## generation 59 - 2027-01-01

Added
- Debug teleport: window.__ncTeleport(x, z), a nc-teleport DOM event, or the URL hash #tp=x,z, returning the new position and the ground height there
- The frame publishes its player position and item count into the page, so a pickup can be confirmed without reading pixels

Fixed
- The game box is sized to the screen below the host header, so the hotbar and bars are fully on screen without scrolling

## generation 58 - 2027-01-01

Added
- Pickups stand slightly off the street line so they are visible ahead of the knight and still collected when he walks past

## generation 53 - 2027-01-01

Added
- The item table is real: 106 models from the Ultimate RPG Items pack, each with the pack author's own icon render, a category, a weight and a value
- Hotbar with six slots at the bottom centre and a Bag button beside it; picked-up items appear in the slots with their counts
- Inventory grid: 24 slots showing the icon and count for everything in the bag, with total items, weight and value
- Three pickups stand in the village where you can walk over them: a chest that opens and gives three coins, a filled potion and a loose coin

Fixed
- The status bars are kit art with the track made transparent and a real fill underneath, so a bar at 84 is at 84 and not at the 71 baked into the PNG
- The compass letters are text elements on the strip; the canvas letters were not painting at all
- The weather word sits on a second line inside the clock panel instead of being cut off by it

Still broken
- Weight and value per item are per category, not per model: the manifest carries neither number

## generation 52 - 2027-01-01

Added
- Clock and temperature panel top right, two lines, nothing clipped
- Compass strip top centre with real letters, driven by the camera heading
- The sun's elevation now comes from the same in-world hour the clock shows, so shadows agree with the time

Fixed
- Compass letters render at all
- Weather word no longer cut by its own panel

## generation 48 - 2027-01-01

Added
- A frame probe: draw calls, triangles, ms/frame and mesh count are published into the page on every status tick

Fixed
- Name plate reads the hero name and level above the bars

## generation 32 - 2027-01-01

Added
- The village exists: all 23 plots from plots.csv are buildings you can walk up to - houses, barns, a church with nave, chancel and tower, two manor halls, a smithy, a mill by the pond and the well
- The map interior is drawn, not a blur: field, wood, water and green as flat areas with hard edges, roads as lines, and every building as a plan shape with its real footprint and a ridge line
- The ground in the world is painted from the same data as the map, so the two cannot disagree
- HUD kit chrome: nine-slice panels, the name plate with its curled ends, the four medallions, the plus and minus buttons, and the legend panel with the eleven icons
- Rubik and Suez One self-hosted and inlined, so the HUD looks the same on every machine

Fixed
- The hex plaza sits on the village green instead of across the street

Still broken
- Legend rows for quests, enemies, dungeons and the rest are dimmed: those systems do not exist yet

## generation 31 - 2027-01-01

Added
- Interface is English throughout, with every visible string in one keyed strings file

Fixed
- Map name plate and zoom buttons no longer fall below the fold
- One explicit UI font instead of the system default

## generation 30 - 2027-01-01

Added
- The full map (M) is a round disc with an iron-and-gold frame drawn in canvas, with rivets and gold rims
- N / E / S / W medallions on the frame
- Region name plate under the map
- + and - zoom buttons, alongside the scroll wheel
- The player arrow on the map is gold with a glow
- The corner minimap has a matching gold rim

## generation 29 - 2027-01-01

Added
- Full map that opens with M
- Minimap in the bottom-right corner
- A waypoint set by clicking a place on the map

Still broken
- The character textures still fall back to white in some browsers

## generation 28 - 2027-01-01

Fixed
- The character shows up in colour again instead of vanishing

## generation 27 - 2027-01-01

Added
- FOV setting in the settings panel
- Fullscreen button

Fixed
- The character walks with the walking animation instead of a punch

Still broken
- There was no map yet

## generation 26 - 2027-01-01

Added
- Fullscreen button

Still broken
- The hex plaza was not centred on the player

## generation 25 - 2027-01-01

Added
- First medieval world: ground, sky, a knight, and walking with WASD

Still broken
- No village, trees or huts yet

## generation 21 - 2027-01-01

Added
- Full patch-notes list from the first build

## generation 20 - 2027-01-01

Added
- Right-drag orbits the camera around the car

Still broken
- No touch rotation yet

## generation 19 - 2027-01-01

Added
- Camera aimed lower: more road, fewer rooftops

Fixed
- Dark objects floating in the sky above the roofs
- Curb height set to a realistic 15 cm

## generation 18 - 2027-01-01

Fixed
- Admin panel removed from the game; the free camera is gone

## generation 17 - 2027-01-01

Fixed
- The shaded side of the street is no longer solid black
- Trees look like trees, not green blocks

## generation 16 - 2027-01-01

Added
- Warm low sun with long shadows and horizon haze
- Patch notes on the page

Fixed
- The camera no longer goes inside buildings
- The road looks like asphalt, not noise

Still broken
- The shaded side was too dark - fixed in 17

## generation 15 - 2027-01-01

Added
- The buildings you designed stand in the city at real size, flush to the sidewalk

Fixed
- Black shapes floating in the sky above the roofs

Still broken
- The road still looks like noise up close

## generation 14 - 2027-01-01

Added
- Camera pinned to car height, so the street reads like a real game
- Narrower streets and real sidewalks

Still broken
- Buildings looked too small - fixed in 15

## generation 13 - 2027-01-01

Added
- Five buildings you designed went into the city

Fixed
- A and D swapped on foot as well

Still broken
- Buildings were shrunk to fit - fixed in 15

## generation 12 - 2027-01-01

Added
- Nine people on the street with walk and run animations
- F3 button for game stats

Fixed
- A and D swapped while driving
- A sound error that crashed the game
- Leaving the car no longer puts you on the hood

Still broken
- The road looked like a television full of static

## generation 11 - 2027-01-01

Added
- Keyboard works on a Hebrew layout too

Fixed
- The game no longer crashes mid-drive

Still broken
- A and D swapped - fixed in 12

## generation 10 - 2027-01-01

Added
- Traffic and shops on the street
- Parked cars and sidewalks

Fixed
- An error that stopped the game after seven seconds

Still broken
- The keyboard did not work

## generation 9 - 2027-01-01

Added
- Real asphalt and brick textures
- Moving cars

Fixed
- Windows drawn behind the frames

Still broken
- The city looked flat

## generation 8 - 2027-01-01

Added
- City by day with a clear sky

Still broken
- The characters did not load

## generation 7 - 2027-01-01

Added
- Fullscreen in the browser

Fixed
- The car got stuck inside buildings

## generation 6 - 2027-01-01

Added
- Driving, getting out of the car, and shooting

Still broken
- The camera was too high

## generation 5 - 2027-01-01

Added
- First city with roads and buildings

Still broken
- The game did not load in the browser

## generation 1 - 2027-01-01

Added
- First build of the game

Still broken
- Everything is early
