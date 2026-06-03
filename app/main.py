"""Application entry point."""

from __future__ import annotations

import logging
import sys
from datetime import datetime

from PySide6.QtWidgets import QApplication, QMessageBox

from app.config_loader import load_settings
from app.gui import MainWindow


def configure_logging(logs_folder) -> None:
    logs_folder.mkdir(parents=True, exist_ok=True)
    log_path = logs_folder / f"proof_of_test_{datetime.now().strftime('%Y%m%d')}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def main() -> int:
    app = QApplication(sys.argv)
    try:
        settings = load_settings()
        configure_logging(settings.logs_folder)
        logging.info("App started")
        window = MainWindow(settings)
        window.show()
        return app.exec()
    except Exception as exc:
        logging.exception("Application startup failed")
        QMessageBox.critical(None, "Proof of Test", f"Could not start Proof of Test:\n{exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
