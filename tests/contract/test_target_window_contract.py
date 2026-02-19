from __future__ import annotations

from pathlib import Path


def test_windows_and_target_window_contract_paths_present() -> None:
    spec = Path(__file__).resolve().parents[2] / "specs" / "001-voice-keystroke-mapping" / "contracts" / "openapi.yaml"
    text = spec.read_text(encoding="utf-8")
    assert "/windows:" in text
    assert "operationId: listWindows" in text
    assert "/target-window:" in text
    assert "operationId: setTargetWindow" in text
    assert "required: [window_id]" in text