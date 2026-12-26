#!/usr/bin/env python3
"""Compare the studio eyes* captures with P4.3.3 at 1280 × 720."""
import argparse

from PIL import ImageChops, ImageFilter

from check_raiden_studio import CAPTURES, load


def coverage(image, threshold):
    red, green, blue = image.split()
    return ImageChops.lighter(red, ImageChops.lighter(green, blue)).point(
        lambda x: 255 if x > threshold else 0)


def center(image, channel, tag):
    # Skip partially covered samples along the MSAA edges.
    mask = image.getchannel(channel).point(lambda x: 255 if x > 220 else 0)
    bounds = mask.getbbox()
    if not bounds:
        raise SystemExit(f"Missing eye layer {channel} in {tag}")
    x0, y0, x1, y1 = bounds
    total = sx = sy = 0
    pixels = mask.load()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if pixels[x, y]:
                total += 1
                sx += x
                sy += y
    return sx / total, sy / total, total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raiden-r6", action="store_true", help="use the isolated PMX eye sweep")
    parser.add_argument("--raiden-r8", action="store_true", help="use the integrated PMX sweep")
    args = parser.parse_args()
    pmx = args.raiden_r6 or args.raiden_r8
    captures = CAPTURES.parent / "raiden-migration" / ("r8" if args.raiden_r8 else "r6") if pmx else CAPTURES

    def layers(view, variant="dbg_eyes"):
        return load(f"eyes{view}_{variant}", captures)

    checks = {}
    angles = (25, 30, 35, 40, 45, 50, 60) if pmx else (25, 45, 60)
    turns = [f"_{yaw}" for angle in angles for yaw in (-angle, angle)]
    for view in ("", *turns, "_high", "_low", "_side_sun"):
        yaw = int(view[1:]) if view in turns else 0
        label = view.lstrip("_") or "front"
        old, new = layers(view, "dbg_eyes_p433"), layers(view)
        # A displaced layer must not extend beyond the original eye silhouette.
        outside = ImageChops.subtract(coverage(new, 190), coverage(old, 80))
        checks[f"{label} layers inside iris"] = not outside.getbbox()
        if pmx:
            # Fully covered samples must stay inside even at the antialiased rim.
            solid = ImageChops.subtract(coverage(new, 220), coverage(old, 150))
            checks[f"{label} solid layers inside iris"] = not solid.getbbox()
        delta = ImageChops.difference(layers(view, "ramp"), layers(view, "p433"))
        mask = coverage(old, 60).filter(ImageFilter.MaxFilter(5))
        checks[f"{label} surrounding face preserved"] = all(
            ImageChops.subtract(channel, mask).getextrema()[1] <= 4 for channel in delta.split())

        for half in (0, 1):
            far = (yaw > 0 and half == 0) or (yaw < 0 and half == 1)
            # At ±60° the far eye is hidden by the face.
            if abs(yaw) == 60 and far:
                continue
            box = (640 * half, 120, 640 * (half + 1), 560)
            tag = f"{label} eye {half + 1}"
            shifts = []
            for channel in ("G", "B"):
                x, y, area = center(old.crop(box), channel, tag)
                u, v, moved_area = center(new.crop(box), channel, tag)
                checks[f"{tag} {channel} coverage"] = 0.90 < moved_area / area < 1.10
                shifts.append((u - x, v - y))
            # In R6 the two glints straddle the pupil. Only one is visible
            # in the far eye at ±45° and ±50°. Keep the combined check there.
            if pmx and not (far and abs(yaw) >= 45):
                split = box[0] + int(center(old.crop(box), "G", tag)[0])
                for name, left, right in (("white", box[0], split), ("lavender", split, box[2])):
                    region = (left, box[1], right, box[3])
                    area = center(old.crop(region), "B", tag)[2]
                    moved = center(new.crop(region), "B", tag)[2]
                    checks[f"{tag} {name} coverage"] = 0.90 < moved / area < 1.10
                    if view == "_high":
                        print(f"{tag} {name} area in px: {area} -> {moved}")
            pupil, glints = shifts
            if view in ("", "_-60", "_60"):
                checks[f"{tag} neutral or profile"] = max(abs(n) for xy in shifts for n in xy) < 0.6
            elif view in ("_high", "_low"):
                sign = 1 if view == "_low" else -1
                checks[f"{tag} vertical"] = sign * pupil[1] > 2 and sign * glints[1] < -2
            elif yaw and (abs(yaw) == 25 or not far):
                sign = -1 if view.startswith("_-") else 1
                checks[f"{tag} horizontal"] = sign * pupil[0] > 1 and sign * glints[0] < -1
                print(f"{tag} horizontal shift in px: pupil {pupil[0]:+.2f}, glints {glints[0]:+.2f}")

    for channel in ("G", "B"):
        # The sun moves but the camera and the eye geometry stay fixed.
        a, b = [layers(v).getchannel(channel).point(lambda x: 255 if x > 220 else 0)
                for v in ("_25", "_side_sun")]
        checks[f"{channel} independent of sun"] = ImageChops.difference(a, b).getbbox() is None
    if pmx:
        checks["sun changed the lighting"] = ImageChops.difference(
            layers("_25", "ramp"), layers("_side_sun", "ramp")).getbbox() is not None
    failures = [label for label, passed in checks.items() if not passed]
    if failures:
        raise SystemExit("FAIL: " + ", ".join(failures))
    print(f"PASS: {len(checks)} eye checks")


if __name__ == "__main__":
    main()
