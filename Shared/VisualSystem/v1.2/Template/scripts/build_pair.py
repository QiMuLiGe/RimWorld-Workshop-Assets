"""Build a cover and its matching transparent header from one configuration."""
import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
import build_cover as cover


def build_header(config, destination):
    base = Image.open(cover.ASSETS / "header-base.png").convert("RGBA")
    cover.SIZE = base.size
    cover.FIELDS = {
        "title_zh": ((597, 434, 1576, 564), "STSONG.TTF", "STSong", 149, "#fff7ee", 2, 14, (0, 0)),
        "title_en": ((756, 572, 1413, 610), "georgiab.ttf", "Georgia", 31, "#fff4de", 0, 4, (0, 0)),
    }
    result = base.copy()
    texts = []
    for key in cover.FIELDS:
        value = config[key].upper() if key == "title_en" else config[key]
        layer, attrs = cover.layout_text(key, value)
        result.alpha_composite(layer)
        texts.append((key, value, attrs))
    result.putalpha(base.getchannel("A"))
    result.save(destination / "header.png")
    cover.write_svg(base, None, None, texts, destination / "header.svg")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=cover.ROOT / "config/cover.json")
    parser.add_argument("--out", type=Path, default=cover.ROOT / "generated")
    args = parser.parse_args()
    data = json.loads(args.config.read_text(encoding="utf-8-sig"))
    cover.build(args.config, args.out / "cover.png")
    build_header(data, args.out)
