---
name: materials-and-textures
description: Use when a three.js scene reads as flat, printed, plastic or "cardboard" instead of like real material, or when building or debugging stone, concrete, plaster, wood or metal surfaces in a browser scene. Covers texel density, killing texture repetition, PBR channel packing, AO and bounce without a GI bake, hard-edge shading, parallax occlusion mapping, and the screen symptoms that identify which technique is at fault.
---

# Materials and textures in three.js

Prescriptive. Work down the sections in order; the order is by visual gain per hour of work.

Target baseline: three.js r160, WebGLRenderer, physically-correct lights (default since r155). Version-specific behaviour is flagged inline. Anything not flagged behaves the same from r155 through r18x.

## When to use this

- A large surface reads as printed paper, cardboard or a photo pasted on a wall.
- One texture tile is visibly repeated.
- Stone, concrete or masonry does not catch light.
- Stepped geometry reads as a smooth ramp.
- You are about to add lights to fix a flat interior.
- You are considering parallax occlusion mapping, SSAO, or a lightmap bake and want to know what each costs.

## Diagnose in five minutes

Before changing anything, run the grey test. Set every material's `map` to `null`, `color` to `0x808080`, and leave everything else. Render.

- Still flat and cardboard: the problem is lighting and AO. Go to steps 2, 3, 4, 8.
- Suddenly reads as real geometry: the problem is the texture channels. Go to steps 5, 6, 7.

Then take three screenshots at 2 m, 20 m and 60 m from the same surface. Most material bugs only appear at one of those three distances, and the fix differs per distance.

## Techniques in order of payoff

### 1. Hard-edge every stepped surface. 0.5 h. Do this first, always.

If a run of steps shares vertex normals, it shades as a single ramp no matter how many steps you modelled. A 0.44 m rise over 0.70 m run is a 32° slope and it will look exactly like a 32° slope.

```js
// cheapest: facets everything, fine for stone
mat.flatShading = true;

// better: per-face normals, keeps genuinely curved parts smooth
const g = geo.toNonIndexed();
g.computeVertexNormals();      // no shared vertices, so each face gets its own normal

// surgical: keep the index, duplicate only the vertices on hard edges
```

Acceptance: with flat grey materials, you can count the steps from 40 m.

### 2. One shadow-casting light, and delete the fill lights. 1 h.

A big interior shadows itself. That shadow is the image, not a bug. Fill lights raise the floor of illumination and collapse the sun-to-shade ratio, which is the thing the eye reads.

Budget: all non-key light together at 15 to 20 percent of the key light's intensity on a lit surface.

```js
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;   // r160. Deprecated in r182+, use PCFShadowMap there

const key = new THREE.DirectionalLight(0xfff3e2, 3.2);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
const c = key.shadow.camera;                        // fit the ortho box to the geometry
c.left = -110; c.right = 110; c.top = 100; c.bottom = -100; c.near = 1; c.far = 320;
key.shadow.bias       = -0.0005;
key.shadow.normalBias = 0.05;                       // metres, for a scene in metres
key.shadow.radius     = 2;
key.shadow.autoUpdate  = false;                     // static sun: render once
key.shadow.needsUpdate = true;                      // after geometry is added, and after any change
```

Shadow map resolution decides what can be shadowed. Ortho extent / mapSize = metres per texel. A 200 m extent at 2048 is 9.8 cm per texel, which cannot resolve a 5 cm detail. 4096 halves it and costs 67 MB of VRAM for the depth texture alone. If you need both wide coverage and fine contact shadows, use CSM (2 to 3 cascades) or let a baked AO map carry the fine scale.

### 3. Tone mapping and an environment map. 1 h.

```js
renderer.toneMapping = THREE.ACESFilmicToneMapping;   // default is NoToneMapping
renderer.toneMappingExposure = 1.0;

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(envScene, 0.04).texture;   // small gradient scene is enough
// r163+: scene.environmentIntensity = 0.5;
// r160:  set material.envMapIntensity = 0.5 on each material instead
```

Without an environment map, `MeshStandardMaterial` gets specular only from lights, so rough stone has almost no response and reads as paper. Without tone mapping, sunlit surfaces clip to flat white and every highlight becomes the same value.

### 4. Filtering and colour space audit. 0.5 h.

```js
tex.anisotropy = renderer.capabilities.getMaxAnisotropy();   // floors, walls seen at grazing
tex.colorSpace = THREE.SRGBColorSpace;      // albedo only
// normal, roughness, AO, metalness, height, lightmap: THREE.NoColorSpace (the default)
tex.generateMipmaps = true;                 // leave on unless the texture is a UI sprite
```

A normal map read as sRGB loses roughly half its slope range and the surface goes waxy. A floor without anisotropy turns to mush at grazing angles.

