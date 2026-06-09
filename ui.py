"""
Desktop User Interface for ShieldPass.

Implements a premium 3-panel layout, visual widgets (circular gauge,
entropy line graph, character bar chart), history timeline, and three
themes (Dark, Light, Cyberpunk).
"""

import os
import json
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QFrame, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QSlider, QSpinBox, QCheckBox, QComboBox,
    QStackedWidget, QScrollArea, QSizePolicy, QGraphicsOpacityEffect,
    QMessageBox, QFileDialog, QListWidget, QListWidgetItem
)
from PyQt6.QtCore import (
    Qt, QSize, QTimer, QRectF, pyqtProperty, QPropertyAnimation, QEasingCurve,
    QSequentialAnimationGroup, QPauseAnimation, QPoint
)
from PyQt6.QtGui import (
    QFont, QClipboard, QColor, QGuiApplication, QPainter, QPen, QBrush
)

from utils import logger, SYMBOLS
from settings_manager import SettingsManager
from clipboard_manager import ClipboardManager
from history_manager import HistoryManager
from strength_checker import PasswordStrengthChecker
from password_generator import PasswordGenerator

# =====================================================================
# Resolve asset paths (Qt QSS does NOT support data: URIs)
# =====================================================================
_ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_CHECKMARK_PATH = os.path.join(_ASSETS_DIR, "checkmark.svg").replace("\\", "/")

# =====================================================================
# Theme QSS Stylesheets
# =====================================================================
DARK_STYLESHEET = """
QMainWindow {
    background-color: #0f172a;
}
QWidget {
    font-family: 'Segoe UI', -apple-system, Roboto, sans-serif;
    color: #f8fafc;
}
QFrame#sidebar {
    background-color: #1e293b;
    border-right: 1px solid #334155;
}
QFrame#header_panel {
    background-color: #1e293b;
    border-bottom: 1px solid #334155;
}
QLabel#app_title {
    font-size: 20px;
    font-weight: bold;
    color: #38bdf8;
}
QLabel#app_subtitle {
    font-size: 11px;
    color: #94a3b8;
}
QPushButton.nav_btn {
    text-align: left;
    padding: 12px 20px;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    background-color: transparent;
    color: #94a3b8;
}
QPushButton.nav_btn:hover {
    background-color: #334155;
    color: #f8fafc;
}
QPushButton.nav_btn:checked {
    background-color: #0ea5e9;
    color: #ffffff;
}
QFrame.card {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
}
QLabel.section_title {
    font-size: 16px;
    font-weight: bold;
    color: #38bdf8;
}
QLabel.card_title {
    font-size: 13px;
    font-weight: bold;
    color: #94a3b8;
    text-transform: uppercase;
}
QLabel.stat_value {
    font-size: 26px;
    font-weight: bold;
    color: #ffffff;
}
QLabel.stat_label {
    font-size: 12px;
    color: #94a3b8;
}
QLineEdit {
    background-color: #0f172a;
    border: 1px solid #475569;
    border-radius: 8px;
    padding: 10px 14px;
    color: #f8fafc;
}
QLineEdit:focus {
    border: 1px solid #0ea5e9;
}
QPushButton.primary_btn {
    background-color: #0ea5e9;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 12px 22px;
    font-weight: bold;
}
QPushButton.primary_btn:hover {
    background-color: #38bdf8;
}
QPushButton.primary_btn:pressed {
    background-color: #0284c7;
}
QPushButton.secondary_btn {
    background-color: #334155;
    color: #f8fafc;
    border: 1px solid #475569;
    border-radius: 8px;
    padding: 10px 18px;
}
QPushButton.secondary_btn:hover {
    background-color: #475569;
}
QCheckBox {
    spacing: 10px;
    padding: 4px;
    color: #f8fafc;
}
QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #475569;
    border-radius: 6px;
    background-color: #0f172a;
}
QCheckBox::indicator:hover {
    border-color: #38bdf8;
}
QCheckBox::indicator:checked {
    background-color: #0ea5e9;
    border-color: #0ea5e9;
    image: url(CHECKMARK_SVG_PATH);
}
QCheckBox::indicator:focus {
    border-color: #38bdf8;
}
QCheckBox:focus {
    color: #38bdf8;
}
QSlider::groove:horizontal {
    border: 1px solid #475569;
    height: 6px;
    background: #0f172a;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #0ea5e9;
    width: 18px;
    margin: -6px 0;
    border-radius: 9px;
}
QSlider::handle:horizontal:hover {
    background: #38bdf8;
}
QSpinBox {
    background-color: #0f172a;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 6px;
    color: #f8fafc;
}
QComboBox {
    background-color: #0f172a;
    border: 1px solid #475569;
    border-radius: 8px;
    padding: 8px 12px;
    color: #f8fafc;
}
QComboBox::drop-down {
    border: none;
}
QScrollBar:vertical {
    border: none;
    background: #0f172a;
    width: 8px;
}
QScrollBar::handle:vertical {
    background: #475569;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}
""".replace("CHECKMARK_SVG_PATH", _CHECKMARK_PATH)

LIGHT_STYLESHEET = """
QMainWindow {
    background-color: #f8fafc;
}
QWidget {
    font-family: 'Segoe UI', -apple-system, Roboto, sans-serif;
    color: #0f172a;
}
QFrame#sidebar {
    background-color: #ffffff;
    border-right: 1px solid #e2e8f0;
}
QFrame#header_panel {
    background-color: #ffffff;
    border-bottom: 1px solid #e2e8f0;
}
QLabel#app_title {
    font-size: 20px;
    font-weight: bold;
    color: #0284c7;
}
QLabel#app_subtitle {
    font-size: 11px;
    color: #64748b;
}
QPushButton.nav_btn {
    text-align: left;
    padding: 12px 20px;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    background-color: transparent;
    color: #64748b;
}
QPushButton.nav_btn:hover {
    background-color: #f1f5f9;
    color: #0f172a;
}
QPushButton.nav_btn:checked {
    background-color: #0284c7;
    color: #ffffff;
}
QFrame.card {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
}
QLabel.section_title {
    font-size: 16px;
    font-weight: bold;
    color: #0284c7;
}
QLabel.card_title {
    font-size: 13px;
    font-weight: bold;
    color: #64748b;
    text-transform: uppercase;
}
QLabel.stat_value {
    font-size: 26px;
    font-weight: bold;
    color: #0f172a;
}
QLabel.stat_label {
    font-size: 12px;
    color: #64748b;
}
QLineEdit {
    background-color: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 10px 14px;
    color: #0f172a;
}
QLineEdit:focus {
    border: 1px solid #0284c7;
}
QPushButton.primary_btn {
    background-color: #0284c7;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 12px 22px;
    font-weight: bold;
}
QPushButton.primary_btn:hover {
    background-color: #0ea5e9;
}
QPushButton.primary_btn:pressed {
    background-color: #0369a1;
}
QPushButton.secondary_btn {
    background-color: #f1f5f9;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 10px 18px;
}
QPushButton.secondary_btn:hover {
    background-color: #e2e8f0;
}
QCheckBox {
    spacing: 10px;
    padding: 4px;
    color: #0f172a;
}
QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #cbd5e1;
    border-radius: 6px;
    background-color: #f1f5f9;
}
QCheckBox::indicator:hover {
    border-color: #0284c7;
}
QCheckBox::indicator:checked {
    background-color: #0284c7;
    border-color: #0284c7;
    image: url(CHECKMARK_SVG_PATH);
}
QCheckBox::indicator:focus {
    border-color: #0284c7;
}
QCheckBox:focus {
    color: #0284c7;
}
QSlider::groove:horizontal {
    border: 1px solid #cbd5e1;
    height: 6px;
    background: #f1f5f9;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #0284c7;
    width: 18px;
    margin: -6px 0;
    border-radius: 9px;
}
QSlider::handle:horizontal:hover {
    background: #0ea5e9;
}
QSpinBox {
    background-color: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 6px;
    color: #0f172a;
}
QComboBox {
    background-color: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 8px 12px;
    color: #0f172a;
}
QComboBox::drop-down {
    border: none;
}
QScrollBar:vertical {
    border: none;
    background: #f1f5f9;
    width: 8px;
}
QScrollBar::handle:vertical {
    background: #cbd5e1;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}
""".replace("CHECKMARK_SVG_PATH", _CHECKMARK_PATH)

