# Render upgrade spec: PBR, planar reflections, bloom, grading

Target: three.js **r160**, WebGL2, 1080p, 60 fps, 400k-800k triangles, one static directional sun, existing ACES tone mapping and 4096 shadow map, existing custom triplanar world-space shaders.

Everything below is written against r160 source. Where a later release changes a fact, it is marked **[r1xx+]**. Version drift is collected in section 9.

---

## 0. Four r160 facts the whole chain depends on

Verify these once, then the ordering in section 6 is forced.

1. **Tone mapping only happens when rendering to the screen.** In `WebGLRenderer`, `toneMapping` is set to `NoToneMapping` for every render whose target is not `null` (and not an XR target). Source: `src/renderers/WebGLRenderer.js` r160, around line 1754:
   ```js
   let toneMapping = NoToneMapping;
   if ( material.toneMapped ) {
     if ( _currentRenderTarget === null || _currentRenderTarget.isXRRenderTarget === true ) {
       toneMapping = _this.toneMapping;
     }
   }
   ```
   Consequence: with an `EffectComposer`, the scene renders **linear HDR** into a half-float target, untouched. Nothing in the chain applies ACES until `OutputPass`.

2. **Render-target output color space is linear.** Same function: `const colorSpace = ( _currentRenderTarget === null ) ? _this.outputColorSpace : ... LinearSRGBColorSpace;`. So the composer buffers hold linear values and the final pass must encode sRGB itself.

3. **`EffectComposer` creates two `HalfFloatType` RGBA targets and no MSAA.** `new WebGLRenderTarget(w*pr, h*pr, { type: HalfFloatType })`, then `renderTarget2 = renderTarget1.clone()`. `RenderTarget` defaults `samples: 0`. The renderer's `antialias: true` is a default-framebuffer setting and does nothing here.

4. **The ORM channel convention is fixed by the shader chunks.** `roughnessmap_fragment` multiplies by `texelRoughness.g`, `metalnessmap_fragment` by `texelMetalness.b`, `aomap_fragment` reads `aoMap.r` as `(r - 1.0) * aoMapIntensity + 1.0`. Both `roughnessFactor` and `metalnessFactor` start from the scalar material property, so the material scalars must be `1.0` when maps are present.

---

## 1. Detailed geometry (the fifth item in the brief)

Budget the triangles against three passes, not one, because the reflection pass re-draws the scene:

| Pass | Triangles | Draw calls |
|---|---|---|
| Main scene | 620k | <= 140 |
| Planar reflection (masked layer) | 200-240k | <= 60 |
| Shadow map | 0 per frame (static sun, `shadowMap.autoUpdate = false`, one `needsUpdate = true` at load) | 0 |

Total per frame: ~860k triangles, well inside budget. If shadows are left auto-updating you add a third full pass and roughly 40% frame time for nothing.

### 1.1 Where the triangles go

| Element | Target tris | Method |
|---|---|---|
| Cavea seating, 61 rows | 140k | Merged per maenianum (3 merged `BufferGeometry`, not 61 meshes), so the bowl frustum-culls behind the camera |
| Outer arcade, 80 bays x 3 tiers + attic | 180k | One 2.2k-tri arch module as an `InstancedMesh` per tier (3 draw calls total) |
| Arena floor sand | 50k | 192 x 128 grid over 87 x 55 m (0.45 m cells), plus normal map detail |
| Podium wall, gates, vomitoria | 90k | Merged static geometry |
| Velarium corbels (240) + mast holes (250) | 40k | Two `InstancedMesh` |
| Spectators (2000) | 60k | One `InstancedMesh`, 30 tris each, per-instance colour + vertex-shader sway, no skinning |
| Props, braziers, barriers | 60k | `BatchedMesh` (exists in r160) for heterogeneous repeats with per-instance culling |

Rules:
- `mergeGeometries()` from `examples/jsm/utils/BufferGeometryUtils.js` for anything static and unique. Keep one merged mesh per maenianum so frustum culling still works.
- Bake ambient occlusion into the merged geometry's `color` attribute at build time. It costs nothing at runtime, survives into the reflection pass, and covers what the 4096 shadow map cannot (crevices, under seat lips, inside arches).
- Two normal-map scales blended in the triplanar shader: block scale (4 m tiling) and pitting (0.5 m tiling). One normal map at one scale is what makes procedural stone read as plastic.
- LOD: 3 levels, switching at 15 m / 40 m / 90 m from the camera. For `InstancedMesh`, swap the whole mesh by distance tier rather than per instance.

### 1.2 Shadow texel density

4096 over a 188 m span is 4.6 cm per texel. Fine for architecture at 20 m, soft at 2 m. Options, in order of cost: keep 4096 and add baked vertex AO (free), then `shadow.normalBias = 0.03`, `shadow.bias = -0.0004`, `PCFSoftShadowMap`. Only go to a second 2048 cascade over the near 30 m if close-up contact shadows are visibly wrong.

### 1.3 Measurement

`renderer.info.render.triangles`, `.calls`, `.textures`, `.programs` on the HUD. Draw calls are the number that kills 60 fps on ordinary hardware, not triangles.

---

## 2. PBR textures

### 2.1 What a complete material needs

Beyond albedo and normal, three more signals, in order of visual payoff on stone and sand:

