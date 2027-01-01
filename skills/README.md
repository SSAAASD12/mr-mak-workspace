# skills/

Third-party agent skills, copied into this repo so the build agent can use them without network access. One folder per source repo, kept in the upstream layout, so every `SKILL.md` still sits next to the `references/`, `assets/` and `scripts/` it points at. Files are unmodified; only the selection of folders is ours (see "What we left out").

Read the one `SKILL.md` a task needs. Do not read the whole tree.

## Start here

| If the task is | Read |
| --- | --- |
| Wave loop, encounter pacing, difficulty curve | `gamedev-skills/skills/disciplines/level-design/SKILL.md`, then `majidmanzarpour-threejs-game-skills/skills/threejs-gameplay-systems/references/genre-design.md` |
| Arena layout and density, the gate, spawn points, "it feels empty" | `scouten2-level-design/skills/level-design/SKILL.md` for the method, `opengame/skills/opengame-maps/SKILL.md` for the numbers |
| Generating arena or wave variety from a seed | `m4bwav-procwright/skills/procwright/SKILL.md` |
| Hit feedback, hit-stop, screen shake, camera kick, impact | `opengame/skills/opengame-game-feel/SKILL.md` |
| Ability and impact VFX | `majidmanzarpour-threejs-game-skills/skills/threejs-aaa-vfx-builder/SKILL.md` (ships a TypeScript VFX kit in `assets/vfx-kit/`), then `swyxio-threejs-procedural-vfx/threejs-procedural-vfx/SKILL.md` |
| Character clips in the game: blending, contact timing, foot sliding | `opengame/skills/opengame-characters/SKILL.md`, then `cloudai-x-threejs-skills/skills/threejs-animation/SKILL.md` |
| Making, rigging, retargeting or fixing clips for a character | `studioigor-3d-animator/SKILL.md` |
| Authoring a character, prop or environment in Blender | `el4cteo-blender-skills/skills/blender-core/SKILL.md` |
| Weapons, view models, sockets, attachment | `opengame/skills/opengame-weapons/SKILL.md` |
| Enemies, hordes, bosses, AI behaviour | `opengame/skills/opengame-enemies/SKILL.md`; algorithm choice in `gamedev-skills/skills/disciplines/game-ai/SKILL.md` |
| HUD, menus, results screens | `sillytoolvalley-game-ui/.claude/skills/game-ux-ui-design/SKILL.md` |
| Sound effects | `m4bwav-sfxwright/skills/sfxwright/SKILL.md` |
| Music, loops, adaptive cues | `m4bwav-musicwright/skills/musicwright-game/SKILL.md` |
| Saving, progression, economy, loot | `gamedev-skills/skills/disciplines/save-systems/SKILL.md` and `gamedev-skills/skills/genres/rpg/SKILL.md` |
| Accessibility | `opengame/skills/opengame-accessibility/SKILL.md`; the Israeli legal angle in `skills-il-localization/israeli-accessibility-compliance/SKILL.md` |
| Hebrew text, RTL layout | `skills-il-localization/hebrew-rtl-best-practices/SKILL.md` and `hebrew-i18n/SKILL.md` |
| Proving a change works in the browser | `shipshitgames-skills/skills/playwright-game-testing/SKILL.md`; generic Playwright in `anthropic-skills/skills/webapp-testing/SKILL.md` |
| A three.js API question, or code that looks like an older three.js | `cloudai-x-threejs-skills/skills/*` (pinned to r188) |
| Draw calls, instancing, LOD, frame time | `cloudai-x-threejs-skills/skills/threejs-performance/SKILL.md` |
| Particles, point clouds, GPU simulation | `cesartevisual-threejs-skills/skills/threejs-particles/SKILL.md` |
| Writing a skill of our own for this project | `anthropic-skills/skills/skill-creator/SKILL.md` |

## Which source is authoritative

Several packs overlap. Where they do, this is the one to follow; the others are second opinions, and a contradiction should be resolved in the authoritative source's favour.

