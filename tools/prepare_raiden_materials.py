#!/usr/bin/env python3
"""R3: prepare the isolated Raiden material study from the pinned local package."""

import io
from collections import Counter

from PIL import Image, ImageDraw

from generate_material_id import raiden_ids
from prepare_raiden import MODELS, OUTPUT, PACKAGE, ROOT, SHA256
from static_pmx import make_glb, open_package, read_mesh, write_file

FOLDER = OUTPUT.parent / "r3"


def png(image):
    data = io.BytesIO()
    image.save(data, format="PNG")
    return data.getvalue()


def triangles(group):
    indices = group[1]
    for i in range(0, len(indices), 3):
        yield indices[i:i + 3]


def resolve_layers(vertices, groups, alpha):
    def key(triangle):
        # Separate PMX materials may have different indices and split normals.
        return tuple(sorted((vertices[i][0], vertices[i][2]) for i in triangle))

    if Counter(map(key, triangles(groups["发"]))) != Counter(map(key, triangles(groups["发sph+"]))):
        raise ValueError("Hair sphere layer no longer matches hair")
    del groups["发sph+"], groups["星目"]  # Sphere effect and inactive star expression.

    owners = {key(t): name for name in ("体", "下身") for t in triangles(groups[name])}
    shared = Counter()
    unique = []
    mask = Image.new("L", alpha.size)
    draw = ImageDraw.Draw(mask)
    for triangle in triangles(groups["肌"]):
        owner = owners.pop(key(triangle), None)
        if owner:
            shared[owner] += 1
        else:
            unique.extend(triangle)
            draw.polygon([(vertices[i][2][0] * alpha.width, vertices[i][2][1] * alpha.height)
                          for i in triangle], 255)
    if shared != {"体": 920, "下身": 284} or len(unique) != 1984 * 3:
        raise ValueError("Unexpected skin overlap")
    if sum(alpha.histogram(mask)[:255]):
        raise ValueError("Unique skin would need transparency")
    groups["肌"] = ("肌", unique)

    # Zero-based triangle ranges of whole connected components in the pinned PMX.
    # The braid ornaments and dress panels share source materials with hair and body.
    def split(source, target, ranges):
        atlas, indices = groups[source]
        extracted = []
        for start, stop in reversed(ranges):
            extracted[:0] = indices[start * 3:stop * 3]
            del indices[start * 3:stop * 3]
        groups[target] = (atlas, extracted)

    split("发", "BraidAccessory", [(0, 170), (2827, 2933)])
    split("体", "Dress", [(5209, 5806)])

    seen = set()
    for name, group in groups.items():
        for t in triangles(group):
            k = key(t)
            if k in seen:
                raise ValueError(f"Duplicate face in {name}")
            seen.add(k)
    if len(seen) != 21306:
        raise ValueError(f"Unexpected triangle count: {len(seen)}")


def main():
    with open_package(PACKAGE, SHA256) as archive:
        vertices, groups = read_mesh(archive.read(MODELS["Raiden"][0]), scale=1)
        images = {part: archive.read(f"tex/{part}.png") for part in ("面", "发", "肌", "衣")}
    skin = Image.open(io.BytesIO(images["肌"]))
    cloth = Image.open(io.BytesIO(images["衣"]))
    alpha = skin.getchannel("A")
    if cloth.getchannel("A").getextrema() != (255, 255):
        raise ValueError("Expected opaque clothing under skin")
    resolve_layers(vertices, groups, alpha)
    body = Image.composite(skin.convert("RGB"), cloth.convert("RGB"), alpha)
    atlases = {"面": "Face", "发": "Hair", "衣": "Body", "肌": "Body"}
    groups = {name: (atlases[atlas], indices) for name, (atlas, indices) in groups.items()}

    # Keep PMX UVs. Only the reviewed ID regions operate in the old flipped-V space.
    hair = Image.open(io.BytesIO(images["发"])).convert("RGB")
    for kind, atlas in (("body", body), ("hair", hair), ("dress", body)):
        reference = atlas.resize((1024, 1024), Image.Resampling.LANCZOS).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        ids = raiden_ids(reference, f"raiden_{kind}").transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        write_file(FOLDER / f"{kind}_id.png", png(ids.point(lambda i: i * 32)), data_map=True)
    for name, data in (("Face", images["面"]), ("Hair", images["发"]), ("Body", png(body))):
        write_file(FOLDER / f"Raiden_{name}.png", data)
    settings = FOLDER / "Raiden.glb.import"
    if not settings.exists():
        write_file(settings, b'[remap]\nimporter="scene"\n\n[params]\nmeshes/force_disable_compression=true\n')
    write_file(FOLDER / "Raiden.glb", make_glb(vertices, groups, "Raiden", ["Face", "Hair", "Body"]))
    write_file(FOLDER / "Raiden.tres", (ROOT / "tools/raiden_pmx.tres.in").read_bytes())
    print(f"{FOLDER} — {len(groups)} meshes, 21306 triangles, 3 atlases, 3 ID maps")


if __name__ == "__main__":
    main()
