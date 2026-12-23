#!/usr/bin/env python3
"""T-20261224-004: 由 shots/ 下的 1440 截图合成 demo.gif（宽 900）。"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "shots"
FRAMES = [
    ("01-hero-1440.png", 1500),
    ("02-leaderboard-1440.png", 1300),
    ("03-taxonomy-1440.png", 1500),
    ("04-llm-modes-1440.png", 1500),
    ("05-ai-honeypot-1440.png", 1500),
    ("06-selection-1440.png", 1300),
]


def main():
    imgs = []
    for name, _ in FRAMES:
        im = Image.open(SHOTS / name).convert("RGB")
        w = 900
        h = round(im.height * w / im.width)
        im = im.resize((w, h), Image.LANCZOS)
        imgs.append(im.convert("P", palette=Image.ADAPTIVE, colors=160))
    out = SHOTS / "demo.gif"
    imgs[0].save(
        out,
        save_all=True,
        append_images=imgs[1:],
        duration=[d for _, d in FRAMES],
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"{out} {out.stat().st_size} bytes, frames={len(imgs)}, size={imgs[0].size}")


if __name__ == "__main__":
    main()
