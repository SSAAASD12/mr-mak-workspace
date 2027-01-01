---
name: reference-to-game
description: "Turn a reference (screenshot, clip, sheet, sketch, model or written brief) into a game the build actually matches, instead of letting the model guess the look. Covers intake and authority per modality, the machine-readable style contract that lives in the build, the first-scene checkpoint, and the separate verdicts that stop a green build from hiding a style failure. Written against the Ashen Yard build (city-driver/index.html, three.js r160)."
applies-to: "city-driver/index.html single-file build, three.js r160, STYLE.md as the visual authority, STYLE_CONTRACT as its executable form"
---

# Reference to game

The technique: author the references first, then build to them. A model asked to
"make a game" fills every unstated decision with its own average. A model handed a
locked contract builds to that contract. The gap between the two is the whole point.

Upstream provenance: the workflow comes from `gokayfem/reference-to-game` (the skill
behind the "Reference to Game" clip). This page is that workflow rewritten against
this repo: one single-file build, one style authority, one capture rig.

## When to use

- A reference arrives: a screenshot, a clip, a character sheet, a sketch, a GLB, a link, or a paragraph.
- The build is about to gain a surface, a crowd, a kit or a level that nobody has a contract for.
- A frame looks wrong and the temptation is to add lights, saturation or detail instead of naming the cause.
- A generation is about to be published and no capture exists that compares it to its reference.

## Invariants

These six facts force the order of the work below. They come from this build, not from taste.

1. **Appearance and rules have different owners.** The reference owns appearance. The brief owns mechanics. When they disagree, the disagreement is resolved in writing, per dimension. Never average two styles into a third one nobody asked for.

2. **One reference is not evidence of a hidden world.** A single frame cannot establish level connectivity, spawn counts, hidden geometry or camera behaviour. Record what the reference shows, mark the rest as authored, and design the missing part deliberately. Writing "the reference implies" over an invented layout is how a build ends up matching nothing.

3. **A palette is roles and proportions, not the top five hexes.** `STYLE.md` names stone lit, stone shadow, timber, terracotta, gold, cloth mid, cloth cold, skin. Those roles, and how much of the frame each covers, are the identity. Sampling the five most frequent colours out of a frame loses exactly the relationships that made it read as itself.

4. **Albedo is not the colour you see.** The build runs ACES filmic at exposure 1.0. A tint sampled from a shaded screenshot then re-tinted through ACES comes back wrong. Sample from unlit flat colour when you have it, otherwise correct by comparing the render, not the hex.

5. **The contract is code, not a paragraph.** `STYLE_CONTRACT` in `city-driver/src/style-contract.js` holds every arena role, the crowd palette and the light colours, and `applyStyleContract(THREE, group)` applies it to the built arena. It is greppable, it runs at load, and `?style=raw` switches it off so a capture can prove the delta. A style decision that lives only in a doc drifts within two generations.

6. **Verdicts are separate.** Style, playability, state and restart, build, performance, assets. A build that compiles and a wave that spawns say nothing about whether the sand reads as sand. One verdict never averages into another.

## The pipeline

Work down the list. Each step has a payoff and a way to be wrong; the ways to be wrong are named.

### 1. Intake the reference and assign authority. 20 min.

Open the actual media, not its thumbnail. For a clip, watch the opening, one later moment and a transition. For a link, resolve it and read the destination; a shortener is not the reference.

| Input | What it can establish | What stays an authored decision |
| --- | --- | --- |
| Screenshot, illustration | Palette roles, silhouette, camera hints, visible HUD | Hidden surfaces, layout, rules, animation |
| Gameplay clip | Motion language, camera behaviour, demonstrated interactions | Consistent physics, persistent counts, unseen controls |
| Sheet, mood board | Asset vocabulary, variants, family consistency | Whether panels are alternatives or simultaneous states |
| GLB, model | Geometry, materials, pivots, rigs | Camera, gameplay, integration |
| Written brief | Constraints, mood, the core verb | Palette, composition, assets: design and label them as designed |

