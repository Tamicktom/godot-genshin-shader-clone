#!/usr/bin/env python3
"""Check the 1280×720 P4.0 studio and garden sweeps listed in README.md."""
import argparse

from PIL import Image, ImageChops, ImageStat

from check_raiden_studio import CAPTURES, load

CHEEK = (695, 401, 735, 440)
SHADOW = (800, 401, 836, 441)
IRIS = (660, 361, 685, 380)
SLEEVE = (15, 562, 346, 646)


def mean(image, box):
    return ImageStat.Stat(image.crop(box)).mean


class LightingViews:
    """Match sample regions to the explicit capture profile, independent of F5."""

    def __init__(self):
        parser = argparse.ArgumentParser()
        parser.add_argument("--raiden-r8", action="store_true", help="use the integrated local Raiden captures")
        self.local = parser.parse_args().raiden_r8
        self.folder = CAPTURES.parent / "raiden-migration/r8" if self.local else CAPTURES
        self.cheek = (695, 418, 732, 446) if self.local else CHEEK
        self.shadow = (775, 430, 799, 451) if self.local else SHADOW
        self.iris = (657, 347, 682, 367) if self.local else IRIS

    def face(self, variant):
        return load("face_" + variant, self.folder)

    def image(self, view, variant):
        path = self.folder / f"raiden_{view}_{variant}.png"
        with Image.open(path) as image:
            if image.size != (1280, 720):
                raise SystemExit(f"Unexpected resolution in {path}")
            return image.convert("RGB")

    def wide(self, variant):
        return self.image("outdoor_wide", variant)

    def bust(self, variant):
        return self.image("outdoor_bust", variant)


def main():
    views = LightingViews()
    face, garden = views.face, views.wide
    sleeve = (34, 648, 205, 702) if views.local else SLEEVE

    def same(a, b, box=None):
        diff = ImageChops.difference(face(a), face(b))
        return (diff.crop(box) if box else diff).getbbox() is None

    def red(variant, box=views.cheek):
        return mean(face(variant), box)[0]

    near, far, off = [red(key) for key in ("night", "night_far", "night_nolamp")]
    print(f"Cheek red at 1.15 m / 2.25 m / off = {near:.1f} / {far:.1f} / {off:.1f}")
    local = face("dbg_local")
    sky = (530, 12, 660, 52)
    path = (507, 547, 567, 577)
    dusk, twilight, midnight = [mean(garden(v), sky)[0] for v in ("sunset", "twilight", "night")]
    checks = {
        "noon matches P3.9": same("ramp", "p39"),
        "local light falls off": near > far + 15 and far > off + 15,
        "out of range matches off": same("night_outside", "night_nolamp"),
        "directional face bands retained": same("night_shade", "shade", (600, 280, 855, 460)),
        "night fill cools shaded skin": red("night_p39", views.shadow) > red("night_nolamp", views.shadow) + 5,
        "local light reaches cloth": red("night", sleeve) > red("night_nolamp", sleeve) + 20,
        "iris protected": same("night", "night_nolamp", views.iris) and not local.crop(views.iris).getbbox(),
        "warm local signal": mean(local, views.cheek)[0] > mean(local, views.cheek)[2] + 40,
        "roof covers head": min(mean(face("interior_cover"), views.cheek)) > 245,
        "interior light reaches skin": red("interior") > red("interior_nolamp") + 20,
        "garden sky darkens": dusk > twilight + 25 and twilight > midnight + 25,
        "garden path receives lamp": mean(garden("night"), path)[0] > mean(garden("night_nolamp"), path)[0] + 50,
    }
    for name, ok in checks.items():
        print(f"{name}: {ok}")
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
