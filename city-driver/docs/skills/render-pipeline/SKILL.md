---
name: render-pipeline
description: "Ordered three.js WebGL post-processing chain: PBR material packing, planar reflections, bloom, tone mapping, colour grading, antialiasing, and the pass order that keeps them from fighting. Use when adding or debugging reflections, glow, a grade, or when a post-processed frame looks washed out, fogged, aliased or double-graded. Written against three.js r160; later-version deltas are marked inline."
applies-to: "three.js r160 baseline, WebGL2, EffectComposer from three/addons/postprocessing"
---

# Render pipeline

## When to use

Load this when a scene needs any of: PBR material maps beyond albedo and normal, reflections on a flat surface, emissive bloom, a colour grade, or antialiasing inside a composer chain. Also load it when a frame is wrong and you suspect the post chain: washed highlights, everything glowing, jagged edges that vanish without the composer, colours that look double-graded.

## Invariants (r160)

These four facts force the ordering in the next section. Check them before restructuring anything.

1. **Tone mapping applies only when rendering to the screen.** In `WebGLRenderer`, the material's `toneMapping` parameter is forced to `NoToneMapping` when the render target is not `null`. A composer chain therefore renders **linear HDR** into half-float buffers and nothing tone maps until `OutputPass`.
2. **Render-target output colour space is linear.** The final pass must encode sRGB itself, which `OutputPass` does.
3. **`EffectComposer` builds two `HalfFloatType` RGBA targets with `samples: 0`.** The renderer's `antialias: true` is a default-framebuffer setting and does nothing for render targets.
4. **ORM convention is fixed by the shader chunks:** `roughnessMap.g`, `metalnessMap.b`, `aoMap.r`. Material scalars multiply the maps, so `material.roughness = 1.0` and `material.metalness = 1.0` whenever those maps exist.

## The chain

```
frame
 |
 +-- planar reflection            scene render into its own RT, before the composer
 |                                (materials sample it while drawing, so it cannot be a post pass)
 |
 +-- EffectComposer.render()
       RenderPass          -> linear HDR, RGBA16F, samples: 4 when using MSAA
       UnrealBloomPass     -> linear HDR, threshold above the sunlit albedo
       OutputPass          -> tone map + sRGB encode. Exactly one of these in the chain.
       LUTPass             -> display-referred grade, renders to screen
       [SMAAPass | FXAAPass]  -> only when not using MSAA, after the grade
```

```js
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { LUTPass } from 'three/addons/postprocessing/LUTPass.js';

renderer.toneMapping = THREE.ACESFilmicToneMapping;   // read by OutputPass; not applied per material in a chain
renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const composer = new EffectComposer(renderer);        // 2 x RGBA16F, samples 0
composer.renderTarget1.samples = 4;                   // MSAA, geometry pass only
composer.renderTarget2.samples = 4;
composer.setSize(innerWidth, innerHeight);            // respects devicePixelRatio

composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.45, 0.35, 1.1));
composer.addPass(new OutputPass());
composer.addPass(new LUTPass({ lut: lut3d, intensity: 1.0 }));

renderer.setAnimationLoop(() => {
  renderPlanarReflection();   // scene render, before the composer
  composer.render();
});
```

Rules that follow from the invariants:

- **One tone map.** Only `OutputPass`. Any manual ACES/Reinhard/`pow(1/2.2)` in a custom shader is a second one.
- **Bloom before `OutputPass`.** The threshold then reads radiance, where an emissive at 12 and sunlit albedo at 0.7 are 17x apart.
- **Grade after `OutputPass`.** A 3D LUT's domain is 0-1; before tone mapping the buffer is unbounded and the LUT clips every highlight.
- **Reflection before `RenderPass`.** It is a scene render feeding a material uniform, not a post pass.
- **AA is either MSAA on the composer targets or a pass after the grade**, never both.
- Set `samples` before the first `composer.render()`; framebuffers build lazily.
- A custom `Pass` must set `needsSwap` to match where it wrote. `RenderPass` writes `readBuffer` with `needsSwap = false`; `UnrealBloomPass` writes `writeBuffer` with `needsSwap = true`.
- Call `composer.setSize(w, h)` on resize; pass the canvas size to `UnrealBloomPass`, which halves it internally.

## Stage settings

### Geometry and MSAA

