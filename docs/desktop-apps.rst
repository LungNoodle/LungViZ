Desktop apps
============

LungViZ can be packaged as a standalone application that runs without a
Python installation. Each package contains its own Python runtime and every
dependency, so it is fairly large (roughly 40 to 60 MB to download).

Available packages
------------------

.. list-table::
   :header-rows: 1

   * - Platform
     - Archive
     - What to run
   * - Ubuntu 22.04 or newer, x64
     - ``LungViZ-<version>-linux-x64.tar.gz``
     - ``LungViZ``
   * - Ubuntu 22.04 or newer, ARM64
     - ``LungViZ-<version>-linux-arm64.tar.gz``
     - ``LungViZ``
   * - macOS 11 or newer, Apple silicon
     - ``LungViZ-<version>-macos-arm64.zip``
     - ``LungViZ.app``
   * - macOS 11 or newer, Intel
     - ``LungViZ-<version>-macos-x64.zip``
     - ``LungViZ.app``
   * - Windows 10 or 11, x64
     - ``LungViZ-<version>-windows-x64.zip``
     - ``LungViZ.exe``
   * - Windows 11, ARM64
     - ``LungViZ-<version>-windows-arm64.zip``
     - ``LungViZ.exe``

Download a package
------------------

Every push to ``develop`` builds all six packages with GitHub Actions. Open
the repository's **Actions** tab, choose the latest **Build desktop apps**
run, and download the archive for your platform from **Artifacts**. GitHub
wraps each artifact in an extra ``.zip``, so unzip it once to get the archive
listed above.

Pushing a tag that starts with ``v`` (for example ``v0.3.0``) also creates a
draft GitHub release with all archives attached, ready to be reviewed and
published.

Run it
------

Ubuntu
   Extract the archive and run the program from a terminal. Files can be
   passed on the command line, exactly as with ``lungviz``.

   .. code-block:: console

      tar xzf LungViZ-0.3.0-linux-x64.tar.gz
      ./LungViZ-0.3.0-linux-x64/LungViZ

   To add LungViZ, with its icon, to the applications menu and dock, run the
   included installer once from the extracted folder. Run it again if you
   move the folder, or with ``--uninstall`` to remove the entry.

   .. code-block:: console

      ./LungViZ-0.3.0-linux-x64/install-desktop-entry.sh

   The program uses the desktop's OpenGL driver, X11 libraries, and C++
   runtime, which every standard Ubuntu desktop already has.

macOS
   Unzip the archive and move ``LungViZ.app`` to **Applications**. The app is
   not signed with an Apple Developer ID, so on first launch macOS blocks it.
   Control-click the app, choose **Open**, and confirm. On recent macOS
   versions you may instead need **System Settings** > **Privacy & Security**
   > **Open Anyway**. Alternatively, clear the download flag in Terminal:

   .. code-block:: console

      xattr -dr com.apple.quarantine /Applications/LungViZ.app

Windows
   Extract the zip file and double-click ``LungViZ.exe`` in the extracted
   folder. Keep the ``_internal`` folder next to it. The executable is not
   code-signed, so Microsoft Defender SmartScreen may show a warning; choose
   **More info** and then **Run anyway**. The x64 package also runs on
   Windows ARM64 through emulation if you prefer it.

Build a package yourself
------------------------

Packages are made with PyInstaller, which cannot cross-compile. Build on the
operating system and processor type you are targeting. From the repository
root, in a fresh virtual environment:

.. code-block:: console

   python -m pip install . -r packaging/requirements.txt
   python packaging/build.py

The bundle is written to ``dist/`` together with the archive. The build
script also starts the bundled program with ``--self-check``, which loads
every dependency and exits without opening a window, to catch an incomplete
bundle early.

On Windows ARM64, polyscope has no prebuilt package, so ``pip`` compiles it
from source. This needs Visual Studio 2022 with the **Desktop development
with C++** workload and its ARM64 build tools.

The packaging files live in ``packaging/``:

``lungviz.spec``
   The PyInstaller recipe, including the macOS ``.app`` settings.
``build.py``
   Runs PyInstaller, the self-check, and creates the archive.
``lungviz_launcher.py``
   The application entry point used inside the bundle.

``install-desktop-entry.sh``
   Copied into the Linux bundle; adds the menu entry and icon.

Application icon
----------------

The icon's source is ``packaging/icons/lungviz.svg``. The macOS bundle uses
``packaging/icons/lungviz.icns``, and Windows uses
``src/LungViZ/resources/lungviz.ico`` for both the ``.exe`` and the running
window. ``src/LungViZ/resources/lungviz.png`` is the icon for Linux menu
entries. After changing the SVG, export it to a 1024 px PNG and regenerate
the other files, for example with Pillow:

.. code-block:: python

   from PIL import Image

   image = Image.open("lungviz-1024.png").convert("RGBA")
   image.resize((512, 512), Image.LANCZOS).save("src/LungViZ/resources/lungviz.png")
   image.save("src/LungViZ/resources/lungviz.ico",
              sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
   image.save("packaging/icons/lungviz.icns")
