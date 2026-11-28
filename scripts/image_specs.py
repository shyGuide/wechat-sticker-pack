from __future__ import annotations

from dataclasses import dataclass
from os import fstat
from pathlib import Path
from typing import Literal

from PIL import Image


@dataclass(frozen=True)
class ImageSpec:
    size: tuple[int, int]
    max_kb: int
    formats: tuple[str, ...]
    background: Literal["opaque", "transparent"] | None = None

    @property
    def max_bytes(self) -> int:
        return self.max_kb * 1024


PNG_AND_JPEG = ("PNG", "JPEG")
FORMAT_BY_SUFFIX = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG"}

SPECS = {
    "sticker": ImageSpec((240, 240), 500, PNG_AND_JPEG),
    "banner": ImageSpec((750, 400), 500, PNG_AND_JPEG, "opaque"),
    "icon": ImageSpec((50, 50), 100, ("PNG",)),
    "cover": ImageSpec((240, 240), 500, ("PNG",), "transparent"),
}


def background_errors(image: Image.Image, spec: ImageSpec) -> list[str]:
    min_alpha, max_alpha = image.convert("RGBA").getchannel("A").getextrema()
    if max_alpha == 0:
        return ["image is fully transparent"]
    if spec.background == "opaque" and min_alpha < 255:
        return ["background must be opaque"]
    if spec.background == "transparent" and min_alpha > 0:
        return ["background must include transparent pixels"]
    return []


def check_image(path: Path, spec: ImageSpec) -> tuple[bool, str]:
    errors = []
    try:
        with path.open("rb") as stream:
            with Image.open(stream, formats=PNG_AND_JPEG) as image:
                file_format = image.format
                if file_format not in spec.formats:
                    errors.append(f"expected {' or '.join(spec.formats)}")
                if FORMAT_BY_SUFFIX.get(path.suffix.lower()) != file_format:
                    errors.append("filename extension does not match image format")
                if getattr(image, "n_frames", 1) != 1:
                    errors.append("expected a single-frame image")
                image.load()
                width, height = image.size
                if image.size != spec.size:
                    errors.append(f"expected {spec.size[0]}x{spec.size[1]} pixels")
                errors.extend(background_errors(image, spec))

            if file_format == "PNG":
                stream.seek(0)
                with Image.open(stream, formats=("PNG",)) as png:
                    png.verify()
            byte_count = fstat(stream.fileno()).st_size
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        return False, f"{path.name}: cannot read as a PNG or JPG ({exc})"

    if byte_count >= spec.max_bytes:
        errors.append(f"file must be smaller than {spec.max_kb}KB")
    info = f"{path.name}: {file_format}, {width}x{height}, {byte_count / 1024:.1f}KB"
    return not errors, f"{info} · {', '.join(errors) if errors else 'OK'}"