- `renderTarget.samples = 4` on both composer targets (WebGL2 resolves on unbind). MSAA only benefits the pass that rasterizes geometry; every later pass is a full-screen quad and pays a resolve for nothing.
- `antialias: true` on the renderer does not reach render targets.
- **[r163+]** the `stencil` context attribute defaults to `false`; set `stencil: true` if you use `MaskPass`.
- Static sun: `renderer.shadowMap.autoUpdate = false` and one `needsUpdate = true` at load. Otherwise every shadow map is a third full scene pass.
- Budget draw calls before triangles. `renderer.info.render.calls` under ~150 for a large scene.

### PBR materials

Three textures per material, all on UV channel 0:

1. Albedo, `SRGBColorSpace`.
2. Normal, `NoColorSpace`.
3. ORM, `NoColorSpace`, one `Texture` instance assigned to `aoMap`, `roughnessMap` and `metalnessMap` (one upload, three samplers).

```js
const orm = loader.load('surface_orm.png');
orm.colorSpace = THREE.NoColorSpace;
orm.wrapS = orm.wrapT = THREE.RepeatWrapping;
orm.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());

const mat = new THREE.MeshStandardMaterial({
  map: albedo, normalMap: normal,
  aoMap: orm, roughnessMap: orm, metalnessMap: orm,
  roughness: 1.0, metalness: 1.0,     // multiplied by the map, so 1.0
  aoMapIntensity: 1.0,
  normalScale: new THREE.Vector2(1.0, 1.0),
  envMapIntensity: 0.8,
  dithering: true,                    // kills 8-bit banding in large gradients
});
```

Starting values, art-direct from here. Metalness is 0 or 1 for dielectrics and metals, never between, except for genuine blends like dirt on metal.

| Surface | metalness | roughness base | map range | normalScale |
|---|---|---|---|---|
| Honed travertine / limestone | 0 | 0.65 | 0.55 - 0.75 (pitting to 0.90) | 1.0 |
| Foot-polished stone | 0 | 0.42 | 0.32 - 0.50 | 0.9 |
| Dry sand / fine gravel | 0 | 0.92 | 0.86 - 0.96 | 0.5 |
| Damp sand | 0 | 0.55 | 0.45 - 0.65 (albedo x0.65) | 0.6 |
| Worn timber | 0 | 0.55 | 0.42 - 0.68 | 0.8 |
| Bronze | 1.0 | 0.42 | 0.30 - 0.55 | 0.7 |
| Weathered iron | 1.0 | 0.65 | 0.55 - 0.80 | 0.8 |

- `anisotropy = 8` on any large ground plane's albedo and normal, or it dissolves at grazing angles.
- `aoMap` attenuates indirect light only. It does not darken sunlit crevices; that is the shadow map's job.
- `aoMap` reads `texture.channel`, default 0 in r160. If the bake lives in UV1, set `channel = 1` on a separate instance.
- Sand and other low-F0 dielectrics: `MeshPhysicalMaterial` with `ior: 1.45` or `specularIntensity: 0.6` instead of the default F0 of 0.04.
- **[r188+]** multi-bounce AO weakens `aoMap` occlusion on bright surfaces and `aoMapIntensity` is clamped to `[0, 1]`; re-bake or darken the map rather than raising the scalar.

### Planar reflection

Hand-roll it. `Reflector` from `three/addons/objects/Reflector.js` replaces the surface material with its own `ShaderMaterial`, so you lose roughness, normal, AO and any custom shader; it also renders the whole scene at 512x512 inside `onBeforeRender` with no layer control.

```js
const REFLECT_LAYER = 1;
const floorY = 0;                                  // real world height of the plane

const reflectRT = new THREE.WebGLRenderTarget(960, 540, {
  type: THREE.HalfFloatType,
  depthBuffer: true,
});
reflectRT.texture.generateMipmaps = true;
reflectRT.texture.minFilter = THREE.LinearMipmapLinearFilter;   // free roughness blur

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
  mirrorCam.far = camera.far;          // must cover twice the scene height above the camera
  mirrorCam.updateProjectionMatrix();
  mirrorCam.updateMatrixWorld();

  const prevBg = scene.background, prevAuto = renderer.shadowMap.autoUpdate;
  const prevTarget = renderer.getRenderTarget();

  floorMesh.visible = false;           // no self-feedback
  scene.background = null;             // add sky in the shader instead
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

- A mirrored camera built with `lookAt` on reflected position, target and up stays right-handed, so face culling is correct. Do not flip `side` or scale the scene by -1.
- The target holds linear HDR (invariant 1), so the reflection is added before tone mapping, like any other radiance term.
- Floor shader lookup, screen-space projected:

```glsl
vec4 clip = projectionMatrix * viewMatrix * vec4(vWorldPos, 1.0);
vec2 ruv = clip.xy / clip.w * 0.5 + 0.5;
ruv += normalWorld.xz * 0.015;                          // ripple

