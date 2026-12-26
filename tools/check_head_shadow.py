#!/usr/bin/env python3
"""P3.6 regression for the 1280 × 720 studio cover sweep in README.md."""
from check_face_relief import StudioViews

from PIL import ImageChops, ImageStat

CHEEK = (695, 401, 830, 456)
COLLAR = (650, 686, 818, 717)
PROTECTED = [(660, 361, 685, 380), (825, 344, 842, 359), (630, 62, 805, 156),
             (15, 562, 346, 646), COLLAR]


def mean(image, box):
    return ImageStat.Stat(image.crop(box)).mean


def main():
    studio = StudioViews()
    load = studio.load
    cheek, collar, protected = CHEEK, COLLAR, PROTECTED
    lit, shaded = (695, 403, 740, 445), (790, 404, 830, 438)
    if studio.r5:
        cheek, collar = (693, 395, 816, 450), (710, 691, 780, 717)
        protected = [*studio.irises, (632, 95, 799, 174), (34, 648, 205, 702), collar]
        lit, shaded = (695, 418, 732, 446), (779, 422, 815, 454)
    checks = {}
    for current, old in [("ramp", "noheadshadow"), ("sunset", "sunset_noheadshadow")]:
        clear, partial, covered = [load(view, current) for view in ("face", "partial", "cover")]
        baseline = load("cover", old)
        checks[f"{current} unobstructed output unchanged"] = (
            ImageChops.difference(clear, load("face", old)).getbbox() is None)
        delta = ImageChops.difference(covered, baseline)
        checks[f"{current} irises, hair, sleeve and collar preserved"] = all(
            delta.crop(box).getbbox() is None for box in protected)
        bright, middle, dark = [mean(im, cheek)[1] for im in (clear, partial, covered)]
        print(f"{current} cheek green: {bright:.1f} -> {middle:.1f} -> {dark:.1f}")
        checks[f"{current} partial and full occlusion"] = bright > middle + 5 and middle > dark + 5
        checks[f"{current} covered face follows skin below collar"] = all(
            abs(a - b) < 14 for a, b in zip(mean(covered, cheek), mean(covered, collar)))
        checks[f"{current} geometric shadow on collar"] = mean(clear, collar)[1] - mean(covered, collar)[1] > 25
        checks[f"{current} cheek drawing survives"] = (
            mean(covered, lit)[1] - mean(covered, shaded)[1] > 3)

    checks["backlight without cover unchanged"] = ImageChops.difference(
        load("back", "ramp"), load("back", "noheadshadow")).getbbox() is None
    weights = [mean(load(view, "dbg_head_shadow"), cheek)[0] for view in ("face", "partial", "cover")]
    checks["debug weights"] = weights[0] == 0 and 80 < weights[1] < 240 and weights[2] == 255
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
