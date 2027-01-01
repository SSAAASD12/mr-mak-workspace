# City Driver - one visual language

Painted low-poly. Flat or hand-painted colour, chunky readable silhouettes, large
simple shapes. No metallic PBR, no realistic texture detail, no normal-mapped stone.
Every asset in the game follows this page. If an asset does not, it is the asset that
changes, not the page.

## Palette

Warm, stone and timber, the family the title screen already uses.

| Use | Hex | Notes |
| --- | --- | --- |
| Stone, lit face | #cfc3a8 | wall and paving base |
| Stone, shadow face | #8e8672 | one step darker, never blue |
| Timber, mid | #6b4a2f | beams, posts, rails |
| Timber, dark | #4a3120 | underside, joints |
| Terracotta roof | #b4472f | roofs, never pure red |
| Roof, weathered | #7d3a2a | alternates with the above |
| Gold | #d9b45a | trim, title plate, HUD accents |
| Cloth, mid | #6b5a3e | tunics, cloth wraps |
| Cloth, cold | #4a5f3a | second cloth family |
| Skin | #c8a07e | one skin tone per family, no gradients |
| Steel (knight only) | #a8adb5 | flat, roughness 0.75, metalness 0 |

Rules: at most three flat values per object (base, shade, accent). No colour over
#e6dcc4 or under #2e2419. Shadows are the shade value, not black.

## Proportion

- Head is one fifth to one quarter of body height. Never a third.
- Adult height band: 1.75 m to 1.85 m. The knight is the anchor at 1.80 m.
- Shoulder width one quarter of height. Hands and feet read as blocks, not fingers.
- Silhouette first: every character must be identifiable at 20 m as one shape.

## Materials

- One material language: MeshLambertMaterial or MeshStandardMaterial with
  roughness 0.75-0.95, metalness 0.
- Colour comes from the texture atlas or the material colour, never both fighting.
- Texture atlas: 256 px or 512 px, flat blocks of colour, no photographic grain,
  no normal maps, no roughness maps.
- No environment maps, no metal reflections. Steel is a flat grey.

## Lighting

- One key light: directional, warm (#fff2d6), from the north-west, 18 degrees above
  the horizon, intensity 2.2.
- One soft fill: hemisphere, sky #b8c6d8, ground #6b5a3e, intensity 0.55.
- Shadows readable rather than accurate: 1024 map over the courtyard only, no
  cascades, contact shadows as flat blobs under characters and props.
- Sky is a flat gradient, no clouds, no sun disc.

## Budget

- Characters: 1.5k-4k triangles each, one atlas.
- Buildings: 300-1200 triangles each, one shared atlas per kit.
- Props: under 300 triangles each.
- Total VFX draw calls: 45 desktop, 20 mobile.
- Whole build under 16 MB with every asset inlined.

## Kit family

One CC0 family for characters, buildings and props, so the set matches by
construction rather than by eye. Chosen family and licence go in this section
before any asset from it ships.

- Chosen family: KayKit (Kay Lousberg), one author, one hand-painted atlas style.
- Licence: CC0 1.0. No attribution required; the licence text goes in the repo with the assets.
- Why: covers characters, skeleton enemies, buildings, dungeon pieces, nature and props in
  one family, and ships its own humanoid animation set for the same rig, so characters and
  animation match by construction instead of by tuning.
- Packs: Adventurers (characters), Character Animations (161 clips), Skeletons (wave
  enemies), Dungeon (modular pieces), Medieval Builder (walls, gates, buildings), Forest.
- Rig note: KayKit bone names contain dots (upperarm.l, toes.r) and three's GLTFLoader
  sanitises them on load (upperarml, toesr). Every retarget map, track rename and animation
  lookup uses the sanitised names, or it fails silently.
- Townsfolk: there is no free KayKit townsfolk pack. The six adventurers are the townsfolk.
- Contact timing: the Mint-clip percentages do not carry over. Re-measure per clip against
  the KayKit animations before any hit is wired to a frame.
