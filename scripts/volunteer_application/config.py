from __future__ import annotations

from typing import Any

import yaml

from .paths import CONFIG_DIR


def load_yaml(name: str) -> dict[str, Any]:
    path = CONFIG_DIR / name
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def load_ranking_rules() -> dict[str, Any]:
    return load_yaml("ranking_rules.yaml")


def load_province_rules() -> dict[str, Any]:
    return load_yaml("province_rules.yaml")
