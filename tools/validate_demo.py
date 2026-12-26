#!/usr/bin/env python3
"""Build the demo without character data and optionally inspect exports from the original checkout."""

import argparse
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def run(directory, *args):
    result = subprocess.run(args, cwd=directory, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, timeout=180)
    # Godot can log a missing dependency while still returning success.
    if result.returncode or "ERROR:" in result.stdout:
        raise SystemExit(result.stdout + f"\nFailed: {args}")
    return result.stdout


def check_pack(path):
    with ZipFile(path) as pack:
        files = set(pack.namelist())
        required = {"project.binary", "shaders/genshin_toon.gdshader", "shaders/genshin_outline.gdshader"}
        required.update(f"scenes/{scene}.tscn.remap" for scene in ("main", "raiden_studio", "raiden_outdoor"))
        if missing := required - files:
            raise SystemExit(f"{path.name}: missing {sorted(missing)}")
        # Converted Godot resources can live outside their original directories.
        allowed = set()
        for name in files:
            if name.startswith(("materials/", "scenes/")) and name.endswith(".remap"):
                allowed.update(re.findall(r'="res://([^"]+)"', pack.read(name).decode()))
        for name in files:
            if name.startswith(("assets/", "looks/", "model-inbox/", "screenshots/")) or \
                    name.lower().endswith((".fbx", ".glb", ".gltf", ".pmx", ".zip")):
                raise SystemExit(f"{path.name}: unexpected file {name}")
            if name.startswith(".godot/imported/") and not Path(name).name.startswith(
                    ("icon.svg-", "metal_matcap.png-", "toon_outline.glsl-")):
                raise SystemExit(f"{path.name}: unexpected import {name}")
            if name.startswith(".godot/exported/") and name not in allowed:
                raise SystemExit(f"{path.name}: unexpected resource {name}")
        print(f"PASS {path.name}: {len(files)} entries")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default=os.environ.get("GODOT"))
    parser.add_argument("--exports", action="store_true", help="also export both desktop packs from this checkout")
    args = parser.parse_args()
    if not args.godot:
        parser.error("Pass --godot or set GODOT to the Godot .NET executable")
    godot = shutil.which(args.godot)
    if not godot:
        parser.error(f"Godot not found: {args.godot}")
    godot = str(Path(godot).resolve())
    with tempfile.TemporaryDirectory(prefix="shader-demo-") as tmp:
        clean = Path(tmp) / "project"
        for folder in ("scripts", "scenes", "materials", "shaders", "tools"):
            shutil.copytree(ROOT / folder, clean / folder, ignore=shutil.ignore_patterns("__pycache__"))
        for pattern in ("project.godot", "*.csproj", "*.sln", "icon.svg", "icon.svg.import"):
            for path in ROOT.glob(pattern):
                shutil.copy2(path, clean)
        run(clean, "dotnet", "build")
        run(clean, godot, "--headless", "--import")
        run(clean, godot, "--headless", "--quit-after", "5")
        output = run(clean, godot, "--headless", "-s", "res://tools/godot/check_demo.gd")
        if "Demo: PASS" not in output:
            raise SystemExit(output)
        print(output.strip())
        if args.exports:
            for preset in ("Linux", "Windows Desktop"):
                pack = Path(tmp) / f"{preset}.zip"
                run(ROOT, godot, "--headless", "--export-pack", preset, str(pack))
                check_pack(pack)


if __name__ == "__main__":
    main()
