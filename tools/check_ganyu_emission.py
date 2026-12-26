#!/usr/bin/env python3
"""Compare isolated Ganyu lookdev shots with emission boosted and disabled."""

import argparse
from pathlib import Path

from PIL import Image, ImageChops

CAPTURES = Path(__file__).resolve().parents[1] / "screenshots/lookdev"


def check(folder, framing, region):
    def load(variant):
        with Image.open(folder / f"ganyu_{framing}_{variant}.png") as image:
            return image.convert("RGB")

    bright, dark = load("emis_locate"), load("noglow")
    if bright.size != (1280, 720) or dark.size != bright.size:
        raise ValueError("Use the 1280 × 720 lookdev framings")
    red, green, blue = ImageChops.difference(bright, dark).split()
    peak = ImageChops.lighter(red, ImageChops.lighter(green, blue))
    # Exclude low-level bloom and antialiasing. The profile must have no strong signal.
    mask = peak.point(lambda level: 255 if level > 32 else 0)
    count = mask.histogram()[255]
    if region is None:
        passed = count == 0
    else:
        inside = mask.crop(region).histogram()[255]
        passed = inside > 0 and inside == count
    print(f"{framing}: {count} pixels above 32/255, bounds {mask.getbbox()} — {'PASS' if passed else 'FAIL'}")
    return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path, default=CAPTURES)
    args = parser.parse_args()
    # Both poses have the gem on the same hip, at slightly different heights.
    regions = {"standing": (665, 245, 710, 310), "vision": (495, 220, 770, 510), "profile": None}
    results = [check(args.captures, shot, rect) for shot, rect in regions.items()]
    return 0 if all(results) else 2


if __name__ == "__main__":
    raise SystemExit(main())
