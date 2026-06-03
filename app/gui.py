"""PySide6 GUI for Proof of Test."""

from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QComboBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QFileDialog,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.capture_engine import CaptureEngine, CaptureError
from app.document_builder import DocumentBuilder
from app.models import AppSettings, CaptureRegion, TestSession
from app.region_selector import RegionSelector
from app.session_manager import SessionManager
from app.utils import open_file, open_folder, timestamp_display

try:
    import keyboard
except Exception:  # pragma: no cover - optional dependency/runtime permissions
    keyboard = None


MODE_LABELS = {
    "full_screen": "Full Screen",
    "active_window": "Active Window",
    "fixed_region": "Fixed Region",
}


class HotkeyBridge(QObject):
    capture_requested = Signal()
    stop_requested = Signal()


class MainWindow(QMainWindow):
    def __init__(self, settings: AppSettings) -> None:
        super().__init__()
        self.settings = settings
        self.session_manager = SessionManager(settings.sessions_folder)
        self.capture_engine = CaptureEngine(settings.image_extension)
        self.document_builder = DocumentBuilder(settings)
        self.current_session: TestSession | None = None
        self.fixed_region: CaptureRegion | None = settings.last_fixed_region
        self.region_selector: RegionSelector | None = None
        self.hotkey_bridge = HotkeyBridge()
        self.hotkey_bridge.capture_requested.connect(self.capture_now)
        self.hotkey_bridge.stop_requested.connect(self.stop_listening)
        self.hotkey_handles: list[object] = []

        self.setWindowTitle(settings.app_name)
        self.resize(1280, 760)
        self.setMinimumSize(1100, 680)
        self._build_ui()
        self._apply_style()
        self._set_status("Ready", "ready")
        self._set_capture_mode(settings.default_capture_mode)
        self._update_region_label()
        self._update_actions_enabled()

    def closeEvent(self, event) -> None:  # type: ignore[override]
        self._unregister_hotkeys()
        super().closeEvent(event)

    def _build_ui(self) -> None:
        root = QWidget()
        outer = QVBoxLayout(root)
        outer.setContentsMargins(22, 16, 22, 18)
        outer.setSpacing(12)

        header = QHBoxLayout()
        header.setSpacing(12)
        title_box = QVBoxLayout()
        title_box.setSpacing(0)
        title = QLabel("Proof of Test")
        title.setObjectName("AppTitle")
        subtitle = QLabel("Capture test proof. Generate the document.")
        subtitle.setObjectName("Subtitle")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        self.status_badge = QLabel("Ready")
        self.status_badge.setObjectName("StatusBadge")
        header.addLayout(title_box)
        header.addStretch(1)
        header.addWidget(self.status_badge, alignment=Qt.AlignmentFlag.AlignTop)
        outer.addLayout(header)

        dashboard = QHBoxLayout()
        dashboard.setSpacing(16)
        left_column = QVBoxLayout()
        right_column = QVBoxLayout()
        left_column.setSpacing(12)
        right_column.setSpacing(12)

        left_column.addWidget(self._build_session_card())
        left_column.addWidget(self._build_controls_card())
        left_column.addStretch(1)
        right_column.addWidget(self._build_capture_mode_card())
        right_column.addWidget(self._build_screenshots_card(), stretch=1)

        dashboard.addLayout(left_column, stretch=58)
        dashboard.addLayout(right_column, stretch=42)
        outer.addLayout(dashboard, stretch=1)
        self.setCentralWidget(root)

        menu = self.menuBar().addMenu("File")
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        menu.addAction(exit_action)

    def _build_session_card(self) -> QWidget:
        card = self._card("Test Session")
        grid = QGridLayout()
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(8)
        self.test_id_input = QLineEdit()
        self.test_name_input = QLineEdit()
        self.project_input = QLineEdit(self.settings.default_project)
        self.application_input = QComboBox()
        self.application_input.addItems(["SAP GUI", "Fiori", "Web App", "Mobile App", "Desktop App", "Excel", "Other"])
        self.application_input.setCurrentText(self.settings.default_application)
        self.tester_input = QLineEdit(self.settings.default_tester)
        self.objective_input = QTextEdit()
        self.objective_input.setFixedHeight(60)
        self.comment_input = QTextEdit()
        self.comment_input.setFixedHeight(60)
        self.result_input = QComboBox()
        self.result_input.addItems(["PASS", "FAIL", "BLOCKED", "IN PROGRESS"])
        self.result_input.setCurrentText(self.settings.default_result)
        self.output_root_input = QLineEdit(str(self.settings.workspace_root))
        self.output_root_input.setReadOnly(False)
        self.browse_output_button = QPushButton("Browse")
        self.browse_output_button.clicked.connect(self.browse_output_root)
        output_root_row = QFrame()
        output_root_row.setObjectName("InlineField")
        output_root_layout = QHBoxLayout(output_root_row)
        output_root_layout.setContentsMargins(0, 0, 0, 0)
        output_root_layout.setSpacing(8)
        output_root_layout.addWidget(self.output_root_input, stretch=1)
        output_root_layout.addWidget(self.browse_output_button)

        grid.addWidget(self._field("Test ID", self.test_id_input), 0, 0)
        grid.addWidget(self._field("Test Name", self.test_name_input), 0, 1, 1, 3)
        grid.addWidget(self._field("Project", self.project_input), 1, 0)
        grid.addWidget(self._field("Application", self.application_input), 1, 1)
        grid.addWidget(self._field("Tester", self.tester_input), 1, 2)
        grid.addWidget(self._field("Result", self.result_input), 1, 3)
        grid.addWidget(self._field("Objective", self.objective_input), 2, 0, 1, 2)
        grid.addWidget(self._field("General Comment", self.comment_input), 2, 2, 1, 2)
        grid.addWidget(self._field("Output Root", output_root_row), 3, 0, 1, 4)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)
        grid.setColumnStretch(3, 1)
        card.layout().addLayout(grid)
        return card

    def _build_capture_mode_card(self) -> QWidget:
        card = self._card("Capture Mode")
        self.mode_group = QButtonGroup(self)
        self.full_radio = QRadioButton("Full Screen")
        self.active_radio = QRadioButton("Active Window")
        self.fixed_radio = QRadioButton("Fixed Region")
        mode_row = QHBoxLayout()
        mode_row.setSpacing(12)
        for button, value in ((self.full_radio, "full_screen"), (self.active_radio, "active_window"), (self.fixed_radio, "fixed_region")):
            self.mode_group.addButton(button)
            button.setProperty("mode", value)
            button.toggled.connect(self._on_mode_changed)
            mode_row.addWidget(button)
        mode_row.addStretch(1)
        card.layout().addLayout(mode_row)

        self.region_label = QLabel()
        self.region_label.setObjectName("RegionLabel")
        self.region_label.setWordWrap(False)
        buttons = QHBoxLayout()
        buttons.setSpacing(8)
        self.select_region_button = QPushButton("Select Region")
        self.use_last_region_button = QPushButton("Use Last Region")
        self.clear_region_button = QPushButton("Clear Region")
        self.select_region_button.clicked.connect(self.select_region)
        self.use_last_region_button.clicked.connect(self.use_last_region)
        self.clear_region_button.clicked.connect(self.clear_region)
        buttons.addWidget(self.select_region_button)
        buttons.addWidget(self.use_last_region_button)
        buttons.addWidget(self.clear_region_button)
        buttons.addStretch(1)
        card.layout().addWidget(self.region_label)
        card.layout().addLayout(buttons)
        return card

    def _build_controls_card(self) -> QWidget:
        card = self._card("Capture Control")
        self.create_session_button = QPushButton("Create Session")
        self.start_button = QPushButton("Start Listening")
        self.stop_button = QPushButton("Stop Listening")
        self.capture_button = QPushButton("Capture Now")
        self.open_folder_button = QPushButton("Open Session Folder")
        self.generate_button = QPushButton("Generate Word")
        self.create_session_button.setObjectName("PrimaryButton")
        self.capture_button.setObjectName("PrimaryButton")
        self.generate_button.setObjectName("SecondaryButton")

        self.create_session_button.clicked.connect(self.create_session)
        self.start_button.clicked.connect(self.start_listening)
        self.stop_button.clicked.connect(self.stop_listening)
        self.capture_button.clicked.connect(self.capture_now)
        self.open_folder_button.clicked.connect(self.open_session_folder)
        self.generate_button.clicked.connect(self.generate_word)

        row1 = QHBoxLayout()
        row2 = QHBoxLayout()
        row1.setSpacing(8)
        row2.setSpacing(8)
        row1.addWidget(self.create_session_button)
        row1.addWidget(self.start_button)
        row1.addWidget(self.stop_button)
        row1.addWidget(self.capture_button)
        row2.addWidget(self.open_folder_button)
        row2.addWidget(self.generate_button)
        row2.addStretch(1)
        card.layout().addLayout(row1)
        card.layout().addLayout(row2)
        self.hotkey_hint = QLabel(f"Capture hotkey: {self.settings.hotkey_capture} | Stop: {self.settings.hotkey_stop}")
        self.hotkey_hint.setObjectName("Hint")
        card.layout().addWidget(self.hotkey_hint)
        return card

    def _build_screenshots_card(self) -> QWidget:
        self.screenshots_card = self._card("Captured Screenshots (0)")
        card = self.screenshots_card
        self.screenshot_count = QLabel("No screenshots captured yet.")
        self.screenshot_count.setObjectName("Hint")
        self.screenshot_list = QListWidget()
        self.screenshot_list.setMinimumHeight(300)
        self.screenshot_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.screenshot_list.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.screenshot_list.setUniformItemSizes(True)
        self.screenshot_list.itemDoubleClicked.connect(self.open_selected_screenshot)
        self.screenshot_list.currentItemChanged.connect(lambda _current, _previous: self._update_actions_enabled())
        list_actions = QHBoxLayout()
        list_actions.setSpacing(8)
        self.delete_screenshot_button = QPushButton("Delete Selected")
        self.refresh_screenshots_button = QPushButton("Refresh List")
        self.delete_screenshot_button.clicked.connect(self.delete_selected_screenshot)
        self.refresh_screenshots_button.clicked.connect(self.refresh_screenshot_list)
        list_actions.addWidget(self.delete_screenshot_button)
        list_actions.addWidget(self.refresh_screenshots_button)
        list_actions.addStretch(1)
        card.layout().addWidget(self.screenshot_count)
        card.layout().addLayout(list_actions)
        card.layout().addWidget(self.screenshot_list)
        return card

    def _card(self, title: str) -> QGroupBox:
        group = QGroupBox(title)
        group.setObjectName("Card")
        layout = QVBoxLayout(group)
        layout.setContentsMargins(14, 18, 14, 14)
        layout.setSpacing(9)
        return group

    def _field(self, label_text: str, widget: QWidget) -> QWidget:
        container = QFrame()
        container.setObjectName("Field")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(3)
        label = QLabel(label_text)
        label.setObjectName("FieldLabel")
        layout.addWidget(label)
        layout.addWidget(widget)
        return container

    def _apply_style(self) -> None:
        theme = {
            "primary_blue": "#00A3E0",
            "deep_navy": "#003B5C",
            "background": "#F5F7FA",
            "surface": "#FFFFFF",
            "text_main": "#1F2937",
            "text_muted": "#6B7280",
            "border": "#D9E2EC",
            **self.settings.theme,
        }
        self.setStyleSheet(
            f"""
            QMainWindow, QWidget {{ background: {theme['background']}; color: {theme['text_main']}; font-family: Segoe UI; font-size: 10pt; }}
            #AppTitle {{ color: {theme['deep_navy']}; font-size: 25px; font-weight: 700; }}
            #Subtitle, #Hint {{ color: {theme['text_muted']}; }}
            #FieldLabel {{ color: {theme['text_muted']}; font-size: 9pt; font-weight: 600; }}
            QFrame#Field {{ background: transparent; border: none; }}
            QFrame#InlineField {{ background: transparent; border: none; }}
            QGroupBox#Card {{ background: {theme['surface']}; border: 1px solid {theme['border']}; border-radius: 10px; margin-top: 12px; font-weight: 650; color: {theme['deep_navy']}; }}
            QGroupBox#Card::title {{ subcontrol-origin: margin; left: 14px; padding: 0 6px; }}
            QLineEdit, QTextEdit, QComboBox, QListWidget {{ background: white; border: 1px solid {theme['border']}; border-radius: 7px; padding: 6px; color: {theme['text_main']}; }}
            QLineEdit, QComboBox {{ min-height: 22px; }}
            QTextEdit {{ padding: 5px; }}
            QListWidget {{ outline: 0; }}
            QListWidget::item {{ border-bottom: 1px solid #EEF2F6; padding: 7px 6px; }}
            QListWidget::item:selected {{ background: #E0F2FE; color: {theme['deep_navy']}; }}
            QPushButton {{ background: white; border: 1px solid {theme['border']}; border-radius: 8px; padding: 8px 12px; color: {theme['deep_navy']}; font-weight: 600; }}
            QPushButton:hover {{ border-color: {theme['primary_blue']}; }}
            QPushButton:disabled {{ color: #9CA3AF; background: #F3F4F6; }}
            QPushButton#PrimaryButton {{ background: {theme['primary_blue']}; color: white; border-color: {theme['primary_blue']}; }}
            QPushButton#SecondaryButton {{ background: white; color: {theme['deep_navy']}; border-color: {theme['border']}; }}
            #StatusBadge {{ border-radius: 12px; padding: 6px 13px; font-weight: 700; }}
            #RegionLabel {{ background: #F8FAFC; border: 1px solid {theme['border']}; border-radius: 8px; padding: 7px 9px; color: {theme['text_main']}; }}
            QRadioButton {{ color: {theme['text_main']}; spacing: 7px; padding: 3px 2px; }}
            QRadioButton:checked {{ color: {theme['deep_navy']}; font-weight: 700; }}
            QRadioButton::indicator {{ width: 16px; height: 16px; border-radius: 8px; border: 2px solid {theme['border']}; background: white; }}
            QRadioButton::indicator:hover {{ border-color: {theme['primary_blue']}; }}
            QRadioButton::indicator:checked {{ border: 4px solid {theme['primary_blue']}; background: white; }}
            """
        )

    def _set_status(self, text: str, state: str) -> None:
        colors = {
            "ready": ("#E0F2FE", "#003B5C"),
            "listening": ("#DCFCE7", "#166534"),
            "captured": ("#FEF3C7", "#92400E"),
            "document": ("#DBEAFE", "#1E40AF"),
            "error": ("#FEE2E2", "#991B1B"),
        }
        bg, fg = colors.get(state, colors["ready"])
        self.status_badge.setText(text)
        self.status_badge.setStyleSheet(f"background: {bg}; color: {fg};")

    def _mode(self) -> str:
        for button in (self.full_radio, self.active_radio, self.fixed_radio):
            if button.isChecked():
                return str(button.property("mode"))
        return "active_window"

    def _set_capture_mode(self, mode: str) -> None:
        mode = mode if mode in MODE_LABELS else "active_window"
        for button in (self.full_radio, self.active_radio, self.fixed_radio):
            button.setChecked(button.property("mode") == mode)

    def _on_mode_changed(self) -> None:
        if self.current_session:
            self.current_session.capture_mode = self._mode()
            self.current_session.fixed_region = self.fixed_region
            self.session_manager.save_metadata(self.current_session)

    def _form_data(self) -> dict[str, str]:
        return {
            "test_id": self.test_id_input.text(),
            "test_name": self.test_name_input.text(),
            "project": self.project_input.text(),
            "application": self.application_input.currentText(),
            "tester": self.tester_input.text(),
            "objective": self.objective_input.toPlainText(),
            "general_comment": self.comment_input.toPlainText(),
            "result": self.result_input.currentText(),
        }

    def _validate_session_inputs(self) -> bool:
        if not self.test_id_input.text().strip() or not self.test_name_input.text().strip():
            self._error("Test ID and Test Name are required.")
            return False
        if not self.output_root_input.text().strip():
            self._error("Output Root is required.")
            return False
        return True

    def _validate_capture_ready(self) -> bool:
        if not self.current_session:
            self._error("Create a session before capturing.")
            return False
        if self._mode() == "fixed_region" and not (self.fixed_region and self.fixed_region.is_valid()):
            self._error("Select a fixed region before capturing.")
            return False
        return True

    def create_session(self) -> None:
        if not self._validate_session_inputs():
            return
        try:
            output_root = Path(self.output_root_input.text().strip()).expanduser()
            self.current_session = self.session_manager.create_session(
                self._form_data(),
                self._mode(),
                self.fixed_region,
                parent_folder=output_root,
            )
            logging.info("Session created: %s", self.current_session.folder)
            self._set_status("Ready", "ready")
            self._refresh_screenshots()
            self._update_actions_enabled()
            QMessageBox.information(self, "Session Created", f"Session folder created:\n{self.current_session.folder}")
        except Exception as exc:
            logging.exception("Session creation failed")
            self._error(f"Could not create session:\n{exc}")

    def browse_output_root(self) -> None:
        selected = QFileDialog.getExistingDirectory(
            self,
            "Select Output Root",
            self.output_root_input.text().strip() or str(self.settings.workspace_root),
        )
        if selected:
            self.output_root_input.setText(selected)

    def start_listening(self) -> None:
        if not self._validate_capture_ready():
            return
        if keyboard is None:
            self._error("Global hotkeys are not available. You can still use Capture Now.")
            return
        try:
            self._unregister_hotkeys()
            self.hotkey_handles.append(keyboard.add_hotkey(self.settings.hotkey_capture, self.hotkey_bridge.capture_requested.emit))
            self.hotkey_handles.append(keyboard.add_hotkey(self.settings.hotkey_stop, self.hotkey_bridge.stop_requested.emit))
            self._set_status("Listening", "listening")
            logging.info("Hotkey listener started")
        except Exception as exc:
            logging.exception("Hotkey registration failed")
            self._error(f"Could not start global hotkeys. Capture Now still works.\n\n{exc}")

    def stop_listening(self) -> None:
        self._unregister_hotkeys()
        if self.current_session and self.current_session.screenshots:
            self._set_status("Captured", "captured")
        else:
            self._set_status("Ready", "ready")
        logging.info("Hotkey listener stopped")

    def _unregister_hotkeys(self) -> None:
        if keyboard is None:
            self.hotkey_handles.clear()
            return
        for handle in self.hotkey_handles:
            try:
                keyboard.remove_hotkey(handle)
            except Exception:
                logging.debug("Ignoring hotkey removal failure", exc_info=True)
        self.hotkey_handles.clear()

    def capture_now(self) -> None:
        if not self._validate_capture_ready() or not self.current_session:
            return
        try:
            self.session_manager.update_form_data(self.current_session, self._form_data(), self._mode(), self.fixed_region)
            QApplication.processEvents()
            record = self.capture_engine.capture(self.current_session, self._mode(), self.fixed_region)
            self.session_manager.add_screenshot(self.current_session, record)
            self._refresh_screenshots()
            self._set_status("Captured", "captured")
        except CaptureError as exc:
            self._error(str(exc))
        except Exception as exc:
            logging.exception("Screenshot capture failed")
            self._error(f"Could not capture screenshot:\n{exc}")

    def select_region(self) -> None:
        self.region_selector = RegionSelector()
        self.region_selector.region_selected.connect(self._region_selected)
        self.region_selector.cancelled.connect(lambda: self._set_status("Ready", "ready"))
        self.region_selector.show()
        self._set_status("Select Region", "listening")

    def _region_selected(self, region: CaptureRegion) -> None:
        self.fixed_region = region
        self._set_capture_mode("fixed_region")
        self._update_region_label()
        if self.current_session:
            self.current_session.fixed_region = region
            self.current_session.capture_mode = "fixed_region"
            self.session_manager.save_metadata(self.current_session)
        self._set_status("Ready", "ready")

    def use_last_region(self) -> None:
        self.fixed_region = self.settings.last_fixed_region
        self._set_capture_mode("fixed_region")
        self._update_region_label()

    def clear_region(self) -> None:
        self.fixed_region = None
        self._update_region_label()

    def _update_region_label(self) -> None:
        if self.fixed_region:
            self.region_label.setText(
                f"X {self.fixed_region.x} | Y {self.fixed_region.y} | "
                f"Width {self.fixed_region.width} | Height {self.fixed_region.height}"
            )
        else:
            self.region_label.setText("No fixed region selected.")

    def open_session_folder(self) -> None:
        if not self.current_session:
            self._error("Create a session before opening its folder.")
            return
        try:
            open_folder(self.current_session.folder)
        except Exception as exc:
            self._error(f"Could not open folder:\n{exc}")

    def open_selected_screenshot(self, item: QListWidgetItem | None = None) -> None:
        selected = item or self.screenshot_list.currentItem()
        if not selected:
            self._error("Select a screenshot first.")
            return
        image_path = Path(str(selected.data(Qt.ItemDataRole.UserRole)))
        try:
            open_file(image_path)
        except FileNotFoundError:
            QMessageBox.warning(self, "Screenshot Missing", "The selected screenshot file no longer exists.")
            self.refresh_screenshot_list()
        except Exception as exc:
            self._error(f"Could not open screenshot:\n{exc}")

    def delete_selected_screenshot(self) -> None:
        if not self.current_session:
            self._error("Create a session before deleting screenshots.")
            return
        selected = self.screenshot_list.currentItem()
        if not selected:
            self._error("Select a screenshot to delete.")
            return
        sequence = selected.data(Qt.ItemDataRole.UserRole + 1)
        image_path = Path(str(selected.data(Qt.ItemDataRole.UserRole)))
        message = "Delete this screenshot from the session?"
        if not image_path.exists():
            message = "This screenshot file is already missing. Remove it from the session metadata?"
        response = QMessageBox.question(
            self,
            "Delete Screenshot",
            message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if response != QMessageBox.StandardButton.Yes:
            return
        try:
            if self.session_manager.delete_screenshot(self.current_session, int(sequence)):
                logging.info("Screenshot deleted: %s", image_path)
                self._refresh_screenshots()
                self._set_status("Captured" if self.current_session.screenshots else "Ready", "captured" if self.current_session.screenshots else "ready")
            else:
                self._error("The selected screenshot was not found in metadata.")
        except Exception as exc:
            logging.exception("Screenshot deletion failed")
            self._error(f"Could not delete screenshot:\n{exc}")

    def refresh_screenshot_list(self) -> None:
        if not self.current_session:
            self._error("Create a session before refreshing screenshots.")
            return
        try:
            self.current_session = self.session_manager.load_session(self.current_session.folder)
            self._refresh_screenshots()
        except Exception as exc:
            logging.exception("Screenshot refresh failed")
            self._error(f"Could not refresh screenshot list:\n{exc}")

    def generate_word(self) -> None:
        if not self.current_session:
            self._error("Create a session before generating Word.")
            return
        try:
            self.session_manager.update_form_data(self.current_session, self._form_data(), self._mode(), self.fixed_region)
            output = self.document_builder.build(self.current_session)
            logging.info("Word document generated: %s", output)
            self._set_status("Document Ready", "document")
            self._show_word_generated_dialog(output)
        except Exception as exc:
            logging.exception("Word generation failed")
            self._error(f"Could not generate Word document:\n{exc}")

    def _show_word_generated_dialog(self, output_path) -> None:
        dialog = QMessageBox(self)
        dialog.setIcon(QMessageBox.Icon.Information)
        dialog.setWindowTitle("Word Generated")
        dialog.setText("Document created successfully.")
        dialog.setInformativeText(f"File:\n{output_path.name}\n\nFolder:\n{output_path.parent}")
        dialog.setDetailedText(str(output_path))
        open_button = dialog.addButton("Open Folder", QMessageBox.ButtonRole.ActionRole)
        dialog.addButton(QMessageBox.StandardButton.Ok)
        dialog.exec()
        if dialog.clickedButton() == open_button:
            try:
                open_folder(output_path.parent)
            except Exception as exc:
                self._error(f"Could not open output folder:\n{exc}")

    def _refresh_screenshots(self) -> None:
        self.screenshot_list.clear()
        screenshots = self.current_session.screenshots if self.current_session else []
        for item in sorted(screenshots, key=lambda record: (record.captured_at, record.sequence)):
            label = f"{item.sequence:03d} | {timestamp_display(item.captured_at)} | {MODE_LABELS.get(item.capture_mode, item.capture_mode)}"
            row = QListWidgetItem(label)
            row.setToolTip(f"{item.filename}\n{item.full_path}")
            row.setData(Qt.ItemDataRole.UserRole, item.full_path)
            row.setData(Qt.ItemDataRole.UserRole + 1, item.sequence)
            self.screenshot_list.addItem(row)
        count = len(screenshots)
        self.screenshots_card.setTitle(f"Captured Screenshots ({count})")
        self.screenshot_count.setText("No screenshots captured yet." if count == 0 else f"{count} item{'s' if count != 1 else ''} captured")
        self.generate_button.setObjectName("PrimaryButton" if count > 0 else "SecondaryButton")
        self.generate_button.style().unpolish(self.generate_button)
        self.generate_button.style().polish(self.generate_button)
        self._update_actions_enabled()

    def _update_actions_enabled(self) -> None:
        has_session = self.current_session is not None
        self.start_button.setEnabled(has_session)
        self.stop_button.setEnabled(has_session)
        self.capture_button.setEnabled(has_session)
        self.open_folder_button.setEnabled(has_session)
        self.generate_button.setEnabled(has_session)
        if hasattr(self, "delete_screenshot_button"):
            self.delete_screenshot_button.setEnabled(has_session and self.screenshot_list.currentItem() is not None)
        if hasattr(self, "refresh_screenshots_button"):
            self.refresh_screenshots_button.setEnabled(has_session)

    def _error(self, message: str) -> None:
        self._set_status("Error", "error")
        QMessageBox.warning(self, "Proof of Test", message)
