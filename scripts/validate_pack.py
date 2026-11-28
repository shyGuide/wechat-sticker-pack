from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


RULES = {
    "stickers": {"size": (240, 240), "max_kb": 500, "formats": {"PNG", "JPEG", "GIF"}, "required": True},
    "banner": {"size": (750, 400), "max_kb": 500, "formats": {"PNG", "JPEG"}, "required": True, "opaque": True},
    "icon": {"size": (50, 50), "max_kb": 100, "formats": {"PNG"}, "required": True},
    "cover": {"size": (240, 240), "max_kb": 500, "formats": {"PNG"}, "required": True, "transparent": True},
}


def has_alpha(im: Image.Image) -> bool:
    if im.mode in {"RGBA", "LA"}:
        return im.getchannel("A").getextrema()[0] < 255
    if im.mode == "P" and "transparency" in im.info:
        return True
    return False


def check_file(path: Path, rule: dict) -> tuple[bool, str]:
    try:
        im = Image.open(path)
    except Exception as exc:
        return False, f"{path.name}: cannot open ({exc})"

    kb = path.stat().st_size / 1024
    checks = [
        im.format in rule["formats"],
        im.size == rule["size"],
        kb < rule["max_kb"],
    ]
    alpha = has_alpha(im)
    if rule.get("transparent"):
        checks.append(alpha)
    if rule.get("opaque"):
        checks.append(not alpha)

    ok = all(checks)
    details = f"{path.name}: format={im.format}, size={im.size[0]}x{im.size[1]}, {kb:.1f}KB"
    if rule.get("transparent"):
        details += f", transparent={alpha}"
    if rule.get("opaque"):
        details += f", opaque={not alpha}"
    return ok, f"{details}, valid={ok}"


def iter_files(root: Path, section: str) -> list[Path]:
    directory = root / section
    if not directory.exists():
        return []
    return [p for p in sorted(directory.iterdir()) if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif"}]


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate WeChat static sticker-pack resources.")
    parser.add_argument("--root", required=True, help="Root directory containing stickers/banner/icon/cover subdirectories.")
    parser.add_argument("--allow-missing", action="store_true", help="Allow missing resource categories when the user explicitly excluded them.")
    args = parser.parse_args()

    root = Path(args.root)
    overall = True
    for section, rule in RULES.items():
        files = iter_files(root, section)
        if rule["required"] and not args.allow_missing and not files:
            overall = False
            print(f"{section}: missing")
            continue
        if not files:
            continue
        for path in files:
            ok, message = check_file(path, rule)
            overall = overall and ok
            print(f"{section}/{message}")

    raise SystemExit(0 if overall else 1)


if __name__ == "__main__":
    main()