CYBERPUNK_STYLESHEET = """
QMainWindow {
    background-color: #050014;
}
QWidget {
    font-family: 'Segoe UI', -apple-system, Roboto, sans-serif;
    color: #00ffff;
}
QFrame#sidebar {
    background-color: #0d0024;
    border-right: 2px solid #ff007f;
}
QFrame#header_panel {
    background-color: #0d0024;
    border-bottom: 2px solid #ff007f;
}
QLabel#app_title {
    font-size: 20px;
    font-weight: bold;
    color: #ff007f;
}
QLabel#app_subtitle {
    font-size: 11px;
    color: #00ffff;
}
QPushButton.nav_btn {
    text-align: left;
    padding: 12px 20px;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    background-color: transparent;
    color: #00ffff;
}
QPushButton.nav_btn:hover {
    background-color: #1a003a;
    color: #ff007f;
}
QPushButton.nav_btn:checked {
    background-color: #ff007f;
    color: #ffffff;
}
QFrame.card {
    background-color: #0d0024;
    border: 1.5px solid #ff007f;
    border-radius: 10px;
}
QLabel.section_title {
    font-size: 16px;
    font-weight: bold;
    color: #ff007f;
}
QLabel.card_title {
    font-size: 13px;
    font-weight: bold;
    color: #ff007f;
    text-transform: uppercase;
}
QLabel.stat_value {
    font-size: 26px;
    font-weight: bold;
    color: #00ffff;
}
QLabel.stat_label {
    font-size: 12px;
    color: #ff007f;
}
QLineEdit {
    background-color: #050014;
    border: 1.5px solid #ff007f;
    border-radius: 8px;
    padding: 10px 14px;
    color: #00ffff;
}
QLineEdit:focus {
    border: 1.5px solid #00ffff;
}
QPushButton.primary_btn {
    background-color: #ff007f;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 12px 22px;
    font-weight: bold;
}
QPushButton.primary_btn:hover {
    background-color: #ff3399;
}
QPushButton.primary_btn:pressed {
    background-color: #cc0066;
}
QPushButton.secondary_btn {
    background-color: #1a003a;
    color: #00ffff;
    border: 1.5px solid #ff007f;
    border-radius: 8px;
    padding: 10px 18px;
}
QPushButton.secondary_btn:hover {
    background-color: #ff007f;
    color: #ffffff;
}
QCheckBox {
    spacing: 10px;
    padding: 4px;
    color: #00ffff;
}
QCheckBox::indicator {
    width: 22px;
    height: 22px;
    border: 2px solid #ff007f;
    border-radius: 6px;
    background-color: #050014;
}
QCheckBox::indicator:hover {
    border-color: #00ffff;
}
QCheckBox::indicator:checked {
    background-color: #ff007f;
    border-color: #00ffff;
    image: url(CHECKMARK_SVG_PATH);
}
QCheckBox::indicator:focus {
    border-color: #00ffff;
}
QCheckBox:focus {
    color: #ff007f;
}
QSlider::groove:horizontal {
    border: 1px solid #ff007f;
    height: 6px;
    background: #050014;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #00ffff;
    width: 18px;
    margin: -6px 0;
    border-radius: 9px;
}
QSlider::handle:horizontal:hover {
    background: #ff007f;
}
QSpinBox {
    background-color: #050014;
    border: 1.5px solid #ff007f;
    border-radius: 6px;
    padding: 6px;
    color: #00ffff;
}
QComboBox {
    background-color: #050014;
    border: 1.5px solid #ff007f;
    border-radius: 8px;
    padding: 8px 12px;
    color: #00ffff;
}
QComboBox::drop-down {
    border: none;
}
QScrollBar:vertical {
    border: none;
    background: #050014;
    width: 8px;
}
QScrollBar::handle:vertical {
    background: #ff007f;
    border-radius: 4px;
}
QScrollBar::handle:vertical:hover {
    background: #00ffff;
}
""".replace("CHECKMARK_SVG_PATH", _CHECKMARK_PATH)

