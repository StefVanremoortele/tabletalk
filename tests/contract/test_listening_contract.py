from __future__ import annotations

from pathlib import Path


def test_listening_pause_resume_contract_present() -> None:
    spec = Path(__file__).resolve().parents[2] / "specs" / "001-voice-keystroke-mapping" / "contracts" / "openapi.yaml"
    text = spec.read_text(encoding="utf-8")
    assert "/listening:" in text
    assert "operationId: updateListeningState" in text
    assert "enum: [paused, listening]" in text