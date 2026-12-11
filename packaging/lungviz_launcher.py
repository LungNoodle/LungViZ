"""Entry point used when LungViZ is bundled as a standalone application.

PyInstaller needs a plain script rather than a ``module:function`` entry point,
so this file simply forwards to :func:`LungViZ.application.main`.

Passing ``--self-check`` imports every runtime dependency and exits without
opening a window. The build pipeline uses it to confirm that a bundle is
complete on machines that have no display.
"""

from __future__ import annotations

import sys

SELF_CHECK_FLAG = "--self-check"


def _self_check() -> int:
    import nibabel  # noqa: F401
    import numpy  # noqa: F401
    import polyscope  # noqa: F401
    import polyscope.imgui  # noqa: F401
    import pydicom  # noqa: F401
    import trimesh  # noqa: F401

    from LungViZ.application import LungVizApplication, build_argument_parser  # noqa: F401
    from LungViZ.surface import load_surface_scene  # noqa: F401
    from LungViZ.volume import load_dicom_directory, load_nifti  # noqa: F401

    return 0


def run() -> int:
    if SELF_CHECK_FLAG in sys.argv[1:]:
        return _self_check()

    from LungViZ.application import main

    return main(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(run())
