import pytest
from pathlib import Path
from organizer import execute_app_organization, execute_file_archiving, _get_file_type_folder


# ── file type detection ──────────────────────────────────────────────────────

def test_get_file_type_xlsx():
    assert _get_file_type_folder(Path("data.xlsx")) == "表格"

def test_get_file_type_csv():
    assert _get_file_type_folder(Path("data.csv")) == "表格"

def test_get_file_type_pdf():
    assert _get_file_type_folder(Path("report.pdf")) == "文档"

def test_get_file_type_md():
    assert _get_file_type_folder(Path("notes.md")) == "文档"

def test_get_file_type_mp4():
    assert _get_file_type_folder(Path("video.mp4")) == "视频"

def test_get_file_type_jpg():
    assert _get_file_type_folder(Path("photo.jpg")) == "图片"

def test_get_file_type_rar():
    assert _get_file_type_folder(Path("archive.rar")) == "压缩包"

def test_get_file_type_unknown():
    assert _get_file_type_folder(Path("mystery.xyz")) == "其他"


# ── app organization (Operation A) ──────────────────────────────────────────

def test_app_org_moves_shortcut_to_category(tmp_path):
    desktop = tmp_path / "Desktop"
    desktop.mkdir()
    lnk = desktop / "Chrome.lnk"
    lnk.write_text("")

    result = execute_app_organization(
        desktop_dir=desktop,
        shortcuts=[lnk],
        app_category_map={"工作工具": ["Chrome.lnk"]},
    )

    assert "Chrome.lnk" in result["moved"]
    assert (desktop / "工作工具" / "Chrome.lnk").exists()
    assert not lnk.exists()


def test_app_org_unknown_shortcut_goes_to_other(tmp_path):
    desktop = tmp_path / "Desktop"
    desktop.mkdir()
    lnk = desktop / "Unknown.lnk"
    lnk.write_text("")

    result = execute_app_organization(
        desktop_dir=desktop,
        shortcuts=[lnk],
        app_category_map={},
    )

    assert "Unknown.lnk" in result["moved"]
    assert (desktop / "其他应用" / "Unknown.lnk").exists()


def test_app_org_conflict_adds_timestamp(tmp_path):
    desktop = tmp_path / "Desktop"
    desktop.mkdir()
    (desktop / "工作工具").mkdir()
    (desktop / "工作工具" / "Chrome.lnk").write_text("existing")
    new_lnk = desktop / "Chrome.lnk"
    new_lnk.write_text("new")

    result = execute_app_organization(
        desktop_dir=desktop,
        shortcuts=[new_lnk],
        app_category_map={"工作工具": ["Chrome.lnk"]},
    )

    assert "Chrome.lnk" in result["moved"]
    files = list((desktop / "工作工具").iterdir())
    assert len(files) == 2  # original + timestamped


# ── file archiving (Operation B) ─────────────────────────────────────────────

def test_file_archive_work_project(tmp_path):
    desktop = tmp_path / "Desktop"
    desktop.mkdir()
    archive = tmp_path / "Archive"
    xlsx = desktop / "GCC六国源数据.xlsx"
    xlsx.write_text("")

    result = execute_file_archiving(
        archive_root=archive,
        files=[xlsx],
        project_file_map={"ROK": ["GCC六国源数据.xlsx"]},
    )

    assert "GCC六国源数据.xlsx" in result["moved"]
    assert (archive / "工作项目" / "ROK" / "表格" / "GCC六国源数据.xlsx").exists()


def test_file_archive_personal_image(tmp_path):
    desktop = tmp_path / "Desktop"
    desktop.mkdir()
    archive = tmp_path / "Archive"
    img = desktop / "微信图片_xxx.jpg"
    img.write_text("")

    result = execute_file_archiving(
        archive_root=archive,
        files=[img],
        project_file_map={"个人文件": ["微信图片_xxx.jpg"]},
    )

    assert "微信图片_xxx.jpg" in result["moved"]
    assert (archive / "个人文件" / "图片" / "微信图片_xxx.jpg").exists()


def test_file_archive_unclassified(tmp_path):
    desktop = tmp_path / "Desktop"
    desktop.mkdir()
    archive = tmp_path / "Archive"
    f = desktop / "新建文本文件.txt"
    f.write_text("")

    result = execute_file_archiving(
        archive_root=archive,
        files=[f],
        project_file_map={"临时未分类": ["新建文本文件.txt"]},
    )

    assert "新建文本文件.txt" in result["moved"]
    assert (archive / "临时未分类" / "新建文本文件.txt").exists()
