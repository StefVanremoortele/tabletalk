from __future__ import annotations

from pathlib import Path


def test_recognitions_path_and_dispatch_schema_present() -> None:
    spec = Path(__file__).resolve().parents[2] / "specs" / "001-voice-keystroke-mapping" / "contracts" / "openapi.yaml"
    text = spec.read_text(encoding="utf-8")
    assert "/recognitions:" in text
    assert "operationId: processRecognitionEvent" in text
    assert "DispatchEvent" in text
    assert "enum: [sent, ignored, failed]" in text