# =====================================================================
# Custom painted visual widgets
# =====================================================================
class CircularGauge(QWidget):
    """Circular animated security score gauge widget."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._score = 0
        self.theme_name = "dark"
        self.animation = QPropertyAnimation(self, b"score")
        self.animation.setDuration(800)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)

    @pyqtProperty(int)
    def score(self) -> int:
        return self._score

    @score.setter
    def score(self, value: int) -> None:
        self._score = value
        self.update()

    def set_score(self, value: int) -> None:
        self.animation.stop()
        self.animation.setStartValue(self._score)
        self.animation.setEndValue(value)
        self.animation.start()

    def set_theme(self, theme: str) -> None:
        self.theme_name = theme
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()
        size = min(width, height) - 20
        x = (width - size) / 2
        y = (height - size) / 2

        # Theme definitions
        if self.theme_name == "light":
            text_color = QColor("#0f172a")
            bg_ring_color = QColor(148, 163, 184, 40)
        elif self.theme_name == "cyberpunk":
            text_color = QColor("#00ffff")
            bg_ring_color = QColor(255, 0, 127, 30)
        else:  # dark
            text_color = QColor("#f8fafc")
            bg_ring_color = QColor(71, 85, 105, 50)

        # Draw background ring
        pen_bg = QPen(bg_ring_color, 8)
        painter.setPen(pen_bg)
        rect = QRectF(x, y, size, size)
        painter.drawEllipse(rect)

        # Dynamic foreground colors based on security score bounds
        if self._score < 40:
            color = QColor("#ef4444")  # Red
        elif self._score < 60:
            color = QColor("#f97316")  # Orange
        elif self._score < 80:
            color = QColor("#10b981")  # Green
        else:
            if self.theme_name == "cyberpunk":
                color = QColor("#00ffff")  # Cyberpunk cyan
            else:
                color = QColor("#06b6d4")  # Cyan

        pen_fg = QPen(color, 8)
        pen_fg.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen_fg)

        # Draw value arc starting at top
        span_angle = -int((self._score / 100) * 360 * 16)
        painter.drawArc(rect, 90 * 16, span_angle)

        # Draw percentage text
        painter.setPen(text_color)
        font = QFont("Segoe UI", 18, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, f"{self._score}%")


class EntropyGraphWidget(QWidget):
    """Line graph visualizing historical password entropy values."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.points = [0.0] * 8
        self.theme_name = "dark"

    def add_value(self, val: float) -> None:
        self.points.pop(0)
        self.points.append(val)
        self.update()

    def set_theme(self, theme: str) -> None:
        self.theme_name = theme
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        # Theme options
        if self.theme_name == "light":
            bg_color = QColor("#f1f5f9")
            grid_color = QColor(15, 23, 42, 12)
            line_color = QColor("#0284c7")
        elif self.theme_name == "cyberpunk":
            bg_color = QColor("#0d0024")
            grid_color = QColor(255, 0, 127, 30)
            line_color = QColor("#ff007f")
        else:
            bg_color = QColor("#0f172a")
            grid_color = QColor(248, 250, 252, 15)
            line_color = QColor("#0ea5e9")

        # Fill background container
        painter.setBrush(bg_color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(0, 0, w, h, 8, 8)

        # Draw grid coordinates
        painter.setPen(QPen(grid_color, 1))
        for i in range(1, 4):
            y = int(h * i / 4)
            painter.drawLine(0, y, w, y)
        for i in range(1, 8):
            x = int(w * i / 8)
            painter.drawLine(x, 0, x, h)

        # Render points path
        max_val = max(max(self.points), 128.0)  # Standardize ceiling to 128 bits
        path_points = []
        for i, val in enumerate(self.points):
            x = int(w * i / (len(self.points) - 1))
            y = int(h - (val / max_val) * (h - 20) - 10)
            path_points.append((x, y))

        # Paint lines
        pen_line = QPen(line_color, 2)
        painter.setPen(pen_line)
        for i in range(len(path_points) - 1):
            painter.drawLine(
                path_points[i][0], path_points[i][1],
                path_points[i+1][0], path_points[i+1][1]
            )

        # Paint glowing dots
        painter.setBrush(line_color)
        painter.setPen(Qt.PenStyle.NoPen)
        for x, y in path_points:
            painter.drawEllipse(x - 3, y - 3, 6, 6)


class CharDistributionChart(QWidget):
    """Bar chart rendering character pools representation in percentages."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.dist = {"upper": 0.0, "lower": 0.0, "numbers": 0.0, "symbols": 0.0}
        self.theme_name = "dark"

    def set_distribution(self, password: str) -> None:
        if not password:
            self.dist = {"upper": 0.0, "lower": 0.0, "numbers": 0.0, "symbols": 0.0}
            self.update()
            return

        tot = len(password)
        upper = sum(1 for c in password if c.isupper())
        lower = sum(1 for c in password if c.islower())
        digits = sum(1 for c in password if c.isdigit())
        symbols = tot - (upper + lower + digits)

        self.dist = {
            "upper": upper / tot,
            "lower": lower / tot,
            "numbers": digits / tot,
            "symbols": symbols / tot
        }
        self.update()

    def set_theme(self, theme: str) -> None:
        self.theme_name = theme
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        # Labels & Colors
        categories = [
            ("A-Z", self.dist["upper"], "#3b82f6"),  # Blue
            ("a-z", self.dist["lower"], "#10b981"),  # Green
            ("0-9", self.dist["numbers"], "#f59e0b"),  # Orange
            ("!@#", self.dist["symbols"], "#ec4899")   # Pink
        ]

        text_color = QColor("#94a3b8")
        if self.theme_name == "light":
            text_color = QColor("#64748b")
            track_color = QColor(226, 232, 240, 100)
        elif self.theme_name == "cyberpunk":
            text_color = QColor("#00ffff")
            track_color = QColor(255, 0, 127, 20)
        else:
            track_color = QColor(51, 65, 85, 100)

        row_h = int(h / 4)
        for idx, (label, val, color_hex) in enumerate(categories):
            y = idx * row_h

            # Label text
            painter.setPen(text_color)
            font = QFont("Segoe UI", 9, QFont.Weight.Bold)
            painter.setFont(font)
            painter.drawText(5, y + 15, label)

            # Bar track
            painter.setBrush(track_color)
            painter.setPen(Qt.PenStyle.NoPen)
            track_w = w - 85
            painter.drawRoundedRect(50, y + 6, track_w, 8, 4, 4)

            # Bar fill
            if val > 0:
                painter.setBrush(QColor(color_hex))
                fill_w = int(val * track_w)
                painter.drawRoundedRect(50, y + 6, fill_w, 8, 4, 4)

            # Percentage printout
            pct_text = f"{int(val * 100)}%"
            painter.setPen(text_color)
            painter.setFont(QFont("Segoe UI", 8))
            painter.drawText(w - 30, y + 15, pct_text)


class TimelineNode(QWidget):
    """Visual connector drawing timeline components."""

    def __init__(self, is_first: bool = False, is_last: bool = False, parent=None) -> None:
        super().__init__(parent)
        self.is_first = is_first
        self.is_last = is_last
        self.color = QColor("#0ea5e9")

    def set_color(self, color_str: str) -> None:
        self.color = QColor(color_str)
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        cx = int(w / 2)

        # Draw vertical connecting line
        pen_line = QPen(self.color, 2, Qt.PenStyle.DashLine)
        painter.setPen(pen_line)
        start_y = 0 if not self.is_first else int(h / 2)
        end_y = h if not self.is_last else int(h / 2)
        painter.drawLine(cx, start_y, cx, end_y)

        # Draw active node circle
        painter.setBrush(self.color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(cx - 5, int(h / 2) - 5, 10, 10)

        # Outer glowing transparent ring
        painter.setBrush(Qt.BrushStyle.NoBrush)
        pen_ring = QPen(QColor(self.color.red(), self.color.green(), self.color.blue(), 60), 3)
        painter.setPen(pen_ring)
        painter.drawEllipse(cx - 9, int(h / 2) - 9, 18, 18)


# =====================================================================
# Floating Notification Toast Widget
# =====================================================================
class ToastNotification(QLabel):
    """Floating alert notification box animating in/out."""

    def __init__(self, text: str, parent: QWidget) -> None:
        super().__init__(text, parent)
        self.setStyleSheet(
            "background-color: #0ea5e9; color: #ffffff; border-radius: 8px; "
            "padding: 12px 24px; font-weight: bold; font-size: 13px; "
            "border: 1px solid rgba(255,255,255,0.25);"
        )
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.adjustSize()
        self.hide()

        # Setup opacity context
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

    def show_toast(self) -> None:
        # Position in top-center boundary of main parent view
        pw = self.parent().width()
        w = self.width()
        self.move(int((pw - w) / 2), 20)
        self.show()
        self.raise_()

        # Sequenced entry/exit animations
        self.anim = QSequentialAnimationGroup(self)

        # Slide-in fade
        fade_in = QPropertyAnimation(self.opacity_effect, b"opacity")
        fade_in.setDuration(200)
        fade_in.setStartValue(0.0)
        fade_in.setEndValue(1.0)

        # Pause open state
        pause = QPauseAnimation(1500)

        # Slide-out fade
        fade_out = QPropertyAnimation(self.opacity_effect, b"opacity")
        fade_out.setDuration(250)
        fade_out.setStartValue(1.0)
        fade_out.setEndValue(0.0)

        self.anim.addAnimation(fade_in)
        self.anim.addAnimation(pause)
        self.anim.addAnimation(fade_out)
        self.anim.finished.connect(self.hide)
        self.anim.start()


# =====================================================================
# Main redesigned application interface
# =====================================================================
class PasswordGeneratorApp(QMainWindow):
    """Redesigned cybersecurity suite window."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("ShieldPass - Security Studio")
        self.resize(1150, 750)
        self.setMinimumSize(1000, 700)

        # Engines & Session managers
        self.settings = SettingsManager()
        self.generator = PasswordGenerator()
        self.checker = PasswordStrengthChecker()
        self.history = HistoryManager(max_size=50)

        app_clip = QGuiApplication.clipboard()
        self.clipboard = ClipboardManager(app_clip)

        self.generated_password = ""
        self.generated_passphrase = ""

        # Cybersecurity Rotational Tips
        self.tips = [
            "Use passphrases containing multiple random words; they offer high entropy and are easy to remember.",
            "Avoid reusing master credentials across multiple services to prevent cascading account compromises.",
            "Passwords containing 16+ characters with mixed character classes are recommended for optimal offline security.",
            "Set up multi-factor authentication (MFA) alongside complex passwords on financial and mail platforms.",
            "Periodically audit settings profiles and delete weak credentials from active environments."
        ]
        self.current_tip_idx = 0

        # Central Layout Tree
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # Toast notification anchor
        self.toast = ToastNotification("Copied successfully!", self.central_widget)

        # Build application structures
        self.create_sidebar()
        self.create_content_area()

        # Theme initialization
        self.apply_theme(self.settings.get("theme"))
        self.load_settings_into_ui()

        # Navigation connection
        self.nav_group.buttonClicked.connect(self.navigate_tab)
        self.btn_dashboard.setChecked(True)

        # Initial metrics refresh
        self.update_dashboard_stats()

    # =====================================================================
    # Layout Framework Creation
    # =====================================================================
    def create_sidebar(self) -> None:
        """Creates Left Navigation Sidebar."""
        self.sidebar_frame = QFrame()
        self.sidebar_frame.setObjectName("sidebar")
        self.sidebar_frame.setFixedWidth(230)

        sidebar_layout = QVBoxLayout(self.sidebar_frame)
        sidebar_layout.setContentsMargins(15, 25, 15, 25)
        sidebar_layout.setSpacing(12)

        # Header panel
        header_panel = QFrame()
        header_panel.setObjectName("header_panel")
        header_layout = QVBoxLayout(header_panel)
        header_layout.setContentsMargins(5, 5, 5, 20)

        lbl_logo = QLabel("🛡️ SHIELD PASS")
        lbl_logo.setObjectName("app_title")
        lbl_sub = QLabel("Advanced Cryptographic Suite")
        lbl_sub.setObjectName("app_subtitle")

        header_layout.addWidget(lbl_logo)
        header_layout.addWidget(lbl_sub)
        sidebar_layout.addWidget(header_panel)

        # Sidebar Buttons Group
        import PyQt6.QtWidgets as qw
        self.nav_group = qw.QButtonGroup(self)
        self.nav_group.setExclusive(True)

        self.btn_dashboard = QPushButton("📊  Dashboard")
        self.btn_generator = QPushButton("🔑  Generator")
        self.btn_passphrase = QPushButton("💬  Passphrase")
        self.btn_history = QPushButton("📜  History")
        self.btn_settings = QPushButton("⚙️  Settings")

        buttons = [
            self.btn_dashboard, self.btn_generator, self.btn_passphrase,
            self.btn_history, self.btn_settings
        ]

        for idx, btn in enumerate(buttons):
            btn.setCheckable(True)
            btn.setProperty("class", "nav_btn")
            self.nav_group.addButton(btn, idx)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        # Policy Info Label
        lbl_status = QLabel("OWASP Compliant\nASVS Level 3 Enforced")
        lbl_status.setStyleSheet("color: #64748b; font-size: 10px; font-weight: bold;")
        lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(lbl_status)

        self.main_layout.addWidget(self.sidebar_frame)

    def create_content_area(self) -> None:
        """Main stacked area hosting screens."""
        self.content_stack = QStackedWidget()

        self.dashboard_tab = self.init_dashboard_tab()
        self.generator_tab = self.init_generator_tab()
        self.passphrase_tab = self.init_passphrase_tab()
        self.history_tab = self.init_history_tab()
        self.settings_tab = self.init_settings_tab()

        self.content_stack.addWidget(self.dashboard_tab)
        self.content_stack.addWidget(self.generator_tab)
        self.content_stack.addWidget(self.passphrase_tab)
        self.content_stack.addWidget(self.history_tab)
        self.content_stack.addWidget(self.settings_tab)

        self.main_layout.addWidget(self.content_stack)

    # =====================================================================
    # Tab Views Initializations
    # =====================================================================
    def init_dashboard_tab(self) -> QWidget:
        """Builds a premium security analysis dashboard tab."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Title
        lbl_title = QLabel("Security Operations Dashboard")
        lbl_title.setProperty("class", "section_title")
        lbl_title.setStyleSheet("font-size: 22px;")
        layout.addWidget(lbl_title)

        # Stats Cards row
        stats_frame = QFrame()
        stats_layout = QHBoxLayout(stats_frame)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(15)

        card_total = QFrame()
        card_total.setProperty("class", "card")
        lay_total = QVBoxLayout(card_total)
        self.lbl_dash_total = QLabel("0")
        self.lbl_dash_total.setProperty("class", "stat_value")
        lbl_tot_title = QLabel("Total Generated")
        lbl_tot_title.setProperty("class", "stat_label")
        lay_total.addWidget(self.lbl_dash_total)
        lay_total.addWidget(lbl_tot_title)

        card_entropy = QFrame()
        card_entropy.setProperty("class", "card")
        lay_entropy = QVBoxLayout(card_entropy)
        self.lbl_dash_entropy = QLabel("0.0 bits")
        self.lbl_dash_entropy.setProperty("class", "stat_value")
        lbl_ent_title = QLabel("Average Session Entropy")
        lbl_ent_title.setProperty("class", "stat_label")
        lay_entropy.addWidget(self.lbl_dash_entropy)
        lay_entropy.addWidget(lbl_ent_title)

        card_status = QFrame()
        card_status.setProperty("class", "card")
        lay_status = QVBoxLayout(card_status)
        self.lbl_dash_status = QLabel("🛡️ Optimal")
        self.lbl_dash_status.setProperty("class", "stat_value")
        self.lbl_dash_status.setStyleSheet("color: #10b981;")
        lbl_status_title = QLabel("System Level")
        lbl_status_title.setProperty("class", "stat_label")
        lay_status.addWidget(self.lbl_dash_status)
        lay_status.addWidget(lbl_status_title)

        stats_layout.addWidget(card_total)
        stats_layout.addWidget(card_entropy)
        stats_layout.addWidget(card_status)
        layout.addWidget(stats_frame)

        # Center Split: Tips Widget (Left) and Quick Presets (Right)
        bottom_split = QFrame()
        bottom_split_lay = QHBoxLayout(bottom_split)
        bottom_split_lay.setContentsMargins(0, 0, 0, 0)
        bottom_split_lay.setSpacing(20)

        # Tip Widget card
        self.card_tip = QFrame()
        self.card_tip.setProperty("class", "card")
        tip_lay = QVBoxLayout(self.card_tip)
        tip_lay.setContentsMargins(20, 20, 20, 20)
        tip_lay.setSpacing(12)

        lbl_tip_title = QLabel("🛡️ Security Intelligence")
        lbl_tip_title.setProperty("class", "card_title")
        self.lbl_tip_content = QLabel(self.tips[0])
        self.lbl_tip_content.setWordWrap(True)
        self.lbl_tip_content.setStyleSheet("font-size: 13px; line-height: 1.5; color: #cbd5e1;")

        tip_btns = QHBoxLayout()
        btn_prev_tip = QPushButton("◀")
        btn_prev_tip.setFixedSize(35, 30)
        btn_prev_tip.setProperty("class", "secondary_btn")
        btn_prev_tip.clicked.connect(self.prev_security_tip)

        btn_next_tip = QPushButton("▶")
        btn_next_tip.setFixedSize(35, 30)
        btn_next_tip.setProperty("class", "secondary_btn")
        btn_next_tip.clicked.connect(self.next_security_tip)

        tip_btns.addWidget(btn_prev_tip)
        tip_btns.addWidget(btn_next_tip)
        tip_btns.addStretch()

        tip_lay.addWidget(lbl_tip_title)
        tip_lay.addWidget(self.lbl_tip_content, 1)
        tip_lay.addLayout(tip_btns)

        bottom_split_lay.addWidget(self.card_tip, stretch=1)

        # Quick Presets card
        card_presets = QFrame()
        card_presets.setProperty("class", "card")
        presets_lay = QVBoxLayout(card_presets)
        presets_lay.setContentsMargins(20, 20, 20, 20)
        presets_lay.setSpacing(12)

        lbl_preset_head = QLabel("⚡ Quick Access Presets")
        lbl_preset_head.setProperty("class", "card_title")
        presets_lay.addWidget(lbl_preset_head)

        presets_grid = QGridLayout()
        presets_grid.setSpacing(10)

        presets_configs = [
            ("🌐 Banking Key", "banking"),
            ("📧 Email Key", "email"),
            ("📶 WiFi Shield", "wifi"),
            ("💻 Developer Key", "developer")
        ]

        for idx, (p_name, p_key) in enumerate(presets_configs):
            btn = QPushButton(p_name)
            btn.setProperty("class", "secondary_btn")
            btn.setMinimumHeight(45)
            btn.clicked.connect(lambda checked, k=p_key: self.trigger_preset(k))
            row = idx // 2
            col = idx % 2
            presets_grid.addWidget(btn, row, col)

        presets_lay.addLayout(presets_grid)
        bottom_split_lay.addWidget(card_presets, stretch=1)

        layout.addWidget(bottom_split)

        # Bottom section: Recent session history timeline preview (last 3 items)
        lbl_recent_title = QLabel("Recent Generation Log")
        lbl_recent_title.setProperty("class", "section_title")
        layout.addWidget(lbl_recent_title)

        self.dash_history_panel = QFrame()
        self.dash_history_panel.setProperty("class", "card")
        self.dash_history_layout = QVBoxLayout(self.dash_history_panel)
        self.dash_history_layout.setSpacing(10)
        self.dash_history_layout.setContentsMargins(15, 15, 15, 15)
        layout.addWidget(self.dash_history_panel)

        layout.addStretch()
        return page

    def init_generator_tab(self) -> QWidget:
        """Builds a responsive 3-panel layout for password generation."""
        page = QWidget()
        main_layout = QHBoxLayout(page)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # -----------------------------------------------------------------
        # Panel 1: Settings Panel (Center Controls)
        # -----------------------------------------------------------------
        settings_scroll = QScrollArea()
        settings_scroll.setWidgetResizable(True)
        settings_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        settings_widget = QWidget()
        settings_widget.setStyleSheet("background: transparent;")
        settings_layout = QVBoxLayout(settings_widget)
        settings_layout.setContentsMargins(0, 0, 0, 0)
        settings_layout.setSpacing(20)

        # 1. Output Prominent Display Card
        output_card = QFrame()
        output_card.setProperty("class", "card")
        output_card_layout = QVBoxLayout(output_card)
        output_card_layout.setContentsMargins(20, 20, 20, 20)
        output_card_layout.setSpacing(12)

        output_title_row = QHBoxLayout()
        lbl_gen_title = QLabel("GENERATED SECURITY PASSWORD")
        lbl_gen_title.setProperty("class", "card_title")
        output_title_row.addWidget(lbl_gen_title)

        self.lbl_len_badge = QLabel("16 CHARS")
        self.lbl_len_badge.setStyleSheet(
            "background-color: #0ea5e9; color: #ffffff; padding: 3px 8px; "
            "border-radius: 6px; font-size: 10px; font-weight: bold;"
        )
        output_title_row.addWidget(self.lbl_len_badge, 0, Qt.AlignmentFlag.AlignRight)
               # Large password output field
        self.txt_output = QLineEdit()
        self.txt_output.setReadOnly(True)
        self.txt_output.setPlaceholderText("Click Generate Password...")
        self.txt_output.setStyleSheet(
            "font-family: 'Consolas', 'Courier New', monospace; font-size: 20px; "
            "font-weight: bold; border: 1.5px solid #334155; padding: 12px 16px; "
            "background-color: rgba(15, 23, 42, 0.4);"
        )
        output_card_layout.addWidget(self.txt_output)

        # Strength badge (initial hidden)
        self.lbl_strength_badge = QLabel("Strength: N/A")
        self.lbl_strength_badge.setStyleSheet(
            "background-color: #64748b; color: #ffffff; padding: 2px 6px; "
            "border-radius: 4px; font-size: 11px; font-weight: bold;"
        )
        self.lbl_strength_badge.setVisible(False)
        output_card_layout.addWidget(self.lbl_strength_badge, 0, Qt.AlignmentFlag.AlignRight)
        icon_row = QHBoxLayout()
        self.btn_copy = QPushButton("📋 Copy")
        self.btn_copy.setProperty("class", "secondary_btn")
        self.btn_copy.clicked.connect(self.copy_generated_password)
        self.btn_regen = QPushButton("🔄 Regenerate")
        self.btn_regen.setProperty("class", "secondary_btn")
        self.btn_regen.clicked.connect(self.generate_password)
        self.btn_gen_toggle_visible = QPushButton("👁️ Reveal")
        self.btn_gen_toggle_visible.setProperty("class", "secondary_btn")
        self.btn_gen_toggle_visible.clicked.connect(self.toggle_password_visibility)
        icon_row.addWidget(self.btn_copy)
        icon_row.addWidget(self.btn_regen)
        icon_row.addWidget(self.btn_gen_toggle_visible)
        output_card_layout.addLayout(icon_row)

        settings_layout.addWidget(output_card)

        # 2. Length Slider Card
        slider_card = QFrame()
        slider_card.setProperty("class", "card")
        slider_lay = QVBoxLayout(slider_card)
        slider_lay.setContentsMargins(15, 15, 15, 15)
        slider_lay.setSpacing(10)

        slider_header = QHBoxLayout()
        lbl_len_label = QLabel("PASSWORD LENGTH LIMIT")
        lbl_len_label.setProperty("class", "card_title")
        slider_header.addWidget(lbl_len_label)

        self.spin_length = QSpinBox()
        self.spin_length.setRange(4, 128)
        self.spin_length.setValue(16)
        self.spin_length.setFixedWidth(65)
        slider_header.addWidget(self.spin_length, 0, Qt.AlignmentFlag.AlignRight)
        slider_lay.addLayout(slider_header)

        slider_row = QHBoxLayout()
        self.slider_length = QSlider(Qt.Orientation.Horizontal)
        self.slider_length.setRange(4, 128)
        self.slider_length.setValue(16)
        slider_row.addWidget(self.slider_length)
        slider_lay.addLayout(slider_row)

        # Link value changes
        self.slider_length.valueChanged.connect(self.spin_length.setValue)
        self.slider_length.valueChanged.connect(self.update_length_badge)
        self.spin_length.valueChanged.connect(self.slider_length.setValue)

        settings_layout.addWidget(slider_card)

        # 3. Card: Character Types
        char_card = QFrame()
        char_card.setProperty("class", "card")
        char_lay = QVBoxLayout(char_card)
        char_lay.setContentsMargins(15, 15, 15, 15)
        char_lay.setSpacing(10)

        lbl_char_title = QLabel("Character Types")
        lbl_char_title.setProperty("class", "card_title")
        char_lay.addWidget(lbl_char_title)

        char_grid = QGridLayout()
        self.cb_upper = QCheckBox("Uppercase letters (A-Z)")
        self.cb_lower = QCheckBox("Lowercase letters (a-z)")
        self.cb_numbers = QCheckBox("Numbers digits (0-9)")
        self.cb_symbols = QCheckBox("Special symbols (!@#...)")

        # Focus policies for keyboard accessibility
        for cb in [self.cb_upper, self.cb_lower, self.cb_numbers, self.cb_symbols]:
            cb.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        char_grid.addWidget(self.cb_upper, 0, 0)
        char_grid.addWidget(self.cb_lower, 0, 1)
        char_grid.addWidget(self.cb_numbers, 1, 0)
        char_grid.addWidget(self.cb_symbols, 1, 1)
        char_lay.addLayout(char_grid)

        settings_layout.addWidget(char_card)

        # 4. Card: Security Rules
        rules_card = QFrame()
        rules_card.setProperty("class", "card")
        rules_lay = QVBoxLayout(rules_card)
        rules_lay.setContentsMargins(15, 15, 15, 15)
        rules_lay.setSpacing(10)

        lbl_rules_title = QLabel("Security Rules")
        lbl_rules_title.setProperty("class", "card_title")
        rules_lay.addWidget(lbl_rules_title)

        self.cb_exclude_ambig = QCheckBox("Exclude ambiguous characters (O, 0, I, l, 1)")
        self.cb_prevent_repeats = QCheckBox("Prevent consecutive repeated characters")
        self.cb_prevent_seq = QCheckBox("Prevent alphabetical / numerical sequences")
        self.cb_require_all = QCheckBox("Require all selected character groups")

        for cb in [self.cb_exclude_ambig, self.cb_prevent_repeats, self.cb_prevent_seq, self.cb_require_all]:
            cb.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        rules_lay.addWidget(self.cb_exclude_ambig)
        rules_lay.addWidget(self.cb_prevent_repeats)
        rules_lay.addWidget(self.cb_prevent_seq)
        rules_lay.addWidget(self.cb_require_all)

        settings_layout.addWidget(rules_card)

        # 5. Card: Custom Exclusions & Pool Override Rules
        custom_card = QFrame()
        custom_card.setProperty("class", "card")
        custom_lay = QVBoxLayout(custom_card)
        custom_lay.setContentsMargins(15, 15, 15, 15)
        custom_lay.setSpacing(12)

        lbl_cust_title = QLabel("Custom Rules")
        lbl_cust_title.setProperty("class", "card_title")
        custom_lay.addWidget(lbl_cust_title)

        custom_grid = QGridLayout()
        custom_grid.addWidget(QLabel("Custom symbols pool:"), 0, 0)
        self.txt_custom_symbols = QLineEdit()
        self.txt_custom_symbols.setText(SYMBOLS)
        custom_grid.addWidget(self.txt_custom_symbols, 0, 1)

        custom_grid.addWidget(QLabel("Exclude characters:"), 1, 0)
        self.txt_exclude_chars = QLineEdit()
        self.txt_exclude_chars.setPlaceholderText("e.g. e, a, @")
        custom_grid.addWidget(self.txt_exclude_chars, 1, 1)

        custom_lay.addLayout(custom_grid)
        settings_layout.addWidget(custom_card)

        # Bottom Action Row
        actions_row = QHBoxLayout()
        self.btn_gen_password = QPushButton("⚡  Generate Secure Key")
        self.btn_gen_password.setProperty("class", "primary_btn")
        self.btn_gen_password.clicked.connect(self.generate_password)

        self.btn_clear_generator = QPushButton("Clear")
        self.btn_clear_generator.setProperty("class", "secondary_btn")
        self.btn_clear_generator.clicked.connect(self.clear_generator_fields)

        actions_row.addWidget(self.btn_gen_password, 1)
        actions_row.addWidget(self.btn_clear_generator)
        settings_layout.addLayout(actions_row)

        settings_scroll.setWidget(settings_widget)
        main_layout.addWidget(settings_scroll, stretch=3)

        # -----------------------------------------------------------------
        # Panel 2: Right Panel (Live Security Analysis Auditing)
        # -----------------------------------------------------------------
        analysis_card = QFrame()
        analysis_card.setProperty("class", "card")
        analysis_lay = QVBoxLayout(analysis_card)
        analysis_lay.setContentsMargins(20, 20, 20, 20)
        analysis_lay.setSpacing(15)

        lbl_auditor = QLabel("🛡️ Live Security Audit")
        lbl_auditor.setProperty("class", "section_title")
        analysis_lay.addWidget(lbl_auditor)

        # Layout Split: circular gauge and metadata labels side-by-side
        metric_metrics_lay = QHBoxLayout()
        self.strength_gauge = CircularGauge()
        self.strength_gauge.setFixedSize(110, 110)
        metric_metrics_lay.addWidget(self.strength_gauge)

        metrics_stats_layout = QVBoxLayout()
        metrics_stats_layout.setSpacing(5)

        # Labels
        lbl_ent_header = QLabel("Shannon Entropy:")
        lbl_ent_header.setStyleSheet("color: #64748b; font-size: 11px;")
        self.lbl_entropy_val = QLabel("0.0 bits")
        self.lbl_entropy_val.setStyleSheet("font-size: 15px; font-weight: bold;")

        lbl_crack_header = QLabel("Est. Offline Crack Time:")
        lbl_crack_header.setStyleSheet("color: #64748b; font-size: 11px;")
        self.lbl_crack_val = QLabel("Instant")
        self.lbl_crack_val.setStyleSheet("font-size: 15px; font-weight: bold; color: #ef4444;")

        metrics_stats_layout.addWidget(lbl_ent_header)
        metrics_stats_layout.addWidget(self.lbl_entropy_val)
        metrics_stats_layout.addWidget(lbl_crack_header)
        metrics_stats_layout.addWidget(self.lbl_crack_val)
        metric_metrics_lay.addLayout(metrics_stats_layout)

        analysis_lay.addLayout(metric_metrics_lay)

        # Entropy visual graph
        lbl_graph_title = QLabel("ENTROPY GRAPH HISTORY")
        lbl_graph_title.setProperty("class", "card_title")
        analysis_lay.addWidget(lbl_graph_title)
        self.entropy_graph = EntropyGraphWidget()
        self.entropy_graph.setFixedHeight(75)
        analysis_lay.addWidget(self.entropy_graph)

        # Character distribution chart
        lbl_dist_title = QLabel("CHARACTER POOL RATIOS")
        lbl_dist_title.setProperty("class", "card_title")
        analysis_lay.addWidget(lbl_dist_title)
        self.char_chart = CharDistributionChart()
        self.char_chart.setFixedHeight(85)
        analysis_lay.addWidget(self.char_chart)

        # Lists for dynamic warnings and rules violations
        lbl_warnings_title = QLabel("RULES VIOLATIONS")
        lbl_warnings_title.setProperty("class", "card_title")
        analysis_lay.addWidget(lbl_warnings_title)

        # Custom list widgets with styling
        import PyQt6.QtWidgets as qw
        self.txt_patterns = qw.QListWidget()
        self.txt_patterns.setStyleSheet("background-color: rgba(15,23,42,0.3); border: 1px solid #334155; border-radius: 6px;")
        self.txt_patterns.setFixedHeight(70)
        analysis_lay.addWidget(self.txt_patterns)

        lbl_recs_title = QLabel("RECOMMENDATIONS")
        lbl_recs_title.setProperty("class", "card_title")
        analysis_lay.addWidget(lbl_recs_title)

        self.txt_recommendations = qw.QListWidget()
        self.txt_recommendations.setStyleSheet("background-color: rgba(15,23,42,0.3); border: 1px solid #334155; border-radius: 6px;")
        self.txt_recommendations.setFixedHeight(80)
        analysis_lay.addWidget(self.txt_recommendations)

        main_layout.addWidget(analysis_card, stretch=2)

        # Connect live updates to password changes
        self.txt_output.textChanged.connect(self.run_strength_analysis)

        return page

    def init_passphrase_tab(self) -> QWidget:
        """MEMORABLE XKCD passphrase generation tab."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Title
        lbl_title = QLabel("XKCD Memorable Passphrase Generator")
        lbl_title.setProperty("class", "section_title")
        lbl_title.setStyleSheet("font-size: 22px;")
        layout.addWidget(lbl_title)

        # Display Card
        display_card = QFrame()
        display_card.setProperty("class", "card")
        disp_lay = QVBoxLayout(display_card)
        disp_lay.setContentsMargins(20, 20, 20, 20)
        disp_lay.setSpacing(12)

        lbl_pass_title = QLabel("GENERATED PASSPHRASE KEY")
        lbl_pass_title.setProperty("class", "card_title")
        disp_lay.addWidget(lbl_pass_title)

        self.txt_passphrase_output = QLineEdit()
        self.txt_passphrase_output.setReadOnly(True)
        self.txt_passphrase_output.setPlaceholderText("Generate memorable passphrase...")
        self.txt_passphrase_output.setStyleSheet(
            "font-family: 'Consolas', 'Courier New', monospace; font-size: 18px; "
            "font-weight: bold; border: 1.5px solid #334155; padding: 12px; "
            "background-color: rgba(15, 23, 42, 0.4);"
        )
        disp_lay.addWidget(self.txt_passphrase_output)

        btn_row = QHBoxLayout()
        self.btn_copy_phrase = QPushButton("📋  Copy Key")
        self.btn_copy_phrase.setProperty("class", "secondary_btn")
        self.btn_copy_phrase.clicked.connect(self.copy_generated_passphrase)

        self.btn_regen_phrase = QPushButton("🔄  Regenerate")
        self.btn_regen_phrase.setProperty("class", "secondary_btn")
        self.btn_regen_phrase.clicked.connect(self.generate_passphrase)

        btn_row.addWidget(self.btn_copy_phrase)
        btn_row.addWidget(self.btn_regen_phrase)
        disp_lay.addLayout(btn_row)

        layout.addWidget(display_card)

        # Configuration options Split (Left options | Right visual info)
        config_frame = QFrame()
        config_lay = QHBoxLayout(config_frame)
        config_lay.setContentsMargins(0, 0, 0, 0)
        config_lay.setSpacing(20)

        # Options Card (Left)
        options_card = QFrame()
        options_card.setProperty("class", "card")
        opt_lay = QVBoxLayout(options_card)
        opt_lay.setContentsMargins(15, 15, 15, 15)
        opt_lay.setSpacing(12)

        opt_lay.addWidget(QLabel("Passphrase Controls"))

        # Words slider
        word_slider_lay = QHBoxLayout()
        word_slider_lay.addWidget(QLabel("Number of Words:"))
        self.slider_words = QSlider(Qt.Orientation.Horizontal)
        self.slider_words.setRange(3, 10)
        self.slider_words.setValue(4)
        self.lbl_words_count = QLabel("4")
        self.lbl_words_count.setStyleSheet("font-weight: bold;")
        self.slider_words.valueChanged.connect(lambda val: self.lbl_words_count.setText(str(val)))
        word_slider_lay.addWidget(self.slider_words)
        word_slider_lay.addWidget(self.lbl_words_count)
        opt_lay.addLayout(word_slider_lay)

        # Toggles
        self.cb_phrase_numbers = QCheckBox("Inject cryptographic numbers")
        self.cb_phrase_symbols = QCheckBox("Inject random symbols")
        self.cb_phrase_numbers.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.cb_phrase_symbols.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        opt_lay.addWidget(self.cb_phrase_numbers)
        opt_lay.addWidget(self.cb_phrase_symbols)

        # Word separator
        sep_lay = QHBoxLayout()
        sep_lay.addWidget(QLabel("Words separator:"))
        self.combo_separator = QComboBox()
        self.combo_separator.addItems(["Hyphen (-)", "Underscore (_)", "Space ( )", "Dot (.)"])
        sep_lay.addWidget(self.combo_separator)
        opt_lay.addLayout(sep_lay)

        # Action generate
        btn_generate_passphrase = QPushButton("⚡  Generate Passphrase")
        btn_generate_passphrase.setProperty("class", "primary_btn")
        btn_generate_passphrase.clicked.connect(self.generate_passphrase)
        opt_lay.addWidget(btn_generate_passphrase)

        config_lay.addWidget(options_card, stretch=1)

        # Auditing card (Right)
        audit_card = QFrame()
        audit_card.setProperty("class", "card")
        aud_lay = QVBoxLayout(audit_card)
        aud_lay.setContentsMargins(20, 20, 20, 20)
        aud_lay.setSpacing(15)

        aud_lay.addWidget(QLabel("Passphrase Security Parameters"))

        ent_row = QHBoxLayout()
        ent_row.addWidget(QLabel("Shannon Entropy:"))
        self.lbl_phrase_entropy = QLabel("0.0 bits")
        self.lbl_phrase_entropy.setStyleSheet("font-size: 16px; font-weight: bold;")
        ent_row.addWidget(self.lbl_phrase_entropy, 0, Qt.AlignmentFlag.AlignRight)
        aud_lay.addLayout(ent_row)

        crack_row = QHBoxLayout()
        crack_row.addWidget(QLabel("Est. Crack Time:"))
        self.lbl_phrase_crack = QLabel("Instant")
        self.lbl_phrase_crack.setStyleSheet("font-size: 15px; font-weight: bold; color: #10b981;")
        crack_row.addWidget(self.lbl_phrase_crack, 0, Qt.AlignmentFlag.AlignRight)
        aud_lay.addLayout(crack_row)

        lbl_mem_desc = QLabel(
            "XKCD passphrases optimize human recall security thresholds. They are "
            "designed to leverage dictionary combinations that present high entropy "
            "bounds against standard brute-force arrays while remaining easily legible."
        )
        lbl_mem_desc.setWordWrap(True)
        lbl_mem_desc.setStyleSheet("color: #64748b; font-size: 11px; line-height: 1.4;")
        aud_lay.addWidget(lbl_mem_desc)
        aud_lay.addStretch()

        config_lay.addWidget(audit_card, stretch=1)

        layout.addWidget(config_frame)
        layout.addStretch()

        # Connect analysis trigger
        self.txt_passphrase_output.textChanged.connect(self.run_passphrase_strength_analysis)

        return page

    def init_history_tab(self) -> QWidget:
        """Visual timeline for session history."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)

        # Header Row
        header_row = QHBoxLayout()
        lbl_title = QLabel("Security Key Logs")
        lbl_title.setProperty("class", "section_title")
        header_row.addWidget(lbl_title)

        self.btn_clear_history = QPushButton("🧹  Erase Logs")
        self.btn_clear_history.setProperty("class", "secondary_btn")
        self.btn_clear_history.clicked.connect(self.clear_history)
        header_row.addWidget(self.btn_clear_history, 0, Qt.AlignmentFlag.AlignRight)
        layout.addLayout(header_row)

        # Info disclaimer
        lbl_info = QLabel(
            "⚠️ SESSION IS SECURED IN RAM ONLY. Plaintext generated entries will be "
            "completely wiped from existence upon application closure."
        )
        lbl_info.setWordWrap(True)
        lbl_info.setStyleSheet(
            "background-color: rgba(245, 158, 11, 0.08); border: 1.5px solid rgba(245, 158, 11, 0.25); "
            "padding: 10px 14px; border-radius: 8px; color: #f59e0b; font-weight: 500;"
        )
        layout.addWidget(lbl_info)

        # Scroll Area for timeline items
        self.history_scroll = QScrollArea()
        self.history_scroll.setWidgetResizable(True)
        self.history_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self.timeline_widget = QWidget()
        self.timeline_widget.setStyleSheet("background: transparent;")
        self.timeline_layout = QVBoxLayout(self.timeline_widget)
        self.timeline_layout.setContentsMargins(0, 0, 0, 0)
        self.timeline_layout.setSpacing(0)  # Tight spacing for node links

        self.history_scroll.setWidget(self.timeline_widget)
        layout.addWidget(self.history_scroll)

        return page

    def init_settings_tab(self) -> QWidget:
        """Initializes configuration settings panel."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        lbl_title = QLabel("Security Profile Settings")
        lbl_title.setProperty("class", "section_title")
        layout.addWidget(lbl_title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        widget = QWidget()
        widget.setStyleSheet("background: transparent;")
        settings_lay = QVBoxLayout(widget)
        settings_lay.setContentsMargins(0, 0, 0, 0)
        settings_lay.setSpacing(20)

        # Theme Selection Card
        card_theme = QFrame()
        card_theme.setProperty("class", "card")
        lay_theme = QVBoxLayout(card_theme)
        lay_theme.setContentsMargins(15, 15, 15, 15)
        lay_theme.addWidget(QLabel("Interface Preferences"))
        lbl_theme_desc = QLabel("Set your visual environment settings profile.")
        lbl_theme_desc.setStyleSheet("color: #64748b; font-size: 11px;")
        lay_theme.addWidget(lbl_theme_desc)

        theme_selection = QHBoxLayout()
        theme_selection.addWidget(QLabel("Theme Interface Mode:"))
        self.combo_theme = QComboBox()
        self.combo_theme.addItems(["Dark Mode", "Light Mode", "Cyberpunk"])
        self.combo_theme.currentTextChanged.connect(self.handle_theme_change_event)
        theme_selection.addWidget(self.combo_theme)
        lay_theme.addLayout(theme_selection)
        settings_lay.addWidget(card_theme)

        # Clipboard Preferences Card
        card_clipboard = QFrame()
        card_clipboard.setProperty("class", "card")
        lay_clip = QVBoxLayout(card_clipboard)
        lay_clip.setContentsMargins(15, 15, 15, 15)
        lay_clip.addWidget(QLabel("Clipboard Buffer Management"))
        lbl_clip_desc = QLabel("Configure timer policies for wiping copy registers to block local credentials leaks.")
        lbl_clip_desc.setStyleSheet("color: #64748b; font-size: 11px;")
        lay_clip.addWidget(lbl_clip_desc)

        clip_selection = QHBoxLayout()
        clip_selection.addWidget(QLabel("Wipe clipboard registers after:"))
        self.combo_clip = QComboBox()
        self.combo_clip.addItems(["10 seconds", "30 seconds", "60 seconds", "Disabled"])
        self.combo_clip.currentTextChanged.connect(self.save_clipboard_setting)
        clip_selection.addWidget(self.combo_clip)
        lay_clip.addLayout(clip_selection)
        settings_lay.addWidget(card_clipboard)

        # Data Export Profiles Card
        card_export = QFrame()
        card_export.setProperty("class", "card")
        lay_export = QVBoxLayout(card_export)
        lay_export.setContentsMargins(15, 15, 15, 15)
        lay_export.addWidget(QLabel("Audit & Config Profiles Export"))
        lbl_export_desc = QLabel("Save active configs or security reports to external storage files.")
        lbl_export_desc.setStyleSheet("color: #64748b; font-size: 11px;")
        lay_export.addWidget(lbl_export_desc)

        export_row = QHBoxLayout()
        btn_exp_config = QPushButton("⚙️  Save Active Profile")
        btn_exp_config.setProperty("class", "secondary_btn")
        btn_exp_config.clicked.connect(self.export_settings_report)

        btn_exp_audit = QPushButton("🛡️  Export Security Report")
        btn_exp_audit.setProperty("class", "secondary_btn")
        btn_exp_audit.clicked.connect(self.export_security_audit)

        export_row.addWidget(btn_exp_config)
        export_row.addWidget(btn_exp_audit)
        lay_export.addLayout(export_row)
        settings_lay.addWidget(card_export)

        # Reset Card
        card_reset = QFrame()
        lay_reset = QHBoxLayout(card_reset)
        lay_reset.setContentsMargins(0, 0, 0, 0)
        btn_reset = QPushButton("🔄  Reset Configurations to Standard Defaults")
        btn_reset.setProperty("class", "secondary_btn")
        btn_reset.setStyleSheet("color: #ef4444; border-color: rgba(239,68,68,0.3);")
        btn_reset.clicked.connect(self.reset_all_settings)
        lay_reset.addWidget(btn_reset)
        settings_lay.addWidget(card_reset)

        settings_lay.addStretch()
        scroll.setWidget(widget)
        layout.addWidget(scroll)

        return page

    # =====================================================================
    # UI Interaction Logics & Syncs
    # =====================================================================
    def load_settings_into_ui(self) -> None:
        """Maps values from SettingsManager into controls."""
        # Theme Combo
        theme_map = {"dark": "Dark Mode", "light": "Light Mode", "cyberpunk": "Cyberpunk"}
        self.combo_theme.setCurrentText(theme_map.get(self.settings.get("theme"), "Dark Mode"))

        # Generator
        self.slider_length.setValue(self.settings.get("default_length"))
        self.cb_upper.setChecked(self.settings.get("include_uppercase"))
        self.cb_lower.setChecked(self.settings.get("include_lowercase"))
        self.cb_numbers.setChecked(self.settings.get("include_numbers"))
        self.cb_symbols.setChecked(self.settings.get("include_symbols"))
        self.txt_custom_symbols.setText(self.settings.get("custom_symbols"))
        self.cb_exclude_ambig.setChecked(self.settings.get("exclude_ambiguous"))
        self.cb_prevent_repeats.setChecked(self.settings.get("prevent_repeats"))
        self.cb_prevent_seq.setChecked(self.settings.get("prevent_sequences"))
        self.cb_require_all.setChecked(self.settings.get("require_all_groups"))
        self.txt_exclude_chars.setText(self.settings.get("exclude_characters"))

        # Passphrase
        self.slider_words.setValue(self.settings.get("passphrase_words"))
        self.cb_phrase_numbers.setChecked(self.settings.get("passphrase_include_numbers"))
        self.cb_phrase_symbols.setChecked(self.settings.get("passphrase_include_symbols"))
        sep_map = {"-": "Hyphen (-)", "_": "Underscore (_)", " ": "Space ( )", ".": "Dot (.)"}
        self.combo_separator.setCurrentText(sep_map.get(self.settings.get("passphrase_separator"), "Hyphen (-)"))

        # Clipboard
        clip_map = {10: "10 seconds", 30: "30 seconds", 60: "60 seconds", 0: "Disabled"}
        self.combo_clip.setCurrentText(clip_map.get(self.settings.get("clipboard_timeout"), "30 seconds"))

    def navigate_tab(self, button: QPushButton) -> None:
        """Handles screen transitions inside stack widget."""
        idx = self.nav_group.id(button)
        self.content_stack.setCurrentIndex(idx)
        if idx == 0:
            self.update_dashboard_stats()
        elif idx == 3:
            self.refresh_history_timeline()

    def apply_theme(self, theme_name: str) -> None:
        """Injects styling rules corresponding to visual modes."""
        if theme_name == "dark":
            self.setStyleSheet(DARK_STYLESHEET)
            self.settings.set("theme", "dark")
            self.strength_gauge.set_theme("dark")
            self.entropy_graph.set_theme("dark")
            self.char_chart.set_theme("dark")
        elif theme_name == "light":
            self.setStyleSheet(LIGHT_STYLESHEET)
            self.settings.set("theme", "light")
            self.strength_gauge.set_theme("light")
            self.entropy_graph.set_theme("light")
            self.char_chart.set_theme("light")
        elif theme_name == "cyberpunk":
            self.setStyleSheet(CYBERPUNK_STYLESHEET)
            self.settings.set("theme", "cyberpunk")
            self.strength_gauge.set_theme("cyberpunk")
            self.entropy_graph.set_theme("cyberpunk")
            self.char_chart.set_theme("cyberpunk")

    def handle_theme_change_event(self, text: str) -> None:
        """Maps ComboBox text to themes."""
        theme_map = {"Dark Mode": "dark", "Light Mode": "light", "Cyberpunk": "cyberpunk"}
        self.apply_theme(theme_map.get(text, "dark"))

    def save_clipboard_setting(self, text: str) -> None:
        """Saves clipboard clearance delay parameters."""
        map_val = {"10 seconds": 10, "30 seconds": 30, "60 seconds": 60, "Disabled": 0}
        self.settings.set("clipboard_timeout", map_val.get(text, 30))

    def reset_all_settings(self) -> None:
        """Wipes settings cache to initial bounds."""
        confirm = QMessageBox.question(
            self, "Reset settings",
            "Are you sure you want to reset all configurations to defaults?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            self.settings.reset_to_defaults()
            self.load_settings_into_ui()
            self.apply_theme(self.settings.get("theme"))
            self.toast.setText("Settings reset to defaults.")
            self.toast.show_toast()

    def update_length_badge(self, val: int) -> None:
        """Updates indicator badge on output card."""
        self.lbl_len_badge.setText(f"{val} CHARS")

    # =====================================================================
    # Password Generator Engine hooks
    # =====================================================================
    def generate_password(self) -> None:
        """Hooks controls to standard generation engines."""
        length = self.slider_length.value()
        up = self.cb_upper.isChecked()
        low = self.cb_lower.isChecked()
        num = self.cb_numbers.isChecked()
        sym = self.cb_symbols.isChecked()
        c_sym = self.txt_custom_symbols.text()
        ex_amb = self.cb_exclude_ambig.isChecked()
        ex_ch = self.txt_exclude_chars.text()
        prev_r = self.cb_prevent_repeats.isChecked()
        prev_s = self.cb_prevent_seq.isChecked()
        req_a = self.cb_require_all.isChecked()

        try:
            password = self.generator.generate_password(
                length=length,
                include_uppercase=up,
                include_lowercase=low,
                include_numbers=num,
                include_symbols=sym,
                custom_symbols=c_sym,
                exclude_ambiguous=ex_amb,
                exclude_chars=ex_ch,
                prevent_repeats=prev_r,
                prevent_sequences=prev_s,
                require_all_groups=req_a
            )
            self.generated_password = password
            self.txt_output.setText(password)

            # Reset display state
            self.txt_output.setEchoMode(QLineEdit.EchoMode.Normal)
            self.btn_gen_toggle_visible.setText("👁️  Reveal")

            # Audit password strength characteristics
            res = self.checker.analyze(password)

            # Store to temporary session logs
            self.history.add_entry(
                password=password,
                entropy=res["entropy"],
                score=res["score"],
                strength_label=res["strength"]
            )

            # Stats updates
            tot = self.settings.get("stats_total_generated") + 1
            self.settings.set("stats_total_generated", tot)
            avg = self.settings.get("stats_average_entropy")
            new_avg = ((avg * (tot - 1)) + res["entropy"]) / tot
            self.settings.set("stats_average_entropy", new_avg)

        except ValueError as ve:
            QMessageBox.critical(self, "Configuration error", str(ve))
        except Exception as e:
            logger.error(f"Unexpected generation fail: {e}")
            QMessageBox.critical(self, "Fault", f"Unexpected error occurred: {e}")

    def clear_generator_fields(self) -> None:
        """Wipes generator inputs."""
        self.txt_output.clear()
        self.generated_password = ""
        self.strength_gauge.set_score(0)
        self.lbl_entropy_val.setText("0.0 bits")
        self.lbl_crack_val.setText("Instant")
        self.txt_patterns.clear()
        self.txt_recommendations.clear()
        self.char_chart.set_distribution("")

    def toggle_password_visibility(self) -> None:
        """Toggles masking on generator text."""
        if self.txt_output.echoMode() == QLineEdit.EchoMode.Normal:
            self.txt_output.setEchoMode(QLineEdit.EchoMode.Password)
            self.btn_gen_toggle_visible.setText("🙈  Hide")
        else:
            self.txt_output.setEchoMode(QLineEdit.EchoMode.Normal)
            self.btn_gen_toggle_visible.setText("👁️  Reveal")

    def copy_generated_password(self) -> None:
        """Pushes password to clipboard registers with clearance alerts."""
        pw = self.txt_output.text()
        if not pw:
            return
        timeout = self.settings.get("clipboard_timeout")
        if self.clipboard.copy_password(pw, timeout):
            msg = "Copied password key!"
            if timeout > 0:
                msg += f" (Wipes in {timeout}s)"
            self.toast.setText(msg)
            self.toast.show_toast()

    def trigger_preset(self, key: str) -> None:
        """Applies configs based on dashboard selection presets."""
        self.cb_upper.setChecked(True)
        self.cb_lower.setChecked(True)
        self.cb_numbers.setChecked(True)
        self.cb_symbols.setChecked(True)
        self.cb_exclude_ambig.setChecked(True)
        self.cb_prevent_repeats.setChecked(False)
        self.cb_prevent_seq.setChecked(False)
        self.cb_require_all.setChecked(True)
        self.txt_exclude_chars.clear()
        self.txt_custom_symbols.setText(SYMBOLS)

        if key == "banking":
            self.slider_length.setValue(20)
            self.cb_prevent_repeats.setChecked(True)
            self.cb_prevent_seq.setChecked(True)
        elif key == "email":
            self.slider_length.setValue(18)
        elif key == "wifi":
            self.slider_length.setValue(32)
            self.cb_symbols.setChecked(False)
        elif key == "developer":
            self.slider_length.setValue(24)
            self.cb_prevent_repeats.setChecked(True)
            self.cb_prevent_seq.setChecked(True)

        # Navigate to generator and launch execution
        self.btn_generator.setChecked(True)
        self.content_stack.setCurrentIndex(1)
        self.generate_password()

        self.toast.setText(f"Preset Applied: {key.upper()}")
        self.toast.show_toast()

    # =====================================================================
    # Memorable Passphrase Engine hooks
    # =====================================================================
    def generate_passphrase(self) -> None:
        """Generates XKCD memorable word blocks."""
        cnt = self.slider_words.value()
        nums = self.cb_phrase_numbers.isChecked()
        syms = self.cb_phrase_symbols.isChecked()
        sep_map = {"Hyphen (-)": "-", "Underscore (_)": "_", "Space ( )": " ", "Dot (.)": "."}
        sep = sep_map.get(self.combo_separator.currentText(), "-")

        try:
            phrase = self.generator.generate_passphrase(
                num_words=cnt,
                include_numbers=nums,
                include_symbols=syms,
                separator=sep
            )
            self.generated_passphrase = phrase
            self.txt_passphrase_output.setText(phrase)

            # Audit characteristics
            res = self.checker.analyze(phrase)
            self.history.add_entry(
                password=phrase,
                entropy=res["entropy"],
                score=res["score"],
                strength_label=res["strength"]
            )

            # Update session stats
            tot = self.settings.get("stats_total_generated") + 1
            self.settings.set("stats_total_generated", tot)
            avg = self.settings.get("stats_average_entropy")
            new_avg = ((avg * (tot - 1)) + res["entropy"]) / tot
            self.settings.set("stats_average_entropy", new_avg)

        except Exception as e:
            logger.error(f"Failed to generate passphrase: {e}")
            QMessageBox.critical(self, "Fault", f"Could not generate passphrase: {e}")

    def copy_generated_passphrase(self) -> None:
        """Copies memorable passphrase to clipboard."""
        phrase = self.txt_passphrase_output.text()
        if not phrase:
            return
        timeout = self.settings.get("clipboard_timeout")
        if self.clipboard.copy_password(phrase, timeout):
            msg = "Copied memorable passphrase!"
            if timeout > 0:
                msg += f" (Wipes in {timeout}s)"
            self.toast.setText(msg)
            self.toast.show_toast()

    # =====================================================================
    # Live Auditing & Visualization Renderers
    # =====================================================================
    def run_strength_analysis(self, password: str) -> None:
        """Evaluates password characteristics and updates visual indicators."""
        res = self.checker.analyze(password)

        # Set score on circular gauge
        self.strength_gauge.set_score(res["score"])

        # Update labels
        self.lbl_entropy_val.setText(f"{res['entropy']} bits")
        self.lbl_crack_val.setText(res["crack_time"])

        # Estimate crack time colors
        color_map = {"Weak": "#ef4444", "Medium": "#f97316", "Strong": "#10b981", "Very Strong": "#06b6d4"}
        self.lbl_crack_val.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {color_map.get(res['strength'], '#ef4444')};")

        # Update line graph
        self.entropy_graph.add_value(res["entropy"])

        # Update distribution bar chart
        self.char_chart.set_distribution(password)

        # Update Rule violations & recommendations lists
        self.txt_patterns.clear()
        if res["patterns_detected"]:
            for pattern in res["patterns_detected"]:
                self.txt_patterns.addItem(pattern)
        else:
            self.txt_patterns.addItem("No pattern rules violated.")

        self.txt_recommendations.clear()
        for recommendation in res["recommendations"]:
            self.txt_recommendations.addItem(recommendation)

    def run_passphrase_strength_analysis(self, phrase: str) -> None:
        """Calculates security bounds specifically for passphrase tab labels."""
        res = self.checker.analyze(phrase)
        self.lbl_phrase_entropy.setText(f"{res['entropy']} bits")
        self.lbl_phrase_crack.setText(res["crack_time"])

        color_map = {"Weak": "#ef4444", "Medium": "#f97316", "Strong": "#10b981", "Very Strong": "#06b6d4"}
        self.lbl_phrase_crack.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {color_map.get(res['strength'], '#ef4444')};")

    def update_dashboard_stats(self) -> None:
        """Refreshes primary metrics display components on dashboard."""
        tot = self.settings.get("stats_total_generated")
        avg = self.settings.get("stats_average_entropy")
        self.lbl_dash_total.setText(str(tot))
        self.lbl_dash_entropy.setText(f"{round(avg, 1)} bits")

        # Refresh dashboard mini history log preview
        while self.dash_history_layout.count() > 0:
            item = self.dash_history_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        recent_items = self.history.get_history()[:3]
        if not recent_items:
            lbl_empty = QLabel("No passwords generated in this session yet.")
            lbl_empty.setStyleSheet("color: #64748b; font-size: 12px; font-weight: 500;")
            lbl_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.dash_history_layout.addWidget(lbl_empty)
            return

        for entry in recent_items:
            row = QFrame()
            row_lay = QHBoxLayout(row)
            row_lay.setContentsMargins(5, 5, 5, 5)

            lbl_time = QLabel(entry.timestamp.split(" ")[1])
            lbl_time.setStyleSheet("color: #64748b; font-weight: bold;")

            # Monospaced masked password
            lbl_masked = QLabel("•" * entry.length)
            lbl_masked.setStyleSheet("font-family: monospace; font-size: 14px; font-weight: bold;")

            lbl_str = QLabel(entry.strength)
            color_map = {"Weak": "#ef4444", "Medium": "#f97316", "Strong": "#10b981", "Very Strong": "#06b6d4"}
            lbl_str.setStyleSheet(f"color: {color_map.get(entry.strength, '#ffffff')}; font-weight: bold;")

            row_lay.addWidget(lbl_time)
            row_lay.addWidget(lbl_masked, 1)
            row_lay.addWidget(lbl_str)
            self.dash_history_layout.addWidget(row)

    # =====================================================================
    # Security Tips rotation handlers
    # =====================================================================
    def next_security_tip(self) -> None:
        self.current_tip_idx = (self.current_tip_idx + 1) % len(self.tips)
        self.lbl_tip_content.setText(self.tips[self.current_tip_idx])

    def prev_security_tip(self) -> None:
        self.current_tip_idx = (self.current_tip_idx - 1) % len(self.tips)
        self.lbl_tip_content.setText(self.tips[self.current_tip_idx])

    # =====================================================================
    # In-memory History Timeline Renderers
    # =====================================================================
    def refresh_history_timeline(self) -> None:
        """Draws visual timeline components in history panel."""
        while self.timeline_layout.count() > 0:
            item = self.timeline_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        items = self.history.get_history()
        if not items:
            lbl_empty = QLabel("No passwords generated in this session yet.")
            lbl_empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl_empty.setStyleSheet("color: #64748b; font-size: 14px; font-weight: bold; padding: 50px;")
            self.timeline_layout.addWidget(lbl_empty)
            return

        for idx, entry in enumerate(items):
            item_frame = QFrame()
            item_layout = QHBoxLayout(item_frame)
            item_layout.setContentsMargins(10, 0, 10, 0)
            item_layout.setSpacing(15)

            # Node link vector
            node = TimelineNode(is_first=(idx == 0), is_last=(idx == len(items) - 1))
            node.setFixedWidth(30)
            # Map strength values to node colors
            color_map = {"Weak": "#ef4444", "Medium": "#f97316", "Strong": "#10b981", "Very Strong": "#06b6d4"}
            node.set_color(color_map.get(entry.strength, "#38bdf8"))
            item_layout.addWidget(node)

            # Timeline event card
            card = QFrame()
            card.setProperty("class", "card")
            card_lay = QHBoxLayout(card)
            card_lay.setContentsMargins(15, 12, 15, 12)
            card_lay.setSpacing(15)

            # Content labels
            lbl_timestamp = QLabel(entry.timestamp)
            lbl_timestamp.setStyleSheet("color: #64748b; font-weight: bold; font-size: 11px;")

            lbl_pass = QLabel("•" * entry.length)
            lbl_pass.setStyleSheet("font-family: monospace; font-size: 15px; font-weight: bold;")
            lbl_pass.setProperty("password", entry.password)  # Cache value

            lbl_strength = QLabel(entry.strength)
            lbl_strength.setStyleSheet(f"font-weight: bold; color: {color_map.get(entry.strength, '#ffffff')};")

            card_lay.addWidget(lbl_timestamp)
            card_lay.addWidget(lbl_pass, 1)
            card_lay.addWidget(lbl_strength)

            # Interactive action items row
            btn_reveal = QPushButton("👁️")
            btn_reveal.setToolTip("Reveal plain text")
            btn_reveal.setFixedSize(30, 26)
            btn_reveal.setStyleSheet("background-color: rgba(71,85,105,0.2); border: none; border-radius: 4px;")
            # Capture references using closures
            btn_reveal.clicked.connect(lambda checked, l=lbl_pass: self.toggle_timeline_entry_mask(l))

            btn_copy = QPushButton("📋")
            btn_copy.setToolTip("Copy password key")
            btn_copy.setFixedSize(30, 26)
            btn_copy.setStyleSheet("background-color: rgba(71,85,105,0.2); border: none; border-radius: 4px;")
            btn_copy.clicked.connect(lambda checked, l=lbl_pass: self.copy_timeline_entry(l))

            btn_delete = QPushButton("❌")
            btn_delete.setToolTip("Delete log entry")
            btn_delete.setFixedSize(30, 26)
            btn_delete.setStyleSheet("background-color: rgba(239,68,68,0.15); color: #ef4444; border: none; border-radius: 4px;")
            btn_delete.clicked.connect(lambda checked, i=idx: self.delete_timeline_entry(i))

            card_lay.addWidget(btn_reveal)
            card_lay.addWidget(btn_copy)
            card_lay.addWidget(btn_delete)

            item_layout.addWidget(card, 1)
            self.timeline_layout.addWidget(item_frame)

    def toggle_timeline_entry_mask(self, label: QLabel) -> None:
        """Toggles between dots and plaintext display inside timeline widget."""
        raw_val = label.property("password")
        curr_text = label.text()
        if curr_text.startswith("•"):
            label.setText(raw_val)
        else:
            label.setText("•" * len(raw_val))

    def copy_timeline_entry(self, label: QLabel) -> None:
        """Extracts cached plaintext value and copies it."""
        raw_val = label.property("password")
        timeout = self.settings.get("clipboard_timeout")
        if self.clipboard.copy_password(raw_val, timeout):
            msg = "Copied password key!"
            if timeout > 0:
                msg += f" (Wipes in {timeout}s)"
            self.toast.setText(msg)
            self.toast.show_toast()

    def delete_timeline_entry(self, idx: int) -> None:
        """Wipes history node from arrays."""
        if self.history.remove_entry(idx):
            self.refresh_history_timeline()

    def clear_history(self) -> None:
        """Completely wipes session logs."""
        confirm = QMessageBox.question(
            self, "Clear Logs",
            "Are you sure you want to completely erase the temporary password session history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            self.history.clear_history()
            self.refresh_history_timeline()
            self.toast.setText("Logs erased.")
            self.toast.show_toast()

    # =====================================================================
    # Export Utilities
    # =====================================================================
    def export_settings_report(self) -> None:
        """Exports profile configuration settings to local storage files."""
        path, _ = QFileDialog.getSaveFileName(
            self, "Export settings configuration profile", "", "JSON Files (*.json);;Text Files (*.txt)"
        )
        if not path:
            return
        try:
            exp_data = {
                k: v for k, v in self.settings.settings.items()
                if not k.startswith("stats_") and k != "theme"
            }
            if path.endswith(".json"):
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(exp_data, f, indent=4)
            else:
                with open(path, "w", encoding="utf-8") as f:
                    for k, v in exp_data.items():
                        f.write(f"{k}: {v}\n")
            self.toast.setText(f"Profile saved to: {os.path.basename(path)}")
            self.toast.show_toast()
        except Exception as e:
            logger.error(f"Failed to export settings profile: {e}")
            QMessageBox.critical(self, "Export error", str(e))

    def export_security_audit(self) -> None:
        """Compiles security log events audit report."""
        path, _ = QFileDialog.getSaveFileName(
            self, "Export security audit report", "", "JSON Files (*.json);;Text Files (*.txt)"
        )
        if not path:
            return

        pw_val = self.generated_password if self.generated_password else "None Generated"
        analysis = self.checker.analyze(pw_val) if self.generated_password else {}

        audit_data = {
            "report_name": "ShieldPass Security Audit Profiler Report",
            "total_keys_generated": self.settings.get("stats_total_generated"),
            "session_average_entropy": round(self.settings.get("stats_average_entropy"), 2),
            "inspected_key_status": "Present" if self.generated_password else "Absent",
            "inspected_key_entropy_bits": analysis.get("entropy", 0.0),
            "inspected_key_strength_level": analysis.get("strength", "N/A"),
            "inspected_key_crack_time": analysis.get("crack_time", "N/A"),
            "detected_rules_violations": analysis.get("patterns_detected", []),
            "recs": analysis.get("recommendations", []),
            "standard_classification": "OWASP Application Security Verification Standard (ASVS v4.0)"
        }

        try:
            if path.endswith(".json"):
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(audit_data, f, indent=4)
            else:
                with open(path, "w", encoding="utf-8") as f:
                    f.write("==================================================\n")
                    f.write("   SHIELDPASS SECURITY AUDIT COMPLIANCE REPORT    \n")
                    f.write("==================================================\n\n")
                    for k, v in audit_data.items():
                        if isinstance(v, list):
                            f.write(f"{k.replace('_',' ').title()}:\n")
                            for val in v:
                                f.write(f"  - {val}\n")
                        else:
                            f.write(f"{k.replace('_',' ').title()}: {v}\n")
            self.toast.setText(f"Audit exported to: {os.path.basename(path)}")
            self.toast.show_toast()
        except Exception as e:
            logger.error(f"Failed to export security audit report: {e}")
            QMessageBox.critical(self, "Export error", str(e))
