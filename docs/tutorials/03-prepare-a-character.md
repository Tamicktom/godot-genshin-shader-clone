# Tutorial 3 — Prepare Any 3D Character for the Shader

This guide covers how to take **any 3D character model** (GLB, glTF, or FBX) and configure its meshes, `CharacterLook` slots, head axes, optional data maps, and Godot `.import` settings so it renders cleanly with the Genshin-like shader.

Before starting, make sure the shader stack is installed in your project ([Tutorial 2](02-integrate-into-your-project.md)).

## Step 1 — Check mesh & texture requirements

For best results, export your character from Blender (or your DCC tool) as **GLB / glTF 2.0**:

1. **UV0 on every mesh:** Required for albedo sampling, colored outlines, shadow-ramp material IDs, and face/neck maps.
2. **Opaque materials preferred:** The shader does not write `ALPHA`. Avoid semi-transparent alpha-blended hair/clothing layers; use opaque geometry or `AlphaScissor = true` on thin cutout cards only when needed.
3. **Separate key surfaces (and named textures):** Keep at least **Face**, **Hair**, **Body/Cloth**, and (optionally) **Eyes/Iris**, **Metal**, and **Weapon** distinguishable by either `MeshInstance3D` node name, albedo texture path, or imported `Material.ResourceName`. Make sure embedded glTF images have explicit names (e.g. `Face`, `Body`, `Hair`) — unnamed images are extracted by Godot as `*_Image_0.png`, which makes texture-pattern matching and bake filters harder.
4. **Clean facing direction:** Conventionally the character faces **+Z** with **+Y** up. If the face is tilted or turned in its rest pose, Step 3 handles it via `HeadAxes`.
5. **Drop duplicate sphere-map / overlay shells:** MMD/anime exports sometimes duplicate hair meshes with `*spa*` or `*sph*` overlays. Hide them via `ApplyCharacterLook.SkipNamePatterns = ["*spa*", "*sph*"]` instead of letting them z-fight with the toon pass.

## Step 2 — Create a `CharacterLook` with ordered `LookSlot`s

`ApplyCharacterLook` evaluates `CharacterLook.Slots` **from top to bottom — the first matching slot wins**. Always place more specific patterns (eyes, face, hair accessories, weapons) **above** broader ones (hair, body, cloth).

Each `LookSlot` matches when:
- `SourceMaterialName` (if non-empty) matches the surface's imported material name **exactly**, **AND**
- At least one wildcard in `NamePatterns` matches `MeshInstance3D.Name` (case-insensitive, e.g. `*face*`), **OR**
- At least one wildcard in `TexturePatterns` matches the surface albedo texture's `ResourcePath` (e.g. `*hair*`).

> **Matching purely by `SourceMaterialName`:** `LookSlot.Matches()` still requires at least one matching pattern in `NamePatterns` or `TexturePatterns`. If you want to match strictly by material name, set `NamePatterns = ["*"]` alongside `SourceMaterialName`.

Recommended slot order for a typical anime character:

| Order | `SlotName` | Match examples | `Preset` | Key flags |
| ---: | --- | --- | --- | --- |
| 1 | `Iris` *(if separate)* | `*iris*`, `*eye*` | `iris.tres` | `EnableOutline = false`, `IncludeInOutlineMask = false` |
| 2 | `Face` | `*face*`, `*head*` | `face.tres` | `DoubleSided = true`, `EnableOutline = true`, `OutlineWidth = 0.9`, `OutlineDepthBias = -0.012`, `IncludeInOutlineMask = false` |
| 3 | `Weapon` *(if any)* | `*sword*`, `*weapon*` | `weapon.tres` | `DoubleSided = true`, `EnableOutline = false` |
| 4 | `Metal` | `*metal*`, `*gold*`, `*acc*` | `metal.tres` | `EnableOutline = true`, `RampRow = 4` |
| 5 | `Hair` | `*hair*` | `hair.tres` | `DoubleSided = true`, `EnableOutline = true` |
| 6 | `Body` / `Cloth` | `*body*`, `*cloth*`, `*dress*` | `cloth.tres` | `DoubleSided = true` (skirts/sleeves), `EnableOutline = true` |
| — | *Fallback* | *(unmatched surfaces)* | `cloth.tres` | `FallbackEnableOutline = true` |

> **Why `Face` sets `IncludeInOutlineMask = false` and `OutlineDepthBias = -0.012`:** Excluding the face from the compositor mask prevents unwanted dark depth-Sobel lines across the nose, lips, and eyelids, while the negative hull depth bias pushes the face outline behind bangs so only the jaw and cheek silhouette appears.

Attach `scripts/ApplyCharacterLook.cs` to your character root, set `Look`, set `LogSlotResolution = true`, and run the scene once. Inspect the console log to confirm every mesh resolved to the intended slot (no face or iris accidentally falling through to `Fallback` or `Hair`).

## Step 3 — Configure `HeadAxes` (for facial shadow maps)

