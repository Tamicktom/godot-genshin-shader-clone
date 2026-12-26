#!/usr/bin/env python3
"""Prepare rigid PMX previews, or pass --godot to install the complete Raiden and sword."""

import argparse
import io
import subprocess
import json
from pathlib import Path

from PIL import Image

from static_pmx import make_glb, open_package, read_mesh, write_file

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "model-inbox/raiden-shogun/shogun.zip"
SHA256 = "14a3cdc510ebfccea584e71a30488332246cb82afa616a75da61e307ffbb845c"
OUTPUT = ROOT / "assets/raiden-shogun/official/r2"
# Source file, PMX vertices, triangles, material groups, BDEF1, BDEF2.
MODELS = {
    "Raiden": ("雷电将军.pmx", 20614, 25517, 23, 9125, 11489),
    "Sword": ("武器.pmx", 1566, 1850, 4, 1566, 0),
}


def bounds(rows):
    return [[min(axis), max(axis)] for axis in zip(*rows)]


def preview(archive, prefix, files):
    source, *expected = MODELS[prefix]
    report = dict(source=source, textures={})
    vertices, groups = read_mesh(archive.read(source), scale=1.0, inventory=report)
    actual = [len(vertices), report["triangles"], len(groups), report["bdef1"], report["bdef2"]]
    if actual != expected:
        raise ValueError(f"{source}: unexpected PMX inventory {actual}")
    report["bounds"] = bounds(position for position, _, _ in vertices)

    for name, (atlas, indices) in groups.items():
        material = report["materials"][name]
        used = set(indices)
        material.update(vertices=len(used), uv0=bounds(vertices[i][2] for i in used))
        if atlas in report["textures"]:
            continue
        data = archive.read(material["diffuse"])
        with Image.open(io.BytesIO(data)) as image:
            alpha = image.getchannel("A")
            report["textures"][atlas] = dict(size=image.size, alpha=alpha.getextrema())
        files[f"{prefix}_{atlas}.png"] = data

    files[f"{prefix}.glb"] = make_glb(vertices, groups, prefix, list(report["textures"]))
    return report


def main():
    files = {}
    with open_package(PACKAGE, SHA256) as archive:
        models = {prefix: preview(archive, prefix, files) for prefix in MODELS}
    inventory = dict(zip_sha256=SHA256, scale=1.0, axes=["X", "Y", "-Z"], models=models)
    files["inventory.json"] = (json.dumps(inventory, indent=2, ensure_ascii=False) + "\n").encode()
    # Default vertex compression collapses a short edge in 体. Seed only new imports.
    for prefix in models:
        settings = OUTPUT / f"{prefix}.glb.import"
        if not settings.exists():
            write_file(settings, b'[remap]\nimporter="scene"\n\n[params]\nmeshes/force_disable_compression=true\n')
    for name, contents in files.items():
        write_file(OUTPUT / name, contents)
    for prefix, model in models.items():
        print(f"{OUTPUT / prefix}.glb — {len(model['materials'])} groups, "
              f"{model['vertices']} source vertices, {model['triangles']} triangles")


def install(godot):
    import prepare_raiden_materials as materials
    import prepare_raiden_pose as pose
    import prepare_raiden_face as face
    import prepare_raiden_eyes as eyes
    import prepare_raiden_finish as finish

    def run(script, *args):
        subprocess.run([godot, "--headless", "--path", str(ROOT), "-s",
                        f"res://tools/godot/{script}.gd", "--", *args], check=True, timeout=90)

    # Check the package before invalidating the previous local installation.
    with open_package(PACKAGE, SHA256):
        pass
    final = OUTPUT.parent / "r8"
    final.mkdir(parents=True, exist_ok=True)
    marker = final / "ready.txt"
    marker.unlink(missing_ok=True)
    main()
    materials.main()
    pose.prepare()
    face.prepare(godot)
    eyes.prepare(godot, False, None)
    finish.prepare(godot)
    try:
        run("pack_raiden")
        for stage in ("--main", "--studio", "--outdoor"):
            run("check_raiden_model", stage)
        run("check_face_neck_plane")
    except BaseException:
        marker.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", help="Godot .NET executable for full installation (default: R2 previews only)")
    args = parser.parse_args()
    if args.godot:
        install(args.godot)
    else:
        main()
