#!/usr/bin/env python3
"""Raiden nose and jaw lighting, including the pre-P4.3.2 glint comparison."""
import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

CAPTURES = Path(__file__).resolve().parents[1] / "screenshots/lookdev"
IRISES = ((660, 361, 685, 380), (825, 344, 842, 359))
NOSE = (740, 390, 810, 450)
UNDERSIDE = (768, 425, 783, 435)


class StudioViews:
    """Keep R5 framing and inputs independent from the historical GLB captures."""

    def __init__(self):
        parser = argparse.ArgumentParser()
        parser.add_argument("--raiden-r5", action="store_true", help="use the local R5 pose and camera")
        parser.add_argument("--raiden-r8", action="store_true", help="use the integrated PMX sweep")
        args = parser.parse_args()
        self.r5 = args.raiden_r5 or args.raiden_r8
        self.folder = CAPTURES.parent / "raiden-migration" / ("r8" if args.raiden_r8 else "r5") if self.r5 else CAPTURES
        self.irises = ((657, 347, 682, 367), (803, 345, 820, 361)) if self.r5 else IRISES
        self.nose = (738, 386, 780, 436) if self.r5 else NOSE
        self.underside = (757, 411, 768, 419) if self.r5 else UNDERSIDE

    def load(self, view, variant):
        path = self.folder / f"raiden_studio_{view}_{variant}.png"
        if not path.is_file():
            raise SystemExit(f"Missing {path}. Run the studio sweep first.")
        with Image.open(path) as image:
            if image.size != (1280, 720):
                raise SystemExit(f"Unexpected resolution in {path}")
            return image.convert("RGB")


def green(image, box):
    return ImageStat.Stat(image.crop(box)).mean[1]


def main():
    studio = StudioViews()
    load = studio.load
    angles = ("sun_12", "sun_42", "sun_72")
    views = ("face", "front", "back", "cover", *angles)
    old = {view: load(view, "p36") for view in views}
    new = {view: load(view, "ramp") for view in views}
    checks = {}
    checks["iris interiors unchanged in all seven views"] = all(
        ImageChops.difference(new[v].crop(box), old[v].crop(box)).getbbox() is None
        for v in views for box in studio.irises)

    # Keep checking the older glint in the A/B. The current shader keeps
    # the painted nose and the underside shadow without adding that spot.
    legacy = {v: load(v, "p431") for v in ("face", "back", "cover")}
    before, spot, current = [sum(im["face"].crop(studio.nose).getchannel("G").histogram()[223:])
                             for im in (old, legacy, new)]
    print(f"Nose highlight: P3.6 {before}, P4.3.1 {spot}, current {current} pixels")
    checks["legacy compact highlight in side light"] = 0.15 * before < spot < 0.7 * before
    checks["no extra bright core in side light"] = current < 0.1 * spot
    patch, cheek = (825, 377, 840, 387), (805, 401, 836, 441)
    if studio.r5:
        patch, cheek = (803, 379, 818, 389), (782, 401, 809, 433)
    checks["continuous shade below the far eye"] = (
        abs(green(new["face"], patch) - green(new["face"], cheek)) < 12)
    checks["shadow under the tip in front light"] = (
        green(old["front"], studio.underside) - green(new["front"], studio.underside) > 12)
    back, cover, old_cover = [im.crop(studio.nose).getextrema()[1][1]
                              for im in (legacy["back"], legacy["cover"], old["cover"])]
    checks["legacy glint softens under cover"] = back > cover + 10 and cover > old_cover + 3
    checks["no residual specular under cover"] = new["cover"].crop(studio.nose).getextrema()[1][1] <= old_cover + 1

    jaw = (732, 495, 751, 512) if studio.r5 else (744, 515, 774, 533)
    for name, box in (("nose", studio.underside), ("jaw", jaw)):
        low, mid, high = [green(new[v], box) for v in angles]
        print(f"{name} green at 12°, 42°, 72°: {low:.1f} -> {mid:.1f} -> {high:.1f}")
        checks[f"{name} darkens with sun elevation"] = low > mid + 4 and mid > high + 4
    lit = [green(new[v], (697, 408, 735, 439)) for v in angles]
    checks["lit cheek stays stable"] = max(lit) - min(lit) < 2
    direct, covered = [load(v, "dbg_face_relief_p431").crop(studio.nose).getextrema() for v in ("sun_72", "cover")]
    checks["legacy cover suppresses shadow and elevation, retains glint"] = (
        all(hi > 80 for _, hi in direct) and covered[0][1] == covered[2][1] == 0 and covered[1][1] > 80)
    direct, covered = [load(v, "dbg_face_relief").crop(studio.nose).getextrema() for v in ("sun_72", "cover")]
    checks["underside and elevation respond without glint"] = (
        direct[0][1] > 80 and direct[2][1] > 80 and direct[1][1] == 0
        and all(hi == 0 for _, hi in covered))
    if studio.r5:
        # Same forehead window and thresholds as check_raiden_studio.
        def fringe(view):
            delta = ImageChops.difference(new[view], load(view, "nofringe"))
            return sum(max(c) > 5 for c in delta.crop((590, 177, 777, 335)).get_flattened_data())

        checks["fringe reaches the forehead"] = fringe("face") > 1000
        checks["fringe fades in backlight"] = fringe("back") < 10
        jaw_signal = load("face", "dbg_face_light").crop(jaw)
        checks["contact reaches the jaw"] = sum(g > 100 and r < 10 for r, g, b in jaw_signal.get_flattened_data()) > 100
    for name, passed in checks.items():
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
