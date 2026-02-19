from __future__ import annotations

import json
from pathlib import Path

from tabletalk.playground.controller import PlaygroundController


def _config_path() -> str:
    return str(Path(__file__).resolve().parents[2] / "config.json")


def test_spectrum_updates_with_audio_samples() -> None:
    controller = PlaygroundController(_config_path())
    controller.update_monitoring_status("listening")
    samples = [0, 1000, -1000, 500, -500, 0] * 256
    raw = b"".join(int(v).to_bytes(2, byteorder="little", signed=True) for v in samples)
    controller._on_audio_level(
        {
            "rms": 120.0,
            "peak": 1000.0,
            "noise_gate_open": True,
            "raw_audio": raw,
            "sample_rate": 16000,
        }
    )
    spectrum = controller.get_audio_spectrum()
    assert spectrum["signal_state"] in {"active", "low_signal"}
    assert len(spectrum["bands"]) > 0
    assert any(float(band["normalized_level"]) > 0.0 for band in spectrum["bands"])


def test_save_audio_preprocessing_persists_and_reloads(tmp_path: Path) -> None:
    source = Path(_config_path())
    working = tmp_path / "config.json"
    working.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")

    controller = PlaygroundController(str(working))
    save_result = controller.save_audio_preprocessing_settings(
        {
            "filter_lowcut": "280",
            "filter_highcut": "3200",
            "filter_order": "5",
            "noise_gate_threshold_rms": "60",
            "normalize_target_peak": "18000",
        }
    )
    assert save_result["is_valid"] is True

    reloaded = PlaygroundController(str(working))
    settings = reloaded.get_audio_preprocessing_settings()
    assert float(settings["filter_lowcut"]) == 280.0
    assert float(settings["filter_highcut"]) == 3200.0
    assert int(settings["filter_order"]) == 5
    assert float(settings["noise_gate_threshold_rms"]) == 60.0
    assert float(settings["normalize_target_peak"]) == 18000.0


def test_save_audio_preprocessing_blocks_invalid_values(tmp_path: Path) -> None:
    source = Path(_config_path())
    working = tmp_path / "config.json"
    working.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    before = json.loads(working.read_text(encoding="utf-8"))

    controller = PlaygroundController(str(working))
    result = controller.save_audio_preprocessing_settings(
        {"filter_lowcut": "5000", "filter_highcut": "3000"}
    )
    assert result["is_valid"] is False
    assert result["source"] == "save"
    assert any(err["field"] == "filter_highcut" for err in result["errors"])

    after = json.loads(working.read_text(encoding="utf-8"))
    assert before == after

