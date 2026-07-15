#!/usr/bin/env python3
"""Check the local toolchain before starting a Remotion video project."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def command_version(command: str) -> tuple[bool, str]:
    executable = shutil.which(command)
    if not executable:
        return False, "not found"
    result = subprocess.run(
        [executable, "-version" if command.startswith("ff") else "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    output = (result.stdout or result.stderr).strip().splitlines()
    version = output[0] if output else executable
    return result.returncode == 0, version


def check_remotion_project(project: Path) -> tuple[bool, str]:
    package_json = project / "package.json"
    if not package_json.is_file():
        return False, f"package.json not found in {project}"
    try:
        package = json.loads(package_json.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return False, f"cannot read package.json: {exc}"

    dependencies: dict[str, Any] = {}
    dependencies.update(package.get("dependencies", {}))
    dependencies.update(package.get("devDependencies", {}))
    remotion_packages = sorted(
        name for name in dependencies if name == "remotion" or name.startswith("@remotion/")
    )
    if not remotion_packages:
        return False, "Remotion is not listed in dependencies or devDependencies"
    return True, ", ".join(remotion_packages)


def check_brand_asset(project: Path) -> tuple[bool, str]:
    asset = project / "public" / "brand" / "career-international-logo.png"
    if not asset.is_file():
        return False, f"required brand asset not found: {asset}"
    if asset.stat().st_size == 0:
        return False, f"required brand asset is empty: {asset}"
    return True, str(asset)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, help="Remotion project directory")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of text")
    args = parser.parse_args()

    checks: list[dict[str, Any]] = []
    for command in ("node", "npx", "ffmpeg", "ffprobe"):
        passed, detail = command_version(command)
        checks.append({"name": command, "status": "pass" if passed else "fail", "detail": detail})

    python_ok = sys.version_info >= (3, 9)
    checks.append(
        {
            "name": "python",
            "status": "pass" if python_ok else "fail",
            "detail": sys.version.split()[0],
        }
    )

    if args.project:
        project = args.project.expanduser().resolve()
        passed, detail = check_remotion_project(project)
        checks.append(
            {"name": "remotion-project", "status": "pass" if passed else "fail", "detail": detail}
        )
        passed, detail = check_brand_asset(project)
        checks.append(
            {"name": "career-logo", "status": "pass" if passed else "fail", "detail": detail}
        )

    failed = [check for check in checks if check["status"] == "fail"]
    report = {"status": "fail" if failed else "pass", "checks": checks}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for check in checks:
            print(f"[{check['status'].upper()}] {check['name']}: {check['detail']}")
        print(f"Preflight: {report['status'].upper()}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
