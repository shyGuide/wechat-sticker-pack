from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path

from image_specs import SPECS, check_image


COMPANION_ASSETS = ("banner", "icon", "cover")
STICKER_SEQUENCE = re.compile(r"^([0-9]+)(?:_|$)")


def list_assets(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    return sorted(
        path for path in directory.iterdir()
        if path.is_file()
        and not path.name.startswith(".")
        and path.name.lower() not in {"thumbs.db", "desktop.ini"}
    )


def sequence_errors(files: list[Path], count_ok: bool) -> list[str]:
    counts = Counter(
        int(match.group(1))
        for path in files
        if (match := STICKER_SEQUENCE.match(path.stem))
    )
    problems = [("duplicate numbers", {number for number, count in counts.items() if count > 1})]
    if counts and count_ok and sum(counts.values()) == len(files):
        expected = set(range(1, len(files) + 1))
        problems.extend([
            ("missing numbers", expected - counts.keys()),
            ("out-of-range numbers", counts.keys() - expected),
        ])
    return [
        f"{label}: {', '.join(f'{number:02d}' for number in sorted(numbers))}"
        for label, numbers in problems if numbers
    ]


def validate_section(files: list[Path], kind: str, section: str, expected: int | None) -> bool:
    count_ok = len(files) == expected if expected is not None else bool(files)
    if not count_ok:
        requirement = f"exactly {expected}" if expected is not None else "at least one"
        print(f"{section}: expected {requirement} image(s), found {len(files)}")
    naming_errors = sequence_errors(files, count_ok) if kind == "sticker" else []
    for message in naming_errors:
        print(f"{section}: {message}")
    images_ok = True
    for path in files:
        ok, message = check_image(path, SPECS[kind])
        print(f"{section}/{message}")
        images_ok = images_ok and ok
    return count_ok and not naming_errors and images_ok


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate WeChat static sticker-pack resources.")
    parser.add_argument("--root", type=Path, required=True, help="Directory containing stickers/banner/icon/cover.")
    parser.add_argument("--expected-stickers", type=int, help="Exact number of stickers requested for this pack.")
    parser.add_argument("--skip", choices=COMPANION_ASSETS, action="append", default=[],
                        help="Allow a specific companion asset to be absent. Repeat for multiple assets.")
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error(f"pack directory not found: {args.root}")
    if args.expected_stickers is not None and args.expected_stickers < 1:
        parser.error("--expected-stickers must be positive")

    stickers = list_assets(args.root / "stickers")
    results = [validate_section(stickers, "sticker", "stickers", args.expected_stickers)]
    for kind in COMPANION_ASSETS:
        files = list_assets(args.root / kind)
        if not files and kind in args.skip:
            continue
        results.append(validate_section(files, kind, kind, 1))
    raise SystemExit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
