#!/usr/bin/env python3
"""Prepare the static Ganyu model and bake its local maps. Requires Pillow and Godot .NET."""

import argparse
import io
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

from generate_material_id import build
from static_pmx import make_glb, open_package, read_mesh, write_file

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "model-inbox/ganyu/ganyu.zip"
SHA256 = "b99414a35cc5cf2c43255717fb03f786c9267358ce3644964c3fa9715120dcef"
OUTPUT = ROOT / "assets/ganyu/official"
MODEL = "res://assets/ganyu/official/Ganyu.glb"
ATLASES = ("Face_Diffuse", "Hair_Diffuse", "Body_Diffuse")


def png(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def convert():
    with open_package(PACKAGE, SHA256) as archive:
        # Fit the old FBX's foot and crown heights in model space. Keep scene scale 1.25.
        vertices, groups = read_mesh(archive.read("甘雨.pmx"), scale=.08087721, offset_y=-.02086021)
        skin, cloth = [Image.open(io.BytesIO(archive.read(f"tex/{part}.png"))) for part in ("肌", "服")]
        # The two PMX atlases partition coverage, within one 8-bit rounding step.
        mask = skin.getchannel("A")
        if ImageChops.difference(mask, ImageChops.invert(cloth.getchannel("A"))).getextrema()[1] > 1:
            raise ValueError("Skin and clothing coverage no longer complement each other")
        body = Image.composite(skin.convert("RGB"), cloth.convert("RGB"), mask)
        images = [archive.read("tex/面.png"), archive.read("tex/发.png"), png(body)]

    # Every skin triangle is already present in 服 with the same positions and UVs.
    # The blush overlay is an expression, absent from the resting pose.
    del groups["肌"], groups["脸红"]
    names = dict(zip(("面", "发", "服"), ATLASES))
    groups = {name: (names[atlas], indices) for name, (atlas, indices) in groups.items()}
    triangles = sum(len(indices) // 3 for _, indices in groups.values())
    if len(groups) != 17 or triangles != 19965 or len(groups["神之眼"][1]) != 60:
        raise ValueError("Unexpected Ganyu surface inventory")
    for atlas, data in zip(ATLASES, images):
        write_file(OUTPUT / f"Ganyu_{atlas}.png", data)
    for part, mode in (("Hair", "hair"), ("Body", "body")):
        ids = build(OUTPUT / f"Ganyu_{part}_Diffuse.png", f"ganyu_{mode}", mode)
        write_file(OUTPUT / f"ganyu_{mode}.png", png(ids.point(lambda i: i * 32)), data_map=True)
    write_file(OUTPUT / "Ganyu.glb", make_glb(vertices, groups, "Ganyu", ATLASES))


def prepare(godot):
    def run(*args):
        subprocess.run([godot, "--headless", "--path", str(ROOT), *args], check=True, timeout=120)

    convert()
    run("--import")
    with tempfile.TemporaryDirectory() as tmp:
        face, neck = Path(tmp) / "ganyu_face_shadow.png", Path(tmp) / "ganyu_neck_blend.png"
        run("-s", "res://tools/godot/bake_face_map.gd", "--", f"model={MODEL}",
            "tex=Face_Diffuse", f"out={face}", "blend=0.75")
        run("-s", "res://tools/godot/bake_face_neck_blend.gd", "--", f"model={MODEL}",
            "face=Face_Diffuse", "body=Body_Diffuse", f"out={neck}", "width=0.048", "tolerance=0.00016")
        for path in (face, neck):
            write_file(OUTPUT / path.name, path.read_bytes(), data_map=True)
    # Keep the local look with its maps so a checkout without the ZIP has no missing dependencies.
    write_file(OUTPUT / "Ganyu.tres", (ROOT / "tools/ganyu_pmx.tres.in").read_bytes())
    run("--import")
    run("-s", "res://tools/godot/check_ganyu_model.gd")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default=os.environ.get("GODOT"), help="Godot 4.7 .NET executable")
    args = parser.parse_args()
    if not args.godot:
        parser.error("Pass --godot or set GODOT to the Godot .NET executable")
    prepare(args.godot)