| Signal | Channel | What it buys here |
|---|---|---|
| Roughness | ORM **G** | The single biggest win. Travertine is not uniformly matte: foot-polished bands, pitting, dust. Without it every surface reads as chalk |
| AO | ORM **R** | Contact darkening in crevices, under seat lips, between blocks. It only attenuates **indirect** light, so it complements the shadow map rather than replacing it |
| Metalness | ORM **B** | Zero everywhere except bronze clamps, iron gates, blade steel. It exists in the pack because the channel is free, not because stone needs it |
| Height (optional) | ORM **A** | three.js never reads alpha, so alpha is a free slot for parallax or a wet mask. Use it for the wet mask (section 3) |

Packing: **three textures per material**, all on `uv` channel 0.

1. Albedo, `SRGBColorSpace`.
2. Normal, `NoColorSpace` (two-channel BC5/ASTC if your pipeline allows).
3. ORM, `NoColorSpace`, one `Texture` instance assigned to `aoMap`, `roughnessMap` and `metalnessMap`. Same object means one upload, one memory allocation, three samplers.

```js
const orm = loader.load('travertine_orm.png');
orm.colorSpace = THREE.NoColorSpace;
orm.wrapS = orm.wrapT = THREE.RepeatWrapping;
orm.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());

const stone = new THREE.MeshStandardMaterial({
  map: albedo, normalMap: normal,
  aoMap: orm, roughnessMap: orm, metalnessMap: orm,
  roughness: 1.0,      // multiplied by ORM.g, so 1.0
  metalness: 1.0,      // multiplied by ORM.b, so 1.0 (the map is 0 on stone)
  aoMapIntensity: 1.0,
  normalScale: new THREE.Vector2(1.0, 1.0),
  envMapIntensity: 0.8,
  dithering: true,     // kills 8-bit banding across the big sunlit sand gradient
});
```

`aoMap` uses `texture.channel`, default 0 in r160, so no second UV set is needed. If your bake lives in UV1, set `orm.channel = 1` for the AO lookup only, which means a separate texture instance.

### 2.2 Values

Starting points, art-direct from here. Metalness is 0 or 1, never in between, for these surfaces (the glTF metallic-roughness model is built for the binary case; intermediate values only represent blends like dirt on metal).

| Surface | metalness | roughness base | roughness range in map | normalScale | Notes |
|---|---|---|---|---|---|
| Travertine, honed | 0 | 0.65 | 0.55 - 0.75 | 1.0 | Pitting up to 0.90 |
| Travertine, foot-polished | 0 | 0.42 | 0.32 - 0.50 | 0.9 | Where the reflection term wakes up |
| Sand, dry | 0 | 0.92 | 0.86 - 0.96 | 0.5 | F0 = 0.02 |
| Sand, damp | 0 | 0.55 | 0.45 - 0.65 | 0.6 | Also multiply albedo by 0.65 |
| Timber, worn deck | 0 | 0.55 | 0.42 - 0.68 | 0.8 | Grain runs along U |
| Bronze fitting | 1.0 | 0.42 | 0.30 - 0.55 | 0.7 | Albedo is F0, use a metal swatch not a photo |
| Iron, weathered | 1.0 | 0.65 | 0.55 - 0.80 | 0.8 | |

Dielectric F0 is 0.04 by default in `MeshStandardMaterial`; sand sits nearer 0.02, so for the floor use `MeshPhysicalMaterial` with `ior: 1.45` or `specularIntensity: 0.6` rather than leaving the default.

Additional settings that matter at 2 m viewing distance:
- `anisotropy: 8` on the sand albedo and normal. Without it the floor turns to mush at grazing angles, which is most of the frame.
- `envMapIntensity: 0.7-1.0` plus a real `scene.environment` (PMREM). A single sun with no environment gives black shadows and no specular shape.
- For polished travertine bands: `MeshPhysicalMaterial` with `clearcoat: 0.3`, `clearcoatRoughness: 0.25`. One extra specular lobe; measure before using it on more than one material.

### 2.3 Texture budget

At 2K with mips, compressed (BC7 colour, BC5 normal):

| Map | Uncompressed RGBA8 | BC7/BC5 with mips |
|---|---|---|
| Albedo 2048 | 16.8 MB | 5.6 MB |
| Normal 2048 | 16.8 MB | 5.6 MB |
| ORM 2048 | 16.8 MB | 5.6 MB |
| **Per material** | **50 MB** | **16.8 MB** |

Sand at 1024 is 4.2 MB for all three. Whole set for stone + sand + timber + metal lands near 45 MB compressed, versus 150 MB+ uncompressed. If 40 MB is a hard cap, ship KTX2/Basis and keep the ORM at 8 bits (roughness banding is invisible under a 0.5 m normal map).

---

## 3. Planar reflections

### 3.1 Recommendation: hand-rolled render-to-texture, not `Reflector`

`Reflector` (r160) is a `Mesh` subclass that replaces your surface material with its own `ShaderMaterial` (`color`, `tDiffuse`, `textureMatrix`). You lose the sand's roughness, normal map, AO and triplanar sampling, or you fork its shader to get them back. It also renders the whole scene at 512x512 with `samples: 4` inside `onBeforeRender`, so it fires mid-frame with no layer control, no LOD override, no way to reuse the static shadow map, and it renders the sky.

Hand-roll it. You get: layer masking, half-res, roughness-driven mip sampling, a Fresnel gate, and the reflection feeding your existing custom shader as one more uniform.

### 3.2 The camera

