from pathlib import Path
from datetime import datetime
import shutil

FILE_TYPE_MAP: dict[str, set[str]] = {
    "表格": {".xlsx", ".xls", ".csv"},
    "文档": {".pdf", ".md", ".docx", ".doc", ".txt", ".pptx", ".ppt"},
    "视频": {".mp4", ".mov", ".avi", ".mkv", ".wmv"},
    "图片": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"},
    "压缩包": {".rar", ".zip", ".7z", ".tar", ".gz"},
}


def _get_file_type_folder(path: Path) -> str:
    suffix = path.suffix.lower()
    for folder, extensions in FILE_TYPE_MAP.items():
        if suffix in extensions:
            return folder
    return "其他"


def _safe_move(src: Path, dest_dir: Path) -> tuple[bool, str]:
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    if dest.exists():
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        dest = dest_dir / f"{src.stem}_{timestamp}{src.suffix}"
    try:
        shutil.move(str(src), str(dest))
        return True, str(dest)
    except (PermissionError, OSError) as e:
        return False, str(e)


def execute_app_organization(
    desktop_dir: Path,
    shortcuts: list[Path],
    app_category_map: dict[str, list[str]],
) -> dict:
    name_to_category: dict[str, str] = {}
    for category, names in app_category_map.items():
        for name in names:
            name_to_category[name] = category

    moved: list[str] = []
    skipped: list[tuple[str, str]] = []

    for shortcut in shortcuts:
        category = name_to_category.get(shortcut.name, "其他应用")
        ok, msg = _safe_move(shortcut, desktop_dir / category)
        if ok:
            moved.append(shortcut.name)
        else:
            skipped.append((shortcut.name, msg))

    return {"moved": moved, "skipped": skipped}


def execute_file_archiving(
    archive_root: Path,
    files: list[Path],
    project_file_map: dict[str, list[str]],
) -> dict:
    name_to_project: dict[str, str] = {}
    for project, names in project_file_map.items():
        for name in names:
            name_to_project[name] = project

    moved: list[str] = []
    skipped: list[tuple[str, str]] = []

    for f in files:
        project = name_to_project.get(f.name, "临时未分类")
        file_type = _get_file_type_folder(f)

        if project == "个人文件":
            dest_dir = archive_root / "个人文件" / file_type
        elif project == "临时未分类":
            dest_dir = archive_root / "临时未分类"
        else:
            dest_dir = archive_root / "工作项目" / project / file_type

        ok, msg = _safe_move(f, dest_dir)
        if ok:
            moved.append(f.name)
        else:
            skipped.append((f.name, msg))

    return {"moved": moved, "skipped": skipped}