Record the authority per dimension: `style`, `identity`, `mechanics`, `motion`, `ui`. A citation names the frame or region: "ref-002 at 3.4 s: camera sits behind the shoulder". An inference says so: "likely a chase camera; orbit unobserved".

Wrong here: treating a generated clip's artefacts (impossible joints, morphing crowd, duplicated pickups) as invariants.

### 2. Write the contract into the build. 1 h.

`city-driver/src/style-contract.js` is the contract, and it is a source file on purpose:

```js
export const STYLE_CONTRACT = {
    version: 1,
    source: 'city-driver/STYLE.md - authored direction, no reference image sampled',
    get locked() { try { return !/[?&]style=raw/.test(location.search); } catch (e) { return true; } },
    arena: { stoneLit: 15258546, wallLit: 16247250, /* ... */ },
    lights: { sun: 16773852, sky: 14674165, ground: 13215864 },
    crowd: { roles: [...], palette: [7035454, 4874042, 7035454, 9340530, 13148286, 4862240, 11814703] },
};
```

The current arena roles, as built:

| Role | Hex | Where it lands |
| --- | --- | --- |
| `stoneLit` | #e8d3b2 | arena stone, untextured fallback |
| `wallLit` | #f7e9d2 | wall course tint |
| `wallFlat` | #bfc6cf | wall with no texture |
| `wallShadow` | #b08a63 | wall shadow tint |
| `wallShadowFlat` | #9c7c5c | wall shadow, no texture |
| `podiumTint`, `podiumFlat` | #d2ab80 | podium band |
| `recess` | #2e2419 | gate and vomitorium interiors (the darkest value `STYLE.md` allows) |
| `stoneWarm` | #9a7754 | warm stone blocks |
| `timberTint`, `timberFlat` | #9a7a58, #4a3a2a | timber |
| `sandTint`, `sandFlat` | #f7ecd6, #fff6e4 | arena floor |
| `sandEmissiveFlat`, `sandEmissiveTex` | #8a7a58, #2a2118 | floor bounce without a GI bake |
| `tile` | #bfa87f | floor slabs |
| crowd | #6b5a3e, #4a5f3a, #8e8672, #c8a07e, #4a3120, #b4472f | the 2 000 instanced stand-ins |

The crowd palette is the one place where the contract corrected the build instead of
describing it: the build sampled ten hues per instance, which put blue, magenta and
teal into a Roman bowl that `STYLE.md` says reads as stone, timber and cloth. Six
roles, seven weighted slots, no saturated blue. That was the largest mismatch on the
frame, so it went first.

Wrong here: renaming a literal without deciding whether it is the right value. A contract that records drift is a census, not a fix. Both are useful; know which one you are writing.

### 3. Bind the contract to the thing that draws. 30 min.

`applyStyleContract(THREE, group)` runs on the built arena group, after the module has
finished, and does three things:

- **Materials and lights.** `MATERIAL_ROLES` maps each number the module shipped to a role name, and each material's colour is set to that role's value. One edit repaints one surface class.
- **The crowd.** The module's ten hues are mapped by index into the seven-slot palette, so the seeded per-instance assignment, the counts and every position survive untouched.
- **The switch.** `locked` is read once; with `?style=raw` the function returns before it touches anything, which is what makes an A/B capture honest.

The contract is applied to the built group rather than by editing the arena module.
The module belongs to whoever builds the arena, and a local edit to it is replaced
the next time they ship; a post-build pass survives that.

Wrong here: binding the contract to a value the renderer then multiplies by a texture. A tinted texture multiplies, so the visible colour is `role x texel`; write that down in the role's note or the next reader will sample the screenshot and get a different number.

### 4. First-scene checkpoint. 30 min.

One frame, the real HUD, the real camera, both states, equal size.

```
node docs/skills/reference-to-game/capture.mjs 'file:///.../index.html' locked
node docs/skills/reference-to-game/capture.mjs 'file:///.../index.html?style=raw' raw
```

