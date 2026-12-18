from pathlib import Path
from typing import Any

import yaml


def load_yaml(path: str | Path) -> dict[str, Any]:
    path = Path(path)
    with path.open("r", encoding="utf-8") as stream:
        value = yaml.safe_load(stream)
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError(f"Expected a YAML mapping in {path}")
    return value


def load_model_config(path: str | Path) -> dict[str, Any]:
    config = load_yaml(path)
    models = config.get("models")
    if not isinstance(models, list):
        raise ValueError("'models' must be a list")
    if config.get("default_model") is not None:
        raise ValueError("No default model is permitted in the initial baseline")
    if models:
        raise ValueError("Model registry must remain empty until explicitly approved")
    return config
