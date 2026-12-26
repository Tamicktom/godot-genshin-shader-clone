#!/usr/bin/env python3
"""R5: bake face and neck on the posed R4 mesh. Write only local data maps."""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from generate_raiden_details import generate
from prepare_raiden import ROOT
from prepare_raiden_pose import FOLDER
from static_pmx import write_file

OUTPUT = FOLDER.parent / "r5"


def prepare(godot):
    def run(*args):
        subprocess.run([godot, "--headless", "--path", str(ROOT), *args], check=True, timeout=120)

    model = FOLDER / "Raiden.glb"
    if not model.is_file():
        raise SystemExit("Run tools/prepare_raiden_pose.py first")
    source = "model=res://" + model.relative_to(ROOT).as_posix()
    run("--import")
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp)
        run("-s", "res://tools/godot/bake_face_map.gd", "--", source, "tex=Raiden_Face",
            f"out={output / 'raiden_face_shadow.png'}", "blend=0.75")
        run("-s", "res://tools/godot/bake_face_neck_blend.gd", "--", source, "face=Raiden_Face",
            "body=Raiden_Body", f"out={output / 'raiden_neck_blend.png'}", "width=0.6")
        generate(output, face_only=True)
        for path in output.glob("*.png"):
            write_file(OUTPUT / path.name, path.read_bytes(), data_map=True)
    # Use a separate folder: Raiden_Face and raiden_face collide on NTFS.
    # BC compression produces different rounding at the shared jaw boundary.
    # Preserve R3 settings for the earlier comparison and keep mipmaps for albedo.
    for name in ("Raiden_Face.png", "Raiden_Body.png"):
        atlas = OUTPUT / "albedo" / name
        write_file(atlas, (FOLDER.parent / "r3" / name).read_bytes(), lossless=True)
    run("--import")
    run("-s", "res://tools/godot/check_face_neck_plane.gd", "--", "--raiden-r5")


def validate(godot, display_driver, *, integrated=False):
    """Capture each comparison in the same pose. Never overwrite the regular sweeps."""
    stage = "r8" if integrated else "r5"
    captures = ROOT / "screenshots/raiden-migration" / stage
    captures.mkdir(parents=True, exist_ok=True)
    (captures / ".gdignore").touch(exist_ok=True)
    command = [godot, "--path", str(ROOT), "--disable-vsync", "--resolution", "1280x720"]
    if display_driver:
        command.extend(["--display-driver", display_driver])
    script = "check_raiden_model" if integrated else "check_raiden_pose"
    command.extend(["-s", f"res://tools/godot/{script}.gd", "--", f"--raiden-{stage}", "--lookdev"])

    def sweep(views, variants, *flags):
        subprocess.run([*command, *flags, "--lookdev-framings=" + views, "--lookdev-variants=" + variants],
                       check=True, timeout=300)

    def check(name, *args):
        subprocess.run([sys.executable, ROOT / "tools" / f"check_{name}.py", *args], check=True)

    characters = ("raiden", "ganyu", "ayaka")
    sweep(",".join(f"{c}_face_neck_{side}_m120" for c in characters for side in ("r", "l")),
          "noneckblend", "--baseline")
    sweep(",".join(f"{c}_face_neck_*" for c in characters), "ramp,noneckblend,neckblend,rampid")
    sweep(",".join(f"{c}_full" for c in characters), "ramp,noneckblend,neckblend,albedo,albedo_noneckblend")
    sweep("raiden_studio_angle_*", "shade", "--studio")
    sweep("raiden_studio_turn_*", "ramp,p43,shade,shade_p432,shade_p431,shade_p43,dbg_face_relief", "--studio")
    sweep("raiden_studio_face,raiden_studio_front,raiden_studio_back,raiden_studio_sun_*,raiden_studio_cover",
          "ramp,p431,p36,dbg_face_relief,dbg_face_relief_p431", "--studio")
    sweep("raiden_studio_face,raiden_studio_back,raiden_studio_partial,raiden_studio_cover",
          "ramp,sunset,noheadshadow,sunset_noheadshadow,dbg_head_shadow", "--studio")
    sweep("raiden_studio_face,raiden_studio_front,raiden_studio_back", "ramp,nofringe,dbg_face_light,shade", "--studio")
    sweep("raiden_studio_angle_67,raiden_studio_angle_90,raiden_studio_angle_115", "ramp", "--studio")
    check("face_map", OUTPUT / "raiden_face_shadow.png")
    check("face_neck_preservation", "--captures-dir", captures, "--baseline-dir", captures / "baseline", "--include-raiden")
    for name in ("face_bands", "face_relief", "head_shadow"):
        check(name, f"--raiden-{stage}")
    check("face_neck_seam", "--captures-dir", captures)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default=os.environ.get("GODOT"))
    parser.add_argument("--validate", action="store_true", help="run windowed Forward+ sweeps and numeric checks")
    parser.add_argument("--display-driver", help="optional window driver for --validate")
    args = parser.parse_args()
    if not args.godot:
        parser.error("Pass --godot or set GODOT to the Godot .NET executable")
    prepare(args.godot)
    if args.validate:
        validate(args.godot, args.display_driver)