`capture.mjs` in this folder is that rig: it clicks Play, waits, writes the canvas frame beside itself and prints the style log.

- Local headless Chrome through `puppeteer-core`, `--enable-unsafe-swiftshader --use-gl=angle --use-angle=swiftshader`. Without a GL backend the canvas comes back empty and every frame is identical black.
- 560x900 viewport. The canvas read back 560x1212, so read the canvas size, never the viewport.
- Wait for the Play button, click it, then wait 4.5 s for the camera to settle before the first frame.
- Grab the canvas inside `requestAnimationFrame` (`canvas.toDataURL`), not `Page.captureScreenshot`: the HUD is DOM, and the frame must be locked to the game's own render.
- The crowd layout is seeded (`n3(1234)`), so the two captures are comparable instance for instance. That is what makes an A/B honest.

Compare in this order, because a later difference can hide an earlier one: silhouette and coverage, then camera and scale, then palette and material, then detail. A wrong field of view reads exactly like a wrong asset.

Wrong here: comparing a hero close-up against a wide reference, or capturing with the HUD off when the HUD is half the identity.

### 5. Fix the largest mismatch, then stop. 1 h, repeatable.

One change, same capture state, capture again, write down what moved. Keep the previous capture; a revision without its before-frame is an opinion.

### 6. Verify with the build's own hooks, not with hope.

The build exposes enough state to check a change without guessing:

```js
window.__stats          // {swept, strips, divisions, bayInstances, crowd}
window.__ncNpcLog       // the build's own log lines, including the style check
window.__ncMaterials()  // materials in the scene
window.__ncCombat()     // hp, phase, enemies, swing state
```

The drift check prints on every load:

```
style: locked, 8 material colours, 2 off-contract #ffffff #f9e5cb
```

Eight colours is the arena group's material set after the contract; the two off-contract entries are the untinted texture base and a seating tint computed at runtime that no role names yet. The line is the drift meter: it should shrink, and a new number is a decision someone made without recording it.

Then play one wave. Style verdicts do not cover the wave loop: 20 damage a swing, two alive at a time, 2.5 s apart are rules, and a rule is checked by playing, not by looking.

### 7. Publish the verdicts, separately.

One line per dimension, in the generation's `CHANGELOG.md` section:

| Dimension | Evidence | A failure that must stay visible |
| --- | --- | --- |
| Style | locked and raw captures, same camera, same seed | Rainbow crowd, photographic grain on a painted surface, lost silhouette |
| Playability | input-driven wave: spawn, swing, hit, death, restart | Showcase frame, unreachable goal, decorative controls |
| State | repeat a swing, reload, resize | Double rewards, stale HUD, leaked listeners |
| Build | page loads with no console error, syntax check passes | Broken bundle, missing asset, dev-only route |
| Performance | named viewport and hardware, triangle and draw counts | FPS claimed without measurement |
| Assets | provenance and licence per texture set | Pretty asset that fails at gameplay scale |

Limitations go in the same place, stated plainly: "captured in headless Chrome with software GL at 560x1212", not "looks right everywhere".

## What this technique does not do

- It does not make a level. An arena that matches its reference is still a room until the wave loop, the spawn points and the restart work.
- It does not replace `STYLE.md`. The contract is `STYLE.md` made executable; when they disagree, `STYLE.md` is the authority and the code is the bug.
- It does not authorise paid generation, publication or a rebuild of the page. Those are separate decisions with their own permissions.
- It does not turn a contact sheet into a verdict. Three frames of one camera angle cannot show drift that only appears at 20 m.

## Where the next pass starts

1. Name the seating tint (#f9e5cb) as a role, or replace it with one.
2. The sand is a photographic texture with grain; `STYLE.md` allows flat blocks and no photographic detail. Decide which wins, in writing.
3. The crowd is stand-ins, not spectators. When the real set lands, it enters through `STYLE_CONTRACT.crowd`, not through a new array.