| Topic | Authoritative | Secondary |
| --- | --- | --- |
| three.js API, performance mechanics, animation mixer | `cloudai-x-threejs-skills` (pinned r188) | `cesartevisual-threejs-skills`, `gamedev-skills/skills/web-engines` |
| Game feel, hit feedback, camera | `opengame-game-feel` (numbers measured on shipped games) | `gamedev-skills/skills/disciplines/game-feel`, `m4bwav-game-juice` |
| Arena and level design | `scouten2-level-design` for the design method | `opengame-maps` for the numeric proof, `gamedev-skills level-design` for a short version |
| Procedural generation and seeded variety | `m4bwav-procwright` | `gamedev-skills/skills/disciplines/procedural-gen` |
| Character clip auditing and contact in-engine | `opengame-characters` | `cloudai-x-threejs-skills/threejs-animation` |
| Making and retargeting the clips themselves | `studioigor-3d-animator` | `el4cteo-blender-skills/skills/blender-animation` |
| Blender authoring of assets | `el4cteo-blender-skills` | `studioigor-3d-animator/references/rigging.md` |
| Weapons | `opengame-weapons` | `mengto-skills author-game-levels` neighbours, `opengame-game-feel` |
| Enemy behaviour | `opengame-enemies` | `gamedev-skills/skills/disciplines/game-ai` |
| UI and HUD | `sillytoolvalley-game-ui` | `gamedev-skills/skills/disciplines/game-ui-ux`, `anthropic-skills frontend-design` for plain web aesthetics |
| Sound effects | `m4bwav-sfxwright` | `gamedev-skills/skills/disciplines/audio-design` for mix and buses |
| Music | `m4bwav-musicwright` | `gamedev-skills/skills/disciplines/audio-design` |
| Saving, progression, economy | `gamedev-skills` (`save-systems`, `rpg`, `tower-defense`) | nothing else here covers it |
| Hebrew and RTL | `skills-il-localization` | `anthropic-skills frontend-design` for general typography |
| Browser verification | `shipshitgames-skills playwright-game-testing` for driving a three.js game | `anthropic-skills webapp-testing` for generic Playwright, `gamedev-skills web-game-playtest`, `opengame-verification` for what to prove |
| VFX craft | `majidmanzarpour-threejs-game-skills threejs-aaa-vfx-builder` | `swyxio-threejs-procedural-vfx`, `mengto-skills create-game-vfx` |

Two opinions to be aware of rather than obey: `mengto-skills author-game-levels` forbids all verticality (no stairs, ramps or raised platforms), which suits the flat courtyard but not necessarily a later arena; and `opengame-characters` assumes generated characters, which is not how our rig was made. Take the checks, not the constraint.

## Folders

### opengame/
- Source: https://github.com/opengamehq/opengame - Apache-2.0 (`LICENSE`, `NOTICE`)
- For: browser 3D game craft written from measured production numbers. Strongest source here for characters, maps, hit feedback, enemies, weapons and verification.
- Use: `opengame-characters`, `opengame-maps`, `opengame-game-feel`, `opengame-look`, `opengame-lighting`, `opengame-depth`, `opengame-enemies`, `opengame-world-physics`, `opengame-weapons`, `opengame-scene-audit`, `opengame-quality-bar`, `opengame-performance`, `opengame-verification`, `opengame-stability`, `opengame-capture`, `opengame-front-end`, `opengame-audio`, `opengame-loading`, `opengame-accessibility`, `opengame-router`.
- Left out: `opengame-assets` (paid image-to-3D), `opengame-cli`, `opengame-api`, `opengame-sdk`, `opengame-deploy`, `opengame-all-in-one`, the montage and trailer skills, and the art-style packs.

### scouten2-level-design/
- Source: https://github.com/Scouten2/LevelDesignSkill - MIT (`LICENSE`)
- For: the deepest level-design method here: find the idea, peak first, lay out from real player metrics, checker scripts for tile, grid, platformer reach, 3D jumps and lock-and-key graphs, genre guides including shooters, 3D traversal and arenas, then a build-look-play loop.
- Use: `skills/level-design/SKILL.md` and the references it sends you to.

