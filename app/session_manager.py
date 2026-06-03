"""Session folder and metadata management."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.models import CaptureRegion, ScreenshotRecord, TestSession
from app.utils import ensure_directory, now_iso, safe_filename, timestamp_compact


class SessionManager:
    def __init__(self, sessions_root: Path) -> None:
        self.sessions_root = ensure_directory(sessions_root)

    def create_session(
        self,
        data: dict[str, str],
        capture_mode: str,
        fixed_region: CaptureRegion | None,
        parent_folder: Path | None = None,
    ) -> TestSession:
        test_id = data["test_id"].strip()
        test_name = data["test_name"].strip()
        safe_id = safe_filename(test_id, "TEST")
        safe_name = safe_filename(test_name, "Test_Session")
        session_parent = ensure_directory(parent_folder or self.sessions_root)
        base_folder = session_parent / f"{timestamp_compact()}_{safe_id}_{safe_name}"
        folder = base_folder
        counter = 2
        while folder.exists():
            folder = self.sessions_root / f"{base_folder.name}_{counter}"
            counter += 1

        screenshots_folder = ensure_directory(folder / "screenshots")
        output_folder = ensure_directory(folder / "output")
        created_at = now_iso()
        session = TestSession(
            test_id=test_id,
            test_name=test_name,
            project=data.get("project", ""),
            application=data.get("application", ""),
            tester=data.get("tester", ""),
            objective=data.get("objective", ""),
            general_comment=data.get("general_comment", ""),
            result=data.get("result", "PASS"),
            capture_mode=capture_mode,
            fixed_region=fixed_region,
            created_at=created_at,
            updated_at=created_at,
            folder=folder,
            screenshots_folder=screenshots_folder,
            output_folder=output_folder,
        )
        self.save_metadata(session)
        return session

    def save_metadata(self, session: TestSession) -> None:
        session.updated_at = now_iso()
        ensure_directory(session.folder)
        (session.folder / "metadata.json").write_text(
            json.dumps(session.to_metadata(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def update_form_data(
        self,
        session: TestSession,
        data: dict[str, str],
        capture_mode: str,
        fixed_region: CaptureRegion | None,
    ) -> None:
        session.test_id = data.get("test_id", session.test_id).strip()
        session.test_name = data.get("test_name", session.test_name).strip()
        session.project = data.get("project", session.project)
        session.application = data.get("application", session.application)
        session.tester = data.get("tester", session.tester)
        session.objective = data.get("objective", session.objective)
        session.general_comment = data.get("general_comment", session.general_comment)
        session.result = data.get("result", session.result)
        session.capture_mode = capture_mode
        session.fixed_region = fixed_region
        self.save_metadata(session)

    def add_screenshot(self, session: TestSession, record: ScreenshotRecord) -> None:
        session.screenshots.append(record)
        session.screenshots.sort(key=lambda item: (item.captured_at, item.sequence))
        self.save_metadata(session)

    def delete_screenshot(self, session: TestSession, sequence: int) -> bool:
        record = next((item for item in session.screenshots if item.sequence == sequence), None)
        if not record:
            return False
        image_path = Path(record.full_path)
        if image_path.exists():
            image_path.unlink()
        session.screenshots = [item for item in session.screenshots if item.sequence != sequence]
        self.save_metadata(session)
        return True

    def load_session(self, folder: Path) -> TestSession:
        metadata_path = folder / "metadata.json"
        data: dict[str, Any] = json.loads(metadata_path.read_text(encoding="utf-8"))
        screenshots = [ScreenshotRecord.from_dict(item) for item in data.get("screenshots", [])]
        return TestSession(
            test_id=data.get("test_id", ""),
            test_name=data.get("test_name", ""),
            project=data.get("project", ""),
            application=data.get("application", ""),
            tester=data.get("tester", ""),
            objective=data.get("objective", ""),
            general_comment=data.get("general_comment", ""),
            result=data.get("result", "PASS"),
            capture_mode=data.get("capture_mode", "active_window"),
            fixed_region=CaptureRegion.from_dict(data.get("fixed_region")),
            created_at=data.get("created_at", now_iso()),
            updated_at=data.get("updated_at", now_iso()),
            folder=folder,
            screenshots_folder=folder / "screenshots",
            output_folder=folder / "output",
            screenshots=screenshots,
        )