### 5. Macro variation. 2 h. The best anti-tiling per hour.

A low-frequency multiplier on albedo and roughness, in world space, with a period large enough that it cannot repeat inside one frame (10 to 60 m on a building).

```js
mat.onBeforeCompile = (shader) => {
  shader.uniforms.macroMap   = { value: macroTex };      // tileable noise, mid-grey, NoColorSpace
  shader.uniforms.macroScale = { value: 1 / 45 };        // 45 m period

  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vWPos;')
    .replace('#include <worldpos_vertex>',
      '#include <worldpos_vertex>\nvWPos = (modelMatrix * vec4(transformed, 1.0)).xyz;');

  shader.fragmentShader = shader.fragmentShader
    .replace('#include <common>',
      '#include <common>\nuniform sampler2D macroMap;\nuniform float macroScale;\nvarying vec3 vWPos;')
    .replace('#include <map_fragment>', `#include <map_fragment>
      vec3 macro = texture2D(macroMap, vWPos.xz * macroScale).rgb;   // .xy on walls
      diffuseColor.rgb *= mix(vec3(1.0), macro, 0.35);`)
    .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      roughnessFactor *= mix(1.0, macro.g, 0.5);`);
};
```

Amplitude 10 to 20 percent; more reads as camouflage. This is the only anti-tiling fix that survives past 60 m, because mipmapping has averaged every high-frequency term into flat grey by then and tone is all that is left.

### 6. Roughness first, then normal, then AO. 5 h. Pack them.

Value per byte on stone and concrete: roughness > AO > normal. Without roughness variation every texel shares one specular lobe, and the surface reads as a printed image with a highlight on it. Normal maps only pay within about 8 m: mipmapping averages normals back toward the geometric normal and the break-up disappears.

three.js reads `aoMap` from red, `roughnessMap` from green, `metalnessMap` from blue. So one RGB texture assigned to all three slots gives three channels for one texture's memory. Ship three textures per material: albedo (sRGB), normal (linear), ORM (linear).

`metalness` is 0 for stone, concrete, plaster, wood and brick. Do not ship a metalness map for them.

### 7. Per-vertex colour and per-vertex AO. 3 h.

`material.vertexColors = true` plus a `color` attribute. Zero texture memory, zero draw calls, survives mipmapping. Use it for per-element variation (each step, block or plank slightly different) and for occlusion in creases.

```js
const c = new THREE.Color();
// ao: 0 in the crease, 1 at 10 cm out of it
const ao = THREE.MathUtils.smoothstep(hAboveCrease, 0.0, 0.10);
c.setHSL(hue + jitterHue, sat, lum * (0.55 + 0.45 * ao));
```

Vertex colours multiply albedo and are linear. `Color.setHex()` converts from sRGB in r152+.

### 8. Bake AO, or bake a lightmap. 8 h.

Screen-space AO only sees contact scale (0.3 to 2 m radius); it can never darken a room's own depth. Bake instead:

- **Vertex AO**: free, resolution limited by vertex density, right answer for stepped or heavily subdivided geometry.
- **Baked AO map to a second UV set**: correct at every scale, one texture, 0 ms at runtime.
- **Baked lightmap** (sun + AO + 1 bounce, Cycles, uv2): replaces the shadow map for static geometry entirely.

Never paint AO into albedo. It doubles when real AO is added, it fixes a light direction into the base colour, and it kills bounce.

```js
lightMapTex.channel = 1;              // r152+: aoMap and lightMap use uv by default; pick uv2 with channel
mat.lightMap = lightMapTex;
mat.lightMapIntensity = 1.0;
```

### 9. Detail normal, faded by distance. 2 h.

A high-frequency normal at 0.3 to 0.6 m scale, faded out past about 8 m so it does not alias. This is the only thing that makes a 2 m view convincing and it does nothing beyond 6 m.

```glsl
// after #include <normal_fragment_maps>
vec2 duv  = vWPos.xz * 2.0;                                  // 0.5 m period
vec3 dn   = texture2D(detailNormal, duv).xyz * 2.0 - 1.0;
float fade = 1.0 - smoothstep(2.0, 8.0, length(vViewPosition));
normal = normalize(normal + dn.xy * 0.6 * fade);
```

### 10. Decals. 3 h.

Separate quads lifted 1 to 2 cm off the surface (`polygonOffset`), each with a unique stain, repair patch, rust streak or scuff. Placed once, so it cannot tile, and it pulls the eye off the base texture. Twenty 512 maps buy more than any shader here.

### 11. Parallax occlusion mapping. 6 to 10 h. Only when real relief matters.

Use it when a surface must show depth at grazing angles: block walls, brick, cobbles, deep joints. Skip it on anything the camera only sees face-on.

Variant: steep parallax with 10 linear steps at normal incidence to 20 at grazing, plus 4 binary refinement steps. Do not ship runtime self-shadowing; bake AO from the displacement instead (Poly Haven and ambientCG both ship an AO map derived from the height).

Frame without tangents: derive it per pixel from derivatives (Mikkelsen). three.js already does exactly this in `perturbNormal2Arb()` when no `tangent` attribute exists.

```glsl
vec2  texDx = dFdx(uv), texDy = dFdy(uv);
vec3  sX = dFdx(surfPos), sY = dFdy(surfPos);
vec3  r1 = cross(sY, vN), r2 = cross(vN, sX);
float det = dot(sX, r1);
vec2  proj = (1.0 / det) * vec2(dot(r1, vV), dot(r2, vV));
vec2  dir  = (texDx * proj.x + texDy * proj.y) * heightScale;   // UV offset per unit height
```

`heightScale` is in UV units: `relief_metres / tile_metres`. For 3 cm of relief on a 4.8 m tile that is 0.00625.

Bit depth: 8-bit is enough. At 12 steps over 3 cm, one step is 2.5 mm and 8-bit quantisation over the same range is 0.12 mm, twenty times finer. Dither when quantising from the 16-bit source so chamfers do not terrace.

Triplanar and POM do not mix: triplanar's UV is three functions blended, so `dFdx(uv)` is discontinuous at the blend and each projection would have to be marched separately. Switch the surface to a single continuous UV (cylindrical or planar) before adding POM.

Fade: full strength to 8 m, `smoothstep` to zero by 20 m, and fade `heightScale`, never the material, so nothing recompiles.

### 12. Hex or stochastic tiling. 8 h. Last.

True non-repetition at 3 colour and 3 normal reads per pixel instead of 2. Mikkelsen, JCGT 11(2) 2022 (https://jcgt.org/published/0011/03/05/), reference implementation https://github.com/mmikk/hextile-demo. Correct tool for sand, gravel, rock and large ground planes. Not worth it on a wall that macro variation, vertex colour and decals have already broken up.

## Settings reference

| Thing | Value | Note |
| --- | --- | --- |
| Texel density, surfaces the camera can reach | 512 px/m | 2K map covers 4 m. Below 256 reads soft; above 1024 wastes memory |
| Texel density, hero prop within 1 m | 1024 px/m | |
| Screen resolution at distance d (1080p, 60° vFOV) | `935 / d` px per metre | Compare against your texel density to see if resolution is wasted |
| Anisotropy | `renderer.capabilities.getMaxAnisotropy()` | Usually 16. Mandatory on floors |
| Shadow ortho extent | tight to the geometry | metres per texel = extent / mapSize |
| `shadow.normalBias` | 0.02 to 0.05 m | Raise in small steps; too high detaches shadows |
| `shadow.bias` | 0 to -0.0005 | Only if acne remains after normalBias |
| Key light intensity | 3.0 to 3.5 | Physically-correct units |
| All fills combined | 15 to 20% of key | Higher collapses contrast |
| Texture memory, 2K with mips | 22 MB uncompressed, 5.6 MB BC7/UASTC, 2.8 MB BC1/ETC1S | `pixels x bytesPerPixel x 1.33` |
| Texture memory, 1K with mips | 5.6 / 1.4 / 0.7 MB | Same |
| Shadow map VRAM | 2048 = 17 MB, 4096 = 67 MB | Depth texture, outside the texture budget |
| Normal map compression | UASTC / BC7 / BC5 | ETC1S damages normals and the damage shows as lighting noise |
| Lightmap compression | BC7 | ETC1S blocks badly on smooth gradients |

## Failure modes: what you see on screen

| What you see | Cause | Fix |
| --- | --- | --- |
| Flat, papery, "printed" surface in direct sun | No roughness variation, no environment map | Add an ORM map; add `scene.environment`; check `metalness` is 0 |
| The same tile visibly repeated in a grid | Tile too small for the surface, no macro variation | Macro variation (step 5), then second UV scale at a non-integer ratio (2.9:1, not 3:1), then decals |
| Surface looks like a photo of stone glued to a smooth wall | No normal map, or normal map at the wrong scale for the tile | Normal map whose implied relief matches the tile's real size |
| Waxy, plastic sheen; highlights look painted on | Normal map loaded as sRGB, or `normalScale` above 1 | `colorSpace = NoColorSpace`; keep `normalScale` at or below 1 |
| Everything the same value; sky and stone both near white | No tone mapping, or exposure too high | ACESFilmic + exposure 1.0 |
| Interior flat, no shadows anywhere | No shadow-casting light, or shadow camera too small to include the geometry | Enable shadows, fit the ortho box, freeze it once static |
| Striped self-shadowing on flat surfaces | Shadow acne: bias too small for the texel size | Raise `normalBias` in 0.01 steps, then `bias` slightly negative |
| Shadows float away from their casters | Bias too large | Lower `normalBias`, then `bias` |
| Steps, seats or bricks read as one smooth ramp | Vertex normals averaged across hard edges | `toNonIndexed()` + `computeVertexNormals()`, or `flatShading`, or split the edge |
| Floor or wall turns to mush at grazing angles | No anisotropic filtering, or too few mips | `anisotropy = max`, mipmaps on |
| Distant surfaces crawl and shimmer | High-frequency detail at a scale the screen cannot resolve | Mipmaps, then a distance-faded detail map instead of a sharper base map |
| Corners look double-dark, or AO looks painted on | AO baked into albedo | Remove it from albedo; put it in `aoMap` or a lightmap |
| POM texture slides or swims at grazing angles | Offset grows as `1 / dot(N,V)` without limit | Offset limiting (clamp `dir`), fade POM out by 20 m |
| POM looks carved in; blocks appear recessed instead of proud | Sign convention between `dFdy` and the texture's V axis | Negate `dir`, or flip the height map with `1.0 - h` |
| Whole surface sunk by the relief depth | The march starts at the block face and only moves deeper | Inset the mesh by the relief, or author the height with the face at 0 |
| A visible band or ring where POM stops | Hard cut at the fade distance, or a material switch that recompiled | `smoothstep` on `heightScale`, one program, no variant swap |
| Relief and shading disagree; blocks look like they float | Normal map implies a different relief depth than `heightScale` | Make the two agree in metres |
| Seam line where a UV wraps | `u` jumps 1 to 0 at the seam vertex | Duplicate the seam vertex; never let `u` wrap inside a triangle |
| Close-up surface is soft and blurry | Texel density below what the camera resolves | Halve the tile size or double the map; check against `935 / d` |
| Silhouette looks like a cardboard cutout | No AO at contact, no shadow at the base | Baked AO, contact shadow, or a shadow map that resolves the base |

## Version notes

| Version | Change that matters here |
| --- | --- |
| r152 | `outputColorSpace` defaults to sRGB. `aoMap` and `lightMap` stop using uv2 and use `uv` by default; select the set with `texture.channel` |
| r155 | Physically-correct lights become the default (`useLegacyLights = false`). Light intensities are now in physical-ish units: a sun is about 3, not 1 |
| r160 | Baseline for this skill. `PCFSoftShadowMap` available. `SSAOPass`, `GTAOPass`, `SAOPass` available in addons. `LightProbe` works. No `Scene.environmentIntensity`, use `material.envMapIntensity` |
| r163 | `Scene.environmentIntensity` added; `envMapIntensity` then only affects a material's own `envMap` |
| r182 | `PCFSoftShadowMap` deprecated with WebGLRenderer; `PCFShadowMap` is soft now |
| r188 | `SSAOPass`, `GTAOPass`, `SAOPass` removed from addons; use `WebGPURenderer` with `SSAONode` / `GTAONode`. `LightProbe` deprecated and no longer lights anything; use `Scene.environment` or `LightProbeGridWebGL`. Multi-bounce AO weakens occlusion on bright surfaces: re-bake darker, and never raise `aoMapIntensity` above 1 |

## Sources

- Texel density: https://vitchalany.com/reference/texel-density/ , https://www.numivo.org/blog/texel-density-standards
- Anti-tiling techniques: https://cgaxis.com/texture-repetition-anti-tiling/
- Hex tiling: https://jcgt.org/published/0011/03/05/ , https://github.com/mmikk/hextile-demo
- three.js channels and colour space: https://threejs.org/docs/pages/MeshStandardMaterial.html
- Shadows and bias: https://threejs.org/docs/pages/LightShadow.html , https://3d-asset.com/guides/threejs-shadow-acne-bias-pixelation-soft-shadows/
- Normal maps flatten with distance: https://developer.download.nvidia.com/whitepapers/2006/Mipmapping_Normal_Maps.pdf
- Albedo carries no lighting or AO: https://marmoset.co/posts/physically-based-rendering-and-you-can-too/
- Texture memory and KTX2: https://threejsresources.com/guides/ktx2-texture-compression
- Parallax mapping, sample counts: https://learnopengl.com/Advanced-Lighting/Parallax-Mapping
- POM without tangent space: http://mmikkelsen3d.blogspot.com/2012/02/parallaxpoc-mapping-and-no-tangent.html
- Version behaviour: https://github.com/mrdoob/three.js/wiki/Migration-Guide
