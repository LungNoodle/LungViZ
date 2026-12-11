"""Give the Polyscope window the LungViZ icon where the platform needs help.

Polyscope creates its window through GLFW without setting an icon. On macOS
the Dock icon comes from the ``.app`` bundle, and on Linux desktops it comes
from the installed ``.desktop`` entry, so nothing is needed there. On Windows
the title bar and taskbar would show a generic icon, so this module sets the
icon on the window directly.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

RESOURCE_DIR = Path(__file__).resolve().parent / "resources"
ICON_ICO = RESOURCE_DIR / "lungviz.ico"
ICON_PNG = RESOURCE_DIR / "lungviz.png"


def apply_window_icon(window_title: str = "LungViZ") -> bool:
    """Set the application icon on the current process's main window.

    Returns ``True`` when an icon was applied. Failures are silent because a
    missing icon must never stop the viewer from starting.
    """
    if sys.platform != "win32" or not ICON_ICO.exists():
        return False
    try:
        return _apply_windows_icon(window_title)
    except Exception:
        return False


def set_windows_app_id(app_id: str = "LungViZ.Viewer") -> None:
    """Group LungViZ windows under their own taskbar entry on Windows.

    Without this, a LungViZ started through ``python -m LungViZ`` shares the
    Python interpreter's taskbar button and icon.
    """
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
    except Exception:
        pass


def _apply_windows_icon(window_title: str) -> bool:
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.LoadImageW.restype = wintypes.HANDLE
    user32.LoadImageW.argtypes = [
        wintypes.HINSTANCE,
        wintypes.LPCWSTR,
        wintypes.UINT,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    user32.SendMessageW.restype = ctypes.c_ssize_t
    user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]

    IMAGE_ICON = 1
    LR_LOADFROMFILE = 0x00000010
    WM_SETICON = 0x0080
    ICON_SMALL, ICON_BIG = 0, 1
    SM_CXICON, SM_CYICON, SM_CXSMICON, SM_CYSMICON = 11, 12, 49, 50

    pid = os.getpid()
    windows: list[int] = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def collect(hwnd, _lparam):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid:
            buffer = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, buffer, 256)
            if buffer.value.startswith(window_title):
                windows.append(hwnd)
        return True

    user32.EnumWindows(collect, 0)
    if not windows:
        return False

    path = str(ICON_ICO)
    big = user32.LoadImageW(
        None, path, IMAGE_ICON,
        user32.GetSystemMetrics(SM_CXICON), user32.GetSystemMetrics(SM_CYICON),
        LR_LOADFROMFILE,
    )
    small = user32.LoadImageW(
        None, path, IMAGE_ICON,
        user32.GetSystemMetrics(SM_CXSMICON), user32.GetSystemMetrics(SM_CYSMICON),
        LR_LOADFROMFILE,
    )
    if not big and not small:
        return False
    for hwnd in windows:
        if big:
            user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, big)
        if small:
            user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, small)
    return True
