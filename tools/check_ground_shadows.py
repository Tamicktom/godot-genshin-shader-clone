#!/usr/bin/env python3
"""P4.2 ground receivers at the fixed 1280×720 feet framing in README.md."""
from PIL import ImageChops, ImageStat

from check_environment import LightingViews


def mean(image, box):
    return ImageStat.Stat(image.crop(box)).mean[0]


def main():
    views = LightingViews()

    def red_drop(scene, before, after):
        # Compare the warm emitter with one feature disabled in the same framing.
        name = scene + "_feet"
        return ImageChops.subtract(views.image(name, before), views.image(name, after)).getchannel("R")

    soles = [(450, 532, 518, 546), (690, 470, 750, 482)]
    # Two different shadows extend to the right with a lit gap between them.
    rear, front = (910, 448, 940, 470), (910, 560, 940, 584)
    gap = (910, 500, 940, 520)
    if views.local:
        soles = [(460, 527, 490, 539), (620, 599, 652, 610)]
        rear, front = (930, 458, 960, 475), (930, 510, 960, 530)
        gap = (930, 488, 960, 496)
    checks = {}
    for scene in ("studio", "outdoor"):
        for label, old, new in (("day", "p41", "ramp"), ("night", "night_nocontact", "night")):
            contact = red_drop(scene, old, new)
            checks[f"{scene} {label} both soles grounded"] = all(mean(contact, box) > 12 for box in soles)
            checks[f"{scene} {label} contact confined to feet"] = (
                mean(contact, front) < 1 and mean(contact, (0, 0, 1280, 325)) < 0.1)
        for lighting in ("night", "interior"):
            cast = red_drop(scene, lighting + "_noshadows", lighting)
            checks[f"{scene} {lighting} separate projected shadows"] = (
                min(mean(cast, front), mean(cast, rear)) > mean(cast, gap) + 6)

    near = red_drop("outdoor", "night_noshadows", "night")
    far = red_drop("outdoor", "night_far_noshadows", "night_far")
    checks["weaker projection with distant lamp"] = mean(near, front) > mean(far, front) + 30
    for lighting in ("night", "interior"):
        checks[f"{lighting} portrait preserved"] = ImageChops.difference(
            views.face(lighting), views.face(lighting + "_p41")).getbbox() is None
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
