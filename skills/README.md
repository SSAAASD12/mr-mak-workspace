# skills/

Third-party agent skills, copied into this repo so the build agent can use them without network access. One folder per source repo, kept in the upstream layout, so every `SKILL.md` still sits next to the `references/`, `assets/` and `scripts/` it points at. Files are unmodified; only the selection of folders is ours (see "What we left out").

Read the one `SKILL.md` a task needs. Do not read the whole tree.

## Start here

| If the task is | Read |
| --- | --- |
| The wave loop, encounter pacing, difficulty curve | `gamedev-skills/skills/disciplines/level-design/SKILL.md`, then `majidmanzarpour-threejs-game-skills/skills/threejs-gameplay-systems/references/genre-design.md` |
| Arena density, layout, lanes, spawn points, "it feels empty" | `opengame/skills/opengame-maps/SKILL.md` |
| Hit feedback, hit-stop, screen shake, camera kick, impact | `opengame/skills/opengame-game-feel/SKILL.md` and `gamedev-skills/skills/disciplines/game-feel/SKILL.md` |
| Ability and impact VFX | `majidmanzarpour-threejs-game-skills/skills/threejs-aaa-vfx-builder/SKILL.md` (it ships a TypeScript VFX kit in `assets/vfx-kit/`), then `swyxio-threejs-procedural-vfx/threejs-procedural-vfx/SKILL.md` |
| Character clips, blending, contact timing, foot sliding, root motion | `opengame/skills/opengame-characters/SKILL.md`, then `cloudai-x-threejs-skills/skills/threejs-animation/SKILL.md` |
| Draw calls, instancing, LOD, frame time | `cloudai-x-threejs-skills/skills/threejs-performance/SKILL.md` and `gamedev-skills/skills/disciplines/performance-optimization/SKILL.md` |
| Proving a change actually works in the browser | `shipshitgames-skills/skills/playwright-game-testing/SKILL.md` and `gamedev-skills/skills/web-engines/web-game-playtest/SKILL.md` |
| A three.js API question, or code that looks like an older three.js | `cloudai-x-threejs-skills/skills/*` (pinned to r188) |
| Particles, point clouds, GPU simulation | `cesartevisual-threejs-skills/skills/threejs-particles/SKILL.md` |
| Enemy behaviour, hordes, boss pacing | `opengame/skills/opengame-enemies/SKILL.md`, `gamedev-skills/skills/disciplines/game-ai/SKILL.md` |
| A whole pass on "does this feel good" | `m4bwav-game-juice/skills/juice-scan/SKILL.md` (it scans the code and writes a ranked report) |

## Folders

### opengame/
- Source: https://github.com/opengamehq/opengame
- License: Apache-2.0 (`LICENSE`, `NOTICE`)
- For: browser 3D game craft written from measured production numbers. The strongest source here for characters, maps, hit feedback and verification.
- Use: `opengame-characters`, `opengame-maps`, `opengame-game-feel`, `opengame-look`, `opengame-lighting`, `opengame-depth`, `opengame-enemies`, `opengame-world-physics`, `opengame-scene-audit`, `opengame-quality-bar`, `opengame-performance`, `opengame-verification`, `opengame-stability`, `opengame-capture`, `opengame-front-end`, `opengame-audio`, `opengame-loading`, `opengame-accessibility`, `opengame-weapons`, `opengame-router`.
- Cross-references: some skills point at siblings we did not take (`opengame-assets` for asset generation, `opengame-weapons` is included, `opengame-cli`/`opengame-api`/`opengame-sdk`/`opengame-deploy` are not). Follow the reference if the file is here; otherwise work it out from the skill you are reading.
- Left out: `opengame-assets` (paid image-to-3D generation), `opengame-cli`, `opengame-api`, `opengame-sdk`, `opengame-deploy` (their CLI and hosting), `opengame-all-in-one` (3.9 MB bundle of the rest), the montage and trailer video skills, and the art-style packs (retro, lo-fi, low-poly, brush-stroke) because this game already has its own art direction.

### majidmanzarpour-threejs-game-skills/
- Source: https://github.com/majidmanzarpour/threejs-game-skills
- License: MIT (`LICENSE`, Majid Manzarpour)
- For: three.js game production, and the best VFX material in this folder. `threejs-aaa-vfx-builder` carries a copyable strict-TypeScript kit (`assets/vfx-kit/`: VfxTimeline, ProceduralVfxTextures, VfxGeometry, VfxShaders, ImpactPostPass) plus references on choreography, shaders and geometry.
- Use: `threejs-aaa-vfx-builder`, `threejs-gameplay-systems`, `threejs-aaa-graphics-builder`, `threejs-debug-profiler`, `threejs-qa-release`, `threejs-game-ui-designer`, `threejs-game-director`.
- Left out: `threejs-3d-generator`, `threejs-image-generator`, `threejs-audio-generator`. They call paid generation APIs.
- Note: `threejs-game-director` is an entry point that routes to all ten skills, including the three we dropped. Read the specific skill instead of the director.