### mengto-skills/
- Source: https://github.com/MengTo/Skills - MIT (`LICENSE`, Meng To)
- For: a large Claude Code game skill set, mostly three.js. Short, dense checklists rather than essays.
- Use: `agent-skills/game-development/` - `author-game-levels`, `build-threejs-enemy-systems`, `design-action-combat`, `design-game-encounters`, `tune-enemy-ai`, `build-game-monster-system`, `game-bosses`, `build-game-inventory`, `build-game-map-editor`, `build-game-camera-controls`, `build-game-audio-feedback`, `author-game-foley`, `create-game-vfx`, `game-vfx`, `build-wayfinder-hud`, `design-glass-game-hud`, `character-rig`, `build-rigged-game-assets`, `image-to-rigged-character`, `procedural-dungeons`, `optimize-threejs-games`, `ship-web-games`, `test-playable-web-games`, `build-first-person-spellblade`, `build-mobile-threejs-games`, `build-hybrid-game-assets`, `aaa-realism-persistence`, `build-game-changelog`.
- Left out: the rest of that repo (the `3d/`, `web-design/`, `illustration/`, `media/`, `video-editing/` skill sets, which are scene and page art rather than game systems) and the genre demos we do not build (cooking, farming, fishing, driving towns, car garages). Its skill folders each carry a `demo/` app; those are reference implementations, not documentation.

### m4bwav-procwright/
- Source: https://github.com/m4bwav/procwright - MIT (`LICENSE`)
- For: procedural generation with proof: seeded RNG discipline, noise, caves, BSP, WFC, Poisson scatter, L-systems, grammars, loot tables, plus a stdlib Python tool (`skills/procwright/scripts/pcg.py`) and checks for determinism, connectivity and expressive range over hundreds of seeds.
- Use: `skills/procwright/SKILL.md`.

### m4bwav-sfxwright/
- Source: https://github.com/m4bwav/sfxwright - MIT (`LICENSE`)
- For: sound effects from brief to shipped file, with per-file provenance and licence records, procedural recipes, variation sets, loops, footsteps, and measured checks for clipping, clicks, DC and bad seams.
- Use: `skills/sfxwright/SKILL.md`.

### m4bwav-musicwright/
- Source: https://github.com/m4bwav/musicwright - MIT (`LICENSE`)
- For: music, including game loops and scoring to picture: compose, produce, generate, curate, and a `musicwright-game` skill for loops and adaptive cues.
- Use: `skills/musicwright-game/SKILL.md` first, then the sibling skills it names.

### studioigor-3d-animator/
- Source: https://github.com/studioigor/3d-animator-skill - MIT (`LICENSE`)
- For: taking a character from mesh to approved motion: rigging scanned or generated bodies, retargeting and baking clips, locomotion without foot sliding, procedural layers (IK, look-at, hand contacts, props and weapons, hit reactions), facial rigs and lip sync, and a measure-fix-compare loop with scripts.
- Use: `SKILL.md`, then `references/locomotion.md`, `references/procedural.md` and `references/performance.md` for our case.
- Note: its engine chapter is Unity. The craft transfers; the Unity API details do not.

### el4cteo-blender-skills/
- Source: https://github.com/EL4CTEO/blender-skills - MIT (`LICENSE`)
- For: 28 Blender 5.2/5.3 skills with headless tools for rigging, animation, materials, environment kits, export pipelines and asset QA.
- Use: `skills/blender-character-rigging`, `blender-animation`, `blender-environment-kits`, `blender-export-pipelines`, `blender-asset-qa`, `blender-game-optimization`, `blender-core` (the entry point that routes the rest).
- Needs Blender installed. Nothing here requires their CLI; run the skills' own `scripts/run_in_blender.py`.

### sillytoolvalley-game-ui/
- Source: https://github.com/SillyToolValley/game-ux-ui-skill - MIT (`LICENSE`)
- For: game UI design as a loop: reference, wireframe, parts, screen, then verify in the running game (states, focus, localisation, contrast), with Python measuring tools (`ui_ref_*.py`) and a spec skill for handoff.
- Use: `.claude/skills/game-ux-ui-design/SKILL.md`, then `game-ui-spec` when a written spec is wanted.
- Left out: their `docs/` and `examples/` (26 MB of sample screens).

