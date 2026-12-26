"""R7 checks at 1280 × 720. Camera boxes refer only to the isolated PMX study."""
from itertools import groupby

from PIL import Image, ImageChops, ImageDraw, ImageStat

from check_raiden_studio import load
from prepare_raiden import MODELS, PACKAGE, SHA256
from prepare_raiden_finish import CAPTURES, OUTPUT
from prepare_raiden_materials import triangles
from static_pmx import open_package, read_mesh


def shot(view, variant):
    return load(f"{view}_{variant}", CAPTURES)


def delta(view, a, b):
    return ImageChops.difference(shot(view, a), shot(view, b))


def changed(image, box, threshold=5):
    return sum(max(p) > threshold for p in image.crop(box).get_flattened_data())


def green(view, variant, box):
    return ImageStat.Stat(shot(view, variant).crop(box)).mean[1]


def matches_slot(pixel, color):
    return max(abs(x - y) for x, y in zip(pixel, color)) <= 4


def check(label, condition):
    if not condition:
        raise SystemExit("FAIL: " + label)
    print("PASS:", label)


def check_uv():
    # Rasterize the pinned PMX a second time, independently of the GLB importer.
    with open_package(PACKAGE, SHA256) as package:
        parts = [read_mesh(package.read(MODELS[k][0]), scale=1) for k in ("Raiden", "Sword")]
    for (vertices, groups), kind, names in zip(parts, ("body", "weapon"),
            (("体", "左袖", "右袖", "蝴蝶结"), ("材质1", "AL2", "AL3")), strict=True):
        mask = Image.open(OUTPUT / (kind + "_emission.png"))
        ids = Image.open(OUTPUT / (kind + "_id.png"))
        for name in names:
            used = Image.new("L", mask.size)
            draw = ImageDraw.Draw(used)
            for tri in triangles(groups[name]):
                draw.polygon([(vertices[i][2][0] * mask.width, vertices[i][2][1] * mask.height)
                              for i in tri], 255)
            lit = sum(mask.histogram(used)[100:])
            area = used.histogram()[255]
            fabric = name in ("左袖", "右袖", "蝴蝶结")
            active = Image.open(OUTPUT / "fabric_id.png") if fabric else ids
            metal = active.histogram(used.resize(active.size, Image.Resampling.NEAREST))[128]
            print(f"{name} emission {lit}/{area}, metal {metal}")
            if name == "AL2":
                check("blade strokes only", 0.15 < lit / area < 0.45 and metal == 0)
            elif name == "AL3":
                check("violet guard inset", lit == area and metal == 0)
            elif name == "材质1":
                check("inlays and warm fittings", 0.01 < lit / area < 0.06 and metal > 100000)
            elif name == "体":
                check("body emblems", 0.005 < lit / area < 0.025)
            else:
                check(name + " stays fabric", lit == 0 and metal == 0)
    grip = (320, 594, 355, 606)
    check("matte grip", not mask.crop(grip).getbbox() and 128 not in ids.crop(grip).get_flattened_data())
    check("gold guard orientation", ids.crop((640, 894, 655, 904)).getextrema() == (128, 128))


def studio():
    check_uv()
    for view, box, color in [
        ("face", (655, 344, 680, 365), (137, 218, 255)),
        ("face", (803, 345, 820, 361), (137, 218, 255)),
        ("face", (670, 160, 740, 190), (211, 160, 255)),
        ("sleeve", (515, 325, 650, 530), (137, 255, 255)),
        ("guard", (650, 100, 678, 124), (255, 97, 179)),
        ("guard", (549, 387, 570, 402), (89, 160, 255)),
    ]:
        sample = shot(view, "dbg_slot").crop(box)
        hits = sum(matches_slot(pixel, color) for pixel in sample.get_flattened_data())
        check(f"{view} slot {color}", hits >= 0.95 * sample.width * sample.height)

    for view, area in (("braid", (545, 120, 800, 650)), ("face", (590, 90, 870, 280))):
        check(view + " hair contact", changed(delta(view, "ramp", "nohairao"), area) > 200)
        check(view + " tint", green(view, "dbg_hair_light", area) > 5)
    panel = (490, 340, 650, 535)
    check("embroidered silk", changed(delta("cloth_front", "ramp", "nosilk"), panel) > 1000
          and not changed(shot("sleeve", "metalmask"), panel))
    check("outfit contact", changed(delta("obi", "ramp", "noao"), (395, 90, 860, 465)) > 5000)
    check("contact fades below belt", green("obi", "dbg_outfit_ao", (531, 453, 807, 487)) > 10
          and green("obi", "dbg_outfit_ao", (531, 639, 807, 699)) < 5)
    # With bloom disabled on both sides, only actual emitters may brighten.
    emblem = delta("obi", "noglow", "noemis")
    x0, y0, x1, y1 = emblem.getbbox() or (0, 0, 0, 0)
    check("emission within emblem", 460 <= x0 < x1 <= 540 and 220 <= y0 < y1 <= 312
          and changed(emblem, (460, 220, 540, 312)) > 2000)
    check("no light on sleeve", not changed(delta("sleeve", "noglow", "noemis"), (446, 80, 675, 665)))
    check("palm preserved", not changed(delta("palm", "noglow", "noemis"), (250, 140, 900, 540)))
    blade = (500, 260, 800, 675)
    slots = shot("sword", "dbg_slot").crop(blade)
    emission = delta("sword", "noglow", "noemis").crop(blade)
    visible = [max(diff) for slot, diff in zip(slots.get_flattened_data(), emission.get_flattened_data())
               if matches_slot(slot, (89, 160, 255))]
    lit = sum(value > 5 for value in visible)
    check(f"emissive strokes on visible blade {lit}/{len(visible)}",
          len(visible) > 6000 and 0.2 < lit / len(visible) < 0.6)
    for view, box in (("guard", (300, 80, 800, 610)), ("obi", (390, 120, 650, 400))):
        for variant in ("emis_locate", "noglow", "nometal"):
            check(view + " " + variant, changed(delta(view, "ramp", variant), box) > 1000)
    for view, box in (("guard_backlight", (325, 110, 715, 515)),
                      ("braid_backlight", (552, 158, 793, 650))):
        mask = shot(view, "comp_mask").crop(box).getchannel("R")
        check(view + " mask foreground and background", mask.histogram()[255] > 12000
              and mask.histogram()[0] > 2000)
        check(view + " compositor", changed(delta(view, "ramp", "nocomp"), box) > 500)
        hull = changed(delta(view, "ramp", "nohull"), box)
        check(view + " hull ownership", hull > 1200 if view.startswith("braid") else hull == 0)


