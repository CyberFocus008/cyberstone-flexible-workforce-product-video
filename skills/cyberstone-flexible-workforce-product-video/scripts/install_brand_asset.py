#!/usr/bin/env python3
"""Install the required Career International logo into a Remotion project."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="Remotion project directory")
    parser.add_argument("--force", action="store_true", help="Replace an existing logo asset")
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parent.parent
    source = skill_root / "assets" / "brand" / "career-international-logo.png"
    destination = (
        args.project.expanduser().resolve()
        / "public"
        / "brand"
        / "career-international-logo.png"
    )

    if not source.is_file():
        parser.error(f"bundled logo asset not found: {source}")
    if destination.exists() and not args.force:
        print(f"Brand asset already exists: {destination}")
        return 0

    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    print(f"Installed brand asset: {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
