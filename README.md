# Genshin-like Shader (Godot 4.7 .NET)

An opt-in, data-driven **Genshin Impact–inspired character cel shader** for **Godot 4.7 .NET (Forward+)** featuring shadow ramps, colored inverted-hull + depth Sobel outlines, metal matcap, HDR emission, and day/night indirect lighting.

The project runs **out of the box** with three procedural explorer robots across all three scenes — no third-party assets required.

![Raiden Shogun shader showcase in coastal garden](docs/showcase/raiden-bust-day.webp)

## Showcase

### With optional Genshin Impact model (Raiden Shogun)

| Studio facial shading & hair highlights | Sunset (`raiden_outdoor.tscn`) |
| --- | --- |
| ![Raiden Shogun studio face close-up](docs/showcase/raiden-face-studio.webp) | ![Raiden Shogun sunset coastal garden](docs/showcase/raiden-garden-sunset.webp) |

| Midnight & lantern light |
| --- |
| ![Raiden Shogun midnight lantern lighting](docs/showcase/raiden-garden-night.webp) |

*Character model © HoYoverse (miHoYo) / MMD adaptation by 观海 — not redistributed in this repository; see [Optional Genshin Impact character models](#optional-genshin-impact-character-models) below to download and prepare locally.*

### Built-in standalone demo (procedural robots, no external assets)

| Daylight (`raiden_outdoor.tscn`) | Sunset |
| --- | --- |
| ![Coastal garden daylight showcase](docs/showcase/garden-day.webp) | ![Sunset coastal garden](docs/showcase/garden-sunset.webp) |

| Midnight & lantern light | Tea room interior |
| --- | --- |
| ![Midnight lantern lighting](docs/showcase/garden-night.webp) | ![Tea room interior lighting](docs/showcase/tea-room.webp) |

| Studio close-up | Three-character lineup (`main.tscn`) |
| --- | --- |
| ![Studio close-up](docs/showcase/studio-closeup.webp) | ![Three procedural robots in lineup](docs/showcase/lineup.webp) |

## Features

- **Data-driven, opt-in look system** — Assign `ApplyCharacterLook.cs` + a `CharacterLook` resource to any character root; meshes without it keep their original materials.
- **Genshin-style cel shading** (`shaders/genshin_toon.gdshader`) — Wrapped N·L with soft terminator, optional outer shadow band, 8-row per-material shadow ramps, ordered Bayer terminator dither, and remapped cast shadows.
- **Dual outline pipeline** — Smoothed inverted-hull outlines (`shaders/genshin_outline.gdshader` + `OutlineNormalBaker.cs`) tinted from local albedo, paired with a character-masked Forward+ compute Sobel depth pass (`shaders/toon_outline.glsl`).
- **Stylized materials** — View-space metal matcap, HDR glow/bloom for emissive parts, baked facial shadow maps, and face/neck boundary blending.
- **Scene & environment lighting** — Day/night/sunset/interior cycle, sky/ground indirect fill, local lantern lighting, sole ground contact, and adaptive HDR color grading.

<a id="standalone-demo"></a>
## Quick start (standalone demo)

Requires **Godot 4.7 .NET (Mono)**, **.NET 8 SDK**, and a Forward+-capable GPU.

```bash
dotnet build
"$GODOT" --headless --path . --import
"$GODOT" --path .
```

Or open the folder in **Godot 4.7 .NET** and press **F5** (`scenes/main.tscn`). Press **F6** on `scenes/raiden_outdoor.tscn` (coastal garden) or `scenes/raiden_studio.tscn` (studio).

- Add `-- --demo` to force the procedural robots even when optional character models are installed locally.
- Run headless verification (clean asset-free copy + optional desktop export pack check):

```bash
python3 tools/validate_demo.py --godot "$GODOT"
python3 tools/validate_demo.py --godot "$GODOT" --exports
```

### Interactive controls

| Input | Action |
| --- | --- |
| **Tab** | Toggle lookdev sidebar (switch scenes, lighting, debug views) |
| **Left drag / Scroll** | Orbit / zoom camera |
| **Arrow keys / Space** | Move sun / toggle turntable |
| **1–9, 0, X, /** | Camera framing presets (body, face, back, close-ups, feet, eyes) |
| **E / K / I / T / Y** | Sunset / midnight / tea room / roof shade / day-night cycle |
| **R** | Reset camera, pose, and default lighting |

## Applying the shader to your own model

1. Create or duplicate a `CharacterLook` resource (`scripts/resources/CharacterLook.cs`).
2. Add ordered `LookSlot` entries matching mesh/texture wildcards (`*face*`, `*hair*`, `*metal*`, …) to shared presets in `materials/presets/`.
3. Instance your model (`GLB`/`glTF`, opaque materials with UV0).
4. Attach `scripts/ApplyCharacterLook.cs` to the model root and assign your `CharacterLook`.
5. Run the scene — materials and smoothed outline normals (`CUSTOM0`) are applied automatically at runtime without modifying source files on disk.

## Optional Genshin Impact character models

Third-party character models are **not** redistributed in this repository. To test the shader on Kamisato Ayaka, Ganyu, and Raiden Shogun locally, download the official MMD/PMX archives directly from HoYoverse's distribution channels:

- **HoYoverse official 3D model announcement:** [genshin.hoyoverse.com/m/ja/news/detail/104561](https://genshin.hoyoverse.com/m/ja/news/detail/104561)
- **Official Aplaybox profile:** [aplaybox.com/u/680828836](https://www.aplaybox.com/u/680828836) — locate Kamisato Ayaka (`神里绫华`), Ganyu (`甘雨`), and Raiden Shogun + sword (`雷电将军` / `武器`)

Place the unmodified ZIPs in `model-inbox/ayaka/ayaka.zip`, `model-inbox/ganyu/ganyu.zip`, and `model-inbox/raiden-shogun/shogun.zip` (ignored by Git and Godot), restore or generate `looks/`, and prepare them in order:

```bash
dotnet build
python3 tools/prepare_ayaka.py
"$GODOT" --headless --path . --import
python3 tools/prepare_ganyu.py --godot "$GODOT"
python3 tools/prepare_raiden.py --godot "$GODOT"
```

Each converter verifies the [inspected SHA-256 hashes](docs/comparacao-modelos-pmx.md#entradas-e-procedência) and follows the terms in each archive's `readme【一定要看】.txt` (miHoYo / 观海 — non-commercial, no redistribution). See [assets/README.md](assets/README.md) for full restoration steps and legacy flags (`--ayaka-legacy`, `--ganyu-legacy`, `--raiden-legacy`).

## Project layout

```text
scenes/        main.tscn (lineup), raiden_studio.tscn, raiden_outdoor.tscn, character scenes
shaders/       genshin_toon.gdshader, genshin_outline.gdshader, toon_outline.glsl
scripts/       ApplyCharacterLook.cs, ToonOutlineCompositorEffect.cs, OutlineNormalBaker.cs, demo/
materials/     Shared ToonPreset resources, procedural metal matcap, compositor resource
tools/         PMX converters, headless bakes, LookdevSweep numeric checks, validate_demo.py
assets/        Restoration guide only (local models ignored by Git)
docs/          Showcase gallery, lookdev reference, decisions, sources, migration & cleanup audit
```

## Tutorials & documentation

| Guide | Contents |
| --- | --- |
| [Tutorial 1 — How the Shader Works](docs/tutorials/01-how-the-shader-works.md) | Architecture, cel shading, shadow ramps, material IDs, matcap, face SDF, hull + Sobel outlines, and `debug_view` |
| [Tutorial 2 — Integrate Into Your Project](docs/tutorials/02-integrate-into-your-project.md) | Minimal file list, `.csproj` embed, `project.godot`, `WorldEnvironment` + compositor setup for another Godot 4.7 .NET project |
| [Tutorial 3 — Prepare Any 3D Character](docs/tutorials/03-prepare-a-character.md) | Mesh/UV requirements, `LookSlot` order, `HeadAxes`, shadow ramps, material IDs, face/neck bakes, and `.import` settings |
| [docs/lookdev-reference.md](docs/lookdev-reference.md) | Detailed shader knobs, P0–P4.4 lookdev stages, and CLI sweep commands |
| [assets/README.md](assets/README.md) | Official Genshin model download links, local conversion order, and private archive restoration |
| [docs/decisions.md](docs/decisions.md) & [docs/references.md](docs/references.md) | Technical/artistic decisions and primary sources (PT-BR) |
| [docs/migracao-modelos-oficiais.md](docs/migracao-modelos-oficiais.md) | Official PMX migration workflow and per-character validation reports (PT-BR) |
| [docs/repo-cleanup-audit/README.md](docs/repo-cleanup-audit/README.md) | Repository cleanup audit and L1–L4 publication record (PT-BR) |
