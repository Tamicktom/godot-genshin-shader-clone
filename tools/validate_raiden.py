#!/usr/bin/env python3
"""R8: validate the installed scene with Forward+ and optional R1 reversal checks."""

import argparse
import os
import subprocess
import sys

from prepare_raiden import ROOT
from prepare_raiden_face import validate as validate_face

OUTPUT = ROOT / "screenshots/raiden-migration/r8"


def validate(godot, driver, legacy_reference):
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / ".gdignore").touch(exist_ok=True)
    command = [godot, "--path", str(ROOT), "--disable-vsync", "--resolution", "1280x720"]
    if driver:
        command.extend(["--display-driver", driver])
    command.extend(["-s", "res://tools/godot/check_raiden_model.gd", "--", "--lookdev"])

    def sweep(stage, views, variants, *flags):
        subprocess.run([*command, "--" + stage, *flags, "--lookdev-framings=" + views,
                        "--lookdev-variants=" + variants], check=True, timeout=300)

    def controls(*flags):
        # Preserve R1 order, including the short feet series. The long shadow
        # comparison below has a different frame history and its own folder.
        sweep("main", "lineup,lineup_tight,raiden_full,raiden_back,raiden_rear,raiden_obi,"
              "raiden_face_neck_front_low_m47,raiden_face_neck_front_low_m51", "ramp", "--control", *flags)
        sweep("studio", ",".join("raiden_studio_" + view for view in (
            "face", "full", "back", "eyes", "eyes_45", "eyes_-45", "braid", "profile", "palm", "sword", "guard", "feet"
        )), "ramp", "--control", *flags)
        sweep("outdoor", "raiden_outdoor,raiden_outdoor_back,raiden_outdoor_feet,raiden_outdoor_palm,"
              "raiden_outdoor_guard,raiden_outdoor_sword", "ramp,sunset,night,night_nolamp", "--control", *flags)
        sweep("main", "ayaka_face_neck_r_m120,ayaka_face_neck_l_m120,ganyu_face_neck_r_m120,ganyu_face_neck_l_m120",
              "noneckblend", "--control", *flags)

    controls()
    if legacy_reference:
        source = OUTPUT.parent / "r1/control"
        reference = list(source.glob("*.png"))
        if len(reference) != 48:
            raise SystemExit(f"Expected the 48 original R1 captures in {source}")
        controls("--raiden-legacy")
        for path in reference:
            if path.read_bytes() != (OUTPUT / "legacy" / path.name).read_bytes():
                raise SystemExit(f"R1 reversal differs at {path.name}")
        print("PASS: all 48 R1 captures reproduced")

    sweep("studio", "raiden_studio_face", "ramp,p42,bounce_half,sunset,sunset_p42,interior,interior_p42,"
          "night,night_p42,dbg_bounce,interior_bounce,night_bounce,night_bounce_far,shade,shade_p42,p41,"
          "night_p41,interior_p41,p40,grade_half,sunset_p40,night_p40,interior_p40,p39,night_shade,night_p39,"
          "night_nolamp,night_far,night_outside,dbg_local,interior_nolamp,interior_cover,interior_night,dbg_slot")
    feet = "ramp,p41,night,night_p41,night_noshadows,night_nocontact,interior,interior_p41,interior_noshadows"
    sweep("studio", "raiden_studio_feet", feet)
    sweep("outdoor", "raiden_outdoor_feet", feet + ",night_far,night_far_noshadows")
    sweep("outdoor", "raiden_outdoor_bust", "ramp,p42,night,night_p42,dbg_bounce,interior_bounce,"
          "night_bounce,night_bounce_far,shade,shade_p42,dbg_slot")
    sweep("outdoor", "raiden_outdoor_wide", "ramp,p40,sunset,sunset_p40,twilight,twilight_p40,night,night_p40,"
          "interior,interior_p40,night_nolamp,interior_night")
    sweep("studio", "raiden_studio_eyes*", "ramp,p433,dbg_eyes,dbg_eyes_p433")
    for name in ("environment", "color_grade", "ground_shadows", "indirect_light", "eye_parallax"):
        subprocess.run([sys.executable, ROOT / f"tools/check_{name}.py", "--raiden-r8"], check=True)
    validate_face(godot, driver, integrated=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default=os.environ.get("GODOT"))
    parser.add_argument("--display-driver")
    parser.add_argument("--compare-r1", action="store_true", help="also require the old model and the frozen R1 images")
    args = parser.parse_args()
    if not args.godot:
        parser.error("Pass --godot or set GODOT to the Godot .NET executable")
    validate(args.godot, args.display_driver, args.compare_r1)
