from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


SPECS = {
    "sticker": {"size": (240, 240), "max_kb": 500, "png": True},
    "banner": {"size": (750, 400), "max_kb": 500, "png": False},
    "icon": {"size": (50, 50), "max_kb": 100, "png": True},
    "cover": {"size": (240, 240), "max_kb": 500, "png": True},
}


def cover_crop(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    target_w, target_h = size
    w, h = img.size
    target_ratio = target_w / target_h
    ratio = w / h
    if ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))
    return img.resize(size, Image.Resampling.LANCZOS)


def flatten(img: Image.Image, color: tuple[int, int, int]) -> Image.Image:
    img = img.convert("RGBA")
    bg = Image.new("RGBA", img.size, (*color, 255))
    bg.alpha_composite(img)
    return bg.convert("RGB")


def remove_border_key(img: Image.Image, threshold: int = 36) -> Image.Image:
    img = img.convert("RGBA")
    points = [
        img.getpixel((0, 0)),
        img.getpixel((img.width - 1, 0)),
        img.getpixel((0, img.height - 1)),
        img.getpixel((img.width - 1, img.height - 1)),
    ]
    key = tuple(sum(p[i] for p in points) // 4 for i in range(3))
    data = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = data[x, y]
            dist = abs(r - key[0]) + abs(g - key[1]) + abs(b - key[2])
            if dist <= threshold:
                data[x, y] = (r, g, b, 0)
            elif dist <= threshold * 2:
                data[x, y] = (r, g, b, int(a * (dist - threshold) / threshold))
    return img


def save_png(img: Image.Image, output: Path, compress_level: int = 1, optimize: bool = False) -> None:
    # PNG compression is lossless, but heavy optimization can create unnecessarily tiny
    # files. Default to a light compression level so outputs stay crisp and not
    # over-compressed; fall back to stronger compression only if the file is too large.
    img.save(output, format="PNG", optimize=optimize, compress_level=compress_level)


def save_png_under_limit(img: Image.Image, output: Path, max_kb: int) -> None:
    for compress_level, optimize in [(1, False), (3, False), (6, False), (9, True)]:
        save_png(img, output, compress_level=compress_level, optimize=optimize)
        if output.stat().st_size < max_kb * 1024:
            return


def save_jpeg_under_limit(img: Image.Image, output: Path, max_kb: int) -> None:
    rgb = flatten(img, (255, 242, 235)) if img.mode == "RGBA" else img.convert("RGB")
    for quality in [92, 88, 84, 80, 76, 72, 68, 64, 60]:
        rgb.save(output, format="JPEG", quality=quality, optimize=True, progressive=True)
        if output.stat().st_size < max_kb * 1024:
            return
    rgb.save(output, format="JPEG", quality=56, optimize=True, progressive=True)


def process(args: argparse.Namespace) -> Path:
    spec = SPECS[args.kind]
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    img = Image.open(args.input)
    img = img.convert("RGBA")
    img = cover_crop(img, spec["size"])

    if args.transparent:
        img = remove_border_key(img, args.key_threshold) if args.remove_border_key else img
        output = output.with_suffix(".png")
        save_png_under_limit(img, output, spec["max_kb"])
    elif args.kind == "banner":
        img = flatten(img, tuple(args.background))
        if output.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            output = output.with_suffix(".jpg")
        if output.suffix.lower() == ".png":
            save_png_under_limit(img, output, spec["max_kb"])
        else:
            save_jpeg_under_limit(img, output, spec["max_kb"])
    else:
        img = flatten(img, tuple(args.background))
        output = output.with_suffix(".png")
        save_png_under_limit(img, output, spec["max_kb"])

    if output.stat().st_size >= spec["max_kb"] * 1024 and args.kind in {"sticker", "banner"}:
        output = output.with_suffix(".jpg")
        save_jpeg_under_limit(img, output, spec["max_kb"])

    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Process WeChat sticker-pack images to required dimensions and file sizes.")
    parser.add_argument("--kind", choices=sorted(SPECS), required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--transparent", action="store_true", help="Preserve transparent PNG output, required for cover images.")
    parser.add_argument("--remove-border-key", action="store_true", help="Make a flat border/background color transparent.")
    parser.add_argument("--key-threshold", type=int, default=36)
    parser.add_argument("--background", nargs=3, type=int, default=(255, 242, 235), metavar=("R", "G", "B"))
    args = parser.parse_args()

    out = process(args)
    spec = SPECS[args.kind]
    with Image.open(out) as im:
        size = f"{im.size[0]}x{im.size[1]}"
        kb = out.stat().st_size / 1024
        ok = im.size == spec["size"] and kb < spec["max_kb"]
        print(f"{out} format={im.format} size={size} {kb:.1f}KB valid={ok}")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
