from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest


@pytest.fixture
def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tabletalk.config.loader import load_config


@pytest.fixture
def config_path(repo_root: Path) -> Path:
    return repo_root / "config.json"


@pytest.fixture
def sample_config(config_path: Path) -> dict:
    return load_config(str(config_path))


@pytest.fixture
def mutable_config(sample_config: dict) -> dict:
    return copy.deepcopy(sample_config)