The shader computes the horizontal light angle on the face from two unit vectors:
- `head_forward` = world `+Z` of the head frame (pointing straight out of the nose)
- `head_right` = world `+X` of the head frame (pointing toward the character's right/left consistently with the face map)

Two ways to supply the head frame on `ApplyCharacterLook`:
1. **Static pose or fixed root:** Add a child `Marker3D` named **`HeadAxes`** under the character root (this is `ApplyCharacterLook.HeadNodePath`'s default value `"HeadAxes"`). Orient `+Z` out of the face and `+Y` up. *(If you bake a face shadow map in Step 5, `bake_face_map.gd` prints a `Transform3D(..., <origin>)` basis for `.tscn` files — replace `<origin>` with numeric coordinates such as `0, 0, 0` when pasting into a `.tscn`, or copy the corresponding rotation in the Inspector.)*
2. **Skinned/animated character:** Point `HeadNodePath` at the character's `Skeleton3D` and set `HeadBoneName` to the head bone name (for example `"Head"` or `"頭"`).

## Step 4 — Add a shadow ramp & per-pixel material IDs

### Shadow ramp (`ShadowRampTex`)
Without `ShadowRampTex`, presets use their flat `ShadowColor` and **metal matcap is disabled** (because metal IDs come from the ramp table).

Format for `ShadowRampTex`:
- **256 × 32 PNG** (8 horizontal rows × 4 px tall).
- Row `0` (top, Y = 0..3) = skin; Row `1` = hair; Row `2` = light cloth; Row `3` = dark cloth; Row `4` = metal/gold; Row `5` = red/accent; Row `6` = neutral; Row `7` (bottom, Y = 28..31) = face.
- Left (`U = 0`) = deep shadow color; right (`U = 1`) = terminator edge (warmer/more saturated in the last ~15%).
- Assign it to `CharacterLook.ShadowRampTex`, set `RampRowCount = 8`, and set `MetalMaterialId = 4` (with `MetalMatcapTex = res://materials/textures/metal_matcap.png`).

You can generate starter ramps with no models required using `tools/generate_shadow_ramps.py` from this repository as a template, or paint a 256×32 PNG in any image editor.

### Per-pixel material ID map (`MaterialIdTex`, optional)
If one texture atlas mixes skin, cloth, and gold trim on the same mesh, create a **Material ID map** matching that atlas's UV layout:
- Paint the **red channel** with `R = id * 32` in 8-bit (`0`, `32`, `64`, `96`, `128`, `160`, `192`, `224` for IDs `0..7`).
- Bind it on the corresponding `LookSlot.MaterialIdTex`.
- Any pixel with `id == MetalMaterialId` (`4`, i.e. `R = 128`) automatically gets the metallic matcap + stepped highlight!

## Step 5 — Bake facial shadow & neck continuity maps (optional)

If your character has a dedicated face mesh and adjoining body/neck mesh, copy `tools/godot/bake_face_map.gd`, `tools/godot/bake_face_neck_blend.gd`, and `tools/godot/posed_mesh.gd` into your project's `tools/godot/` folder.

First, **import your character GLB** (`"$GODOT" --headless --path . --import` or open the project in the editor) so `load("res://characters/my_char.glb")` works and Godot extracts its named textures (for example `my_char_Face.png`, `my_char_Body.png`).

### 5a. Face shadow map (`FaceShadowTex`)
```bash
timeout -s INT 60 "$GODOT" --path . --headless -s res://tools/godot/bake_face_map.gd -- \
    model=res://characters/my_char.glb tex=Face out=res://looks/my_char_face_shadow.png blend=0.75
```
- `tex=` is a **case-sensitive** substring matching the imported face albedo texture path (`albedo_texture.resource_path`, e.g. `Face` for `my_char_Face.png`).
- The script outputs:
  - The baked greyscale SDF texture (`out=`) — assign to the Face slot's `FaceShadowTex`.
  - `mirror axis ≈ ...` — assign to the Face slot's `FaceMirrorAxis` (typically `0.5`).
  - `HeadAxes basis (root space) = Transform3D(..., <origin>)` — paste into your `HeadAxes` `Marker3D`'s `transform =` line in the `.tscn` (replacing `<origin>` with `0, 0, 0`), or match the orientation in the Inspector.
- **Non-planar UV wraps:** By default `bake_face_map.gd` estimates the head frame from front-projected face UVs. On a full 360° spherical head unwrap, back-of-head UVs can skew the estimated basis; pass `frame=root` (or explicit `forward=0,0,1 up=0,1,0`) to force the model root's frame instead.

### 5b. Neck continuity map (`FaceNeckBlendTex`)
If the jaw seam shows a lighting jump between the face (SDF) and the neck on the body mesh (wrapped `N·L`), bake a neck projection map:

```bash
timeout -s INT 60 "$GODOT" --path . --headless -s res://tools/godot/bake_face_neck_blend.gd -- \
    model=res://characters/my_char.glb face=Face body=Body \
    out=res://looks/my_char_neck_blend.png width=0.06 tolerance=0.002
```
- `face=` and `body=` are **case-sensitive** substrings matching the imported albedo texture paths.
- **Mesh boundary requirement:** The face mesh must have an open jaw/neck boundary loop whose vertices meet the body mesh within `tolerance` (a completely closed head sphere has no open boundary edges), and the face UVs are folded around mirror axis `0.5`.
- `width` and `tolerance` are in the **imported model root's local units** (for a 1:1 meter-scale GLB, `width=0.06` = 6 cm band below the jaw; scale accordingly if your model root is scaled `0.1` or `10.0`).
- Bind **both** `FaceShadowTex` and `FaceNeckBlendTex` on the **Body** slot (ensure neck skin pixels have material ID `0`).

### 5c. Hair highlights & emission masks (optional)
- **Hair highlights (`HairHighlightTex`):** Greyscale PNG in hair UV space (white = highlight streak, black = none). Bind on the `Hair` slot.
- **Emission (`EmissionSource` + `EmissionMaskTex`):**
  - If your diffuse texture's alpha channel already stores the glow mask, set `EmissionSource = AlbedoAlpha` (and disable `fix_alpha_border` in that diffuse texture's `.import`!).
  - Otherwise paint a greyscale mask PNG (white = glowing gem/ornament), set `EmissionSource = MaskTexture`, bind `EmissionMaskTex`, and set `EmissionStrength = 2.5`–`3.0`.

## Step 6 — Mandatory `.import` settings for data maps

**This is the most common source of broken shading.** Godot compresses textures to VRAM lossy formats and generates mipmaps by default, which corrupts discrete material IDs, shadow ramps, face SDFs, and neck UV projections!

For **every** data texture (`ShadowRampTex`, `MaterialIdTex`, `FaceShadowTex`, `FaceNeckBlendTex`, `HairHighlightTex`, `EmissionMaskTex`), set these values in the Godot **Import** dock (or edit the generated `.png.import` file):

| Import setting | Required value | Why |
| --- | --- | --- |
| `compress/mode` | **`0` (Lossless)** | Lossy BC7/S3TC shifts `R = id * 32` values into wrong ramp rows and introduces artifacts in face SDFs |
| `mipmaps/generate` | **`false`** | Mipmaps blend neighboring material IDs across UV island seams (e.g. skin + metal → cloth!) |
| `detect_3d/compress_to` | **`0` (Disabled)** | Prevents Godot from silently switching the texture back to VRAM Compressed when used in 3D |
| `process/fix_alpha_border` | **`false`** | Keeps alpha intact when alpha carries emission or lighting data |

> **CLI workflow for newly created/baked PNGs:** Godot only creates `.png.import` files after scanning the project once (defaulting to `detect_3d/compress_to=1` and `process/fix_alpha_border=true`). Run `"$GODOT" --headless --path . --import` once to generate the `.png.import` files, update the four settings above, and run `"$GODOT" --headless --path . --import` a second time to apply them.

## Step 7 — Verify & troubleshoot with `debug_view`

When inspecting your character, temporarily set the `debug_view` shader parameter on the runtime `ShaderMaterial` surface override (via a small test script calling `mat.SetShaderParameter("debug_view", 10)` or via the Godot **Remote** scene tree Inspector while running) to verify each signal independently:

| Symptom | Check `debug_view` | Fix |
| --- | --- | --- |
| Wrong preset on a mesh (e.g., face looks metallic or hair has no outline) | `7` (slot ID palette) + `LogSlotResolution = true` | Reorder `Slots` (more specific first) or tighten `NamePatterns` / `TexturePatterns` / `SourceMaterialName` |
| Gold trim stays matte or skin looks metallic | `10` (material ID palette) & `11` (metal mask × matcap) | Verify `ShadowRampTex` is bound, `MetalMatcapTex` is bound, `MetalMaterialId = 4`, and `MaterialIdTex` is imported **Lossless + no mipmaps** |
| Face shadow flips to the wrong side when rotating the sun | `5` (face map) & `6` (face angular threshold) | Check `HeadAxes` `+Z`/`+X` orientation, or toggle `FaceForwardFlip` / `FaceSwapSides` on the Face `LookSlot` |
| Harsh shadow seam at the jaw/neck | `12` (neck blend weight) & `10` (material ID) | Ensure neck pixels are ID `0` (skin), `FaceNeckBlendTex` is Lossless + no mipmaps, and `FaceShadowTex` is bound on the Body slot too |
| Outlines tear apart at sharp edges | Compare `SmoothOutlineNormals = true` vs `false` on `CharacterLook` | Keep `SmoothOutlineNormals = true` so `OutlineNormalBaker` populates `CUSTOM0` |
| Dark outline blotches on the face | Inspect Face `LookSlot` | Set `IncludeInOutlineMask = false`, `OutlineDepthBias = -0.012`, `OutlineWidth = 0.8–1.0` |
| Colors look washed out or bloom covers the whole character | Check `WorldEnvironment` & `Sun` | Use `Tonemap = Linear (0)`, `Glow HDR Threshold = 1.0`, `Sun.light_energy = 0.45` |

## Further reading

- [Tutorial 1 — How the Shader Works](01-how-the-shader-works.md)
- [Tutorial 2 — Integrate the Shader Into Your Own Project](02-integrate-into-your-project.md)
- [Lookdev & Shader Reference](../lookdev-reference.md)
