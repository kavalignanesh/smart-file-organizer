"""Safely organize files in one folder by file type."""

from __future__ import annotations

import argparse
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path


CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt"},
    "Videos": {".mp4", ".mkv", ".mov", ".avi", ".webm"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a", ".aac"},
    "Archives": {".zip", ".tar", ".gz", ".7z", ".rar"},
}


@dataclass(frozen=True)
class MovePlan:
    source: Path
    destination: Path


def category_for(path: Path) -> str | None:
    """Return the category for a file, ignoring extension case."""
    suffix = path.suffix.lower()
    return next((name for name, extensions in CATEGORIES.items() if suffix in extensions), None)


def unique_destination(destination: Path, reserved: set[Path] | None = None) -> Path:
    """Choose a path not present on disk or already reserved by this plan."""
    reserved = reserved or set()
    if not destination.exists() and destination not in reserved:
        return destination

    index = 1
    while True:
        candidate = destination.with_name(f"{destination.stem} ({index}){destination.suffix}")
        if not candidate.exists() and candidate not in reserved:
            return candidate
        index += 1


def plan_organization(directory: Path) -> list[MovePlan]:
    """Plan moves for supported files directly inside ``directory``."""
    directory = directory.expanduser().resolve()
    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    plans = []
    reserved_destinations: set[Path] = set()
    for source in sorted(directory.iterdir(), key=lambda item: item.name.casefold()):
        if not source.is_file() or source.is_symlink():
            continue
        category = category_for(source)
        if category is None:
            continue
        destination = unique_destination(directory / category / source.name, reserved_destinations)
        reserved_destinations.add(destination)
        plans.append(MovePlan(source=source, destination=destination))
    return plans


def organize_directory(directory: Path, *, apply: bool = False) -> list[MovePlan]:
    """Preview file moves, or apply them when ``apply`` is true."""
    plans = plan_organization(directory)
    if apply:
        for plan in plans:
            plan.destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(plan.source), str(plan.destination))
    return plans


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Organize files by type in one folder.")
    parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=Path.cwd(),
        help="folder to organize (default: current folder)",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="move files after showing the planned destinations; without this, only preview",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    directory = args.directory.expanduser().resolve()
    try:
        plans = organize_directory(directory, apply=args.apply)
    except (NotADirectoryError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    if not plans:
        print("No supported files found.")
        return 0

    for plan in plans:
        action = "Moved" if args.apply else "Would move"
        print(f"{action}: {plan.source.name} -> {plan.destination.relative_to(directory)}")
    if not args.apply:
        print("Preview only. Run again with --apply to move these files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
