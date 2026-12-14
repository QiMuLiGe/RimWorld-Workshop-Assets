"""Build one RimWorld localization cover from the original raster master."""
import argparse
import base64
import hashlib
import io
import json
from math import gcd
import os
from pathlib import Path
from statistics import median
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
from PIL import ImageColor, Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
MASTER_HASH = "afe00002c994b59ceaa30ca5fff59932c5a1932fba03062cf51b4705da97850c"
SIZE = (1672, 941)
WINDOW = (701, 231, 1619, 769)
# Rectangle endpoints are exclusive. Each mask is limited to its own field.
ORIGINAL = {"author": "风与黄昏 × ChatGPT", "version": "1.7"}
FIELDS = {
    "author": ((114,462,364,498), "STSONG.TTF", "STSong", 25, "#fff1cf", 0, 2, (0,0)),
    "version": ((172,827,255,880), "georgiab.ttf", "Georgia", 50, "#271324", 0, 2, (0,0)),
    "title_zh": ((41, 170, 606, 274), "STSONG.TTF", "STSong", 108, "#fff7ee", 2, 12, (0, -2)),
    "subtitle": ((112, 313, 542, 369), "STSONG.TTF", "STSong", 49, "#20141b", 1, 3, (0, 0)),
    "title_en": ((843, 57, 1183, 107), "georgiab.ttf", "Georgia", 48, "#fff5e8", 0, 3, (0, 0)),
}
PLACEHOLDER = (842, 329, 1450, 544)
FONT_DIR = Path(os.environ.get("COVER_FONT_DIR", Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"))
SVG = "{http://www.w3.org/2000/svg}"
INK = "{http://www.inkscape.org/namespaces/inkscape}"
ET.register_namespace("", SVG[1:-1])
ET.register_namespace("inkscape", INK[1:-1])


def save_png(image, path):
    image.save(path, format="PNG")


def png_bytes(image):
    result = io.BytesIO()
    save_png(image, result)
    return result.getvalue()


def detect_ink(master, box, light, dilation):
    area = master.crop(box)
    selected = Image.new("L", area.size)
    if light:
        selected.putdata([255 if max(rgb) > 122 and min(rgb) > 65 else 0 for rgb in (area.get_flattened_data() if hasattr(area, "get_flattened_data") else area.getdata())])
    else:
        selected.putdata([255 if rgb[0] < 161 and rgb[1] < 116 else 0 for rgb in (area.get_flattened_data() if hasattr(area, "get_flattened_data") else area.getdata())])
    selected = selected.filter(ImageFilter.MaxFilter(dilation * 2 + 1))
    mask = Image.new("L", SIZE)
    mask.paste(selected, box[:2])
    return mask


def repair_ink(image, mask, box, vertical=False):
    """Interpolate from the nearest unmasked pixels across each ink run."""
    if vertical:
        x0, y0, x1, y1 = box
        region = image.crop((x0-1, y0-1, x1+1, y1+1)).transpose(Image.Transpose.TRANSPOSE)
        local = mask.crop((x0-1, y0-1, x1+1, y1+1)).transpose(Image.Transpose.TRANSPOSE)
        repair_ink(region, local, (1, 1, region.width-1, region.height-1))
        image.paste(region.transpose(Image.Transpose.TRANSPOSE), (x0-1, y0-1))
        return
    x0, y0, x1, y1 = box
    source = image.copy().load()
    marks = mask.load()
    target = image.load()
    for y in range(y0, y1):
        x = x0
        while x < x1:
            if not marks[x, y]:
                x += 1
                continue
            start = x
            while x < x1 and marks[x, y]:
                x += 1
            left, right = source[start - 1, y], source[x, y]
            span = x - start + 1
            for xi in range(start, x):
                fraction = (xi - start + 1) / span
                target[xi, y] = tuple(round(a + (b - a) * fraction) for a, b in zip(left, right))


def clean_window_placeholder(master, cleaned):
    """Fit local sky surfaces around the glyphs and each registration mark."""
    regions = [(893, 400, 1410, 472), (844, 329, 902, 383),
               (1394, 329, 1450, 383), (844, 490, 902, 544),
               (1394, 490, 1450, 544)]
    mask = Image.new("L", SIZE)
    for left, top, right, bottom in regions:
        if not (PLACEHOLDER[0] <= left < right <= PLACEHOLDER[2] and
                PLACEHOLDER[1] <= top < bottom <= PLACEHOLDER[3]):
            raise ValueError("Window repair exceeds placeholder bounds")
        # Sample a collar outside each region, never drawing on the collar.
        pad = 12
        origin = (left - pad, top - pad)
        box = (*origin, right + pad, bottom + pad)
        source = master.crop(box)
        rgb = np.asarray(source, dtype=float)
        bright = source.getchannel("G").point(lambda g: 255 if g > 135 else 0)
        core = bright.filter(ImageFilter.MaxFilter(13))
        outer = core.filter(ImageFilter.MaxFilter(9))
        yy, xx = np.indices(rgb.shape[:2])
        u = 2 * xx / (source.width - 1) - 1
        v = 2 * yy / (source.height - 1) - 1
        terms = np.stack([np.ones_like(u), u, v, u*u, u*v, v*v,
                          u**3, u*u*v, u*v*v, v**3, u**4], axis=-1)
        sky = np.asarray(outer) == 0
        for _ in range(3):
            coefficients = np.linalg.lstsq(terms[sky], rgb[sky], rcond=None)[0]
            surface = terms @ coefficients
            sky &= np.max(np.abs(rgb-surface), axis=2) < 4
        # Feather the silhouette only. The source image is never blurred.
        opacity = np.asarray(outer.filter(ImageFilter.BoxBlur(3))).copy()
        opacity[:pad] = opacity[-pad:] = 0
        opacity[:, :pad] = opacity[:, -pad:] = 0
        # Carry local sky variations into the fit using two-dimensional
        # normalized neighbourhoods. Exclude every marked sample.
        residual = (rgb - surface) * sky[:, :, None]
        samples = np.dstack((residual, sky.astype(float)))
        for radius in (42, 21, 9):
            integral = np.pad(samples, ((1, 0), (1, 0), (0, 0))).cumsum(0).cumsum(1)
            x0, y0 = np.maximum(xx-radius, 0), np.maximum(yy-radius, 0)
            x1 = np.minimum(xx+radius+1, source.width)
            y1 = np.minimum(yy+radius+1, source.height)
            total = integral[y1,x1] - integral[y0,x1] - integral[y1,x0] + integral[y0,x0]
            count = total[:, :, 3:]
            adjustment = total[:, :, :3] / np.maximum(count, 1)
            if radius == 42:
                correction = adjustment
            else:
                correction += (adjustment-correction) * np.minimum(1, count/(radius*radius))
        surface += correction
        grain = np.random.default_rng(left + top * SIZE[0]).normal(0, .48, (*u.shape, 1))
        pixels = np.clip(np.rint(surface + grain), 0, 255).astype("uint8")
        alpha = Image.fromarray(opacity)
        cleaned.paste(Image.fromarray(pixels), origin, alpha)
        mask.paste(alpha, origin)
    save_png(mask, ASSETS / "masks" / "ink-window-placeholder.png")


def make_base(master):
    cleaned = master.copy()
    allowed = Image.new("L", SIZE)
    for key, (box, *_rest) in FIELDS.items():
        if key in ORIGINAL:
            continue
        ink = detect_ink(master, box, key != "subtitle", 7 if key == "title_zh" else 3)
        save_png(ink, ASSETS / "masks" / f"ink-{key}.png")
        if key == "title_zh":
            # Expand beyond the original letter edges to include the pink bloom.
            x0, y0, x1, y1 = box
            local = ink.crop(box).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(3))
            patch = Image.new("RGB", local.size)
            patch_pixels, opacity = patch.load(), local.load()
            samples = master.load()
            left, right = [
                tuple(round(median(samples[sample_x, sy][c] for sy in range(y0+8, y1-8)))
                      for c in range(3))
                for sample_x in (x0+5, x1-6)
            ]
            for y in range(local.height):

                for x in range(local.width):
                    position = x / (local.width - 1)
                    edge = min(1, x/10, (local.width-1-x)/10, y/3, (local.height-1-y)/3)
                    opacity[x, y] = round(opacity[x, y] * edge)
                    patch_pixels[x, y] = tuple(round(a + (b-a)*position) for a,b in zip(left,right))
            cleaned.paste(patch, box[:2], local)
            ink = Image.new("L", SIZE)
            ink.paste(local, box[:2])
            save_png(ink, ASSETS / "masks" / "ink-title_zh.png")
        else:
            repair_ink(cleaned, ink, box)
        allowed.paste(255, box)
    lower_jewel = Image.new("L", SIZE)
    draw = ImageDraw.Draw(lower_jewel)
    draw.polygon([(321, 263), (331, 263), (342, 284), (309, 284)], fill=255)
    cleaned.paste(master, (0, 0), lower_jewel)
    allowed.paste(0, (0, 0), lower_jewel)
    clean_window_placeholder(master, cleaned)
    window = Image.new("L", SIZE)
    window.paste(255, WINDOW)
    allowed.paste(255, WINDOW)
    save_png(window, ASSETS / "masks" / "window.png")

    save_png(cleaned, ASSETS / "background.png")
    return cleaned, window, allowed


def layout_text(key, text):
    box, filename, family, maximum, fill, stroke, inset, offset = FIELDS[key]
    font_path = ROOT / "fonts" / filename
    if not font_path.is_file():
        font_path = FONT_DIR / filename
    width, height = box[2] - box[0], box[3] - box[1]
    step = 19 if key == "title_zh" else 1 if key == "title_en" else 0
    for size in range(maximum, 13, -1):
        font = ImageFont.truetype(str(font_path), size)
        left, top, right, bottom = font.getbbox(text, anchor="ls", stroke_width=stroke)
        right += step * (len(text) - 1)
        if right - left <= width - 2 * inset and bottom - top <= height - 2 * inset:
            break
    else:
        raise ValueError(f"{key}: text exceeds its printable area")
    x = round((box[0] + box[2] - left - right) / 2) + offset[0]
    y = round((box[1] + box[3] - top - bottom) / 2) + offset[1]
    ink = Image.new("L", SIZE)
    draw = ImageDraw.Draw(ink)
    if step:
        for i, char in enumerate(text):
            position = x + font.getlength(text[:i]) + i * step
            draw.text((position, y), char, font=font, fill=255, anchor="ls",
                      stroke_width=stroke, stroke_fill=255)
    else:
        draw.text((x, y), text, font=font, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
    layer = Image.new("RGBA", SIZE)
    limits = Image.new("L", SIZE)
    limits.paste(255, box)
    if key in {"title_zh", "title_en"}:
        if key == "title_zh":
            shadow = Image.new("L", SIZE)
            shadow.paste(ink.filter(ImageFilter.GaussianBlur(5)), (0, 3))
            glow = Image.new("RGBA", SIZE, "#e051a2")
            glow.putalpha(ImageChops.multiply(shadow.point(lambda alpha: round(alpha * .72)), limits))
            layer.alpha_composite(glow)
        light, dark = map(ImageColor.getrgb, (fill, "#eeb77b" if key == "title_zh" else "#e6c49c"))
        gradient = Image.new("RGBA", SIZE)
        brush = ImageDraw.Draw(gradient)
        _, upper, _, lower = ink.getbbox()
        for row in range(upper, lower):
            factor = (row - upper) / max(1, lower - upper - 1)
            tone = tuple(round(a + (b-a)*factor) for a,b in zip(light,dark))
            brush.line((box[0], row, box[2], row), fill=(*tone, 255))
        gradient.putalpha(ink)
        layer.alpha_composite(gradient)
    else:
        face = Image.new("RGBA", SIZE, fill)
        face.putalpha(ink)
        layer.alpha_composite(face)
    bounds = layer.getbbox()
    if not bounds or any((bounds[0] < box[0], bounds[1] < box[1], bounds[2] > box[2], bounds[3] > box[3])):
        raise ValueError(f"{key}: text exceeded its bounds")
    return layer, {"x": str(x), "y": str(y), "font-size": str(size),
                   "font-family": family, "fill": fill, "letter-spacing": str(step),
                   "font-weight": "700" if filename == "georgiab.ttf" else "400",
                   "stroke": fill if stroke else "none", "stroke-width": str(stroke * 2),
                   "stroke-linejoin": "round", "paint-order": "stroke fill"}


def write_svg(background, picture, scaled, texts, path):
    svg = ET.Element(SVG + "svg", {"width": str(SIZE[0]), "height": str(SIZE[1]),
                                    "viewBox": f"0 0 {SIZE[0]} {SIZE[1]}"})
    defs = ET.SubElement(svg, SVG + "defs")
    if picture is not None:
        clip = ET.SubElement(defs, SVG + "clipPath", {"id": "window-mask"})
        x, y, right, bottom = WINDOW
        position = {"x": str(x), "y": str(y), "width": str(right-x), "height": str(bottom-y)}
        ET.SubElement(clip, SVG + "rect", position)
    
    def group(name):
        return ET.SubElement(svg, SVG + "g", {INK + "groupmode": "layer", INK + "label": name})

    def uri(image):
        return "data:image/png;base64," + base64.b64encode(png_bytes(image)).decode("ascii")

    ET.SubElement(group("固定母版底图"), SVG + "image", {
        "href": uri(background), "width": str(SIZE[0]), "height": str(SIZE[1])})
    if picture is not None:
        placement = {"x": str(x + (right-x-scaled.width)//2), "y": str(y + (bottom-y-scaled.height)//2),
                     "width": str(scaled.width), "height": str(scaled.height)}
        ET.SubElement(group("原 MOD 图片 · 蒙版"), SVG + "image", {
            "href": uri(picture), **placement, "preserveAspectRatio": "xMidYMid meet",
            "clip-path": "url(#window-mask)"})
    for key, text, attrs in texts:
        x0, y0, x1, y1 = FIELDS[key][0]
        clip = ET.SubElement(defs, SVG + "clipPath", {"id": f"clip-{key}"})
        ET.SubElement(clip, SVG + "rect", {"x": str(x0), "y": str(y0),
                                          "width": str(x1-x0), "height": str(y1-y0)})
        group_el = group(key)
        if key in ORIGINAL:
            if text == ORIGINAL[key]:
                group_el.set("style", "display:none")
            patch = clean_field(background, key)
            ET.SubElement(group_el, SVG + "image", {
                "href": uri(patch), "x": str(x0), "y": str(y0),
                "width": str(patch.width), "height": str(patch.height)})
        group_el.set("clip-path", f"url(#clip-{key})")
        if key in {"title_zh", "title_en"}:
            grad = ET.SubElement(defs, SVG + "linearGradient", {"id": f"grad-{key}", "x2": "0%", "y2": "100%"})
            ET.SubElement(grad, SVG + "stop", {"offset": "0%", "stop-color": attrs["fill"]})
            ET.SubElement(grad, SVG + "stop", {"offset": "100%", "stop-color": "#eeb77b" if key == "title_zh" else "#e6c49c"})
            attrs = {**attrs, "fill": f"url(#grad-{key})"}
            if key == "title_zh":
                attrs["stroke"] = attrs["fill"]
                effect = ET.SubElement(defs, SVG + "filter", {"id": "title-bloom", "x": "-10%", "y": "-20%", "width": "120%", "height": "145%"})
                ET.SubElement(effect, SVG + "feDropShadow", {"dx": "0", "dy": "3", "stdDeviation": "5", "flood-color": "#e051a2", "flood-opacity": ".72"})
                attrs["filter"] = "url(#title-bloom)"
        ET.SubElement(group_el, SVG + "text", attrs).text = text
    ET.ElementTree(svg).write(path, encoding="utf-8", xml_declaration=True)


def write_ora(path, layers, merged):
    image = ET.Element("image", {"w": str(SIZE[0]), "h": str(SIZE[1]), "version": "0.0.3",
                                 "name": "RimWorld Cover Template"})
    stack = ET.SubElement(image, "stack")
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("mimetype", "image/openraster", compress_type=zipfile.ZIP_STORED)
        for i, (name, layer) in enumerate(reversed(layers)):
            src = f"data/layer{i:02}.png"
            ET.SubElement(stack, "layer", {"name": name, "src": src, "x": "0", "y": "0",
                                            "opacity": "1.0", "visibility": "visible",
                                            "composite-op": "svg:src-over"})
            archive.writestr(src, png_bytes(layer))
        archive.writestr("stack.xml", ET.tostring(image, encoding="utf-8"))
        archive.writestr("mergedimage.png", png_bytes(merged))
        archive.writestr("Thumbnails/thumbnail.png", png_bytes(ImageOps.contain(merged, (256, 256))))


def clean_field(background, key):
    box = FIELDS[key][0]
    patch = background.copy()
    mask = detect_ink(background, box, key == "author", 2)
    repair_ink(patch, mask, box)
    return patch.crop(box)


def build(config_path, output_path):
    master_path = ASSETS / "master.png"
    if hashlib.sha256(master_path.read_bytes()).hexdigest() != MASTER_HASH:
        raise ValueError("Master PNG checksum differs from the approved input")
    master = Image.open(master_path).convert("RGB")
    if master.size != SIZE:
        raise ValueError("Master PNG has unexpected dimensions")
    config = json.loads(config_path.read_text(encoding="utf-8-sig"))
    config = {**ORIGINAL, **config}
    fields = {key: ("简体中文汉化补丁" if key == "subtitle" else config[key]) for key in FIELDS}
    for key, value in fields.items():
        if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 for c in value):
            raise ValueError(f"{key}: expected a nonempty single line")
    picture = ImageOps.exif_transpose(Image.open(ROOT / config["image"])).convert("RGBA")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    base, window, allowed = make_base(master)
    x, y, right, bottom = WINDOW
    divisor = gcd(*picture.size)
    unit_width, unit_height = picture.width // divisor, picture.height // divisor
    copies = min((right - x) // unit_width, (bottom - y) // unit_height)
    if copies:
        scaled = picture.resize((unit_width * copies, unit_height * copies), Image.Resampling.LANCZOS)
    else:
        scaled = ImageOps.contain(picture, (right - x, bottom - y), Image.Resampling.LANCZOS)
    insert = Image.new("RGBA", SIZE)
    insert.paste(scaled, (x + (right - x - scaled.width) // 2, y + (bottom - y - scaled.height) // 2))
    insert.putalpha(ImageChops.multiply(insert.getchannel("A"), window))
    layers = [("固定母版底图", base.convert("RGBA")), ("原 MOD 图片 · 已应用蒙版", insert)]
    texts = []
    for key, value in fields.items():
        layer, attributes = layout_text(key, value)
        if key in ORIGINAL:
            box = FIELDS[key][0]
            if value == ORIGINAL[key]:
                layer = Image.new("RGBA", SIZE)
                layer.paste(master.crop(box), box[:2])
            else:
                allowed.paste(255, box)
                patch = Image.new("RGBA", SIZE)
                patch.paste(clean_field(base, key), box[:2])
                layer = Image.alpha_composite(patch, layer)
        else:
            layer.putalpha(ImageChops.multiply(layer.getchannel("A"), allowed))
        layers.append((key, layer))
        texts.append((key, value, attributes))
    save_png(allowed, ASSETS / "masks" / "editable.png")
    result = layers[0][1].copy()
    for _, layer in layers[1:]:
        result.alpha_composite(layer)
    result = result.convert("RGB")
    difference = ImageChops.difference(master, result)
    channels = difference.split()
    changed = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2])
    outside = ImageChops.multiply(changed, ImageChops.invert(allowed))
    outside_count = sum(outside.histogram()[1:])
    if outside_count:
        raise RuntimeError(f"Fixed region changed: {outside_count} pixels")
    save_png(result, output_path)
    write_svg(base, picture, scaled, texts, output_path.with_suffix(".svg"))
    write_ora(output_path.with_suffix(".ora"), layers, result)
    verification = {
        "original_version_plaque": (36, 800, 298, 904),
        "original_author": (49, 449, 370, 505),
        "original_character_and_left_background": (12, 400, 609, 922),
        "original_spine": (612, 10, 667, 930),
    }
    if fields["version"] != ORIGINAL["version"]:
        del verification["original_version_plaque"]
    if fields["author"] != ORIGINAL["author"]:
        del verification["original_author"]
    protected = ImageChops.multiply(changed, ImageChops.invert(allowed))
    for label, region in verification.items():
        if protected.crop(region).getbbox():
            raise RuntimeError(f"Protected crop changed: {label}")
    report = {
        "protected_crop_checks": dict.fromkeys(verification, "pixel-identical"),
        "master_sha256": MASTER_HASH, "canvas": list(SIZE), "color_mode": result.mode,
        "modifiable_regions": {**{key: list(spec[0]) for key, spec in FIELDS.items() if fields[key] != ORIGINAL.get(key)}, "image": list(WINDOW)},
        "fixed_pixels": allowed.histogram()[0], "changed_pixels_outside_editable_regions": outside_count,
        "changed_pixels_total": sum(changed.histogram()[1:]), "source_image_size": list(picture.size),
        "composited_image_size": list(scaled.size)
    }
    output_path.with_suffix(".json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config" / "cover.json")
    parser.add_argument("--output", type=Path, default=ROOT / "output" / "prison-expanded.png")
    options = parser.parse_args()
    build(options.config, options.output)





