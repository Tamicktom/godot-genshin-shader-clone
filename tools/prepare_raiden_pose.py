#!/usr/bin/env python3
"""R4: bake one static arm pose for the pinned package. Keep R3's UVs and atlases."""

import io
import math

from PIL import Image

from prepare_raiden import MODELS, OUTPUT, PACKAGE, SHA256
from prepare_raiden_materials import resolve_layers
from static_pmx import make_glb, open_package, read_mesh, write_file

FOLDER = OUTPUT.parent / "r4"
# Rest pivots of 右腕 (59) and 右手首 (69) in the reflected, Y-up frame.
ARM = (-1.43091881, 17.07110023, 0.00582608)
WRIST = (-5.64371109, 13.80907345, -0.03213625)


def rotate(a, b, degrees):
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    return c * a - s * b, s * a + c * b


def raise_arm(point, pivot):
    x, y, z = point
    dx, dy = rotate(x - pivot[0], y - pivot[1], -38)
    return pivot[0] + dx, pivot[1] + dy, z


def pose(vertices, groups, influences):
    wrist = raise_arm(WRIST, ARM)
    sleeve = set(groups["右袖"][1] + groups["饰品2"][1])
    floor = min(p[1] for p, _, _ in vertices)
    for i, ((point, normal, uv), weights) in enumerate(zip(vertices, influences, strict=True)):
        # Blend only the shoulder into the fixed torso. Keep the fingers rigid.
        weight = sum(w for bone, w in weights if 59 <= bone <= 90 or 282 <= bone <= 302)
        if weight:
            x, y, z = raise_arm(point, ARM)
            nx, ny, nz = raise_arm(normal, (0, 0, 0))
            # The hanging cloth and its ornaments do not follow the palm roll.
            roll = 0
            if i in sleeve:
                roll = -58
            elif any(65 <= bone <= 90 and w for bone, w in weights):
                roll = 90
            dy, dz = rotate(y - wrist[1], z - wrist[2], roll)
            ny, nz = rotate(ny, nz, roll)
            moved = (x, wrist[1] + dy, wrist[2] + dz)
            point = tuple(a + weight * (b - a) for a, b in zip(point, moved))
            normal = tuple(a + weight * (b - a) for a, b in zip(normal, (nx, ny, nz)))
            length = math.hypot(*normal)
            normal = tuple(v / length for v in normal)
        vertices[i] = ((point[0], point[1] - floor, point[2]), normal, uv)
    print("Raised wrist:", wrist[0], wrist[1] - floor, wrist[2])


def prepare(folder=FOLDER, *, adjust_hair=None):
    if not (OUTPUT / "Sword.glb").is_file() or not (OUTPUT.parent / "r3/Raiden.tres").is_file():
        raise SystemExit("Run tools/prepare_raiden.py and tools/prepare_raiden_materials.py first")
    influences = []
    with open_package(PACKAGE, SHA256) as archive:
        vertices, groups = read_mesh(archive.read(MODELS["Raiden"][0]), scale=1, influences=influences)
        alpha = Image.open(io.BytesIO(archive.read("tex/肌.png"))).getchannel("A")
    resolve_layers(vertices, groups, alpha)
    pose(vertices, groups, influences)
    if adjust_hair:
        adjust_hair(vertices, groups)
    atlases = {"面": "Face", "发": "Hair", "衣": "Body", "肌": "Body"}
    groups = {name: (atlases[atlas], indices) for name, (atlas, indices) in groups.items()}
    settings = folder / "Raiden.glb.import"
    if not settings.exists():
        write_file(settings, b'[remap]\nimporter="scene"\n\n[params]\nmeshes/force_disable_compression=true\n')
    write_file(folder / "Raiden.glb", make_glb(vertices, groups, "../r3/Raiden", ["Face", "Hair", "Body"]))


if __name__ == "__main__":
    prepare()
