#!/usr/bin/env python3
"""P4.3 indirect light in the fixed studio and outdoor views from README.md."""
from PIL import ImageChops

from check_environment import LightingViews, mean


def main():
    views = LightingViews()
    face, garden = views.face, views.bust
    checks = {}
    for view in (face, garden):
        checks[f"{view.__name__} cel boundaries unchanged"] = (
            ImageChops.difference(view("shade"), view("shade_p42")).getbbox() is None)
    for variant in ("ramp", "sunset", "interior", "night"):
        baseline = "p42" if variant == "ramp" else variant + "_p42"
        delta = ImageChops.difference(face(variant), face(baseline))
        checks[f"{variant} iris preserved"] = not delta.crop(views.iris).getbbox()
        checks[f"{variant} shaded cheek responds"] = max(mean(delta, views.shadow)) > 1
        if variant == "ramp":
            checks["sunlit cheek preserved"] = not delta.crop(views.cheek).getbbox()

    off, half, full = [mean(face(v), views.shadow)[2] for v in ("p42", "bounce_half", "ramp")]
    print(f"Shaded cheek blue at 0%, 50%, 100% = {off:.1f}, {half:.1f}, {full:.1f}")
    checks["adjustable intensity"] = off + 1 < half < full - 1
    checks["no bounce on lit cheek"] = not face("dbg_bounce").crop(views.cheek).getbbox()

    # View 27 isolates the diffuse term from direct light, textures and grade.
    fabric = (685, 412, 700, 440) if views.local else (320, 433, 386, 451)
    for view, box in ((face, views.shadow), (garden, fabric)):
        sky, room, near, far = [mean(view(v), box) for v in
                               ("dbg_bounce", "interior_bounce", "night_bounce", "night_bounce_far")]
        checks[f"{view.__name__} cool daylight"] = sky[2] > sky[0] + 5
        checks[f"{view.__name__} warm room"] = room[0] > room[2] + 25
        checks[f"{view.__name__} lantern falloff"] = near[0] - far[0] > near[2] - far[2] + 10
    for label, ok in checks.items():
        print(f"{'PASS' if ok else 'FAIL'}: {label}")
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