```js
const REFLECT_LAYER = 1;
const floorY = 0;                       // world height of the sand plane

const reflectRT = new THREE.WebGLRenderTarget(960, 540, {
  type: THREE.HalfFloatType,            // linear HDR, matches the composer
  depthBuffer: true,
});
reflectRT.texture.generateMipmaps = true;
reflectRT.texture.minFilter = THREE.LinearMipmapLinearFilter;  // roughness blur for free

const mirrorCam = new THREE.PerspectiveCamera();
mirrorCam.layers.set(REFLECT_LAYER);

const _p = new THREE.Vector3(), _d = new THREE.Vector3();

function renderPlanarReflection(renderer, scene, camera) {
  camera.getWorldPosition(_p);
  camera.getWorldDirection(_d);

  mirrorCam.position.set(_p.x, 2 * floorY - _p.y, _p.z);
  mirrorCam.up.set(camera.up.x, -camera.up.y, camera.up.z);
  mirrorCam.lookAt(_d.x + _p.x, 2 * floorY - (_d.y + _p.y), _d.z + _p.z);
  mirrorCam.fov = camera.fov;
  mirrorCam.aspect = camera.aspect;
  mirrorCam.near = camera.near;
  mirrorCam.far = camera.far;
  mirrorCam.updateProjectionMatrix();
  mirrorCam.updateMatrixWorld();

  const prevBg = scene.background;
  const prevAuto = renderer.shadowMap.autoUpdate;
  const prevTarget = renderer.getRenderTarget();

  floorMesh.visible = false;            // no feedback loop
  scene.background = null;              // sky is added in the floor shader instead
  renderer.shadowMap.autoUpdate = false;

  renderer.setRenderTarget(reflectRT);
  renderer.clear();
  renderer.render(scene, mirrorCam);
  renderer.setRenderTarget(prevTarget);

  renderer.shadowMap.autoUpdate = prevAuto;
  scene.background = prevBg;
  floorMesh.visible = true;
}
```

Two facts that make this safe:
- A mirrored camera built with `lookAt` on the reflected position, target and up is a proper right-handed camera, so **face culling stays correct**. No `side: DoubleSide`, no scene scale of -1, no manual `frontFace` flipping. (This is why `Reflector` gets away with the same trick.)
- Because the target is a render target, r160 applies no tone mapping to it (section 0.1). `reflectRT` holds linear HDR, which is exactly what the floor shader wants to add before `OutputPass` tonemaps everything once.

### 3.3 Sampling it in the floor shader

Screen-space projected lookup, no texture matrix needed, because the reflection is what the mirrored camera saw at that pixel:

```glsl
uniform sampler2D tReflect;
uniform float uReflectStrength;
varying vec3 vWorldPos;

// fragment
vec4 clip = projectionMatrix * viewMatrix * vec4(vWorldPos, 1.0);
vec2 ruv = clip.xy / clip.w * 0.5 + 0.5;

// ripple: offset by the world normal's horizontal component
ruv += normalWorld.xz * 0.015;

float NdotV = saturate(dot(N, V));
float fresnel = 0.02 + 0.98 * pow(1.0 - NdotV, 5.0);   // F0 0.02 for sand

// roughness drives the mip: rough sand samples a blurred level
float lod = roughness * 4.0;                            // GLSL3: textureLod
vec3 refl = textureLod(tReflect, ruv, lod).rgb;         // GLSL1: texture2D(tReflect, ruv, lod - 1.0)

// gate: only wet or polished areas reflect meaningfully
float gate = smoothstep(0.85, 0.25, roughness) * wetMask;

totalSpecular += refl * uReflectStrength * fresnel * gate;
```

Add it as a specular term, not a mix over the final colour. Mixing washes out the diffuse sand instead of layering a reflection on top of it.

The `(1 - roughness)` coupling is the cheap physical win: the polished travertine bands reflect and the dry sand does not, from one channel you already have.

### 3.4 Resolution and cost

| Target | Pixels | Verdict |
|---|---|---|
| 960x540 (0.5x) | 518k | **Ship this.** 4.1 MB RGBA16F |
| 480x270 (0.25x) | 130k | Enough if floor roughness >= 0.85 everywhere; visible stair-stepping on the travertine |
| 1920x1080 | 2.07M | No. You cannot see the detail through rough sand |

Cost per frame is dominated by draw calls and vertex work, not pixels: the pass re-draws the reflection layer (~220k triangles, ~60 draw calls after masking). On a scene where the main pass is 620k triangles, expect **+35 to +50% frame time**. Fill cost at 960x540 is small. Mipmap generation on the target costs one extra pass over 518k pixels, roughly 0.1 ms.

Cheaper variants if the budget goes:
- Update every second frame and reuse the previous matrix. Acceptable at roughness 0.9, visible as swim on polished stone.
- Render only the far half of the floor's reflected content, since Fresnel already suppresses the near band.

### 3.5 Masking

Three separate masks, all needed:

1. **Render-side, by layer.** `mirrorCam.layers.set(1)`; `mesh.layers.enable(1)` on the seating, facade and walls; leave spectators, dust particles, birds and UI proxies on layer 0 only. This is where most of the saving is.
2. **Render-side, by plane.** `floorMesh.visible = false` during the pass, and clip anything below the sand (hypogeum, undercroft, service tunnels) with `renderer.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0,1,0), -0.02)]` scoped to the pass, or simply do not put them on the reflection layer.
3. **Shader-side, by material.** The `gate` term above: only the floor material samples `tReflect` at all, and within the floor only the wet/polished mask shows it.

### 3.6 The ellipse inside a bowl

