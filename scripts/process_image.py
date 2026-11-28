from __future__ import annotations

import argparse
from collections import deque
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps

from image_specs import FORMAT_BY_SUFFIX, PNG_AND_JPEG, SPECS, background_errors, check_image


def flatten(img: Image.Image, color: tuple[int, int, int]) -> Image.Image:
    img = img.convert("RGBA")
    bg = Image.new("RGBA", img.size, (*color, 255))
    bg.alpha_composite(img)
    return bg.convert("RGB")


def remove_border_key(img: Image.Image, threshold: int = 36) -> Image.Image:
    img = img.convert("RGBA")
    width, height = img.size
    pixels = img.load()
    corners = [pixels[0, 0], pixels[width - 1, 0], pixels[0, height - 1], pixels[width - 1, height - 1]]
    opaque_corners = [pixel for pixel in corners if pixel[3] == 255]
    if not opaque_corners:
        return img
    key = tuple(sum(pixel[i] for pixel in opaque_corners) // len(opaque_corners) for i in range(3))

    pending = deque((x, 0) for x in range(width))
    pending.extend((x, height - 1) for x in range(width))
    pending.extend((0, y) for y in range(1, height - 1))
    pending.extend((width - 1, y) for y in range(1, height - 1))
    visited = set()
    while pending:
        x, y = pending.popleft()
        if (x, y) in visited:
            continue
        visited.add((x, y))
        red, green, blue, alpha = pixels[x, y]
        if alpha:
            distance = abs(red - key[0]) + abs(green - key[1]) + abs(blue - key[2])
            if distance > threshold * 2:
                continue
            opacity = 0 if distance <= threshold else alpha * (distance - threshold) // threshold
            pixels[x, y] = (red, green, blue, opacity)

        for next_x, next_y in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= next_x < width and 0 <= next_y < height and (next_x, next_y) not in visited:
                pending.append((next_x, next_y))
    return img


def encode_png(img: Image.Image, max_bytes: int) -> bytes | None:
    for compress_level, optimize in [(1, False), (3, False), (6, False), (9, True)]:
        with BytesIO() as buffer:
            img.save(buffer, format="PNG", optimize=optimize, compress_level=compress_level)
            if buffer.tell() < max_bytes:
                return buffer.getvalue()
    return None


def encode_jpeg(img: Image.Image, max_bytes: int) -> bytes | None:
    for quality in range(92, 55, -4):
        with BytesIO() as buffer:
            img.save(buffer, format="JPEG", quality=quality, optimize=True, progressive=True)
            if buffer.tell() < max_bytes:
                return buffer.getvalue()
    return None


def process(args: argparse.Namespace) -> Path:
    spec = SPECS[args.kind]
    output = Path(args.output)
    if spec.background == "opaque" and (args.transparent or args.remove_border_key):
        raise ValueError("banner requires an opaque background")

    with Image.open(args.input, formats=PNG_AND_JPEG) as source:
        if getattr(source, "n_frames", 1) != 1:
            raise ValueError("input must be a single-frame PNG or JPG")
        img = ImageOps.exif_transpose(source).convert("RGBA")

    resample = Image.Resampling.LANCZOS
    if args.remove_border_key:
        img = remove_border_key(ImageOps.contain(img, spec.size, resample), args.key_threshold)

    min_alpha, max_alpha = img.getchannel("A").getextrema()
    if max_alpha == 0:
        raise ValueError("input has no visible content")
    if spec.background == "transparent" and min_alpha > 0:
        raise ValueError("cover needs a source with a transparent background")

    background = tuple(args.background)
    transparent = spec.background != "opaque" and (args.transparent or args.remove_border_key or min_alpha < 255)
    if spec.background == "opaque":
        img = ImageOps.fit(flatten(img, background), spec.size, resample)
    elif transparent:
        img = ImageOps.pad(img, spec.size, resample, color=(0, 0, 0, 0))
    else:
        img = ImageOps.pad(flatten(img, background), spec.size, resample, color=background)

    errors = background_errors(img, spec)
    if errors:
        raise ValueError(", ".join(errors))

    can_use_jpeg = not transparent and "JPEG" in spec.formats
    requested_format = FORMAT_BY_SUFFIX.get(output.suffix.lower())
    use_jpeg = can_use_jpeg and (requested_format == "JPEG" or (requested_format is None and args.kind == "banner"))
    data = None if use_jpeg else encode_png(img, spec.max_bytes)
    suffix = ".png"
    if data is None and can_use_jpeg:
        data = encode_jpeg(img, spec.max_bytes)
        suffix = output.suffix if requested_format == "JPEG" else ".jpg"
    if data is None:
        raise ValueError(f"could not encode image below {spec.max_kb}KB")

    output = output.with_suffix(suffix)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Process WeChat sticker-pack images to required dimensions and file sizes.")
    parser.add_argument("--kind", choices=sorted(SPECS), required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--transparent", action="store_true", help="Use a transparent PNG canvas.")
    parser.add_argument("--remove-border-key", action="store_true", help="Remove a flat background connected to the image edges.")
    parser.add_argument("--key-threshold", type=int, default=36)
    parser.add_argument("--background", nargs=3, type=int, default=(255, 242, 235), metavar=("R", "G", "B"))
    args = parser.parse_args()

    try:
        out = process(args)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.exit(1, f"{args.input}: {exc}\n")
    ok, info = check_image(out, SPECS[args.kind])
    print(f"{out.parent}: {info}")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
