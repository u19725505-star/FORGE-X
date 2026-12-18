from pathlib import Path
import pytest
from forge_x.config import load_model_config


def test_empty_model_config_is_accepted():
    path = Path(__file__).parents[1] / "config" / "models.yaml"
    config = load_model_config(path)
    assert config == {"models": [], "default_model": None}


def test_nonempty_model_registry_is_rejected(tmp_path):
    path = tmp_path / "models.yaml"
    path.write_text("models: [some-model]\ndefault_model: null\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_model_config(path)
