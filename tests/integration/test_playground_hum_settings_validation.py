from __future__ import annotations

import json
from pathlib import Path

from tabletalk.playground.controller import PlaygroundController
from tests.helpers.hum_config_fixtures import make_hum_settings


def _repo_config() -> Path:
    return Path(__file__).resolve().parents[2] / "config.json"


def _write_temp_config(tmp_path: Path) -> Path:
    payload = json.loads(_repo_config().read_text())
    destination = tmp_path / "config.json"
    destination.write_text(json.dumps(payload, indent=2))
    return destination


def test_apply_rejects_invalid_duration_and_allows_fix() -> None:
    controller = PlaygroundController(str(_repo_config()))

    invalid = controller.apply_hum_settings(make_hum_settings(min_duration=2.0, max_duration=0.5))
    assert invalid["is_valid"] is False
    assert any(err["field"] == "min_duration" for err in invalid["errors"])

    valid = controller.apply_hum_settings(make_hum_settings(min_duration=0.2, max_duration=0.8))
    assert valid["is_valid"] is True


def test_save_rejects_invalid_rms_and_allows_fix(tmp_path: Path) -> None:
    controller = PlaygroundController(str(_write_temp_config(tmp_path)))

    invalid = controller.save_hum_settings(make_hum_settings(rms_threshold=1200.0, rms_max=900.0))
    assert invalid["is_valid"] is False
    assert any(err["field"] == "rms_threshold" for err in invalid["errors"])

    valid = controller.save_hum_settings(make_hum_settings(rms_threshold=200.0, rms_max=900.0))
    assert valid["is_valid"] is True
