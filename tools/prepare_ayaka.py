#!/usr/bin/env python3
"""Build the local, static lookdev GLB from the inspected Ayaka ZIP (Python 3.11+)."""

from pathlib import Path

from static_pmx import make_glb, open_package, read_mesh, write_file

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "model-inbox/ayaka/ayaka.zip"
SHA256 = "80c7f4910ccb91ebaffe5ab8fd815cc43a36a5a6d9b773d27741d7b5ea73089b"
OUTPUT = ROOT / "assets/ayaka/official"
ATLASES = ("发", "服", "肌", "面")


def main():
    with open_package(PACKAGE, SHA256) as archive:
        files = {f"Ayaka_{key}.png": archive.read(f"tex/{key}.png") for key in ATLASES}
        vertices, groups = read_mesh(archive.read("神里绫华.pmx"), scale=.01)

    # Duplicated hair shells hidden by the original scene.
    del groups["髮spa+"], groups["前髮spa+"]
    groups["服"][1].extend(groups.pop("新規")[1])
    if len(groups) != 23 or sum(len(g[1]) for g in groups.values()) != 23388 * 3:
        raise ValueError("Unexpected visible mesh inventory")
    files["Ayaka.glb"] = make_glb(vertices, groups, "Ayaka", ATLASES)
    for name, contents in files.items():
        write_file(OUTPUT / name, contents)
    print(f"{OUTPUT}/Ayaka.glb — 23 meshes, 23388 triangles, static pose, 4 external textures")


if __name__ == "__main__":
    main()
