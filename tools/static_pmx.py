"""Static PMX 2.0 subset shared by the SHA-256 pinned local packages."""

import hashlib
import io
import json
import math
import struct
import zipfile
from pathlib import Path
from urllib.parse import quote


def open_package(package, sha256):
    if not package.is_file():
        raise SystemExit(f"Missing local package: {package}")
    data = package.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha256:
        raise SystemExit(f"Unrecognized ZIP: {package}. Check the package version before converting.")
    return zipfile.ZipFile(io.BytesIO(data), metadata_encoding="gb18030")


def read_mesh(data, scale, offset_y=0.0, *, inventory=None, influences=None):
    """Read through the material table, optionally recording metadata before filtering."""
    stream = io.BytesIO(data)

    def read(fmt):
        layout = struct.Struct("<" + fmt)
        return layout.unpack(stream.read(layout.size))

    def count():
        value, = read("i")
        if value < 0:
            raise ValueError("Negative PMX count")
        return value

    def text():
        return stream.read(count()).decode("utf-16-le")

    header = read("4sf9B")
    # Only the sword uses one-byte bone and rigid-body indices.
    if header[:8] != (b"PMX ", 2.0, 8, 0, 0, 2, 1, 1) or header[8:] not in ((2, 1, 2), (1, 1, 1)):
        raise ValueError("Unexpected PMX layout")
    bone_bytes = header[8]
    weights = [0, 0]
    for _ in range(4):
        text()  # Model names and comments.
    vertices = []
    normal_lengths = []
    for _ in range(count()):
        x, y, z, nx, ny, nz, u, v = read("8f")
        mode, = read("B")
        if mode not in (0, 1):
            raise ValueError(f"Unsupported PMX weight mode {mode}")
        weights[mode] += 1
        # BDEF1: one index. BDEF2: two indices and a float. Both end with edge scale.
        if influences is None:
            stream.seek(bone_bytes if mode == 0 else 2 * bone_bytes + 4, 1)
        else:
            index = "h" if bone_bytes == 2 else "b"
            if mode == 0:
                influences.append(((read(index)[0], 1.0),))
            else:
                a, b, weight = read(index * 2 + "f")
                if not 0 <= weight <= 1:
                    raise ValueError("Invalid BDEF2 weight")
                influences.append(((a, weight), (b, 1 - weight)))
        stream.seek(4, 1)
        length = math.hypot(nx, ny, nz)
        if not length or not all(map(math.isfinite, (x, y, z, length, u, v))):
            raise ValueError("Invalid position, normal or UV")
        if inventory is not None:
            normal_lengths.append(length)
        vertices.append(((x * scale, y * scale + offset_y, -z * scale),
                         (nx / length, ny / length, -nz / length), (u, v)))

    indices = read(f"{count()}H")
    if any(index >= len(vertices) for index in indices):
        raise ValueError("Vertex index outside PMX buffer")
    textures = [text() for _ in range(count())]
    if inventory is not None:
        inventory.update(vertices=len(vertices), triangles=len(indices) // 3, bone_bytes=bone_bytes,
                         bdef1=weights[0], bdef2=weights[1], materials={})
    groups = {}
    start = 0
    for _ in range(count()):
        name = text()
        text()  # English name.
        alpha, flags = read("12xf28xB20x")  # Diffuse alpha and drawing flags.
        texture, sphere, mode, shared, toon = read("bbbBb")
        if name in groups or not 0 <= texture < len(textures):
            raise ValueError(f"Duplicate material or invalid diffuse texture: {name}")
        if not -1 <= sphere < len(textures) or (not shared and not -1 <= toon < len(textures)):
            raise ValueError(f"Invalid PMX auxiliary texture: {name}")
        text()  # Memo.
        end = start + count()
        if end == start or end > len(indices) or end % 3:
            raise ValueError(f"Invalid PMX triangle range: {name}")
        faces = indices[start:end]
        if inventory is not None:
            lengths = [normal_lengths[i] for i in faces]
            inventory["materials"][name] = dict(
                first_triangle=start // 3, triangles=(end - start) // 3,
                source_normal_length=[min(lengths), max(lengths)],
                diffuse=textures[texture], alpha=alpha, flags=flags,
                sphere=textures[sphere] if sphere >= 0 else None, sphere_mode=mode,
                toon_shared=bool(shared), toon=toon if shared else textures[toon] if toon >= 0 else None)
        start = end
        triangles = []
        groups[name] = (Path(textures[texture]).stem, triangles)
        for i in range(0, len(faces), 3):
            a, b, c = faces[i:i + 3]
            triangles.extend((a, c, b))  # Reflecting Z reverses winding.
    if start != len(indices):
        raise ValueError("Material ranges do not cover the index buffer")
    return vertices, groups


