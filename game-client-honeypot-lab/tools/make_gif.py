#!/usr/bin/env python3
"""T-20261224-008: compose shots/demo.gif from the 1440px dashboard screenshots (width 900)."""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "shots"
FRAMES = [
    ("01-hero-1440.png", 1700),
    ("02-design-1440.png", 1600),
    ("03-results-1440.png", 1600),
    ("04-behavior-1440.png", 1600),
    ("05-honeylog-1440.png", 1600),
    ("06-practices-1440.png", 1600),
]


def main() -> None:
    imgs = []
    for name, _ in FRAMES:
        im = Image.open(SHOTS / name).convert("RGB")
        w = 900
        h = round(im.height * w / im.width)
        im = im.resize((w, h), Image.LANCZOS)
        imgs.append(im.convert("P", palette=Image.ADAPTIVE, colors=160))
    out = SHOTS / "demo.gif"
    imgs[0].save(out, save_all=True, append_images=imgs[1:], duration=[d for _, d in FRAMES],
                 loop=0, optimize=True, disposal=2)
    print(f"{out} {out.stat().st_size} bytes, frames={len(imgs)}, size={imgs[0].size}")


if __name__ == "__main__":
    main()