### cloudai-x-threejs-skills/
- Source: https://github.com/CloudAI-X/threejs-skills
- License: MIT (`LICENSE`, CloudAI-X)
- For: current three.js API knowledge, pinned to r188 (WebGLRenderer examples with WebGPU/TSL sections). Use it to stop the agent writing r160-era code: `Timer` not `Clock`, `HDRLoader` not `RGBELoader`, `BatchedMesh`, current post-processing.
- Use: all 18 are here; the load-bearing ones for this game are `threejs-performance`, `threejs-animation`, `threejs-shaders`, `threejs-postprocessing`, `threejs-geometry`, `threejs-materials`, `threejs-textures`, `threejs-lighting`, `threejs-loaders`.
- Not used here: `threejs-react-three-fiber` (this game is vanilla three.js) and `threejs-webxr`.

### gamedev-skills/
- Source: https://github.com/gamedev-skills/awesome-gamedev-agent-skills
- License: Apache-2.0 (`LICENSE`, `NOTICE`)
- For: engine-neutral craft plus the three.js engine skills. Its discipline skills are the best short treatments of game feel, level design and procedural generation in this folder.
- Use: `skills/web-engines/threejs-scene-setup`, `threejs-gltf-loading` (AnimationMixer crossfades, SkeletonUtils clones), `threejs-materials-lighting`, `web-game-playtest`, and `skills/disciplines/`: `game-feel`, `level-design`, `procedural-gen`, `performance-optimization`, `camera-systems`, `input-systems`, `game-visuals`, `game-ai`, `physics-tuning`, `shader-programming`. `router/SKILL.md` routes a game request to the right one.
- Left out: 67 of the 82 upstream skills, all of them Godot, Unity, Unreal, Roblox, Bevy, Phaser, PixiJS, Defold, LOVE, pygame, Ebitengine, plus the genre and publishing skills. The router still mentions some of them; ignore routes to files that are not here.

### swyxio-threejs-procedural-vfx/
- Source: https://github.com/swyxio/skills (folder `threejs-procedural-vfx`)
- License: MIT (`LICENSE`, Shawn Wang)
- For: high-craft three.js VFX with runnable example code: instanced analytic sparks, timed dissolving debris, effect pools, Fresnel rim shells, HDR emission hierarchy, localized bloom, holographic transitions.
- Use: `threejs-procedural-vfx/SKILL.md` and its `references/` and `examples/`.
- Left out: the rest of that repo (Cloudflare, web-app and agent-workflow skills).

### cesartevisual-threejs-skills/
- Source: https://github.com/cesartevisual/threejs-skills
- License: MIT (`LICENSE`, Three.js Skills contributors)
- For: terse, revision-aware three.js skills that fill gaps the CloudAI-X set leaves.
- Use: `threejs-particles`, `threejs-game` (fixed-step loop, pooled spawns, playtest checklist), `threejs-testing` (deterministic visual fixtures, device evidence).
- Left out: the other 23 skills (R3F, WebGPU, product viewer, deployment, upgrade, and so on).

### m4bwav-game-juice/
- Source: https://github.com/m4bwav/game-juice
- License: MIT (`LICENSE`, Mark Rogers)
- For: a feel audit rather than advice. `juice-scan` runs a Python scanner over the game code (`skills/juice-scan/scripts/juice_scan.py`), maps every feel moment, and writes a ranked report; `juice-apply` implements a chosen fix; `juice-principles` is the parameter table behind both.
- Use: all three. The scanner's web reference covers Phaser/Pixi/GSAP and only touches three.js, so treat its three.js findings as leads, not verdicts.
- Left out: nothing from this repo's skills.

### shipshitgames-skills/
- Source: https://github.com/shipshitgames/skills
- License: MIT (`LICENSE`, Ship Shit Games)
- For: giving the agent eyes on the running game. Boots the dev server, drives the game with Playwright (click-to-pointer-lock, WASD, mouse), screenshots the canvas, asserts HUD state, diffs screenshots across runs, and loops screenshot-diagnose-fix.
- Use: `skills/playwright-game-testing`.
- Left out: every other skill in that repo. They front onto their own paid `assetgen` runtime and engine, which this project does not use.

## Licenses

MIT folders carry their copyright line in `LICENSE`. Apache-2.0 folders carry `LICENSE` and `NOTICE`, and the NOTICE names the source repo and says the copy is a subset with files unmodified. Keep both files with any folder we copy further.

## Keeping this current

These are snapshots, taken 1 January 2027. To update one, re-clone the source repo and replace the folder, keeping the same selection listed above. Do not edit files in place: local edits will be lost on the next sync, and a skill that no longer matches its upstream references is worse than an old one.
