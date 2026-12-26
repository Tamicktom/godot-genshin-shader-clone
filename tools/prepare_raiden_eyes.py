#!/usr/bin/env python3
"""R6: prepare the painted head control and verify the R4 eyes with R5 lighting."""

import argparse
import os
import subprocess
import sys
from io import BytesIO

from generate_raiden_details import head
from prepare_raiden import ROOT
from prepare_raiden_pose import FOLDER
from static_pmx import write_file


def prepare(godot, validate, driver):
    output = FOLDER.parent / "r6" / "raiden_head.png"
    data = BytesIO()
    head().save(data, format="PNG")
    write_file(output, data.getvalue(), data_map=True)

    command = [godot, "--path", str(ROOT)]
    study = ["-s", "res://tools/godot/check_raiden_pose.gd", "--", "--raiden-r6", "--studio"]
    subprocess.run([*command, "--headless", "--import"], check=True, timeout=120)
    subprocess.run([*command, "--headless", *study], check=True, timeout=60)
    if validate:
        captures = ROOT / "screenshots/raiden-migration/r6"
        captures.mkdir(parents=True, exist_ok=True)
        (captures / ".gdignore").touch(exist_ok=True)
        if driver:
            command.extend(["--display-driver", driver])
        subprocess.run([*command, "--disable-vsync", "--resolution", "1280x720", *study, "--lookdev",
                        "--lookdev-framings=raiden_studio_eyes*",
                        "--lookdev-variants=ramp,p433,dbg_eyes,dbg_eyes_p433"], check=True, timeout=180)
        subprocess.run([sys.executable, ROOT / "tools/check_eye_parallax.py", "--raiden-r6"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default=os.environ.get("GODOT"))
    parser.add_argument("--validate", action="store_true", help="run the Forward+ eye sweep and numeric checks")
    parser.add_argument("--display-driver", help="optional window driver for --validate")
    args = parser.parse_args()
    if not args.godot:
        parser.error("Pass --godot or set GODOT to the Godot .NET executable")
    prepare(args.godot, args.validate, args.display_driver)