def make_glb(vertices, groups, prefix, atlases):
    """Write one indexed mesh per slot candidate, retaining source UVs and split normals."""
    binary = bytearray()
    views, accessors, meshes, nodes = [], [], [], []

    def accessor(rows, fmt, kind, bounds=False):
        layout = struct.Struct("<" + fmt)
        offset = len(binary)
        for row in rows:
            binary.extend(layout.pack(*row))
        views.append(dict(buffer=0, byteOffset=offset, byteLength=len(binary) - offset))
        binary.extend(bytes(-len(binary) % 4))
        info = dict(bufferView=len(views) - 1, type=kind, count=len(rows),
                    componentType=5123 if fmt == "H" else 5126)
        if bounds:
            info.update(min=list(map(min, zip(*rows))), max=list(map(max, zip(*rows))))
        accessors.append(info)
        return len(accessors) - 1

    for name, (atlas, indices) in groups.items():
        local = {index: i for i, index in enumerate(dict.fromkeys(indices))}
        positions, normals, uvs = zip(*(vertices[index] for index in local))
        attributes = dict(POSITION=accessor(positions, "3f", "VEC3", True),
                          NORMAL=accessor(normals, "3f", "VEC3"),
                          TEXCOORD_0=accessor(uvs, "2f", "VEC2"))
        faces = accessor([(local[index],) for index in indices], "H", "SCALAR")
        nodes.append(dict(name=name, mesh=len(meshes)))
        meshes.append(dict(name=name, primitives=[dict(attributes=attributes, indices=faces, material=atlases.index(atlas))]))

    document = dict(
        asset={"version": "2.0"}, scene=0, scenes=[dict(nodes=list(range(len(nodes))))],
        nodes=nodes, meshes=meshes, accessors=accessors, bufferViews=views,
        buffers=[dict(byteLength=len(binary))],
        images=[dict(uri=quote(f"{prefix}_{name}.png")) for name in atlases],
        textures=[dict(source=i) for i in range(len(atlases))],
        materials=[dict(name=name, pbrMetallicRoughness=dict(baseColorTexture=dict(index=i), metallicFactor=0))
                   for i, name in enumerate(atlases)],
    )
    encoded = json.dumps(document, separators=(",", ":")).encode()
    encoded += b" " * (-len(encoded) % 4)
    return (struct.pack("<4sIII4s", b"glTF", 2, 28 + len(encoded) + len(binary), len(encoded), b"JSON")
            + encoded + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


def write_file(path, contents, *, data_map=False, lossless=False):
    """Preserve existing import settings and avoid reimporting unchanged files."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_bytes() != contents:
        path.write_bytes(contents)
    settings = path.with_suffix(path.suffix + ".import")
    if path.suffix == ".png" and not settings.exists():
        mode = 0 if data_map or lossless else 2
        mipmaps = "false" if data_map else "true"
        settings.write_text('[remap]\nimporter="texture"\n\n[params]\n'
                            f'compress/mode={mode}\nmipmaps/generate={mipmaps}\ndetect_3d/compress_to=0\n')
