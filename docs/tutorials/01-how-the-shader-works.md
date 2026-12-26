# Tutorial 1 — How the Shader Works

This guide explains the rendering architecture behind **Genshin-like Shader** in Godot 4.7 .NET (Forward+), why each pass exists, and how the shaders, resources, and compositor fit together.

## High-level pipeline

The look is **opt-in** and **data-driven**. Source mesh files on disk are never edited; at runtime, `ApplyCharacterLook.cs` inspects every `MeshInstance3D` under a character root, resolves the first matching `LookSlot` in a `CharacterLook` resource, and assigns a two-pass surface override plus an optional screen-space compositor mask.

```mermaid
flowchart LR
    Mesh["Imported Mesh (GLB / glTF / FBX)"] --> Baker["OutlineNormalBaker (CUSTOM0 smoothed normals)"]
    Mesh --> Apply["ApplyCharacterLook.cs"]
    Look["CharacterLook + LookSlot + ToonPreset"] --> Apply
    Apply --> Pass1["Pass 1: genshin_toon.gdshader (Opaque cel shading)"]
    Apply --> Pass2["Pass 2 (NextPass): genshin_outline.gdshader (Inverted-hull outline)"]
    Apply --> MaskLayer["Render Layer 2 (CharacterMaskLayer)"]
    MaskLayer --> MaskPass["CharacterMaskPass (Half-res SubViewport)"]
    MaskPass --> Comp["ToonOutlineCompositorEffect + toon_outline.glsl (Depth Sobel + rim + grade)"]
    Pass1 --> Comp
    Pass2 --> Comp
```

## 1. Base pass — `shaders/genshin_toon.gdshader`

### Why the shader stays strictly opaque
The base shader uses `cull_disabled` and **never writes `ALPHA`**. Assigning `ALPHA` in Godot pushes geometry into the transparent sorting queue, causing hair, sleeves, and body parts to sort through each other. Instead:
- Solid meshes set `double_sided = false`, which discards backfaces in `fragment()` (`if (!double_sided && !FRONT_FACING) discard;`).
- Thin cutouts (when explicitly needed) use `alpha_scissor` (`discard` below `alpha_scissor_threshold`), keeping opaque depth writes and MSAA intact.
- Fragment `DEPTH` is never overwritten so MSAA 4× coverage stays clean.

### Lighting & two-band cel shading
Inside `light()`:
1. **Wrapped diffuse:** `raw_ndl = dot(NORMAL, LIGHT)` is wrapped with `light_wrap` (`0.0` = Lambert, `0.5` = Half-Lambert).
2. **Soft cel terminator:** `smoothstep(shadow_threshold - shadow_smoothness, shadow_threshold + shadow_smoothness, wrapped)` produces `shade` in `[0, 1]`. Hair and cloth optionally apply 4×4 ordered Bayer dithering (`dither_strength`) strictly across the terminator band.
3. **Cast shadows:** Godot's `ATTENUATION` is remapped through `cast_shadow_softness` into the cel band instead of multiplying shadows to black.
4. **Ambient floor without washing out highlights:** Soft indirect fill is emitted in `fragment()` via `EMISSION`. With `ambient_max_blend = 1.0`, `light()` subtracts that floor from direct contribution so a single directional sun approximates `albedo * max(indirect, direct)`.

### Shadow ramps & per-pixel material IDs
Instead of one flat `shadow_color` per mesh, Genshin shades different materials on the same texture atlas (skin, hair, cloth, gold, red accents) using an 8-row **shadow ramp texture** (`ShadowRampTex`, `256 × 32`, 8 rows × 4 px):

| ID | Ramp row | Typical surface |
| ---: | --- | --- |
| 0 | Skin | Body skin, neck, legs |
| 1 | Hair | Hair strands, bangs |
| 2 | Cloth (light) | Light fabric, sleeves |
| 3 | Cloth (dark) | Dark bodice, stockings |
| 4 | Metal / gold | Armor trim, buckles, Vision frame |
| 5 | Accent | Red ribbons, tassels |
| 6 | Neutral | Weapons, neutral details |
| 7 | Face | Facial skin (warm shadow ramp) |

- If a slot has no `MaterialIdTex`, the whole surface uses `LookSlot.RampRow` (or `ToonPreset.RampRow`).
- If `MaterialIdTex` is bound, each pixel reads its row from the red channel (`id = round(R * 255 / 32)`).
- Along U (`0 → 1`), the ramp transitions from deep shadow to a slightly warmer, more saturated terminator edge (`RampShadowWidth`, `RampCastPosition`).

### Metal matcap & HDR emission
- **Metal matcap:** Pixels whose material ID equals `CharacterLook.MetalMaterialId` (default `4`) sample `MetalMatcapTex` (`materials/textures/metal_matcap.png`) with the view-space normal (`uv = n.xy * 0.5 + 0.5`, V flipped) and add a stepped Blinn highlight in the lit band.
- **Emission / bloom:** Controlled by `LookSlot.EmissionSource` (`Off`, `AlbedoAlpha`, or `MaskTexture`). Multiplying albedo by `EmissionColor * EmissionStrength` (HDR values `> 1.0`, typically `2.5–3.0`) crosses the scene's `glow_hdr_threshold = 1.0` so Visions and glowing details bloom without washing out normal surfaces.

