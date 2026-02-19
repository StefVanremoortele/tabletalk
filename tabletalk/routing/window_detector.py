"""
window_detector.py - Detect which poker platform window is in the foreground.
"""

from __future__ import annotations

import ctypes

user32 = ctypes.windll.user32


def get_foreground_window_title() -> str:
    """Get the title of the currently focused window."""
    hwnd = user32.GetForegroundWindow()
    length = user32.GetWindowTextLengthW(hwnd)
    if length == 0:
        return ""
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    return buf.value


def get_active_platform(platforms: dict) -> str | None:
    """Check if the foreground window matches any configured poker platform.

    Args:
        platforms: dict from config.json["platforms"], keyed by platform name,
                   each having a "window_title_contains" field.

    Returns:
        Platform key (e.g. "ggpoker") or None if no match.
    """
    title = get_foreground_window_title()
    if not title:
        return None

    title_lower = title.lower()
    for platform_key, platform_cfg in platforms.items():
        match_text = platform_cfg.get("window_title_contains", "").lower()
        if match_text and match_text in title_lower:
            return platform_key

    return None


def find_window_by_title(title_contains: str) -> int | None:
    """Find a window (including background) whose title contains the given text.

    Returns:
        Window handle (HWND) or None if not found.
    """
    target = title_contains.lower()
    result = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def enum_callback(hwnd, _lparam):
        length = user32.GetWindowTextLengthW(hwnd)
        if length > 0:
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            if target in buf.value.lower():
                result.append(hwnd)
                return False  # stop enumerating
        return True  # continue

    user32.EnumWindows(enum_callback, 0)
    return result[0] if result else None


def is_window_available(hwnd: int | None) -> bool:
    """Check whether a window handle is still valid."""
    if hwnd is None:
        return False
    return bool(user32.IsWindow(hwnd))


def list_detected_windows(platforms: dict) -> list[dict]:
    """Return one detected window candidate per configured platform."""
    detected: list[dict] = []
    for platform_key, platform_cfg in platforms.items():
        title_contains = platform_cfg.get("window_title_contains", "")
        if not title_contains:
            continue
        hwnd = find_window_by_title(title_contains)
        if hwnd is None:
            continue
        detected.append(
            {
                "window_id": str(hwnd),
                "title_contains": title_contains,
                "platform_key": platform_key,
                "is_available": is_window_available(hwnd),
            }
        )
    return detected
