"""Screenshot capture logic."""

from __future__ import annotations

import ctypes
import ctypes.wintypes
import logging
from pathlib import Path

from PIL import ImageGrab

from app.models import CaptureRegion, ScreenshotRecord, TestSession
from app.utils import now_iso, safe_filename, timestamp_compact, unique_path


class CaptureError(RuntimeError):
    """Raised when a screenshot cannot be captured."""


class CaptureEngine:
    def __init__(self, image_extension: str = ".png") -> None:
        self.image_extension = image_extension if image_extension.startswith(".") else f".{image_extension}"

    def capture(self, session: TestSession, mode: str, region: CaptureRegion | None = None) -> ScreenshotRecord:
        sequence = len(session.screenshots) + 1
        test_id = safe_filename(session.test_id, "TEST")
        filename = f"{test_id}_{sequence:03d}_{timestamp_compact()}{self.image_extension}"
        output_path = unique_path(session.screenshots_folder / filename)

        if mode == "full_screen":
            image = ImageGrab.grab()
            used_region = None
        elif mode == "active_window":
            bbox = self._active_window_bbox()
            image = ImageGrab.grab(bbox=bbox)
            used_region = CaptureRegion(bbox[0], bbox[1], bbox[2] - bbox[0], bbox[3] - bbox[1])
        elif mode == "fixed_region":
            if not region or not region.is_valid():
                raise CaptureError("Select a valid fixed region before capturing.")
            bbox = (region.x, region.y, region.x + region.width, region.y + region.height)
            image = ImageGrab.grab(bbox=bbox)
            used_region = region
        else:
            raise CaptureError(f"Unsupported capture mode: {mode}")

        if image.width <= 0 or image.height <= 0:
            raise CaptureError("The captured image is empty.")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_path)
        logging.info("Screenshot captured: %s", output_path)
        return ScreenshotRecord(
            sequence=sequence,
            filename=output_path.name,
            full_path=str(output_path),
            captured_at=now_iso(),
            capture_mode=mode,
            region=used_region,
        )

    def _active_window_bbox(self) -> tuple[int, int, int, int]:
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            raise CaptureError("No active window was detected.")

        rect = ctypes.wintypes.RECT()
        if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            raise CaptureError("Could not read the active window bounds.")

        left, top, right, bottom = rect.left, rect.top, rect.right, rect.bottom
        if right <= left or bottom <= top:
            raise CaptureError("The active window bounds are invalid.")
        return left, top, right, bottom
