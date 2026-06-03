"""Fullscreen overlay for selecting a fixed capture region."""

from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QLabel, QWidget

from app.models import CaptureRegion


class RegionSelector(QWidget):
    """A primary-monitor region selector with a dark overlay.

    TODO: Add multi-monitor geometry handling and Windows DPI scaling validation.
    """

    region_selected = Signal(object)
    cancelled = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowState(Qt.WindowState.WindowFullScreen)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.start_point: QPoint | None = None
        self.current_rect = QRect()
        self.size_label = QLabel(self)
        self.size_label.setStyleSheet(
            "background: #003B5C; color: white; padding: 6px 10px; "
            "border-radius: 6px; font-family: Segoe UI; font-size: 12px;"
        )
        self.size_label.hide()

    def mousePressEvent(self, event) -> None:  # type: ignore[override]
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_point = event.position().toPoint()
            self.current_rect = QRect(self.start_point, self.start_point)
            self.size_label.hide()
            self.update()

    def mouseMoveEvent(self, event) -> None:  # type: ignore[override]
        if self.start_point:
            self.current_rect = QRect(self.start_point, event.position().toPoint()).normalized()
            self._update_label()
            self.update()

    def mouseReleaseEvent(self, event) -> None:  # type: ignore[override]
        if event.button() == Qt.MouseButton.LeftButton and self.start_point:
            self.current_rect = QRect(self.start_point, event.position().toPoint()).normalized()
            self.start_point = None
            self._update_label()
            self.update()

    def keyPressEvent(self, event) -> None:  # type: ignore[override]
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if self.current_rect.width() > 5 and self.current_rect.height() > 5:
                rect = self.current_rect
                self.region_selected.emit(CaptureRegion(rect.x(), rect.y(), rect.width(), rect.height()))
                self.close()
        elif event.key() == Qt.Key.Key_Escape:
            self.cancelled.emit()
            self.close()

    def paintEvent(self, event) -> None:  # type: ignore[override]
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 135))
        if self.current_rect.isValid() and self.current_rect.width() > 0 and self.current_rect.height() > 0:
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Clear)
            painter.fillRect(self.current_rect, QColor(0, 0, 0, 0))
            painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)
            painter.setPen(QPen(QColor("#00A3E0"), 3))
            painter.drawRect(self.current_rect)

    def _update_label(self) -> None:
        width = self.current_rect.width()
        height = self.current_rect.height()
        if width <= 0 or height <= 0:
            self.size_label.hide()
            return
        self.size_label.setText(f"{width} x {height}  |  Enter confirms, Esc cancels")
        self.size_label.adjustSize()
        label_x = min(self.current_rect.right() + 10, max(0, self.width() - self.size_label.width() - 10))
        label_y = max(10, self.current_rect.top() - self.size_label.height() - 10)
        self.size_label.move(label_x, label_y)
        self.size_label.show()