### Facial shadow maps & face/neck continuity
Raw `N·L` on an anime face creates harsh, unflattering shadows across the nose and mouth. Instead:
- The **Face** preset disables cast self-shadows (`CastShadowStrength = 0`) and samples a single-channel directional threshold map (`FaceShadowTex`).
- `ApplyCharacterLook._Process()` uploads `head_forward` (`basis.Z`) and `head_right` (`basis.X`) from the character's `HeadAxes` marker (or head bone).
- The shader mirrors UV horizontally around `face_mirror_axis` when the sun is on the opposite side and lights pixels where `map > 2θ / π`.
- **Neck continuity (`FaceNeckBlendTex`):** On adjoining body/neck meshes, a baked data texture stores blend weight in `R` and the nearest folded facial UV in `GB`. Restricted to skin (`ID 0`), the top of the neck blends seamlessly into facial lighting and ramp row 7, then returns smoothly to normal body shading and cast shadows below.

### Hair highlights & optional scene fill
- Hair can use a painted greyscale streak mask (`HairHighlightTex`) gated by cel `shade` and suppressed at grazing angles by Fresnel (`HairHighlightFresnel`), falling back to Kajiya-Kay anisotropic specular when no mask is bound.
- Optional **Scene Lighting** fields on `ApplyCharacterLook` (`FillSky`, `FillSurface`, `FillStrength`, `SunRimStrength`) blend sky and ground bounce by world normal and add a directional sun rim.

## 2. Inverted-hull outline — `shaders/genshin_outline.gdshader`

Attached as `material.NextPass` on slots with `EnableOutline = true`:
- Uses `cull_front` and `depth_draw_never` so back-facing extruded shells never punch holes into adjacent geometry.
- **Smoothed normals (`OutlineNormalBaker.cs`):** Hard UV seams and split normals normally tear inverted hulls apart. At apply time, `OutlineNormalBaker` averages same-side vertex normals and stores the smoothed normal in vertex `CUSTOM0` (in tangent space, so it survives skeletal skinning!). Lighting keeps the original split normals.
- **Screen-space width with distance falloff:** Expands in clip XY so line thickness stays consistent across resolutions (`720p` reference) and thins gracefully with distance (`OutlineReferenceDistance / depth`, clamped to `OutlineMinScale`).
- **Colored ink:** Samples the mesh's albedo texture, darkens it (`outline_darken`), and boosts saturation (`outline_saturation`) so purple cloth gets purple ink and skin gets warm brown ink.
- **Depth bias (`outline_depth_bias`):** Positive pulls the shell slightly forward; negative (e.g. `-0.012` on faces) pushes it behind bangs and eye sockets so only the outer jaw/cheek silhouette shows.

## 3. Depth Sobel compositor — `shaders/toon_outline.glsl` + `ToonOutlineCompositorEffect.cs`

Inverted hulls handle outer silhouettes cleanly, while the Forward+ **compute compositor pass** adds crisp internal crease lines and a subtle far-side edge highlight:
- `CharacterMaskPass.cs` renders a half-resolution `SubViewport` (`MaskCamera`) culling only `MaskCullLayer` (render layer 2 by default).
- `ApplyCharacterLook` adds layer 2 to slots with `IncludeInOutlineMask = true` (faces typically set `IncludeInOutlineMask = false` so the compositor leaves internal facial features clean).
- `ToonOutlineCompositorEffect` runs `PostTransparent` (`AccessResolvedColor = true`, `AccessResolvedDepth = true`, `NeedsNormalRoughness = false` — note that enabling `NeedsNormalRoughness` breaks custom `light()` shaders in Godot!).
- The compute shader reads reverse-Z depth gradients (Sobel) gated by the character mask and adds dark crease lines plus an optional bright edge highlight on the far-depth side.

## 4. Tone mapping & lighting calibration

In `scenes/main.tscn`, the scene uses:
- **Linear tonemap (`tonemap_mode = 0`)** + `adjustment_saturation = 1.1` + `glow_hdr_threshold = 1.0`.
- **Sun energy `0.45`** paired with preset `LightIntensity = 0.7`: in Godot, `LIGHT_COLOR = color * energy * π`, so `0.45 * π * 0.7 ≈ 0.99`. Lit toon bands land right near `1.0 × albedo`, preserving vibrant painted colors while keeping everything `≤ 1.0` so only HDR emissions (`> 1.0`) bloom.

## 5. Built-in debug views (`debug_view`)

You can inspect every stage of `genshin_toon.gdshader` by setting the `debug_view` uniform on any applied material:

| `debug_view` | Signal visualized |
| ---: | --- |
| `0` | Final production color |
| `1` | Signed `N·L` (`0.5 * raw + 0.5`) |
| `2` | Wrapped `N·L` |
| `3` | Final cel `shade` |
| `4` | Cast-shadow term (`ATTENUATION`) |
| `5` | Face shadow map sample |
| `6` | Face angular threshold |
| `7` | Resolved slot ID palette |
| `8` | Shadow-ramp `U` coordinate |
| `9` | Shadow-ramp RGB color |
| `10` | Material-ID palette (ramp row `0..7`) |
| `11` | Metal mask × matcap value |
| `12` | Face/neck blend weight |

## Next steps

- [Tutorial 2 — Integrate the Shader Into Your Own Project](02-integrate-into-your-project.md)
- [Tutorial 3 — Prepare Any 3D Character for the Shader](03-prepare-a-character.md)
