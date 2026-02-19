from __future__ import annotations

from pathlib import Path

from tabletalk.playground.controller import PlaygroundController


def _config_path() -> str:
    return str(Path(__file__).resolve().parents[2] / "config.json")


def test_audio_preprocessing_settings_contract_contains_all_required_fields() -> None:
    controller = PlaygroundController(_config_path())
    settings = controller.get_audio_preprocessing_settings()
    assert set(settings.keys()) == {
        "filter_lowcut",
        "filter_highcut",
        "filter_order",
        "noise_gate_threshold_rms",
        "normalize_target_peak",
    }


def test_audio_spectrum_contract_contains_expected_keys() -> None:
    controller = PlaygroundController(_config_path())
    payload = controller.get_audio_spectrum()
    assert set(payload.keys()) == {
        "snapshot_id",
        "session_id",
        "captured_at",
        "signal_state",
        "bands",
    }
    assert payload["bands"]


def test_apply_audio_preprocessing_invalid_returns_blocking_errors() -> None:
    controller = PlaygroundController(_config_path())
    result = controller.apply_audio_preprocessing_settings(
        {"filter_lowcut": "4000", "filter_highcut": "3000"}
    )
    assert result["is_valid"] is False
    assert result["source"] == "apply"
    assert result["errors"]
    assert result["errors"][0]["blocking"] is True

