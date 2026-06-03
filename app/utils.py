"""Utility helpers for filesystem, timestamps, and Windows shell actions."""

from __future__ import annotations

import re
import subprocess
from datetime import datetime
from os import startfile
from pathlib import Path


INVALID_FILENAME_CHARS = r'<>:"/\|?*'


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def timestamp_compact() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def timestamp_display(value: str) -> str:
    try:
        return datetime.fromisoformat(value).strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return value


def safe_filename(value: str, fallback: str = "untitled") -> str:
    cleaned = value.strip()
    for char in INVALID_FILENAME_CHARS:
        cleaned = cleaned.replace(char, "_")
    cleaned = re.sub(r"\s+", "_", cleaned)
    cleaned = re.sub(r"_+", "_", cleaned).strip("._ ")
    return cleaned or fallback


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def unique_path(path: Path) -> Path:
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    parent = path.parent
    counter = 2
    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def unique_versioned_path(path: Path) -> Path:
    """Return a non-existing path using _v2, _v3 suffixes."""
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    parent = path.parent
    counter = 2
    while True:
        candidate = parent / f"{stem}_v{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def open_folder(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Folder does not exist: {path}")
    subprocess.Popen(["explorer", str(path)])


def open_file(path: Path) -> None:
    """Open a local file with the default Windows application."""
    if not path.exists():
        raise FileNotFoundError(f"File does not exist: {path}")
    startfile(str(path))


def cm_to_inches(value: float) -> float:
    return value / 2.54
