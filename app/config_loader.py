"""Settings loader for settings.md YAML front matter."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import yaml

from app.models import AppSettings, CaptureRegion
from app.utils import ensure_directory


PROGRAM_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROGRAM_ROOT.parent
SETTINGS_PATH = PROGRAM_ROOT / "settings.md"

DEFAULT_SETTINGS_MD = """---
app_name: "Proof of Test"
workspace_root: "C:/ZFILES/Proof_of_test"
sessions_folder: "C:/ZFILES/Proof_of_test/Sessions"
templates_folder: "C:/ZFILES/Proof_of_test/Templates"

default_tester: "Tester Name"
default_project: "Project Name"
default_application: "Web App"
default_result: "PASS"

capture:
  default_mode: "active_window"
  hotkey_capture: "ctrl+alt+shift+p"
  hotkey_stop: "ctrl+esc"
  image_extension: ".png"
  image_width_cm: 14
  last_fixed_region:
    x: 100
    y: 100
    width: 800
    height: 600

document:
  header_text: "PROOF OF TEST"
  footer_text: "Proof of Test"
  include_cover_page: false
  include_timestamps: true
  include_general_comment: true
  context_text: "This document contains the proof captured during the execution of the test session."

theme:
  primary_blue: "#00A3E0"
  deep_navy: "#003B5C"
  background: "#F5F7FA"
  surface: "#FFFFFF"
  text_main: "#1F2937"
  text_muted: "#6B7280"
  border: "#D9E2EC"
---

# Proof of Test Settings

This file controls the default behavior of the local Proof of Test application.

You can update the YAML values above to adjust folders, default tester, capture hotkeys, document text, and visual theme.

The app must not require the user to edit this file for normal use.
"""


def ensure_default_settings(path: Path = SETTINGS_PATH) -> None:
    if not path.exists():
        path.write_text(DEFAULT_SETTINGS_MD, encoding="utf-8")


def extract_front_matter(text: str) -> dict[str, Any]:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    parsed = yaml.safe_load(parts[1]) or {}
    if not isinstance(parsed, dict):
        return {}
    return parsed


def load_settings(path: Path = SETTINGS_PATH) -> AppSettings:
    ensure_default_settings(path)
    raw = path.read_text(encoding="utf-8")
    data = extract_front_matter(raw)
    if not data:
        logging.warning("Settings front matter missing or invalid. Using defaults.")
        data = extract_front_matter(DEFAULT_SETTINGS_MD)

    capture = data.get("capture", {}) or {}
    document = data.get("document", {}) or {}
    region = CaptureRegion.from_dict(capture.get("last_fixed_region")) or CaptureRegion(100, 100, 800, 600)
    workspace_root = Path(data.get("workspace_root", str(WORKSPACE_ROOT)))
    sessions_folder = Path(data.get("sessions_folder", str(workspace_root / "Sessions")))
    templates_folder = Path(data.get("templates_folder", str(workspace_root / "Templates")))
    logs_folder = PROGRAM_ROOT / "logs"

    for folder in (workspace_root, PROGRAM_ROOT, sessions_folder, templates_folder, PROGRAM_ROOT / "app", PROGRAM_ROOT / "assets", logs_folder):
        ensure_directory(folder)

    return AppSettings(
        app_name=str(data.get("app_name", "Proof of Test")),
        workspace_root=workspace_root,
        sessions_folder=sessions_folder,
        templates_folder=templates_folder,
        program_folder=PROGRAM_ROOT,
        logs_folder=logs_folder,
        default_tester=str(data.get("default_tester", "")),
        default_project=str(data.get("default_project", "")),
        default_application=str(data.get("default_application", "Fiori")),
        default_result=str(data.get("default_result", "PASS")),
        default_capture_mode=str(capture.get("default_mode", "active_window")),
        hotkey_capture=str(capture.get("hotkey_capture", "ctrl+alt+shift+p")),
        hotkey_stop=str(capture.get("hotkey_stop", "ctrl+esc")),
        image_extension=str(capture.get("image_extension", ".png")),
        image_width_cm=float(capture.get("image_width_cm", 14)),
        last_fixed_region=region,
        header_text=str(document.get("header_text", "PROOF OF TEST")),
        footer_text=str(document.get("footer_text", "Proof of Test")),
        include_cover_page=bool(document.get("include_cover_page", False)),
        include_timestamps=bool(document.get("include_timestamps", True)),
        include_general_comment=bool(document.get("include_general_comment", True)),
        context_text=str(document.get("context_text", "")),
        theme=dict(data.get("theme", {}) or {}),
    )
