"""Shared data models for Proof of Test."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class CaptureRegion:
    x: int
    y: int
    width: int
    height: int

    def is_valid(self) -> bool:
        return self.width > 0 and self.height > 0

    def to_dict(self) -> dict[str, int]:
        return {
            "x": int(self.x),
            "y": int(self.y),
            "width": int(self.width),
            "height": int(self.height),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "CaptureRegion | None":
        if not data:
            return None
        try:
            region = cls(
                x=int(data.get("x", 0)),
                y=int(data.get("y", 0)),
                width=int(data.get("width", 0)),
                height=int(data.get("height", 0)),
            )
        except (TypeError, ValueError):
            return None
        return region if region.is_valid() else None


@dataclass(slots=True)
class ScreenshotRecord:
    sequence: int
    filename: str
    full_path: str
    captured_at: str
    capture_mode: str
    region: CaptureRegion | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "sequence": self.sequence,
            "filename": self.filename,
            "full_path": self.full_path,
            "captured_at": self.captured_at,
            "capture_mode": self.capture_mode,
            "region": self.region.to_dict() if self.region else None,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ScreenshotRecord":
        return cls(
            sequence=int(data["sequence"]),
            filename=str(data["filename"]),
            full_path=str(data["full_path"]),
            captured_at=str(data["captured_at"]),
            capture_mode=str(data["capture_mode"]),
            region=CaptureRegion.from_dict(data.get("region")),
        )


@dataclass(slots=True)
class AppSettings:
    app_name: str
    workspace_root: Path
    sessions_folder: Path
    templates_folder: Path
    program_folder: Path
    logs_folder: Path
    default_tester: str
    default_project: str
    default_application: str
    default_result: str
    default_capture_mode: str
    hotkey_capture: str
    hotkey_stop: str
    image_extension: str
    image_width_cm: float
    last_fixed_region: CaptureRegion
    header_text: str
    footer_text: str
    include_cover_page: bool
    include_timestamps: bool
    include_general_comment: bool
    context_text: str
    theme: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class TestSession:
    test_id: str
    test_name: str
    project: str
    application: str
    tester: str
    objective: str
    general_comment: str
    result: str
    capture_mode: str
    fixed_region: CaptureRegion | None
    created_at: str
    updated_at: str
    folder: Path
    screenshots_folder: Path
    output_folder: Path
    screenshots: list[ScreenshotRecord] = field(default_factory=list)

    def to_metadata(self) -> dict[str, Any]:
        return {
            "test_id": self.test_id,
            "test_name": self.test_name,
            "project": self.project,
            "application": self.application,
            "tester": self.tester,
            "objective": self.objective,
            "general_comment": self.general_comment,
            "result": self.result,
            "capture_mode": self.capture_mode,
            "fixed_region": self.fixed_region.to_dict() if self.fixed_region else None,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "session_folder": str(self.folder),
            "screenshots": [item.to_dict() for item in self.screenshots],
        }
