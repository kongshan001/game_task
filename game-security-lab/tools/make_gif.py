#!/usr/bin/env python3
"""Compose shots/demo.gif from the 1440px dashboard screenshots (width 960, <=8MB)."""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "shots"
FRAMES = [
    ("01-hero-1440.png", 1800),
    ("02-rounds-1440.png", 1800),
    ("03-redblue-1440.png", 1800),
    ("04-behavior-1440.png", 1800),
    ("05-rating-1440.png", 1800),
    ("07-light-1440.png", 1500),
]


def main() -> None:
    imgs = []
    for name, _ in FRAMES:
        im = Image.open(SHOTS / name).convert("RGB")
        w = 960
        h = round(im.height * w / im.width)
        im = im.resize((w, h), Image.LANCZOS)
        imgs.append(im.convert("P", palette=Image.ADAPTIVE, colors=160))
    out = SHOTS / "demo.gif"
    imgs[0].save(out, save_all=True, append_images=imgs[1:], duration=[d for _, d in FRAMES],
                 loop=0, optimize=True, disposal=2)
    print(f"{out} {out.stat().st_size} bytes, frames={len(imgs)}, size={imgs[0].size}")


if __name__ == "__main__":
    main()
