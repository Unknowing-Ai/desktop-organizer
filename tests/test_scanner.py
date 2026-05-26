import pytest
from pathlib import Path
from scanner import scan_desktop, ScanResult

WHITELIST = ["此电脑", "网络", "回收站", "控制面板", "desktop.ini"]


def _make(tmp_path, name, is_dir=False):
    p = tmp_path / name
    if is_dir:
        p.mkdir()
    else:
        p.write_text("")
    return p


def test_scan_excludes_whitelist(tmp_path):
    _make(tmp_path, "desktop.ini")
    _make(tmp_path, "此电脑.lnk")
    result = scan_desktop(tmp_path, WHITELIST)
    assert len(result["skipped"]) == 2
    assert result["shortcuts"] == []
    assert result["files"] == []


def test_scan_identifies_shortcuts(tmp_path):
    _make(tmp_path, "Chrome.lnk")
    _make(tmp_path, "TapTap.url")
    result = scan_desktop(tmp_path, WHITELIST)
    names = [p.name for p in result["shortcuts"]]
    assert "Chrome.lnk" in names
    assert "TapTap.url" in names


def test_scan_identifies_folders(tmp_path):
    _make(tmp_path, "ROK阿语7月方案", is_dir=True)
    result = scan_desktop(tmp_path, WHITELIST)
    names = [p.name for p in result["folders"]]
    assert "ROK阿语7月方案" in names


def test_scan_identifies_regular_files(tmp_path):
    _make(tmp_path, "GCC六国源数据.xlsx")
    _make(tmp_path, "ROK广告素材分析.md")
    result = scan_desktop(tmp_path, WHITELIST)
    names = [p.name for p in result["files"]]
    assert "GCC六国源数据.xlsx" in names
    assert "ROK广告素材分析.md" in names


def test_scan_folders_not_in_files(tmp_path):
    _make(tmp_path, "万龙相关", is_dir=True)
    result = scan_desktop(tmp_path, WHITELIST)
    assert result["files"] == []
