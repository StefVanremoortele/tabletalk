"""
key_sender.py - Low-level keystroke simulation via Windows SendInput API.
Based on: https://gist.github.com/Aniruddha-Tapas/1627257344780e5429b10bc92eb2f52a
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import time

user32 = ctypes.WinDLL('user32', use_last_error=True)

INPUT_KEYBOARD = 1

KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_SCANCODE = 0x0008

MAPVK_VK_TO_VSC = 0

# Virtual key codes
# Full reference: https://learn.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes
VK = {
    # Letters
    'a': 0x41, 'b': 0x42, 'c': 0x43, 'd': 0x44, 'e': 0x45,
    'f': 0x46, 'g': 0x47, 'h': 0x48, 'i': 0x49, 'j': 0x4A,
    'k': 0x4B, 'l': 0x4C, 'm': 0x4D, 'n': 0x4E, 'o': 0x4F,
    'p': 0x50, 'q': 0x51, 'r': 0x52, 's': 0x53, 't': 0x54,
    'u': 0x55, 'v': 0x56, 'w': 0x57, 'x': 0x58, 'y': 0x59,
    'z': 0x5A,
    # Digits
    '0': 0x30, '1': 0x31, '2': 0x32, '3': 0x33, '4': 0x34,
    '5': 0x35, '6': 0x36, '7': 0x37, '8': 0x38, '9': 0x39,
    # Function keys
    'f1': 0x70, 'f2': 0x71, 'f3': 0x72, 'f4': 0x73,
    'f5': 0x74, 'f6': 0x75, 'f7': 0x76, 'f8': 0x77,
    'f9': 0x78, 'f10': 0x79, 'f11': 0x7A, 'f12': 0x7B,
    # Modifiers
    'shift': 0x10, 'ctrl': 0x11, 'alt': 0x12,
    'lshift': 0xA0, 'rshift': 0xA1,
    'lctrl': 0xA2, 'rctrl': 0xA3,
    # Special keys
    'enter': 0x0D, 'tab': 0x09, 'space': 0x20,
    'backspace': 0x08, 'delete': 0x2E, 'escape': 0x1B,
    'up': 0x26, 'down': 0x28, 'left': 0x25, 'right': 0x27,
    'home': 0x24, 'end': 0x23,
}

# ctypes struct definitions
wintypes.ULONG_PTR = wintypes.WPARAM


class KEYBDINPUT(ctypes.Structure):
    _fields_ = (
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", wintypes.ULONG_PTR),
    )

    def __init__(self, *args, **kwds):
        super().__init__(*args, **kwds)
        if not self.dwFlags & KEYEVENTF_UNICODE:
            self.wScan = user32.MapVirtualKeyExW(self.wVk, MAPVK_VK_TO_VSC, 0)


class MOUSEINPUT(ctypes.Structure):
    _fields_ = (
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", wintypes.ULONG_PTR),
    )


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = (
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    )


class INPUT(ctypes.Structure):
    class _INPUT(ctypes.Union):
        _fields_ = (("ki", KEYBDINPUT), ("mi", MOUSEINPUT), ("hi", HARDWAREINPUT))

    _anonymous_ = ("_input",)
    _fields_ = (("type", wintypes.DWORD), ("_input", _INPUT))


LPINPUT = ctypes.POINTER(INPUT)


def _check_count(result, func, args):
    if result == 0:
        raise ctypes.WinError(ctypes.get_last_error())
    return args


user32.SendInput.errcheck = _check_count
user32.SendInput.argtypes = (wintypes.UINT, LPINPUT, ctypes.c_int)


def press_key(vk_code: int):
    """Press a key down."""
    x = INPUT(type=INPUT_KEYBOARD, ki=KEYBDINPUT(wVk=vk_code))
    user32.SendInput(1, ctypes.byref(x), ctypes.sizeof(x))


def release_key(vk_code: int):
    """Release a key."""
    x = INPUT(
        type=INPUT_KEYBOARD,
        ki=KEYBDINPUT(wVk=vk_code, dwFlags=KEYEVENTF_KEYUP),
    )
    user32.SendInput(1, ctypes.byref(x), ctypes.sizeof(x))


def press_and_release(vk_code: int, duration: float = 0.05):
    """Press and release a single key."""
    press_key(vk_code)
    time.sleep(duration)
    release_key(vk_code)


def press_combo(keys: list[int], duration: float = 0.05):
    """Press a key combination (e.g. Shift+F). Keys are pressed in order, released in reverse."""
    for vk in keys:
        press_key(vk)
        time.sleep(0.02)
    time.sleep(duration)
    for vk in reversed(keys):
        release_key(vk)


def type_number(n: int, delay: float = 0.03):
    """Type a number digit by digit (for bet sizing input fields)."""
    for digit in str(n):
        vk = VK[digit]
        press_and_release(vk, duration=delay)
        time.sleep(delay)


def select_all_and_type(n: int):
    """Select all text in a field (Ctrl+A), then type a number."""
    press_combo([VK['ctrl'], VK['a']])
    time.sleep(0.05)
    type_number(n)


def resolve_key_string(key_string: str) -> list[int]:
    """Parse a keybinding string like 'shift+f' into a list of VK codes.

    Examples:
        'f'       -> [0x46]
        'shift+f' -> [0x10, 0x46]
        'ctrl+a'  -> [0x11, 0x41]
    """
    parts = [p.strip().lower() for p in key_string.split('+')]
    codes = []
    for part in parts:
        if part not in VK:
            raise ValueError(f"Unknown key name: '{part}'. Valid keys: {sorted(VK.keys())}")
        codes.append(VK[part])
    return codes


def send_keybinding(key_string: str):
    """Send a keybinding from a config string like 'f' or 'shift+f'."""
    codes = resolve_key_string(key_string)
    if len(codes) == 1:
        press_and_release(codes[0])
    else:
        press_combo(codes)


def send_keybinding_to_window(hwnd: int, key_string: str):
    """Send a keybinding to a specific window by briefly focusing it.

    Saves the current foreground window, brings the target to front,
    sends the key via SendInput, then restores the original window.
    """
    original_hwnd = user32.GetForegroundWindow()

    # Bring target window to foreground
    user32.SetForegroundWindow(hwnd)
    time.sleep(0.05)

    # Send the key
    send_keybinding(key_string)
    time.sleep(0.05)

    # Restore original foreground window
    if original_hwnd:
        user32.SetForegroundWindow(original_hwnd)
