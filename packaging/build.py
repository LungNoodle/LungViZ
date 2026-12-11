"""Build a standalone LungViZ application for the current platform.

Usage (from the repository root, inside an environment where LungViZ and
PyInstaller are installed)::

    python -m pip install -e . -r packaging/requirements.txt
    python packaging/build.py

The bundle is written to ``dist/`` and an archive ready for download is
written next to it:

* Windows: ``dist/LungViZ-<version>-windows-<arch>.zip``
* macOS:   ``dist/LungViZ-<version>-macos-<arch>.dmg`` (contains LungViZ.app)
* Linux:   ``dist/LungViZ-<version>-linux-<arch>.tar.gz``

PyInstaller cannot cross-compile, so each archive must be built on the
operating system and CPU architecture it targets.
"""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
import sysconfig
import tarfile
from pathlib import Path

PACKAGING_DIR = Path(__file__).resolve().parent
REPO_ROOT = PACKAGING_DIR.parent
SPEC_FILE = PACKAGING_DIR / "lungviz.spec"
DIST_DIR = REPO_ROOT / "dist"
WORK_DIR = REPO_ROOT / "build" / "pyinstaller"

_ARCH_ALIASES = {
    "amd64": "x64",
    "x86_64": "x64",
    "x64": "x64",
    "arm64": "arm64",
    "aarch64": "arm64",
}


def project_version() -> str:
    try:
        import tomllib
    except ModuleNotFoundError:  # Python < 3.11
        import re

        text = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
        match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
        return match.group(1) if match else "0.0.0"
    with open(REPO_ROOT / "pyproject.toml", "rb") as handle:
        return tomllib.load(handle)["project"]["version"]


def platform_name() -> str:
    if sys.platform == "win32":
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def arch_name() -> str:
    # sysconfig describes the interpreter, which is what PyInstaller bundles.
    # That matters on Windows ARM64, where an emulated x64 Python produces
    # an x64 application.
    machine = sysconfig.get_platform().rsplit("-", 1)[-1].lower()
    if machine not in _ARCH_ALIASES:  # e.g. macOS "universal2"
        machine = platform.machine().lower()
    return _ARCH_ALIASES.get(machine, machine)


def run_pyinstaller(version: str) -> None:
    env = dict(os.environ, LUNGVIZ_VERSION=version)
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        str(SPEC_FILE),
        "--noconfirm",
        "--clean",
        "--distpath",
        str(DIST_DIR),
        "--workpath",
        str(WORK_DIR),
    ]
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True, cwd=REPO_ROOT, env=env)


def bundle_path() -> Path:
    if sys.platform == "darwin":
        return DIST_DIR / "LungViZ.app"
    return DIST_DIR / "LungViZ"


def executable_path() -> Path:
    if sys.platform == "darwin":
        return bundle_path() / "Contents" / "MacOS" / "LungViZ"
    if sys.platform == "win32":
        return bundle_path() / "LungViZ.exe"
    return bundle_path() / "LungViZ"


def add_linux_extras() -> None:
    installer = PACKAGING_DIR / "install-desktop-entry.sh"
    target = bundle_path() / installer.name
    shutil.copy2(installer, target)
    target.chmod(0o755)


def self_check() -> None:
    executable = executable_path()
    print(f"+ {executable} --self-check", flush=True)
    subprocess.run([str(executable), "--self-check"], check=True, timeout=300)


def archive_stem(version: str) -> str:
    return f"LungViZ-{version}-{platform_name()}-{arch_name()}"


def make_dmg(version: str) -> Path:
    dmg = DIST_DIR / f"{archive_stem(version)}.dmg"
    subprocess.run(
        ["bash", str(PACKAGING_DIR / "make_dmg.sh"), str(bundle_path()), str(dmg)],
        check=True,
    )
    return dmg


def make_archive(version: str) -> Path:
    if sys.platform == "darwin":
        return make_dmg(version)

    stem = archive_stem(version)
    source = bundle_path()

    if sys.platform.startswith("linux"):
        archive = DIST_DIR / f"{stem}.tar.gz"
        with tarfile.open(archive, "w:gz") as tar:
            tar.add(source, arcname=stem)
        return archive

    archive = DIST_DIR / f"{stem}.zip"
    if archive.exists():
        archive.unlink()
    staging = DIST_DIR / stem
    if staging.exists():
        shutil.rmtree(staging)
    shutil.copytree(source, staging)
    shutil.make_archive(str(DIST_DIR / stem), "zip", root_dir=DIST_DIR, base_dir=stem)
    shutil.rmtree(staging)
    return archive


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--skip-check",
        action="store_true",
        help="Do not run the bundled executable's import self-check",
    )
    parser.add_argument(
        "--no-archive",
        action="store_true",
        help="Leave the bundle in dist/ without creating a .zip, .tar.gz or .dmg",
    )
    parser.add_argument(
        "--archive-only",
        action="store_true",
        help=(
            "Skip PyInstaller and only archive the bundle already in dist/, "
            "e.g. after code signing the macOS app"
        ),
    )
    args = parser.parse_args(argv)

    version = project_version()
    if args.archive_only:
        archive = make_archive(version)
        print(f"Created {archive}", flush=True)
        return 0

    print(f"Building LungViZ {version} for {platform_name()}-{arch_name()}", flush=True)
    run_pyinstaller(version)
    if sys.platform.startswith("linux"):
        add_linux_extras()
    if not args.skip_check:
        self_check()
    if not args.no_archive:
        archive = make_archive(version)
        print(f"Created {archive}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
