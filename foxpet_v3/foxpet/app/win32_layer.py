"""Windows z-order control through ctypes. Not used on other systems.

Desktop mode: the desktop window OWNS the fox. Windows keeps an owned window
just above its owner, so "Show desktop" (Win+D) brings the fox up with it.
"""
import ctypes
import sys
from ctypes import wintypes

IS_WINDOWS = sys.platform == "win32"

HWND_BOTTOM, HWND_TOPMOST = 1, -1
GWLP_HWNDPARENT = -8          # for a top-level window this sets the owner
SWP_FLAGS = 0x0001 | 0x0002 | 0x0010 | 0x0200  # NOSIZE NOMOVE NOACTIVATE NOOWNERZORDER
WM_MOUSEACTIVATE, MA_NOACTIVATE = 0x0021, 3


def load_user32():
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    H, S = wintypes.HWND, wintypes.LPCWSTR
    user32.SetWindowPos.argtypes = [H, H, ctypes.c_int, ctypes.c_int,
                                    ctypes.c_int, ctypes.c_int, wintypes.UINT]
    set_long = getattr(user32, "SetWindowLongPtrW", user32.SetWindowLongW)
    set_long.argtypes = [H, ctypes.c_int, ctypes.c_void_p]
    set_long.restype = ctypes.c_void_p
    user32.SetWindowLongPtrW = set_long
    user32.FindWindowW.argtypes = [S, S]
    user32.FindWindowW.restype = H
    user32.FindWindowExW.argtypes = [H, H, S, S]
    user32.FindWindowExW.restype = H
    user32.IsWindow.argtypes = [H]
    user32.IsWindowVisible.argtypes = [H]
    return user32


def find_desktop(user32):
    """The window that holds the desktop icons (Progman or a WorkerW)."""
    progman = user32.FindWindowW("Progman", None)
    if user32.FindWindowExW(progman, None, "SHELLDLL_DefView", None):
        return progman
    worker = user32.FindWindowExW(None, None, "WorkerW", None)
    while worker:
        if user32.FindWindowExW(worker, None, "SHELLDLL_DefView", None):
            return worker
        worker = user32.FindWindowExW(None, worker, "WorkerW", None)
    return progman


def set_z(user32, hwnd, floating):
    after = HWND_TOPMOST if floating else HWND_BOTTOM
    user32.SetWindowPos(hwnd, after, 0, 0, 0, 0, SWP_FLAGS)


def apply_layer(user32, hwnd, floating):
    """Set the owner first, then the z-order."""
    owner = 0 if floating else find_desktop(user32)
    user32.SetWindowLongPtrW(hwnd, GWLP_HWNDPARENT, owner)
    set_z(user32, hwnd, floating)
