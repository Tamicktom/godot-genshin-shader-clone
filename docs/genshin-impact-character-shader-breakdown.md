# Technical Notes: Adrian Mendez — Genshin Impact Character Shader Breakdown [Unity URP]

**Author & original source.** [Adrian Mendez](https://www.artstation.com/adrianmendez) — [Genshin Impact Character Shader Breakdown (ArtStation)](https://www.artstation.com/artwork/wJZ4Gg) and [companion YouTube video](https://www.youtube.com/watch?v=WR_SP4LmOlw).

> This document is an independent technical summary of the Unity URP reconstruction referenced by [shader-comparison-with-genshin-breakdown.md](shader-comparison-with-genshin-breakdown.md) and [genshin-like-refactor-plan.md](genshin-like-refactor-plan.md). Verbatim text and third-party ArtStation media (`docs/images/`) were removed from the public repository; consult the original ArtStation post for all figures, animations and official model download links.

## Scope & context

Adrian Mendez reconstructed a Genshin Impact–inspired character look in Unity URP for educational study using HoYoverse character models. The breakdown is a third-party recreation rather than HoYoverse source code, and covers eleven shader/post-process components:

1. **Custom cel lighting.** Computes raw diffuse `NdotL`, applies a narrow `smoothstep(0, _LightSmooth, lDot)` (around `0.1`) so the terminator is slightly softened rather than binary, interpolates between independently tinted `_ShadowColor` and `_BaseColor`, and multiplies by the base albedo texture (with support for multiple lights and cast shadows).
2. **Outer shadow band.** Adds a second, offset, harder-edged `NdotL` step inside the main shadow boundary with a warmer secondary tint to create the double-band terminator visible on hair, cloth and footwear.
3. **Anisotropic hair highlight.** Masks painted hair highlight streaks using a texture mask gated by direct light (`LightDot`) and suppresses edge grazing highlights with a Fresnel term (`pow`, `dot(Normal, ViewDir)`).
4. **Face shadow map.** Replaces raw `NdotL` on the face (which creates unflattering shadows across the nose and mouth) with a dual-channel directional threshold texture (R for 0°–180°, G for 180°–360°) evaluated against script-provided head `forward` / `right` vectors and `mainLight.dir.xz`.
5. **Metallic shading.** Approximates metallic reflections using a 1D/gradient lookup driven by `dot(WorldNormalVec, normalize(WorldViewDir + mainLight.dir))`, optionally distorted by a metallic normal map for patterned materials.
6. **Light color & atmospheric fog.** Multiplies the shaded character output by scene light color and blends it into scene fog before post-processing.
7. **Post-process outline.** Prefers screen-space edge detection over inverted-hull meshes, implemented via [Cyanilux's URP_BlitRenderFeature](https://github.com/Cyanilux/URP_BlitRenderFeature) and depth + world-normal edge detection based on [Roystan's outline shader tutorial](https://roystan.net/articles/outline-shader.html).
8. **Special face outline.** Adjusts face depth contribution to suppress unwanted interior lines around eyes, nose and mouth while preserving the outer silhouette.
9. **Edge highlight (silhouette rim).** Uses a screen-space Sobel depth-edge pass (not Fresnel), placing a thin white highlight on the greater-depth silhouette side and offsetting it slightly downward.
10. **Custom cartoon tonemapper.** Avoids Unity URP's Neutral (flat/muted highlights) and ACES (desaturated/high contrast) in favor of a Gran Turismo tonemap curve ([Desmos reference](https://www.desmos.com/calculator/gslcdxvipg?lang=es)) to preserve saturation while controlling bright highlights.
11. **Extras noted in the post.** Ordered dithering and an optional glasses-lens parallax effect (explicitly noted by the author as an extra not present in the original game).

## Related documents in this repository

- [Shader comparison (Godot vs. Unity breakdown)](shader-comparison-with-genshin-breakdown.md)
- [Staged refactor plan](genshin-like-refactor-plan.md)
- [Source index and limits](references.md#estudos-em-unity-urp)
