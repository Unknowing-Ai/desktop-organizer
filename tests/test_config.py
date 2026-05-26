import pytest
from pathlib import Path
import yaml
from config import load_config, save_config, get_config, DEFAULT_CONFIG


def test_load_config_missing_file(tmp_path):
    result = load_config(tmp_path / "nonexistent.yaml")
    assert result == {}


def test_load_config_existing_file(tmp_path):
    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text("archive_dir: D:\\test\n", encoding="utf-8")
    result = load_config(cfg_file)
    assert result["archive_dir"] == "D:\\test"


def test_save_config_creates_file(tmp_path):
    cfg_file = tmp_path / "config.yaml"
    save_config({"archive_dir": "D:\\foo"}, cfg_file)
    assert cfg_file.exists()
    with open(cfg_file, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    assert data["archive_dir"] == "D:\\foo"


def test_get_config_merges_defaults(tmp_path):
    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text("archive_dir: D:\\custom\n", encoding="utf-8")
    result = get_config(cfg_file)
    assert result["archive_dir"] == "D:\\custom"
    # Default keys still present
    assert "project_keywords" in result
    assert "app_categories" in result
    assert "system_whitelist" in result


def test_get_config_uses_defaults_when_missing(tmp_path):
    result = get_config(tmp_path / "nonexistent.yaml")
    assert result == DEFAULT_CONFIG
