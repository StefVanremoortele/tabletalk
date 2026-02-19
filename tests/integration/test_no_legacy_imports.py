from __future__ import annotations

from pathlib import Path
import re

LEGACY = {
    "audio_preprocessor",
    "command_router",
    "hum_detector",
    "key_sender",
    "playground",
    "playground_config",
    "voice_engine",
    "window_detector",
}


def test_no_legacy_root_imports_remain(repo_root: Path):
    py_files = [
        p
        for p in repo_root.rglob("*.py")
        if "specs" not in p.parts and "docs" not in p.parts and p.name != "test_no_legacy_imports.py"
    ]
    offending = []

    for py_file in py_files:
        text = py_file.read_text(encoding="utf-8")
        for module in LEGACY:
            root_from = re.compile(rf"^\s*from\s+{re.escape(module)}\s+import", re.MULTILINE)
            root_import = re.compile(rf"^\s*import\s+{re.escape(module)}(\s|,|$)", re.MULTILINE)
            if root_from.search(text) or root_import.search(text):
                offending.append(str(py_file))
                break

    assert offending == []
