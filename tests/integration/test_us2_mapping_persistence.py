from __future__ import annotations

import json

from tabletalk.config.loader import load_config


def test_mapping_persistence_roundtrip(tmp_path, mutable_config):
    mutable_config["voice_commands"]["check"].append("verify check")

    target = tmp_path / "config.json"
    target.write_text(json.dumps(mutable_config), encoding="utf-8")

    loaded = load_config(str(target))

    assert "verify check" in loaded["voice_commands"]["check"]