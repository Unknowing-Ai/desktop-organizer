from pathlib import Path
from typing import TypedDict


class ScanResult(TypedDict):
    shortcuts: list[Path]
    files: list[Path]
    folders: list[Path]
    skipped: list[Path]


def scan_desktop(desktop_dir: Path, system_whitelist: list[str]) -> ScanResult:
    shortcuts: list[Path] = []
    files: list[Path] = []
    folders: list[Path] = []
    skipped: list[Path] = []

    for item in desktop_dir.iterdir():
        name_lower = item.name.lower()
        if any(w.lower() in name_lower for w in system_whitelist):
            skipped.append(item)
            continue
        if item.is_dir():
            folders.append(item)
        elif item.suffix.lower() in (".lnk", ".url"):
            shortcuts.append(item)
        else:
            files.append(item)

    return ScanResult(shortcuts=shortcuts, files=files, folders=folders, skipped=skipped)