def cloth():
    panel = (455, 330, 672, 545)
    fold = (680, 170, 710, 190)
    sash = (740, 170, 770, 190)
    for view, box, channel in (("fold", fold, 0), ("sleeve", panel, 1)):
        weights = ImageStat.Stat(shot(view, "dbg_cloth_shadow").crop(box)).mean
        check(view + " signed control", weights[channel] > 100 and weights[1-channel] < 10)
    for variant in ("shade_p37", "shade"):
        image = shot("sleeve", variant).crop(panel)
        mid = sum(image.getchannel("G").histogram()[30:226]) / (image.width * image.height)
        check(f"{variant} intermediate coverage {mid:.1%}", mid > 0.60 if variant == "shade_p37" else mid < 0.25)
    front, key, side = [green(view, "shade", panel) for view in ("cloth_front", "sleeve", "cloth_side")]
    check("sleeve follows sun", front > key + 10 and key > side + 30)
    check("sash in shadow", green("obi", "shade_p37", sash) - green("obi", "shade", sash) > 120)
    for hour in ("", "sunset_"):
        a, b = hour + "p37", hour + "p38"
        for view, box, sign in (("fold", fold, -1), ("sleeve", panel, 1),
                                ("sleeve", (430, 680, 460, 700), -1), ("obi", sash, -1)):
            change = green(view, b, box) - green(view, a, box)
            check(f"{b} {view} {box} {change:+.1f}", sign * change > 7)
        check(b + " hand and guard preserved", not changed(delta("sleeve", a, b), (210, 0, 404, 490), 2))
        check(b + " gold, emblem and cord preserved", all(not changed(delta("obi", a, b), region, 2)
              for region in ((400, 140, 450, 175), (470, 239, 532, 294), (657, 258, 810, 290))))
    check("cover cancels cloth bias", delta("obi_cover", "p38", "p37").getbbox() is None)


def reflections():
    fringe = (600, 125, 850, 178)
    mask = shot("face", "dbg_reflections").crop(fringe).getchannel("R")
    occupied = (mask.crop((x, 0, x+1, mask.height)).getextrema()[1] > 90 for x in range(mask.width))
    widths = [sum(group) for present, group in groupby(occupied) if present]
    check(f"fringe groups {widths}", sum(w >= 32 for w in widths) >= 2 and sum(4 <= w <= 12 for w in widths) >= 2)
    side = shot("fringe_side", "dbg_reflections").crop((535, 110, 740, 175))
    check("side strokes", sum(side.getchannel("R").histogram()[100:]) > 500)
    box = (390, 120, 648, 397)
    finish = shot("obi", "dbg_finish").crop(box)
    for a, b in (("noreflections", "ramp"), ("sunset_noreflections", "sunset")):
        for view in ("face", "back"):
            change = ImageChops.subtract(shot(view, b), shot(view, a)).crop(fringe)
            check(view + " " + b + " hair strokes", sum(change.getchannel("G").histogram()[23:]) > 75)
            check(view + " " + b + " irises and cheek", not changed(delta(view, b, a), (643, 330, 842, 442), 0))
        samples = zip(*(shot("obi", v).crop(box).get_flattened_data() for v in (a, b)), finish.get_flattened_data())
        gold = [(x, y) for x, y, c in samples if c[0] > 233 and max(c[1:]) < 35]
        dark = [sum(pair[i][1] < 110 for pair in gold) for i in (0, 1)]
        bright = [sum(pair[i][1] > 160 for pair in gold) for i in (0, 1)]
        check(f"{b} gold {dark=} {bright=}", len(gold) > 12000 and dark[1] < 0.75 * dark[0]
              and bright[1] > 1.5 * bright[0] and sum(min(y) > 230 for _, y in gold) < 20)
        check(b + " emblem preserved", not changed(delta("obi", a, b), (470, 239, 532, 294), 2))
    bands = shot("obi", "dbg_reflections").crop(box)
    broad = sum(bands.getchannel("G").histogram()[141:])
    flash = sum(g > 110 and b > 180 for _, g, b in bands.get_flattened_data())
    check(f"gold flash {flash}/{broad}", 20 < flash < 0.08 * broad)
