#!/usr/bin/env python3
"""R7: prepare the local PMX finish maps and optionally render the studio checks."""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

import generate_emission_mask as emission
import generate_raiden_details as details
import generate_raiden_hair_highlight as highlights
from generate_material_id import CLOTH_LIGHT, METAL, raiden_ids
from prepare_raiden import OUTPUT as PREVIEW, ROOT
from prepare_raiden_materials import FOLDER as MATERIALS, png
from prepare_raiden_pose import prepare as prepare_pose, rotate
from static_pmx import write_file

OUTPUT = PREVIEW.parent / "r7"
CAPTURES = ROOT / "screenshots/raiden-migration/r7"
STUDY = ["-s", "res://tools/godot/check_raiden_pose.gd", "--", "--raiden-r7", "--studio"]


def clear_sleeve(vertices, groups):
    # The hanging braid crosses 左袖 in the rest PMX. Bend below the nape
    # about local Z, including the tie. Preserve the head and all other meshes.
    hair = set(groups["发"][1] + groups["BraidAccessory"][1])
    for i in hair:
        ((x, y, z), (nx, ny, nz), uv) = vertices[i]
        if y >= 16:
            continue
        if z > -1:
            raise ValueError("Unexpected front hair in the braid region")
        t = min(1, (16 - y) / 1.2)
        angle = -17 * t * t * (3 - 2 * t)
        x, dy = rotate(x, y - 16, angle)
        nx, ny = rotate(nx, ny, angle)
        vertices[i] = ((x, dy + 16, z), (nx, ny, nz), uv)


def controls():
    # The painted regions are in bottom-up 1024-texel space. Store every
    # surface map in native PMX UVs, including the sword and the two emblems.
    def flip(image):
        return image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    def reference(path):
        image = Image.open(path).convert("RGB")
        if image.size != (2048, 2048):
            raise ValueError(f"Unexpected PMX atlas size: {path}")
        return flip(image.resize((1024, 1024), Image.Resampling.LANCZOS))

    def save(name, image):
        write_file(OUTPUT / f"{name}.png", png(flip(image)), data_map=True)

    hair = reference(MATERIALS / "Raiden_Hair.png")
    body = reference(MATERIALS / "Raiden_Body.png")
    weapon = reference(PREVIEW / "Sword_刀.png")
    for kind, image in (("hair", hair), ("body", body), ("dress", body), ("legs", body), ("weapon", weapon)):
        ids = raiden_ids(image, "raiden_" + kind)
        save(kind + "_id", ids.point(lambda i: i * 32))
        if kind == "body":
            # The bow overlaps the metal UVs of the torso. Its yellow trim is woven.
            save("fabric_id", ids.point(lambda i: (CLOTH_LIGHT if i == METAL else i) * 32))
    save("hair_highlight", highlights.build(hair).getchannel("R"))
    for build in (details.head, details.body, details.cloth_shadow, details.weapon):
        save(build.__name__, build())
    save("weapon_emission", emission.raiden_weapon(weapon, strokes_only=True))
    _, _, hue, saturation, value, circles = next(job for job in emission.JOBS if job[1] == "raiden_body")
    mask = emission.build(MATERIALS / "Raiden_Body.png", hue, saturation, value,
                          [(u, 1 - v, r) for u, v, r in circles])
    write_file(OUTPUT / "body_emission.png", png(mask), data_map=True)


def prepare(godot):
    def run(*args):
        subprocess.run([godot, "--headless", "--path", str(ROOT), *args], check=True, timeout=180)

    prepare_pose(OUTPUT, adjust_hair=clear_sleeve)
    run("--import")
    with tempfile.TemporaryDirectory() as folder:
        for name in ("hair", "outfit"):
            run("-s", f"res://tools/godot/bake_raiden_{name}.gd", "--", "--raiden-r7", folder)
        for name in ("hair_light", "ao_body", "ao_dress", "ao_metal", "ao_fabric"):
            write_file(OUTPUT / f"{name}.png", (Path(folder) / f"raiden_{name}.png").read_bytes(), data_map=True)
    controls()
    run("--import")
    run(*STUDY)


def validate(godot, driver):
    CAPTURES.mkdir(parents=True, exist_ok=True)
    (CAPTURES / ".gdignore").touch(exist_ok=True)
    command = [godot, "--path", str(ROOT), "--disable-vsync", "--resolution", "1280x720"]
    if driver:
        command.extend(["--display-driver", driver])
    subprocess.run([*command, "-s", "res://tools/godot/check_character_mask.gd", "--", "--raiden-r7"],
                   check=True, timeout=60)

    def sweep(views, variants):
        framings = ",".join("raiden_studio_" + view for view in views.split(","))
        subprocess.run([*command, *STUDY, "--lookdev", "--lookdev-framings=" + framings,
                        "--lookdev-variants=" + variants], check=True, timeout=240)

    sweep("sleeve,obi", "ramp,dbg_slot,rampid,dbg_finish,dbg_cloth_shadow,shade,shade_p37,p37,p38,"
          "sunset_p37,sunset_p38,dbg_outfit_ao,noao,nosilk,metalmask,nometal,noemis,noglow,emis_locate")
    sweep("fold", "dbg_cloth_shadow,p37,p38,sunset_p37,sunset_p38")
    sweep("cloth_front,cloth_side", "shade")
    sweep("cloth_front", "ramp,nosilk")
    sweep("obi_cover", "p37,p38")
    sweep("face,back,obi", "ramp,noreflections,sunset,sunset_noreflections,dbg_reflections")
    sweep("fringe_side", "dbg_reflections")
    sweep("face,braid", "ramp,dbg_hair_light,nohairao,dbg_slot")
    sweep("full,rear,guard,sword,palm", "ramp,dbg_slot,rampid,metalmask,emis_locate,noglow,noemis,nometal")
    sweep("braid_backlight,guard_backlight", "ramp,nohull,nocomp,comp_mask,dbg_slot")
    for name in ("raiden_studio", "cloth_shadow", "reflections"):
        subprocess.run([sys.executable, ROOT / f"tools/check_{name}.py", "--raiden-r7"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default=os.environ.get("GODOT"))
    parser.add_argument("--validate", action="store_true", help="run the Forward+ material sweep and checks")
    parser.add_argument("--display-driver", help="optional window driver for --validate")
    args = parser.parse_args()
    if not args.godot:
        parser.error("Pass --godot or set GODOT to the Godot .NET executable")
    prepare(args.godot)
    if args.validate:
        validate(args.godot, args.display_driver)
