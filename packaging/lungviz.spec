# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller recipe for the LungViZ desktop application.

Build it through ``python packaging/build.py`` rather than calling
PyInstaller directly, so the output is named and archived consistently.

The result is a folder-style bundle (fast start-up, no unpacking on every
launch). On macOS the folder is wrapped in a ``LungViZ.app`` bundle.
"""

import os
import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules

SPEC_DIR = Path(SPECPATH).resolve()
REPO_ROOT = SPEC_DIR.parent
VERSION = os.environ.get("LUNGVIZ_VERSION", "0.0.0")

datas = []
binaries = []
hiddenimports = collect_submodules("LungViZ") + ["polyscope_bindings"]
# The application icon used for the window at run time.
datas += collect_data_files("LungViZ")

# polyscope ships a compiled extension plus shader and font resources;
# trimesh, nibabel and pydicom load parts of themselves lazily.
for package in ("polyscope", "trimesh", "nibabel", "pydicom"):
    try:
        package_datas, package_binaries, package_hidden = collect_all(package)
    except Exception:  # package not installed in this environment
        continue
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hidden

# Large optional packages that LungViZ never uses but that the dependency
# scanners can pull in through optional imports.
#
# Pillow is excluded on purpose: when it is bundled, pydicom's optional
# Pillow decoder changes pydicom's import order inside the frozen app and
# pydicom fails to import. LungViZ reads uncompressed DICOM with numpy.
excludes = [
    "IPython",
    "PIL",
    "jupyter",
    "matplotlib",
    "notebook",
    "pytest",
    "tkinter",
]

a = Analysis(
    [str(SPEC_DIR / "lungviz_launcher.py")],
    pathex=[str(REPO_ROOT / "src")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    excludes=excludes,
    noarchive=False,
)

if sys.platform.startswith("linux"):
    # Use the desktop's own C++ runtime and X11 client libraries. Bundled
    # copies from the (older) build machine clash with the system OpenGL
    # drivers, which are always loaded from the host and expect the host's
    # libstdc++.
    _system_prefixes = ("libstdc++.so", "libgcc_s.so", "libX11", "libxcb", "libXau", "libXdmcp")
    a.binaries = [
        entry for entry in a.binaries
        if not os.path.basename(entry[0]).startswith(_system_prefixes)
    ]

pyz = PYZ(a.pure)

if sys.platform == "win32":
    icon = str(REPO_ROOT / "src" / "LungViZ" / "resources" / "lungviz.ico")
elif sys.platform == "darwin":
    icon = str(SPEC_DIR / "icons" / "lungviz.icns")
else:
    icon = None  # Linux desktops take the icon from the .desktop entry

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="LungViZ",
    debug=False,
    strip=False,
    upx=False,
    # A Windows/macOS GUI app should not open a terminal window next to it.
    # Linux users start it from a terminal or a .desktop file, where a
    # console-mode binary is the normal choice.
    console=sys.platform.startswith("linux"),
    icon=icon,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="LungViZ",
)

if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name="LungViZ.app",
        icon=icon,
        bundle_identifier="org.lungviz.LungViZ",
        version=VERSION,
        info_plist={
            "CFBundleDisplayName": "LungViZ",
            "CFBundleShortVersionString": VERSION,
            "CFBundleVersion": VERSION,
            "NSHighResolutionCapable": True,
            # numpy's macOS wheels for the build machines need macOS 14.
            "LSMinimumSystemVersion": "14.0",
        },
    )