float NdotV = saturate(dot(N, V));
float fresnel = 0.02 + 0.98 * pow(1.0 - NdotV, 5.0);
vec3 refl = textureLod(tReflect, ruv, roughness * 4.0).rgb;   // GLSL1: texture2D(..., bias)

totalSpecular += refl * uReflectStrength * fresnel * gate;    // add, do not mix
```

- `gate` comes from the surface itself: `smoothstep(0.85, 0.25, roughness) * wetMask`. Polished and wet reflect, dry does not, from one channel.
- Resolution: 0.5x canvas (960x540 at 1080p, 4.1 MB RGBA16F) is the default. 0.25x only when the plane is rough everywhere. Never full res.
- Masking, all three: layer mask on the mirror camera (exclude particles, characters, anything above the reflection's useful band), hide the floor, and clip below the plane (`new THREE.Plane(new THREE.Vector3(0,1,0), -0.02)` for the pass, or keep undercrofts off the reflection layer).
- Sky: set `scene.background = null` for the pass and add the sky in the shader from the environment map along the reflected ray. Cheaper than drawing a sky dome, and it avoids exposing the sky twice.
- Cost: a second scene render. Fill is cheap at half res; draw calls and vertices are not. Expect +35 to +50% frame time on a large scene.
- Screen-space reflections are the wrong trade on a large rough plane: they need extra beauty/depth/normal targets, cannot reflect off-screen content (which is most of what a ground plane reflects), and are noisy. **[r188+]** `SSRPass` was removed from the repo entirely.

### Bloom

`UnrealBloomPass` with half-res bright pass, 5 mips, 9-tap separable blur, composite weights `[1.0, 0.8, 0.6, 0.4, 0.2]`, additive blend over the input.

| Setting | Value | Note |
|---|---|---|
| `threshold` | 1.1 (0.9 - 1.4) | Hard cut on linear luminance, `smoothWidth` is fixed at 0.01. Above the sunlit albedo, below the emissives |
| `strength` | 0.45 (0.3 - 0.6) | Above 0.7 point sources become headlights |
| `radius` | 0.35 (0.2 - 0.45 point sources, 0.7 - 0.9 haze) | Lerps each mip weight toward its mirror: low is tight, high is wide |
| `bloomTintColors` | warm, per mip | Cheapest fix for grey digital glow |

```js
bloom.bloomTintColors = [
  new THREE.Vector3(1.0, 0.72, 0.42), new THREE.Vector3(1.0, 0.74, 0.45),
  new THREE.Vector3(1.0, 0.76, 0.48), new THREE.Vector3(1.0, 0.78, 0.52),
  new THREE.Vector3(1.0, 0.80, 0.55),
];
```

- Separate bright surfaces from emitters by intensity, not by threshold. Emissive 8-25 against a sunlit albedo of 0.5-0.9 linear separates cleanly at 1.1.
- `toneMappingExposure` does not help here: it is applied inside the tone-mapping shader, downstream of the buffer the threshold reads. To lower the sunlit value, lower light intensity or albedo.
- Selective bloom by layer (black override material on non-emitters, second scene render) only if the above fails. It costs a full extra scene pass.
- Cost at 1080p: ~4.5M fragments, ~13M texture fetches, 11 draw calls. Estimate 1.2-2.5 ms mid discrete, 3-6 ms integrated.
- Quarter-res single-mip hand-rolled alternative: bright pass + 2 blurs at 480x270, ~0.4-0.8 ms, one glow scale, no pyramid.

### Tone map and encode

`OutputPass` only. It reads `renderer.toneMapping`, `renderer.toneMappingExposure` and `renderer.outputColorSpace` and rebuilds its defines when they change, so configuring the renderer is the whole API.

- Tone mapping list in r160: Linear, Reinhard, Cineon, ACES Filmic, AgX. **[r162+]** Neutral (`NeutralToneMapping`) is also supported. **[r188+]** `CustomToneMapping` is supported too.
- Never place `OutputPass` anywhere but second-to-last, and never twice.
- `renderer.toneMapping` must still be set: `OutputPass` reads it as configuration even though the renderer will not apply it to render targets.

### Colour grade

3D LUT for the look, one small shader pass after it for vignette and grain.

- 32^3 RGBA8 is 131 KB. 33^3 is the `.cube` convention; `LUTPass` reads the size from the texture.
- Load `.cube` with `LUT3dlLoader` or a 1024x32 PNG strip with `LUTImageLoader`; both give a `Data3DTexture` at `.texture3D`.
- `LUTPass` uses one 3D texture fetch. `intensity: 0` must reproduce the ungraded frame exactly; verify that before tuning.
- Author the LUT in the same domain it runs in. Running after `OutputPass` means authoring on sRGB input. Grading in linear means moving the pass before `OutputPass`, where the LUT clips HDR.
- A shader grade is a fine substitute: ASC CDL (`pow(c * slope + offset, power)`), saturation around luma, a three-way split tone, ~0.15-0.25 ms at 1080p.

### Antialiasing

- MSAA 4x on the composer targets: best for thin geometry, order-independent relative to the grade.
- `SMAAPass` / `FXAAPass`: last pass, after the grade, so edge detection sees final luma. In r160 the official SMAA example puts `SMAAPass` before `OutputPass`, which detects edges on linear HDR; that works but is less perceptually even.
- **[r188+]** there is a dedicated `FXAAPass` (no constructor args). In r160 use `ShaderPass` with `FXAAShader`.

## Version notes

Baseline r160. Check these when the project is on a later release.

| Change | Version | Action |
|---|---|---|
| `NeutralToneMapping` added | r162 | Optional alternative to ACES in `OutputPass` |
| `WebGLMultipleRenderTargets` removed, use `count` | r162 | Only affects MRT passes |
| WebGL 1 dropped | r163 | MSAA and 3D LUT paths can assume WebGL2 |
| `stencil` context attribute defaults to `false` | r163 | `MaskPass` needs `stencil: true` |
| `Scene.environmentIntensity` added; `envMapIntensity` only affects a material's own `envMap` | r163 | Retune environment strength |
| Rough materials brighter (energy conservation) | r180 | Retune exposure and roughness after upgrading |
| `PostProcessing` renamed `RenderPipeline` | r183 | WebGPU/TSL path only |
| `SSRPass`, `SSRShader`, `ReflectorForSSRPass` removed | r188 | Confirms the planar-reflection recommendation |
| `TAARenderPass` removed; `GTAOPass`, `SAOPass`, `SSAOPass` removed | r188 | Use `SSAARenderPass`, or WebGPU `GTAONode` / `SSAONode` |
| `GammaCorrectionShader` removed | r188 | Use `OutputPass` or `WebGLRenderer.setEffects()` |
| Multi-bounce AO weakens `aoMap`; `aoMapIntensity` clamped to `[0,1]` | r188 | Re-bake or darken the AO map |
| `FXAAPass` added | by r188 | Replaces the manual `FXAAShader` pass |
| `WebGLRenderer.setEffects()` | r188 | Built-in alternative to a manual chain; requires `outputBufferType` half-float and warns if you include an `OutputPass`, because it tone maps and encodes itself |
| `EffectComposer`, `RenderPass`, `UnrealBloomPass`, `OutputPass`, `LUTPass` | still present at r188 | Same API for this chain |

## Failure modes

| What you see on screen | Cause | Fix |
|---|---|---|
| Frame milky, low contrast, whites stuck near 0.85, colours flat | Tone mapping applied twice: `OutputPass` plus a manual ACES in a later shader, or two `OutputPass` passes | Exactly one tone map, in `OutputPass` |
| Frame dark, shadows crushed, highlights clipped to flat white, colours look raw | No `OutputPass`: linear values written straight to an sRGB canvas | `OutputPass` as second-to-last pass |
| Everything glows, image looks fogged, bright ground and sky bloom | Bloom after tone mapping, or `threshold` below the sunlit albedo | Bloom before `OutputPass`; threshold 1.1 |
| Glow is grey and digital, no colour | Default white `bloomTintColors` | Set a warm per-mip tint |
| Glow flickers or pulses as the camera moves | `threshold` sitting on the scene's average luminance, so pixels cross it constantly | Raise threshold, raise emissive intensity |
| Rectangular halo, or a whole region glows evenly | Bloom reading an 8-bit target: values above 1 clip, the bright pass floods | `HalfFloatType` composer targets |
| Hard square edge at the screen border of the glow | Bright pass sampling outside the target, or the pass still sized for the old canvas after a resize | Clamp sampling, call `composer.setSize` and recreate the pass size on resize |
| Edges jagged inside the chain, clean without it | `samples: 0` on the composer targets; `antialias: true` does not reach render targets | `samples = 4`, or an AA pass after the grade |
| Edges shimmer, thin geometry drops out at distance | AA pass running on linear HDR, or AA not the last pass | AA after the grade |
| Sky and shadow gradients posterize into bands | LUT before tone mapping (0-1 clamp), or 8-bit intermediate targets | LUT after `OutputPass`; keep targets half-float |
| Colours double-saturated and contrasty, sky looks wrong | LUT authored for linear but run on sRGB, or the reverse | Author and run in the same domain |
| Grade has no effect in the highlights | `intensity` low, or the LUT exported without the tone curve | `intensity: 1.0`, re-export |
| Reflection detached from the wall base, floating a few cm | Mirror plane not at the plane's real world height | Use the actual surface y, not an assumed 0 |
| Geometry from below the plane appears in the reflection | No plane clip, or below-ground geometry on the reflection layer | Clip plane at plane y minus 0.02, or a layer mask |
| Doubled image, or the plane reflecting itself | Plane not hidden during the reflection pass | `planeMesh.visible = false` |
| Reflection smears or lags when turning | Target updated every N frames without reprojection | Update every frame, or accept it only on a rough plane |
| Reflection looks like a photo pasted on the surface | No Fresnel, no roughness mip, no gate | `fresnel * gate`, `textureLod` by roughness, add as specular |
| Frame time roughly doubles when the plane is on screen | Reflection at full res, with shadows and the full layer set | Half res, layer mask, `shadowMap.autoUpdate = false` |
| Image shifts or darkens when a custom pass is toggled | Wrong `needsSwap` on that pass | Match `needsSwap` to where the pass wrote |
| Whole scene one stop darker after adding the composer | `renderer.toneMapping` left on, plus a manual `pow(1/2.2)` that used to be needed | Remove the manual encode, keep `OutputPass` |

## Checklist

- [ ] `toneMapping = ACESFilmicToneMapping`, `outputColorSpace = SRGBColorSpace`, no manual tone map anywhere in custom shaders.
- [ ] Composer with two passes only, `RenderPass` + `OutputPass`. Frame must match the pre-composer look. Fix the colour pipeline here before adding anything.
- [ ] `samples = 4` on both composer targets. Edges stop crawling.
- [ ] Merge static geometry, instance repeats. `renderer.info.render.calls` under ~150.
- [ ] Bake vertex AO into merged geometry.
- [ ] ORM textures built, `roughness = metalness = 1.0` on every mapped material. Roughness variation visible at close range.
- [ ] `anisotropy = 8` on large ground-plane albedo and normal.
- [ ] `shadowMap.autoUpdate = false`, one `needsUpdate = true` at load.
- [ ] Reflection target and mirror camera added. Blit the target to screen once to confirm the mirrored image is upright and clipped correctly.
- [ ] Reflection wired into the plane shader with Fresnel and the roughness mip. It fades out at the camera's feet and appears toward the far edge.
- [ ] Reflection layer mask on. Characters, particles and below-plane geometry absent from it; frame time drops.
- [ ] `UnrealBloomPass` at threshold 1.1. Bright ground does not bloom, emitters do. If the ground blooms, lower light intensity or albedo, not the threshold.
- [ ] Warm `bloomTintColors`.
- [ ] LUT authored and loaded, `LUTPass` last. `intensity: 0` reproduces the pre-grade frame exactly.
- [ ] Optional vignette/grain as one `ShaderPass` after the LUT.
- [ ] Profile. If over budget, cut in this order: bloom (glow cards or quarter-res single-mip), then the planar reflection (environment-map sheen instead), then geometry LOD, then PBR detail, then fold the LUT into `OutputPass`. MSAA 4x -> 2x -> FXAA/SMAA is a separate axis.