### skills-il-localization/
- Source: https://github.com/skills-il/localization - MIT (`LICENSE`)
- For: Hebrew and RTL done properly, plus the Israeli accessibility rules.
- Use: `hebrew-rtl-best-practices`, `hebrew-i18n`, `israeli-ui-design-system`, `israeli-accessibility-compliance`, `hebrew-content-writer` (game copy and UI strings in Hebrew).
- Left out: the non-game skills in that repo (book typesetting, document generator, OCR forms, NLP toolkit, tailwind preset, apartment hunting, wedding planner, shabbat scheduler).

### anthropic-skills/
- Source: https://github.com/anthropics/skills - Apache-2.0, per-skill `LICENSE.txt` (`LICENSE`), see `NOTICE`
- For: Anthropic's own published skills. This repo is mostly office documents and general web work; these three are the ones that bear on a browser game.
- Use: `skills/frontend-design` (visual direction for HTML UI), `skills/webapp-testing` (Playwright toolkit with a server helper), `skills/skill-creator` (how to write and test a skill of our own).
- Left out: `docx`, `pdf`, `pptx`, `xlsx`, `brand-guidelines`, `internal-comms`, `doc-coauthoring`, `academy-guide`, `theme-factory`, `slack-gif-creator`, `mcp-builder`, `claude-api`, `discernment-nudge`, `canvas-design`, `algorithmic-art` (2D canvas and p5.js art, not three.js), `web-artifacts-builder`.

### gamedev-skills/
- Source: https://github.com/gamedev-skills/awesome-gamedev-agent-skills - Apache-2.0 (`LICENSE`, `NOTICE`)
- For: engine-neutral craft plus the three.js engine skills, with a router.
- Use: `skills/web-engines/` (`threejs-scene-setup`, `threejs-gltf-loading`, `threejs-materials-lighting`, `web-game-playtest`), `skills/disciplines/` (`game-feel`, `level-design`, `procedural-gen`, `performance-optimization`, `camera-systems`, `input-systems`, `game-visuals`, `game-ai`, `physics-tuning`, `shader-programming`, `save-systems`, `game-ui-ux`, `audio-design`, `create-game-assets`, `ai-behavior-trees-utility-ai`), `skills/genres/` (`rpg` for stats, modifiers and damage formulas; `tower-defense` for wave pacing and a wave-curve checker; `survival-crafting` for economy and progression), `router/SKILL.md`.
- Left out: the other engine skill sets (Godot, Unity, Unreal, Roblox, Bevy, Phaser, PixiJS, Defold, LOVE, pygame, Ebitengine) and the remaining genres and publishing skills.

### cloudai-x-threejs-skills/
- Source: https://github.com/CloudAI-X/threejs-skills - MIT (`LICENSE`)
- For: current three.js API knowledge pinned to r188, WebGLRenderer examples with WebGPU/TSL sections. Use it to stop the agent writing r160-era code.
- Use: all 18; the load-bearing ones are `threejs-performance`, `threejs-animation`, `threejs-shaders`, `threejs-postprocessing`, `threejs-geometry`, `threejs-materials`, `threejs-textures`, `threejs-lighting`, `threejs-loaders`.
- Not used here: `threejs-react-three-fiber` (vanilla three.js project) and `threejs-webxr`.

### majidmanzarpour-threejs-game-skills/
- Source: https://github.com/majidmanzarpour/threejs-game-skills - MIT (`LICENSE`)
- For: three.js game production and the best VFX material here. `threejs-aaa-vfx-builder` ships a copyable strict-TypeScript kit (`assets/vfx-kit/`).
- Use: `threejs-aaa-vfx-builder`, `threejs-gameplay-systems`, `threejs-aaa-graphics-builder`, `threejs-debug-profiler`, `threejs-qa-release`, `threejs-game-ui-designer`, `threejs-game-director`.
- Left out: `threejs-3d-generator`, `threejs-image-generator`, `threejs-audio-generator` (paid generation APIs).

### swyxio-threejs-procedural-vfx/
- Source: https://github.com/swyxio/skills (folder `threejs-procedural-vfx`) - MIT (`LICENSE`)
- For: high-craft three.js VFX with runnable examples: instanced sparks, dissolving debris, effect pools, Fresnel shells, HDR emission hierarchy.
- Use: `threejs-procedural-vfx/SKILL.md`, `references/`, `examples/`.