The floor is one plane at y = 0, so there is exactly one mirror matrix and no per-fragment plane math. What the shape changes is the content:

- Almost everything reflected is seating and sky, both above the horizon in the reflection. The reflected image compresses toward the far edge of the ellipse, so half resolution loses little.
- **Do not render the sky into the reflection target.** Set `scene.background = null` for the pass and add the sky in the shader from the environment map along the reflected ray, weighted by the reflected ray's elevation. You save a sky dome draw, and you avoid exposing the sky twice (once through the target, once as background).
- `mirrorCam.far` must cover twice the wall height above the camera, so 2 x 48 m + camera height. A near-clipped reflection of the wall top is a common and confusing bug.
- At eye height looking across the sand, Fresnel is near 1 at grazing angles, so the reflection is strongest far away and nearly absent at your feet. That is correct and it is also why the near band can be skipped.

### 3.7 Screen-space reflections: no

`SSRPass` in r160 renders beauty, depth/normal and metalness targets of its own (4 extra render targets, one extra scene render), then raymarches with `MAX_STEP` derived from the screen diagonal, at the resolution you pass in. At 1080p half-res that is on the order of 16M depth fetches per frame plus a blur and denoise.

It also fails the specific case: SSR cannot reflect anything off-screen, and here the dominant reflected content is sky and the upper seating, both of which leave the frustum exactly when you look down at the floor. Add temporal noise and no multi-bounce, and it is a worse trade at every budget. Note that **[r188+]** `SSRPass`, `SSRShader` and `ReflectorForSSRPass` were removed from the repo entirely (PR #36044).

---

## 4. Emissive bloom

### 4.1 `UnrealBloomPass`, and why not hand-rolled first

It exists in r160, it works on half-float linear input, and its internals are exactly what a hand-rolled version would do: bright pass at half resolution, 5 mips, 9-tap separable Gaussian per axis per mip, composite with per-mip weights `[1.0, 0.8, 0.6, 0.4, 0.2]`, then additive blend over the input.

Ship it. Hand-roll only the reduced fallback in section 7.

```js
const bloom = new UnrealBloomPass(
  new THREE.Vector2(width, height),  // pass the canvas size; the pass halves it internally
  0.45,   // strength
  0.35,   // radius
  1.1     // threshold, in linear HDR units
);
bloom.bloomTintColors = [
  new THREE.Vector3(1.0, 0.72, 0.42), new THREE.Vector3(1.0, 0.74, 0.45),
  new THREE.Vector3(1.0, 0.76, 0.48), new THREE.Vector3(1.0, 0.78, 0.52),
  new THREE.Vector3(1.0, 0.80, 0.55),
];
```

### 4.2 The settings that matter

| Setting | Value | What it does |
|---|---|---|
| `threshold` | **1.1** (0.9 - 1.4 usable) | Applied to luminance of the **linear HDR** buffer via `luminosityThreshold`, with a hard-coded `smoothWidth = 0.01`, so it is a hard cut. Set it above your sunlit albedo and below your emissives |
| `strength` | **0.45** (0.3 - 0.6) | Multiplier on the composite. Above 0.7 torches become headlights |
| `radius` | **0.35** (0.2 - 0.45 for point sources, 0.7 - 0.9 for haze) | Lerps each mip weight toward its mirror: 0 keeps the tightest mip dominant, 1 spreads to the widest. Point sources want low, atmospheric haze wants high |
| `bloomTintColors` | warm, per mip | Free warm bias on the glow. The single cheapest fix for "the bloom looks grey and digital" |

Keep the emissive intensity of the source high and the threshold high, rather than threshold low and strength low. Emissive intensity 8-25 on a torch flame against a sunlit sand value of 0.5-0.9 linear separates cleanly at threshold 1.1.

### 4.3 Keeping the bright sand out of the bloom

The sand under a hard sun is the thing that will bloom by accident. Three levers, in order:

1. **Check the linear value first.** Sample the frame buffer before `OutputPass`; sunlit sand should sit at 0.5-0.9. If it is above 1.0, lower the directional light intensity or the sand albedo, not the threshold. Exposure does **not** help: `toneMappingExposure` is applied inside the tone-mapping shader, downstream of the buffer the threshold reads.
2. **Threshold above the sand, emissive above the threshold.** Threshold 1.1, flame emissive 12.
3. **Selective bloom by layer** only if 1 and 2 fail: render the bloom-only scene with a black override material on non-emissive meshes (the `webgl_postprocessing_unreal_bloom_selective` pattern). Costs a second scene render; avoid it in this scene, where geometry is the expensive part.
4. **Tint the bloom warm.** Any residual sand contribution then reads as sunlit haze instead of a grey wash.

### 4.4 Before or after tone mapping

**Before.** `UnrealBloomPass` must sit between `RenderPass` and `OutputPass`. The threshold then operates on radiance, where a torch at 12 and sand at 0.7 are separated by a factor of 17. After tone mapping both are compressed into 0-1 and the sand sits around 0.8, so any threshold that catches the torch also catches the sand, and the bloom smears over a compressed image. This is the single most common way this chain is built wrong.

### 4.5 Cost at 1080p

| Stage | Pixels |
|---|---|
| Bright pass (960x540) | 0.52M |
| 10 blur passes (5 mips x 2 axes: 0.52 + 0.13 + 0.032 + 0.008 + 0.002 M each, doubled) | 1.38M |
| Composite (960x540, 5 texture fetches) | 0.52M |
| Additive blend over input (full res) | 2.07M |
| **Total** | **~4.5M fragments, ~13M texture fetches, 11 draw calls** |

Estimate **1.2 - 2.5 ms** on a mid-range discrete GPU at 1080p, **3 - 6 ms** on integrated graphics. Those are estimates from the pass structure, not measurements; confirm with a GPU timer.

---

## 5. Color grading

### 5.1 LUT vs shader

| | LUT (3D) | Shader grade |
|---|---|---|
| Authoring | Any grading app (Resolve, Photoshop, Affinity) exported as `.cube` or a 1024x32 PNG strip | Edit GLSL, rebuild |
| Cost at 1080p | one 3D texture fetch, ~0.15-0.25 ms | ~0.15-0.25 ms |
| Memory | 32^3 RGBA8 = 131 KB | none |
| Iteration | re-export and reload | hot reload |
| Ceiling | a 3D LUT cannot express vignette, grain, or anything spatial | anything |

Ship **both**: a LUT for the look, plus a tiny custom pass after it for vignette and grain. If nobody on the team can author a LUT, a shader grade is fine and cheaper to iterate; the ordering below does not change.

### 5.2 Building the LUT for warm stone, hard sun, deep shade

32^3 is enough; 33^3 is the `.cube` convention and `LUTPass` reads the size from the texture, so either works.

A grade that produces this look, in order:
1. **Contrast**: S-curve, pivot at 0.45, +8% around the midtones, toe lifted 1 IRE so deep shade stays readable.
2. **Split tone**: highlights +3 IRE red, -1 blue (warm stone); shadows -2 red, +1 blue (cool shade). This is what makes sun and shade read as two different light sources.
3. **Saturation**: 1.05 overall, then desaturate the top 10% of luma by 15% so torch cores do not go neon.
4. **Channel trim**: blue -4% in the highlights only, to keep travertine from going cream.

Export as `.cube` (33^3) and load with `LUT3dlLoader`, or as a 1024x32 PNG strip and load with `LUTImageLoader`. Both hand you a `Data3DTexture` as `.texture3D`.

```js
const lut = await new LUT3dlLoader().loadAsync('grade_warm_stone.cube');
const grade = new LUTPass({ lut: lut.texture3D, intensity: 1.0 });
```

`LUTPass` in r160 supports both a `Data3DTexture` (`USE_3DTEXTURE`) and a 2D strip; the 3D path is one fetch and is what you want.

### 5.3 Where it goes

**After `OutputPass`, last in the chain.** This is also what the r160 `webgl_postprocessing_3dlut` example does: `RenderPass` -> `OutputPass` -> `LUTPass`.

Reason: a LUT's domain is 0-1. Before tone mapping the buffer is unbounded linear HDR, so a LUT there clips every highlight and the grade does nothing above 1.0. After tone mapping the image is display-referred 0-1, which is what the LUT was authored against. It also means the bloom you added is graded along with the image, which is what film does: the glow is part of the picture, not a layer on top.

Because `LUTPass` is a `ShaderPass` writing raw values to the canvas, and its input is already sRGB-encoded by `OutputPass`, the LUT must be authored on sRGB input. Grading in linear and then encoding is the other valid arrangement, but then the LUT sits before `OutputPass` and clips HDR. Pick one domain and stay in it.

### 5.4 Before or after antialiasing

- **MSAA** (the recommended path) resolves at rasterization, so the grade's position relative to it is irrelevant.
- **SMAA / FXAA**: put the AA pass after the grade, so edge detection sees final luma. In r160 the `webgl_postprocessing_smaa` example puts `SMAAPass` **before** `OutputPass`, which means it detects edges on linear HDR values. It works, but luma-based edge detection is more perceptually even on the display-referred image. If you follow the example's order, know why. **[r188+]** there is a dedicated `FXAAPass` (no constructor args) that did not exist in r160; in r160 use `ShaderPass` with `FXAAShader`.

---

## 6. The chain

### 6.1 Order

```
frame
 |
 +-- 1. planar reflection RTT      scene render, NOT a post pass
 |      renderer.setRenderTarget(reflectRT); renderer.render(scene, mirrorCam)
 |      (before composer.render(), because the floor material samples it while drawing)
 |
 +-- 2. EffectComposer.render()
        RenderPass            -> linear HDR, RGBA16F, samples: 4 for MSAA
        UnrealBloomPass       -> linear HDR, threshold 1.1
        OutputPass            -> ACES tone map + sRGB encode. Exactly once.
        LUTPass               -> display-referred grade, renders to screen
        [SMAAPass/FXAA]       -> only if not using MSAA, after the grade
```

### 6.2 Code

```js
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { LUTPass } from 'three/addons/postprocessing/LUTPass.js';

renderer.toneMapping = THREE.ACESFilmicToneMapping;   // read by OutputPass, not applied per material
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const composer = new EffectComposer(renderer);        // 2 x RGBA16F, samples 0
composer.renderTarget1.samples = 4;                   // MSAA for the geometry pass
composer.renderTarget2.samples = 4;
composer.setSize(window.innerWidth, window.innerHeight);   // respects pixel ratio

composer.addPass(new RenderPass(scene, camera));

const bloom = new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.45, 0.35, 1.1);
composer.addPass(bloom);

composer.addPass(new OutputPass());

const grade = new LUTPass({ lut: lutTexture3D, intensity: 1.0 });
composer.addPass(grade);

function frame() {
  renderPlanarReflection(renderer, scene, camera);    // 1
  composer.render();                                  // 2
  requestAnimationFrame(frame);
}
```

Set `samples` before the first `composer.render()`; the framebuffers are built lazily on first use.

### 6.3 What exists in r160 vs what you write

**Exists in `examples/jsm/`:** `EffectComposer`, `RenderPass`, `UnrealBloomPass`, `OutputPass`, `LUTPass`, `SMAAPass`, `ShaderPass`, `MaskPass`, `TAARenderPass`, `SSRPass`, `SSAOPass`, `SAOPass`, `GTAOPass`, `BokehPass`, `FilmPass`, `AfterimagePass`, `OutlinePass`, `RenderPixelatedPass`, `TexturePass`, `ClearPass`, `CubeTexturePass`, `SavePass`, `DotScreenPass`, `HalftonePass`, `GlitchPass`, `BloomPass` (the old convolution one, not the one you want), plus `objects/Reflector.js`, `loaders/LUT3dlLoader.js`, `loaders/LUTImageLoader.js`, `shaders/FXAAShader.js`, `shaders/OutputShader.js`.

**Must be written:** the planar reflection pass (mirror camera + target + the loop call), the floor shader's reflection term and Fresnel gate, the wet/polish mask, and any extra grade stage after the LUT (vignette, grain). There is no MSAA pass: MSAA comes from `renderTarget.samples`.

**Notes on ordering mechanics:** `RenderPass` has `needsSwap = false` and writes into `readBuffer`. `UnrealBloomPass` has `needsSwap = true` and writes its result into `writeBuffer`, then the composer swaps. Any custom pass must set `needsSwap` to match where it wrote, or the next pass reads the wrong buffer.

### 6.4 Failure modes, by eye

| What you see | Cause | Fix |
|---|---|---|
| Whole frame milky, low contrast, whites stuck around 0.85, colours desaturated | Tone mapping applied twice: `OutputPass` plus a manual ACES in a later shader, or two `OutputPass` passes | Exactly one tone map, in `OutputPass` |
| Frame too dark, shadows crushed, highlights clipped to flat white, colours look "raw" | No `OutputPass` at all: linear values written straight to an sRGB canvas | Add `OutputPass` as the second-to-last pass |
| Sand, sky and walls all glow; image looks fogged | Bloom after tone mapping, or `threshold` below the sunlit albedo | Bloom before `OutputPass`; threshold 1.1 |
| Glow looks grey and digital, no colour | Default white `bloomTintColors` | Set warm tint per mip |
| Glow flickers or pulses as the camera pans | `threshold` sitting on the sand's average luminance, so pixels cross it constantly | Raise threshold, raise emissive intensity |
| Rectangular halo or a glow that saturates a whole region | Bloom reading an 8-bit target: values above 1 clip to 1, the bright pass floods | `HalfFloatType` on the composer targets |
| Bloom has a hard square edge at the screen border | Bright pass sampling outside the target without clamp, or the RT created at the wrong size after a resize | Pass the canvas size to `UnrealBloomPass`, call `composer.setSize` on resize |
| Edges are jagged inside the chain but fine without it | `samples` is 0 on the composer targets; `antialias: true` does nothing for render targets | `samples = 4`, or an AA pass after the grade |
| Edges shimmer, thin geometry drops out at distance | AA pass running on linear HDR, or AA not last | AA after the grade |
| Sky and shadow gradients posterize into bands | LUT applied before tone mapping (0-1 clamp), or 8-bit intermediate targets | LUT after `OutputPass`; keep targets half-float |
| Colours look double-saturated and contrasty, sky looks wrong | LUT built for linear applied to sRGB (or the reverse) | Author the LUT in the same domain it runs in |
| Grade looks flat, no response in highlights | LUT intensity too low, or the LUT was exported without the tone curve | `intensity: 1.0`, re-export |
| Reflection floats above or sinks below the wall base | Mirror plane not at the sand's actual world y | Use the real floor height, not 0 by assumption |
| Geometry from below the floor appears in the reflection | No plane clip, undercroft on the reflection layer | Clip plane at y - 0.02, or layer mask |
| Reflection of the floor itself, doubled image | Floor not hidden during the reflection pass | `floorMesh.visible = false` |
| Reflection smears or lags when turning | Target updated every N frames without reprojection | Update every frame, or accept it only at high roughness |
| Reflection looks like a photo pasted on the sand | No Fresnel, no roughness mip, no mask | All three: `fresnel * gate`, `textureLod` by roughness |
| Frame time roughly doubles when the floor is on screen | Reflection pass running at full res with shadows and the full layer set | Half res, layer mask, `shadowMap.autoUpdate = false` |
| Image shifts or darkens when a custom pass is toggled | Wrong `needsSwap` on that pass | Match `needsSwap` to where the pass wrote |

---

## 7. Performance

### 7.1 What the chain costs at 1080p

1920x1080 = 2.07M pixels.

| Item | Memory | Per frame |
|---|---|---|
| Composer target 1 + 2, RGBA16F | 8.29 MB each, **16.6 MB** | one full-res write per pass |
| Same two targets with `samples: 4` | 66 MB colour + 33 MB depth each | one MSAA resolve per pass that writes into them |
| `UnrealBloomPass` (11 targets) | ~11.1 MB | 11 passes, ~4.5M fragments |
| `OutputPass` | none | 2.07M fragments |
| `LUTPass` | 131 KB (32^3) | 2.07M fragments |
| `SMAAPass` (if used) | 2 extra full-res targets | 3 passes, ~6M fragments |
| Planar reflection RT 960x540 RGBA16F | 4.1 MB | one scene render, ~220k tris, ~60 draw calls |

Rough per-frame GPU budget on a mid-range discrete card at 1080p: geometry 6-9 ms, reflection 3-5 ms, bloom 1.2-2.5 ms, OutputPass + LUT 0.4-0.6 ms, MSAA resolve 0.3-0.6 ms. Integrated graphics roughly doubles the post cost and triples the fill.

### 7.2 Does MSAA survive inside a composer chain in r160?

Only through `renderTarget.samples`. `antialias: true` configures the default framebuffer and is ignored for render targets; `WebGLRenderTarget` defaults to `samples: 0`. In WebGL2 (the only backend in r160) a multisampled target resolves into its texture when it is unbound, so it works, but:

- MSAA only helps the pass that rasterizes geometry (`RenderPass`). Every later pass is a full-screen quad: it gains nothing and still pays a resolve.
- Both composer targets get used, so set `samples` on both, or hand the composer your own target in the constructor.
- Depth and colour memory both multiply by the sample count.
- `MaskPass` needs `stencil: true` on the renderer context; **[r163+]** the stencil context attribute defaults to `false`.

For this scene MSAA 4x is the right call: thin geometry edges (masts, gate bars, arches) are exactly what post-AA handles worst.

### 7.3 Cut order when the frame budget goes

Cut in this order. Each row is what to cut, the fallback, and what it saves.

| # | Cut | Fallback | Saves | What you lose |
|---|---|---|---|---|
| 1 | Bloom | Additive emissive glow cards (billboard quads, radial gradient texture, additive blending, depth-tested) or a hand-rolled single-mip bright pass at quarter res | 1.2-2.5 ms | Mip-pyramid spread. Point sources still glow, wide haze does not |
| 2 | Planar reflection | Sample `scene.environment` along the reflected ray with a Fresnel weight and a sky gradient. Or 0.25x res, updated every second frame | 3-5 ms | Reflections of the seating. The floor keeps a plausible sheen, loses its contact with the architecture |
| 3 | Geometry | Drop spectators to two LOD tiers (30 / 8 tris), halve the sand grid, collapse the arcade to two tiers of instances | 2-4 ms | Silhouette density at distance. Least visible loss of the three |
| 4 | PBR detail | Drop ORM to two channels (roughness + metalness, use SSAO instead of baked AO), halve normal map size, remove parallax | 0.5-1.5 ms and 15 MB VRAM | Crevice contact, close-up stone detail |
| 5 | Grade | Fold the LUT into `OutputPass`'s shader (one pass instead of two) | 0.2 ms | Nothing visible. Never cut the look itself |

Separate axis: MSAA 4x -> 2x -> FXAA/SMAA, in that order, 0.3-0.6 ms each step.

Order rationale: bloom is the cheapest to fake convincingly and the most expensive per unit of visible value; the planar reflection is the largest single item because it re-draws the scene; geometry cuts are invisible at distance; PBR detail is bandwidth rather than time; the grade is the cheapest thing in the chain and defines the look, so it goes last.

---

## 8. Build checklist

Work down in this order; each step is verifiable by eye before moving on.

- [ ] Set `renderer.toneMapping = ACESFilmicToneMapping`, `outputColorSpace = SRGBColorSpace`, remove any manual tone map from the custom shaders.
- [ ] Composer with two passes only: `RenderPass`, `OutputPass`. Confirm the image looks the same as before the composer. If it does not, stop and fix the color pipeline.
- [ ] Set `samples = 4` on both composer targets. Confirm edges stop crawling.
- [ ] Merge static geometry, instance the repeats. Measure `renderer.info.render.calls`, target <= 140.
- [ ] Bake vertex AO into merged geometry.
- [ ] Build the ORM textures. Set `roughness = metalness = 1.0` on every mapped material. Confirm roughness variation is visible on the travertine at 2 m.
- [ ] Set `anisotropy = 8` on sand albedo and normal.
- [ ] Set `shadowMap.autoUpdate = false` and one `needsUpdate = true` at load.
- [ ] Add the reflection target, mirror camera and loop call. Render it to the screen once as a debug blit to confirm the mirrored image is right side up and correctly clipped.
- [ ] Wire the reflection into the floor shader with Fresnel and the roughness mip. Confirm it disappears at your feet and appears toward the far edge.
- [ ] Add the layer mask; confirm spectators and particles are absent from the reflection and frame time drops.
- [ ] Add `UnrealBloomPass` with threshold 1.1. Confirm the sand does not bloom and the torches do. If the sand blooms, lower the sun intensity or the sand albedo, not the threshold.
- [ ] Set warm `bloomTintColors`.
- [ ] Author and load the LUT; add `LUTPass` last. Confirm `intensity: 0` reproduces the pre-grade frame exactly, and `1` is the intended look.
- [ ] Add vignette/grain as one more `ShaderPass` after the LUT, if wanted.
- [ ] Profile. If under budget, cut in the order in 7.3.

---

## 9. Version drift after r160

The game is on r160. Anyone reading this on a later release should check these:

| Change | Version | Effect on this spec |
|---|---|---|
| `NeutralToneMapping` added | r162 | An alternative to ACES in `OutputPass`; no chain change |
| `WebGLMultipleRenderTargets` removed, use `count` | r162 | Only if you write MRT passes |
| WebGL 1 support dropped | r163 | MSAA and 3D LUT paths can assume WebGL2 |
| Stencil context attribute defaults to `false` | r163 | `MaskPass`-based masking needs `stencil: true` |
| `Scene.environmentIntensity` added; `envMapIntensity` now only affects the material's own `envMap` | r163 | Retune environment strength |
| PBR energy conservation change, rough materials brighter | r180 | Retune exposure and roughness after upgrading |
| `PostProcessing` renamed `RenderPipeline` | r183 | WebGPU/TSL path only |
| `SSRPass`, `SSRShader`, `ReflectorForSSRPass` removed | r188 | Confirms the SSR verdict; use the hand-rolled planar path |
| `TAARenderPass` removed, `GTAOPass` / `SAOPass` / `SSAOPass` removed | r188 | Use WebGPU `GTAONode` / `SSAONode`, or `SSAARenderPass` |
| `GammaCorrectionShader` removed, use `OutputPass` or `WebGLRenderer.setEffects()` | r188 | `OutputPass` still exists and still applies tone map + sRGB |
| Multi-bounce AO: `aoMap` occlusion is weaker on bright surfaces; `aoMapIntensity` range is `[0,1]` | r188 | Re-bake or darken the AO map; do not exceed `aoMapIntensity: 1` |
| `FXAAPass` added | by r188 | Replaces the manual `FXAAShader` `ShaderPass` |
| `UnrealBloomPass`, `EffectComposer`, `OutputPass`, `LUTPass`, `RenderPass` | still present at r188 | Unchanged API for this chain |
| `WebGLRenderer.setEffects()` | r188 | A built-in alternative to a manual composer chain; requires `outputBufferType` half-float, and it warns if you include an `OutputPass` because it applies tone mapping and colour space itself |

---

## Sources

r160 source, read directly:

- `WebGLRenderer.js` (tone mapping and colour space only to screen): https://github.com/mrdoob/three.js/blob/r160/src/renderers/WebGLRenderer.js
- `EffectComposer.js` (two half-float targets, no MSAA): https://github.com/mrdoob/three.js/blob/r160/examples/jsm/postprocessing/EffectComposer.js
- `UnrealBloomPass.js` (5 mips, half-res base, `bloomFactors`, `bloomTintColors`, `smoothWidth`): https://github.com/mrdoob/three.js/blob/r160/examples/jsm/postprocessing/UnrealBloomPass.js
- `OutputPass.js` and `OutputShader.js` (tone map list, sRGB encode, `toneMappingExposure`): https://github.com/mrdoob/three.js/blob/r160/examples/jsm/postprocessing/OutputPass.js
- `LUTPass.js` (3D texture path, `intensity`, `lutSize`): https://github.com/mrdoob/three.js/blob/r160/examples/jsm/postprocessing/LUTPass.js
- `Reflector.js` (512 default, `samples: 4`, half-float, nested render, oblique clip): https://github.com/mrdoob/three.js/blob/r160/examples/jsm/objects/Reflector.js
- `SSRPass.js` (four internal targets, screen-diagonal step count): https://github.com/mrdoob/three.js/blob/r160/examples/jsm/postprocessing/SSRPass.js
- Shader chunks, ORM channel convention: https://github.com/mrdoob/three.js/blob/r160/src/renderers/shaders/ShaderChunk/roughnessmap_fragment.glsl.js , https://github.com/mrdoob/three.js/blob/r160/src/renderers/shaders/ShaderChunk/metalnessmap_fragment.glsl.js , https://github.com/mrdoob/three.js/blob/r160/src/renderers/shaders/ShaderChunk/aomap_fragment.glsl.js
- `RenderTarget.js` (`samples: 0` default): https://github.com/mrdoob/three.js/blob/r160/src/core/RenderTarget.js
- `constants.js` (tone mapping enum: AgX is 6, Neutral absent in r160): https://github.com/mrdoob/three.js/blob/r160/src/constants.js

Official examples, order of passes:

- 3D LUT example, `RenderPass` -> `OutputPass` -> `LUTPass`: https://threejs.org/examples/#webgl_postprocessing_3dlut
- Unreal bloom example, `RenderPass` -> `UnrealBloomPass` -> `OutputPass`: https://threejs.org/examples/#webgl_postprocessing_unreal_bloom
- SMAA example, `RenderPass` -> `SMAAPass` -> `OutputPass`: https://threejs.org/examples/#webgl_postprocessing_smaa
- Selective bloom example (layer-based): https://threejs.org/examples/#webgl_postprocessing_unreal_bloom_selective

Docs and specification:

- `MeshStandardMaterial` (roughnessMap green, metalnessMap blue, aoMap red, uv channel): https://threejs.org/docs/#api/en/materials/MeshStandardMaterial
- `WebGLRenderer` (`antialias`, `toneMapping`, `shadowMap.autoUpdate`): https://threejs.org/docs/#api/en/renderers/WebGLRenderer
- `UnrealBloomPass` docs: https://threejs.org/docs/#examples/en/postprocessing/UnrealBloomPass
- `OutputPass` docs: https://threejs.org/docs/#examples/en/postprocessing/OutputPass
- `LUTPass` docs: https://threejs.org/docs/#examples/en/postprocessing/LUTPass
- `Reflector` docs: https://threejs.org/docs/#examples/en/objects/Reflector
- glTF 2.0 metallic-roughness (G roughness, B metalness, occlusion in R): https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#metallic-roughness-material
- three.js migration guide (every version delta cited in section 9): https://github.com/mrdoob/three.js/wiki/Migration-Guide
