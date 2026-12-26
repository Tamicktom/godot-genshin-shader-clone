# Tutorial 2 — Integrate the Shader Into Your Own Godot 4.7 .NET Project

This tutorial walks through copying the minimal shader stack into a **brand-new or existing Godot 4.7 .NET (Forward+) project** and verifying it on a test scene.

## Prerequisites

- **Godot 4.7 .NET (Mono)**
- **.NET 8 SDK** (`dotnet build` available on `PATH`)
- **Forward Plus** renderer (required for the `CompositorEffect` compute shader `toon_outline.glsl`)

> **GDScript-only projects:** The shaders (`genshin_toon.gdshader`, `genshin_outline.gdshader`) can be assigned to `ShaderMaterial` manually from GDScript or the Inspector, but the automatic `CharacterLook` slot binder, `OutlineNormalBaker`, `HeadSunProbe`, and `ToonOutlineCompositorEffect` are C# classes requiring Godot .NET.

## Step 1 — Copy the minimal required files

Copy the following files into your target project, **preserving their paths relative to `res://`** (the C# scripts load `res://shaders/genshin_toon.gdshader`, `res://shaders/genshin_outline.gdshader`, and `res://shaders/toon_outline.glsl`, and the `.tres` files reference `res://scripts/...`):

| Destination path in your project | Purpose |
| --- | --- |
| `shaders/genshin_toon.gdshader` (+ `.uid`) | Base cel-shading pass |
| `shaders/genshin_outline.gdshader` (+ `.uid`) | Inverted-hull outline pass |
| `shaders/toon_outline.glsl` (+ `.import`) | Forward+ depth-Sobel compute shader (compositor) |
| `scripts/ApplyCharacterLook.cs` (+ `.uid`) | Runtime look applicator (`Node3D`) |
| `scripts/CharacterMaskPass.cs` (+ `.uid`) | Half-res character mask `SubViewport` for compositor |
| `scripts/HeadSunProbe.cs` (+ `.uid`) | Optional scene-shadow visibility probe for character faces |
| `scripts/OutlineNormalBaker.cs` (+ `.uid`) | Writes smoothed outline normals into `CUSTOM0` |
| `scripts/ShaderParams.cs` (+ `.uid`) | `snake_case` shader uniform name constants |
| `scripts/ToonOutlineCompositorEffect.cs` (+ `.uid`) | `CompositorEffect` driving `toon_outline.glsl` |
| `scripts/resources/CharacterLook.cs` (+ `.uid`) | `CharacterLook` `[GlobalClass]` resource |
| `scripts/resources/LookSlot.cs` (+ `.uid`) | `LookSlot` `[GlobalClass]` resource |
| `scripts/resources/ToonPreset.cs` (+ `.uid`) | `ToonPreset` `[GlobalClass]` resource |
| `materials/presets/cloth.tres` | Shared cloth `ToonPreset` |
| `materials/presets/face.tres` | Shared face `ToonPreset` |
| `materials/presets/hair.tres` | Shared hair `ToonPreset` |
| `materials/presets/iris.tres` | Shared iris `ToonPreset` |
| `materials/presets/metal.tres` | Shared metal `ToonPreset` |
| `materials/presets/weapon.tres` | Shared weapon `ToonPreset` |
| `materials/textures/metal_matcap.png` (+ `.import`) | Shared procedural metal matcap texture |
| `materials/compositor/toon_outline_effect.tres` | Preconfigured `ToonOutlineCompositorEffect` resource |

You do **not** need `scenes/`, `scripts/demo/`, `scripts/outdoor/`, `scripts/RaidenStudio.cs`, `scripts/LookdevSweep.cs`, `scripts/SceneSidebar.cs`, or `assets/`.

## Step 2 — Configure `project.godot` and `.csproj`

Ensure your `project.godot` uses **Forward Plus** and **C#**, and configure rendering quality for clean cel edges and sharp shadows:

```ini
config_version=5

[application]

config/name="YourProjectName"
config/features=PackedStringArray("4.7", "C#", "Forward Plus")

[dotnet]

project/assembly_name="YourProjectName"

[rendering]

lights_and_shadows/directional_shadow/size=8192
lights_and_shadows/directional_shadow/soft_shadow_filter_quality=4
anti_aliasing/quality/msaa_3d=2
anti_aliasing/quality/screen_space_aa=1
```

Make sure your `<YourProjectName>.csproj` references `Godot.NET.Sdk/4.7.0` **and embeds `shaders/toon_outline.glsl`** (required so exported builds can load the compute shader from the assembly when raw `.glsl` files are omitted from the PCK):

```xml
<Project Sdk="Godot.NET.Sdk/4.7.0">
  <PropertyGroup>
    <TargetFramework>net8.0</TargetFramework>
    <EnableDynamicLoading>true</EnableDynamicLoading>
  </PropertyGroup>
  <ItemGroup>
    <EmbeddedResource Include="shaders/toon_outline.glsl" LogicalName="toon_outline.glsl" />
  </ItemGroup>
</Project>
```

## Step 3 — Build and import before opening scenes

Run `dotnet build` **before** importing so Godot registers `[GlobalClass]` C# resource types (`ToonPreset`, `LookSlot`, `CharacterLook`, `ToonOutlineCompositorEffect`) when parsing `.tres` files:

```bash
dotnet build
"$GODOT" --headless --path . --import
```

Verify that both commands finish with **0 errors** (no `ERROR:` lines in the Godot import output).

## Step 4 — Build a minimal lit scene

Create a 3D scene (`scenes/test_scene.tscn`) with this node hierarchy:

```text
Main (Node3D)
├── WorldEnvironment
├── Sun (DirectionalLight3D)
├── Camera3D
├── CharacterMaskPass (Node — script: res://scripts/CharacterMaskPass.cs)
└── TestCharacter (Node3D — script: res://scripts/ApplyCharacterLook.cs)
    └── MeshInstance3D (or your instanced GLB model)
```

Configure each node:

1. **`WorldEnvironment`**
   - Create an `Environment`:
     - `Background Mode`: `Sky` (or `Color`)
     - `Tonemap → Mode`: **`Linear` (`0`)** *(important: Filmic/AgX desaturate cel bands)*
     - `Adjustment → Enabled`: `true`, `Saturation`: `1.1`
     - `Glow → Enabled`: `true`, `Intensity`: `0.9`, `Blend Mode`: `Screen (1)`, `HDR Threshold`: `1.0`
   - Create a `Compositor` on `WorldEnvironment` and add `res://materials/compositor/toon_outline_effect.tres` to `Compositor Effects`.
2. **`Sun` (`DirectionalLight3D`)**
   - `Light → Energy`: **`0.45`** *(calibrated with `LightIntensity = 0.7` so lit albedo lands near `1.0`)*
   - `Shadow → Enabled`: `true`
   - `Directional Shadow → Mode`: `Orthogonal (0)`, `Max Distance`: `24.0`
   - Rotate the sun so it lights your character from the front-side (e.g. rotation degrees `(-35, 30, 0)`).
3. **`Camera3D`**
   - `Current`: `true`
   - `Cull Mask`: keep **Layer 1 and Layer 2 enabled** (default `1048575` includes both).
4. **`CharacterMaskPass` (`Node`)**
   - Attach `res://scripts/CharacterMaskPass.cs`.
   - `SourceCameraPath`: `../Camera3D`
   - `MaskCullLayer`: **Layer 2** (`2` as bitmask — matches `ApplyCharacterLook.CharacterMaskLayer`).
   - *Note:* `CharacterMaskPass` looks up `../WorldEnvironment` (or `CurrentScene/WorldEnvironment`) to pass the half-res mask texture to `ToonOutlineCompositorEffect`. Keep `WorldEnvironment` as a direct child of the scene root named `WorldEnvironment`.
5. **`TestCharacter` (`Node3D`)**
   - Attach `res://scripts/ApplyCharacterLook.cs`.
   - `ApplyOnReady`: `true`
   - `OutlineLightPath`: **`../Sun`** *(note: the default in `ApplyCharacterLook.cs` is `../../Sun` because the demo nests characters under `Main/Characters/<Char>`; adjust this `NodePath` to match your hierarchy!)*
   - `CharacterMaskLayer`: **Layer 2** (`2`).
   - `OutlineWidthScale`: `1.5` (tune to taste; `1.0`–`1.8`).
   - `LogSlotResolution`: `true` while setting up so Godot prints every mesh → slot assignment.

## Step 5 — Create a starter `CharacterLook` resource

Create `looks/starter_look.tres` (in the Inspector: **New Resource → `CharacterLook`**) and assign it to `TestCharacter.Look`:

- `ToonShader`: `res://shaders/genshin_toon.gdshader` *(optional — loaded automatically if left null)*
- `OutlineShader`: `res://shaders/genshin_outline.gdshader` *(optional — loaded automatically if left null)*
- `FallbackPreset`: `res://materials/presets/cloth.tres`
- `FallbackEnableOutline`: `true`
- `FallbackOutlineWidth`: `1.25`
- `MetalMatcapTex`: `res://materials/textures/metal_matcap.png`
- Add at least one `LookSlot` to `Slots` (for example `SlotName = "Metal"`, `NamePatterns = ["*metal*", "*gold*"]`, `Preset = res://materials/presets/metal.tres`, `RampRow = 4`).

You can also create `looks/starter_look.tres` directly as text:

```gdscript
[gd_resource type="Resource" script_class="CharacterLook" format=3]

[ext_resource type="Script" path="res://scripts/resources/CharacterLook.cs" id="1_look"]
[ext_resource type="Script" path="res://scripts/resources/LookSlot.cs" id="2_slot"]
[ext_resource type="Resource" path="res://materials/presets/cloth.tres" id="3_cloth"]
[ext_resource type="Resource" path="res://materials/presets/metal.tres" id="4_metal"]
[ext_resource type="Texture2D" path="res://materials/textures/metal_matcap.png" id="5_matcap"]

[sub_resource type="Resource" id="Slot_metal"]
script = ExtResource("2_slot")
SlotName = "Metal"
NamePatterns = PackedStringArray("*metal*", "*gold*")
Preset = ExtResource("4_metal")
EnableOutline = true
IncludeInOutlineMask = true
OutlineWidth = 1.25
RampRow = 4

[resource]
script = ExtResource("1_look")
DisplayName = "StarterLook"
Slots = Array[ExtResource("2_slot")]([SubResource("Slot_metal")])
FallbackPreset = ExtResource("3_cloth")
FallbackEnableOutline = true
FallbackOutlineWidth = 1.25
MetalMatcapTex = ExtResource("5_matcap")
```

## Step 6 — Verify your integration

Run the scene in the editor (**F5**) or launch a short **windowed Forward+** check from the CLI (do **not** pass `--headless` when verifying the Forward+ compositor and rendering):

```bash
dotnet build
"$GODOT" --headless --path . --import
"$GODOT" --path . res://scenes/test_scene.tscn --quit-after 30
```

What to confirm:
- **Console output (with `LogSlotResolution = true`):** prints `apply_character_look: <MeshName> -> slot[...]=... preset=...` for each `MeshInstance3D` and `toon_outline_compositor: depth format=...` without `ERROR:` or missing-resource warnings.
- **Visual output:** sharp two-tone cel bands, colored inverted-hull silhouette outlines, internal depth-Sobel crease lines from the compositor, and metallic matcap highlights on `*metal*` meshes (once a `ShadowRampTex` is assigned — see [Tutorial 3](03-prepare-a-character.md#step-4--add-a-shadow-ramp--per-pixel-material-ids)).
- **No outlines from compositor?** Check that:
  1. Renderer is **Forward Plus** (not Compatibility/Mobile).
  2. `WorldEnvironment` is named `WorldEnvironment` at scene root and has `toon_outline_effect.tres` in its `Compositor`.
  3. `CharacterMaskPass.MaskCullLayer` matches `ApplyCharacterLook.CharacterMaskLayer` (both `2`).
  4. `Camera3D.CullMask` includes Layer 2.

## Next step

- [Tutorial 3 — Prepare Any 3D Character for the Shader](03-prepare-a-character.md)