### cesartevisual-threejs-skills/
- Source: https://github.com/cesartevisual/threejs-skills - MIT (`LICENSE`)
- For: terse, revision-aware three.js skills that fill gaps in the CloudAI-X set.
- Use: `threejs-particles`, `threejs-game`, `threejs-testing`.

### m4bwav-game-juice/
- Source: https://github.com/m4bwav/game-juice - MIT (`LICENSE`)
- For: a feel audit rather than advice. `juice-scan` runs a Python scanner over the game code and writes a ranked report; `juice-apply` implements a fix; `juice-principles` is the parameter table.
- Use: all three. Its web reference is Phaser/Pixi/GSAP-shaped, so three.js findings are leads.

### shipshitgames-skills/
- Source: https://github.com/shipshitgames/skills - MIT (`LICENSE`)
- For: eyes on the running game: boot the dev server, drive it with Playwright, screenshot the canvas, assert HUD state, diff screenshots, loop screenshot-diagnose-fix.
- Use: `skills/playwright-game-testing`.
- Left out: every other skill there, which front onto their paid `assetgen` runtime.

## What we left out, and why

- `m4bwav/mapwright` - a real, well-built generator with proof bars, but it makes 2D map images (fantasy continents, dungeons, relief maps) with Pillow and matplotlib, not 3D levels. Its validation thinking is already carried by `procwright` from the same author, so we took that instead of 139 MB of map tooling.
- `PlayableIntelligence/game-creator` - no licence anywhere: no `LICENSE` file in the tree, and no licence field in `plugin.json` or `marketplace.json`. It also exists to route games onto their `Play.fun` monetisation platform. Not copyable, not wanted.
- `anthropics/skills`, the rest of it - office documents and general web work. There is no game, 3D or graphics skill in Anthropic's public skills repo. The three we took are the closest thing, and they are general web design, generic Playwright testing, and skill authoring.
- `anthropics/claude-plugins-official` - Anthropic's vetted plugin directory. Its plugin list has no game plugin (frontend, LSPs, code review, MCP tooling, security); the external plugins are integrations such as GitHub, Linear and Playwright. Nothing to take for a game.
- `anthropics/claude-cookbooks` - notebooks and one `cookbook-audit` skill. No game material, and nothing that ships usable game instructions.
- `okku-git/battle-map-skill` - printable tabletop battle maps at 300 DPI. Wrong medium.
- `mulosbron/procedural-world-engineering-toolkit` - planets and climates, and no licence.
- `TheOrcDev/skills` - 144 stars and a `game-dev/rig-it` skill, but no licence file.
- `Hanjo92/roguelike-game-designer-skill` - no licence.
- `Donchitos/Claude-Code-Game-Studios` - 45k stars, MIT, 49 agent personas and 75 workflow skills. Rejected because it is an org chart, not craft: it installs a studio hierarchy of role prompts (producer, art director, QA lead) rather than instructions about making a thing, and it would compete with the build agent's own process. If a specific role file is ever wanted, read it on GitHub rather than vendoring the tree.
- `johunsang/game-agent-skills` - mostly a curated link list of tools with 24 thin skills, created four days ago.
- `hanos1987/game-composer-skill` and `TABARC-Code/Sound-Department-Claude-Code-Skill` - plausible but zero stars and untested next to `musicwright` and `sfxwright`, which are maintained and come with scripts and evals.
- `parodyband/game-ui-ux`, `hiddentao/game-ux-skill` - 8 KB and 69 KB single files, superseded by the SillyToolValley pack, which has the same design method plus measuring tools.
- `firzus/agent-skills` - one `inventory-equipment` skill inside an otherwise engineering-focused repo; `gamedev-skills genres/rpg` covers stats and equipment better.

## Licenses

MIT folders carry their copyright line in `LICENSE`. Apache-2.0 folders carry `LICENSE` and `NOTICE`; the NOTICE names the source repo and says the copy is a subset with files unmodified. `anthropic-skills` is Apache-2.0 per skill; the licence text is copied from the skill folder. Keep these files with any folder we copy further.

## Keeping this current

These are snapshots, taken 1 January 2027. To update one, re-clone the source repo and replace the folder, keeping the same selection listed above. Do not edit files in place: local edits are lost on the next sync, and a skill that no longer matches its upstream references is worse than an old one.
