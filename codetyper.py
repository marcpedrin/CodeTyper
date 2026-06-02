"""
CodeTyper - Automated Code Typing Application
=============================================
Types code character-by-character using simulated keyboard input,
bypassing copy-paste restrictions in online LMS editors.

Author: CodeTyper
Version: 1.0.0
"""

import sys
import time
import random
import threading
import pyperclip

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QSlider, QPushButton, QLabel, QFrame, QProgressBar,
    QSpinBox, QCheckBox, QGroupBox, QSizePolicy, QStatusBar,
    QMessageBox, QComboBox, QSystemTrayIcon, QMenu
)
from PyQt6.QtCore import (
    Qt, QThread, pyqtSignal, QTimer, QPropertyAnimation,
    QEasingCurve, QRect, QSize
)
from PyQt6.QtGui import (
    QFont, QColor, QPalette, QIcon, QPixmap, QPainter,
    QLinearGradient, QBrush, QTextCursor, QKeySequence, QShortcut
)

from pynput import keyboard as pynput_keyboard
from pynput.keyboard import Key, Controller

# ─────────────────────────────────────────────────────────────────────────────
#  CONSTANTS & THEME
# ─────────────────────────────────────────────────────────────────────────────

APP_NAME    = "CodeTyper"
APP_VERSION = "1.0.0"

# Dark theme colour palette
C_BG        = "#0D1117"   # deep dark background
C_SURFACE   = "#161B22"   # card / panel surface
C_BORDER    = "#30363D"   # subtle borders
C_ACCENT    = "#58A6FF"   # primary blue accent
C_ACCENT2   = "#3FB950"   # green for success / active
C_WARN      = "#D29922"   # amber warning
C_DANGER    = "#F85149"   # red danger / stop
C_TEXT      = "#E6EDF3"   # primary text
C_TEXT_DIM  = "#8B949E"   # secondary / dim text
C_PURPLE    = "#BC8CFF"   # purple highlight

STYLESHEET = f"""
/* ── Global ── */
QMainWindow, QWidget {{
    background-color: {C_BG};
    color: {C_TEXT};
    font-family: 'Segoe UI', 'Inter', sans-serif;
    font-size: 13px;
}}

/* ── Group boxes ── */
QGroupBox {{
    border: 1px solid {C_BORDER};
    border-radius: 8px;
    margin-top: 14px;
    padding: 8px;
    font-weight: 600;
    color: {C_TEXT_DIM};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px;
    color: {C_ACCENT};
    font-size: 12px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}}

/* ── Text edit (code area) ── */
QTextEdit {{
    background-color: {C_SURFACE};
    color: {C_TEXT};
    border: 1px solid {C_BORDER};
    border-radius: 8px;
    padding: 12px;
    font-family: 'Consolas', 'Cascadia Code', 'Fira Code', monospace;
    font-size: 13px;
    selection-background-color: {C_ACCENT};
}}
QTextEdit:focus {{
    border: 1px solid {C_ACCENT};
}}

/* ── Buttons ── */
QPushButton {{
    background-color: {C_SURFACE};
    color: {C_TEXT};
    border: 1px solid {C_BORDER};
    border-radius: 7px;
    padding: 9px 20px;
    font-weight: 600;
    font-size: 13px;
    min-width: 100px;
}}
QPushButton:hover {{
    background-color: #21262D;
    border-color: {C_ACCENT};
    color: {C_ACCENT};
}}
QPushButton:pressed {{
    background-color: #30363D;
}}
QPushButton:disabled {{
    color: {C_TEXT_DIM};
    border-color: {C_BORDER};
    background-color: {C_SURFACE};
    opacity: 0.5;
}}

QPushButton#btn_start {{
    background-color: {C_ACCENT2};
    color: #0D1117;
    border: none;
    font-size: 14px;
    padding: 11px 28px;
}}
QPushButton#btn_start:hover {{
    background-color: #46D160;
    color: #0D1117;
}}

QPushButton#btn_stop {{
    background-color: {C_DANGER};
    color: #ffffff;
    border: none;
}}
QPushButton#btn_stop:hover {{
    background-color: #FF6B6B;
}}

QPushButton#btn_pause {{
    background-color: {C_WARN};
    color: #0D1117;
    border: none;
}}
QPushButton#btn_pause:hover {{
    background-color: #E3B341;
}}

QPushButton#btn_clipboard {{
    background-color: {C_PURPLE};
    color: #0D1117;
    border: none;
    font-size: 13px;
    padding: 9px 18px;
}}
QPushButton#btn_clipboard:hover {{
    background-color: #D2A8FF;
    color: #0D1117;
}}

/* ── Sliders ── */
QSlider::groove:horizontal {{
    height: 6px;
    background: {C_BORDER};
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    width: 18px;
    height: 18px;
    margin: -6px 0;
    border-radius: 9px;
    background: {C_ACCENT};
}}
QSlider::sub-page:horizontal {{
    background: {C_ACCENT};
    border-radius: 3px;
}}

/* ── Progress bar ── */
QProgressBar {{
    background-color: {C_SURFACE};
    border: 1px solid {C_BORDER};
    border-radius: 5px;
    height: 10px;
    text-align: center;
    color: transparent;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {C_ACCENT}, stop:1 {C_ACCENT2});
    border-radius: 5px;
}}

/* ── Combo box ── */
QComboBox {{
    background-color: {C_SURFACE};
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    padding: 6px 10px;
    color: {C_TEXT};
    min-width: 130px;
}}
QComboBox:hover {{
    border-color: {C_ACCENT};
}}
QComboBox::drop-down {{
    border: none;
    width: 22px;
}}
QComboBox QAbstractItemView {{
    background-color: {C_SURFACE};
    border: 1px solid {C_BORDER};
    color: {C_TEXT};
    selection-background-color: {C_ACCENT};
}}

/* ── SpinBox ── */
QSpinBox {{
    background-color: {C_SURFACE};
    border: 1px solid {C_BORDER};
    border-radius: 6px;
    padding: 5px 8px;
    color: {C_TEXT};
    min-width: 70px;
}}
QSpinBox:hover {{ border-color: {C_ACCENT}; }}

/* ── CheckBox ── */
QCheckBox {{
    color: {C_TEXT};
    spacing: 6px;
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border: 2px solid {C_BORDER};
    border-radius: 4px;
}}
QCheckBox::indicator:checked {{
    background-color: {C_ACCENT};
    border-color: {C_ACCENT};
    image: none;
}}

/* ── Labels ── */
QLabel {{
    color: {C_TEXT};
}}
QLabel#lbl_status_badge {{
    border-radius: 10px;
    padding: 4px 12px;
    font-weight: 700;
    font-size: 12px;
    letter-spacing: 0.5px;
}}

/* ── Status bar ── */
QStatusBar {{
    background-color: {C_SURFACE};
    color: {C_TEXT_DIM};
    border-top: 1px solid {C_BORDER};
    font-size: 12px;
}}

/* ── Scroll bars ── */
QScrollBar:vertical {{
    background: {C_SURFACE};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {C_BORDER};
    border-radius: 4px;
    min-height: 30px;
}}
QScrollBar::handle:vertical:hover {{ background: {C_ACCENT}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
"""


# ─────────────────────────────────────────────────────────────────────────────
#  TYPING WORKER THREAD
# ─────────────────────────────────────────────────────────────────────────────

class TypingWorker(QThread):
    """
    Background thread that drives the actual keystroke simulation.
    Emits signals back to the main thread for UI updates.
    """

    # ── Signals ──────────────────────────────────────────────────
    progress_changed = pyqtSignal(int, int)   # (chars_typed, total_chars)
    status_changed   = pyqtSignal(str)        # status message
    finished         = pyqtSignal(bool)       # True = completed, False = stopped
    countdown_tick   = pyqtSignal(int)        # remaining countdown seconds
    char_typed       = pyqtSignal(str)        # last character typed (for preview)

    def __init__(
        self,
        text: str,
        chars_per_sec: float,
        human_like: bool,
        countdown_secs: int,
        parent=None
    ):
        super().__init__(parent)
        self.text          = text
        self.chars_per_sec = chars_per_sec
        self.human_like    = human_like
        self.countdown_secs = countdown_secs

        self._stop_event   = threading.Event()
        self._pause_event  = threading.Event()  # set = paused
        self._keyboard     = Controller()

    # ── Control methods (called from main thread) ─────────────────
    def stop(self):
        """Signal the worker to stop immediately."""
        self._stop_event.set()
        self._pause_event.clear()   # unblock if paused

    def pause(self):
        """Signal the worker to pause."""
        self._pause_event.set()

    def resume(self):
        """Signal the worker to resume from pause."""
        self._pause_event.clear()

    # ── Internal helpers ──────────────────────────────────────────
    def _sleep(self, seconds: float) -> bool:
        """
        Sleep in small increments so we can respond quickly to stop/pause.
        Returns False if stopped during sleep.
        """
        end_time = time.perf_counter() + seconds
        while time.perf_counter() < end_time:
            if self._stop_event.is_set():
                return False
            # While paused, keep waiting
            while self._pause_event.is_set():
                if self._stop_event.is_set():
                    return False
                time.sleep(0.05)
            time.sleep(0.005)
        return True

    def _type_char(self, ch: str):
        """
        Type a single character using pynput.
        Handles special characters, tabs, newlines, etc.
        """
        if ch == '\n':
            self._keyboard.press(Key.enter)
            self._keyboard.release(Key.enter)
        elif ch == '\t':
            self._keyboard.press(Key.tab)
            self._keyboard.release(Key.tab)
        elif ch == '\r':
            pass  # skip carriage returns (Windows line endings)
        else:
            self._keyboard.type(ch)

    def _calc_delay(self) -> float:
        """
        Calculate per-character delay.
        Optionally adds gaussian noise for human-like typing.
        """
        base_delay = 1.0 / self.chars_per_sec
        if self.human_like:
            # ±30% random variance, gaussian distribution
            noise = random.gauss(0, base_delay * 0.30)
            delay = max(base_delay + noise, 0.001)   # never negative
        else:
            delay = base_delay
        return delay

    # ── Main run loop ─────────────────────────────────────────────
    def run(self):
        """Main thread entry point."""

        # ── Countdown phase ───────────────────────────────────────
        self.status_changed.emit("counting_down")
        for remaining in range(self.countdown_secs, 0, -1):
            self.countdown_tick.emit(remaining)
            if not self._sleep(1.0):
                self.finished.emit(False)
                return

        self.countdown_tick.emit(0)
        self.status_changed.emit("typing")

        # ── Typing phase ──────────────────────────────────────────
        total  = len(self.text)
        typed  = 0

        for ch in self.text:
            # Check stop
            if self._stop_event.is_set():
                self.finished.emit(False)
                return

            # Wait while paused
            while self._pause_event.is_set():
                if self._stop_event.is_set():
                    self.finished.emit(False)
                    return
                self.status_changed.emit("paused")
                time.sleep(0.05)

            self.status_changed.emit("typing")

            # Type the character
            try:
                self._type_char(ch)
            except Exception:
                pass   # silently skip problematic chars

            typed += 1
            self.progress_changed.emit(typed, total)
            self.char_typed.emit(ch)

            # Per-character delay
            delay = self._calc_delay()
            if not self._sleep(delay):
                self.finished.emit(False)
                return

        self.finished.emit(True)


# ─────────────────────────────────────────────────────────────────────────────
#  COUNTDOWN OVERLAY WIDGET
# ─────────────────────────────────────────────────────────────────────────────

class CountdownOverlay(QWidget):
    """
    Floating semi-transparent overlay that displays the countdown timer
    so the user knows when typing will start.
    """

    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.Tool |
                          Qt.WindowType.FramelessWindowHint |
                          Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setFixedSize(200, 200)

        self._count = 0
        self._label = QLabel(self)
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setGeometry(0, 0, 200, 200)

        layout = QVBoxLayout(self)
        layout.addWidget(self._label)

        font = QFont("Segoe UI", 64, QFont.Weight.Bold)
        self._label.setFont(font)
        self._label.setStyleSheet(
            f"color: {C_ACCENT2}; background: transparent;"
        )

    def set_count(self, n: int):
        self._count = n
        if n > 0:
            self._label.setText(str(n))
            self._label.setStyleSheet(
                f"color: {C_ACCENT2}; background: transparent;"
            )
            self.show()
            # Centre on primary screen
            screen = QApplication.primaryScreen().geometry()
            self.move(
                screen.center().x() - self.width() // 2,
                screen.center().y() - self.height() // 2
            )
        else:
            self.hide()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Draw dark circle background
        painter.setBrush(QBrush(QColor(22, 27, 34, 220)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(10, 10, 180, 180)


# ─────────────────────────────────────────────────────────────────────────────
#  GLOBAL HOTKEY LISTENER
# ─────────────────────────────────────────────────────────────────────────────

class GlobalHotkeyListener(QThread):
    """
    Listens for global hotkeys in a background thread using pynput.
    Emits signals when hotkeys are detected.
    """

    hotkey_triggered  = pyqtSignal(str)   # "start", "stop", "pause", "clipboard"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._listener       = None
        self._current_keys   = set()
        self._running        = True

        # Hotkey definitions: frozenset of pynput keys → action name
        self._hotkeys = {
            frozenset([pynput_keyboard.Key.f8]):                   "start",
            frozenset([pynput_keyboard.Key.esc]):                  "stop",
            frozenset([pynput_keyboard.Key.f9]):                   "pause",
            frozenset([
                pynput_keyboard.Key.ctrl_l,
                pynput_keyboard.Key.shift,
                pynput_keyboard.KeyCode.from_char('v')
            ]):                                                     "clipboard",
        }

    def _on_press(self, key):
        self._current_keys.add(key)
        for combo, action in self._hotkeys.items():
            if combo.issubset(self._current_keys):
                self.hotkey_triggered.emit(action)

    def _on_release(self, key):
        self._current_keys.discard(key)

    def run(self):
        with pynput_keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release
        ) as self._listener:
            self._listener.join()

    def stop_listener(self):
        self._running = False
        if self._listener:
            self._listener.stop()


# ─────────────────────────────────────────────────────────────────────────────
#  STAT BADGE WIDGET
# ─────────────────────────────────────────────────────────────────────────────

class StatBadge(QFrame):
    """Small styled card showing a numeric stat with a label."""

    def __init__(self, label: str, value: str = "0", color: str = C_ACCENT):
        super().__init__()
        self.setStyleSheet(f"""
            QFrame {{
                background: {C_SURFACE};
                border: 1px solid {C_BORDER};
                border-radius: 8px;
                padding: 6px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(2)

        self._val_label = QLabel(value)
        self._val_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = QFont("Segoe UI", 22, QFont.Weight.Bold)
        self._val_label.setFont(font)
        self._val_label.setStyleSheet(f"color: {color}; border: none;")

        self._lbl = QLabel(label)
        self._lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lbl.setStyleSheet(
            f"color: {C_TEXT_DIM}; font-size: 11px; border: none;"
        )

        layout.addWidget(self._val_label)
        layout.addWidget(self._lbl)

    def set_value(self, v: str):
        self._val_label.setText(v)


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────────────────────────────────────

class CodeTyperWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self._worker          : TypingWorker | None        = None
        self._hotkey_listener : GlobalHotkeyListener | None = None
        self._countdown_overlay = CountdownOverlay()

        self._is_paused       = False
        self._total_chars     = 0
        self._typed_chars     = 0
        self._start_time      = 0.0

        self._setup_ui()
        self._apply_styles()
        self._connect_signals()
        self._start_hotkey_listener()
        self._update_ui_state("idle")

    # ── UI Construction ───────────────────────────────────────────

    def _setup_ui(self):
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setMinimumSize(800, 700)
        self.resize(960, 780)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 12, 16, 12)
        root.setSpacing(12)

        # ── Header ────────────────────────────────────────────────
        root.addWidget(self._build_header())

        # ── Code input area ───────────────────────────────────────
        code_group = QGroupBox("Code Input")
        cg_layout  = QVBoxLayout(code_group)
        cg_layout.setContentsMargins(8, 8, 8, 8)

        self.code_edit = QTextEdit()
        self.code_edit.setPlaceholderText(
            "Paste your code here (Ctrl+V)…\n\n"
            "Then click inside the target editor,\n"
            "and press F8 to start typing."
        )
        self.code_edit.setMinimumHeight(280)
        self.code_edit.setAcceptRichText(False)
        cg_layout.addWidget(self.code_edit)

        # Character / line count row
        info_row = QHBoxLayout()
        self.lbl_char_count = QLabel("0 chars · 0 lines")
        self.lbl_char_count.setStyleSheet(f"color: {C_TEXT_DIM}; font-size: 11px;")
        self.btn_clear = QPushButton("Clear")
        self.btn_clear.setFixedWidth(70)
        self.btn_clear.setStyleSheet(
            f"background: transparent; color: {C_TEXT_DIM};"
            f"border: 1px solid {C_BORDER}; border-radius: 5px;"
            f"padding: 3px 8px; font-size: 11px;"
        )
        self.btn_paste = QPushButton("Paste from Clipboard")
        self.btn_paste.setFixedWidth(160)
        self.btn_paste.setStyleSheet(
            f"background: transparent; color: {C_ACCENT};"
            f"border: 1px solid {C_ACCENT}; border-radius: 5px;"
            f"padding: 3px 8px; font-size: 11px;"
        )
        info_row.addWidget(self.lbl_char_count)
        info_row.addStretch()
        info_row.addWidget(self.btn_paste)
        info_row.addWidget(self.btn_clear)
        cg_layout.addLayout(info_row)

        root.addWidget(code_group)

        # ── Settings row ──────────────────────────────────────────
        root.addWidget(self._build_settings())

        # ── Progress & Stats ──────────────────────────────────────
        root.addWidget(self._build_progress())

        # ── Control buttons ───────────────────────────────────────
        root.addWidget(self._build_controls())

        # ── Status bar ────────────────────────────────────────────
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage(
            f"Ready  │  F8 = Start  │  F9 = Pause/Resume  │  ESC = Stop  │  Ctrl+Shift+V = Clipboard Type"
        )

    def _build_header(self) -> QWidget:
        frame = QFrame()
        frame.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 {C_SURFACE}, stop:1 #1C2333);"
            f"border-radius: 10px;"
            f"border: 1px solid {C_BORDER};"
        )
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 12, 16, 12)

        # Icon
        icon_lbl = QLabel("⌨️")
        icon_lbl.setStyleSheet("font-size: 32px; border: none; background: transparent;")

        # Title block
        title_block = QVBoxLayout()
        title_block.setSpacing(2)
        title = QLabel(APP_NAME)
        title.setStyleSheet(
            f"font-size: 22px; font-weight: 800; color: {C_TEXT};"
            f"letter-spacing: 1px; border: none; background: transparent;"
        )
        subtitle = QLabel("Automated keyboard typing for LMS code editors")
        subtitle.setStyleSheet(
            f"font-size: 12px; color: {C_TEXT_DIM}; border: none; background: transparent;"
        )
        title_block.addWidget(title)
        title_block.addWidget(subtitle)

        # Status badge
        self.lbl_status_badge = QLabel("IDLE")
        self.lbl_status_badge.setObjectName("lbl_status_badge")
        self.lbl_status_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(icon_lbl)
        layout.addSpacing(8)
        layout.addLayout(title_block)
        layout.addStretch()
        layout.addWidget(self.lbl_status_badge)

        return frame

    def _build_settings(self) -> QWidget:
        group = QGroupBox("Settings")
        layout = QHBoxLayout(group)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(20)

        # ── Speed preset ──
        spd_col = QVBoxLayout()
        spd_col.setSpacing(6)
        spd_col.addWidget(QLabel("Speed Preset"))
        self.combo_speed = QComboBox()
        self.combo_speed.addItems([
            "Very Slow  (5 cps)",
            "Slow       (15 cps)",
            "Normal     (50 cps)",
            "Fast       (100 cps)",
            "Very Fast  (200 cps)",
            "Turbo      (500 cps)",
            "Custom",
        ])
        self.combo_speed.setCurrentIndex(2)   # Normal default
        spd_col.addWidget(self.combo_speed)
        layout.addLayout(spd_col)

        # ── Custom CPS ──
        cps_col = QVBoxLayout()
        cps_col.setSpacing(6)
        self.lbl_cps = QLabel("Chars / sec")
        cps_col.addWidget(self.lbl_cps)
        self.spin_cps = QSpinBox()
        self.spin_cps.setRange(1, 2000)
        self.spin_cps.setValue(50)
        self.spin_cps.setSuffix(" cps")
        cps_col.addWidget(self.spin_cps)
        layout.addLayout(cps_col)

        layout.addWidget(self._vline())

        # ── Countdown ──
        cd_col = QVBoxLayout()
        cd_col.setSpacing(6)
        cd_col.addWidget(QLabel("Countdown (sec)"))
        self.spin_countdown = QSpinBox()
        self.spin_countdown.setRange(1, 30)
        self.spin_countdown.setValue(3)
        cd_col.addWidget(self.spin_countdown)
        layout.addLayout(cd_col)

        layout.addWidget(self._vline())

        # ── Options ──
        opt_col = QVBoxLayout()
        opt_col.setSpacing(8)
        opt_col.addWidget(QLabel("Options"))
        self.chk_human = QCheckBox("Human-like delays")
        self.chk_human.setToolTip("Adds subtle random variation to keystroke timing")
        self.chk_sound = QCheckBox("Sound feedback")
        self.chk_sound.setEnabled(False)   # future feature
        opt_col.addWidget(self.chk_human)
        opt_col.addWidget(self.chk_sound)
        layout.addLayout(opt_col)

        layout.addStretch()

        return group

    def _build_progress(self) -> QWidget:
        group = QGroupBox("Progress")
        outer = QVBoxLayout(group)
        outer.setContentsMargins(12, 8, 12, 8)
        outer.setSpacing(10)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(10)
        outer.addWidget(self.progress_bar)

        # Stat badges row
        stats_row = QHBoxLayout()
        stats_row.setSpacing(10)

        self.badge_typed    = StatBadge("Typed",     "0",    C_ACCENT)
        self.badge_remain   = StatBadge("Remaining", "0",    C_TEXT_DIM)
        self.badge_percent  = StatBadge("Progress",  "0%",   C_ACCENT2)
        self.badge_speed    = StatBadge("Speed",     "0 cps", C_WARN)
        self.badge_eta      = StatBadge("ETA",       "—",    C_PURPLE)

        for badge in (
            self.badge_typed, self.badge_remain,
            self.badge_percent, self.badge_speed, self.badge_eta
        ):
            stats_row.addWidget(badge)

        outer.addLayout(stats_row)
        return group

    def _build_controls(self) -> QWidget:
        frame = QFrame()
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self.btn_start = QPushButton("▶  Start  (F8)")
        self.btn_start.setObjectName("btn_start")
        self.btn_start.setMinimumHeight(46)

        self.btn_pause = QPushButton("⏸  Pause  (F9)")
        self.btn_pause.setObjectName("btn_pause")
        self.btn_pause.setMinimumHeight(46)

        self.btn_stop = QPushButton("⏹  Stop  (ESC)")
        self.btn_stop.setObjectName("btn_stop")
        self.btn_stop.setMinimumHeight(46)

        self.btn_clipboard = QPushButton("📋  Clipboard Type  (Ctrl+Shift+V)")
        self.btn_clipboard.setObjectName("btn_clipboard")
        self.btn_clipboard.setMinimumHeight(46)
        self.btn_clipboard.setToolTip(
            "Reads your current clipboard content and types it into the active window"
        )

        layout.addWidget(self.btn_start,    stretch=3)
        layout.addWidget(self.btn_pause,    stretch=2)
        layout.addWidget(self.btn_stop,     stretch=2)
        layout.addWidget(self.btn_clipboard, stretch=3)

        return frame

    @staticmethod
    def _vline() -> QFrame:
        """Thin vertical separator line."""
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setStyleSheet(f"color: {C_BORDER};")
        line.setFixedWidth(1)
        return line

    # ── Style ─────────────────────────────────────────────────────

    def _apply_styles(self):
        self.setStyleSheet(STYLESHEET)

    # ── Signal Connections ────────────────────────────────────────

    def _connect_signals(self):
        self.btn_start.clicked.connect(self._on_start)
        self.btn_stop.clicked.connect(self._on_stop)
        self.btn_pause.clicked.connect(self._on_pause_resume)
        self.btn_clear.clicked.connect(self.code_edit.clear)
        self.btn_paste.clicked.connect(self._paste_from_clipboard)
        self.btn_clipboard.clicked.connect(self._on_clipboard_type)

        self.code_edit.textChanged.connect(self._on_text_changed)
        self.combo_speed.currentIndexChanged.connect(self._on_speed_preset_changed)

    # ── Hotkey Listener ───────────────────────────────────────────

    def _start_hotkey_listener(self):
        self._hotkey_listener = GlobalHotkeyListener(self)
        self._hotkey_listener.hotkey_triggered.connect(self._on_hotkey)
        self._hotkey_listener.start()

    def _on_hotkey(self, action: str):
        """Dispatch global hotkey actions (called in main thread via signal)."""
        if action == "start":
            self._on_start()
        elif action == "stop":
            self._on_stop()
        elif action == "pause":
            self._on_pause_resume()
        elif action == "clipboard":
            self._on_clipboard_type()

    # ── UI State Machine ──────────────────────────────────────────

    def _update_ui_state(self, state: str):
        """
        Update button enable/disable states and status badge based on state.
        States: "idle", "counting_down", "typing", "paused", "finished", "stopped"
        """
        is_idle     = state == "idle"
        is_active   = state in ("counting_down", "typing", "paused")
        is_typing   = state == "typing"
        is_paused   = state == "paused"

        self.btn_start.setEnabled(is_idle)
        self.btn_clipboard.setEnabled(is_idle)
        self.btn_pause.setEnabled(is_active)
        self.btn_stop.setEnabled(is_active)
        self.code_edit.setReadOnly(is_active)

        badge_configs = {
            "idle":          ("IDLE",          f"color: {C_TEXT_DIM}; background: #21262D;"),
            "counting_down": ("COUNTDOWN",     f"color: #0D1117;      background: {C_WARN};"),
            "typing":        ("TYPING",        f"color: #0D1117;      background: {C_ACCENT2};"),
            "paused":        ("PAUSED",        f"color: #0D1117;      background: {C_WARN};"),
            "finished":      ("DONE ✓",        f"color: #0D1117;      background: {C_ACCENT2};"),
            "stopped":       ("STOPPED",       f"color: {C_TEXT};     background: {C_DANGER};"),
        }
        text, style = badge_configs.get(state, ("IDLE", ""))
        badge_base  = (
            "border-radius: 10px; padding: 4px 14px; "
            "font-weight: 700; font-size: 12px; letter-spacing: 0.5px; "
            "border: none;"
        )
        self.lbl_status_badge.setText(text)
        self.lbl_status_badge.setStyleSheet(badge_base + style)

        if is_paused:
            self.btn_pause.setText("▶  Resume  (F9)")
        else:
            self.btn_pause.setText("⏸  Pause  (F9)")

    # ── Event Handlers ────────────────────────────────────────────

    def _on_text_changed(self):
        text  = self.code_edit.toPlainText()
        chars = len(text)
        lines = text.count('\n') + (1 if text else 0)
        self.lbl_char_count.setText(f"{chars:,} chars · {lines:,} lines")

    def _on_speed_preset_changed(self, idx: int):
        """Sync the spinbox value when a speed preset is chosen."""
        presets = [5, 15, 50, 100, 200, 500]
        if idx < len(presets):
            self.spin_cps.setValue(presets[idx])
            self.spin_cps.setEnabled(False)
        else:
            # "Custom" preset
            self.spin_cps.setEnabled(True)

    def _paste_from_clipboard(self):
        try:
            text = pyperclip.paste()
            if text:
                self.code_edit.setPlainText(text)
                self.status_bar.showMessage(
                    f"Pasted {len(text):,} characters from clipboard.", 4000
                )
            else:
                self.status_bar.showMessage("Clipboard is empty.", 3000)
        except Exception as e:
            self.status_bar.showMessage(f"Clipboard error: {e}", 4000)

    def _on_start(self):
        """Validate and start the typing worker."""
        text = self.code_edit.toPlainText()
        if not text.strip():
            QMessageBox.warning(
                self, "No Code",
                "Please paste some code into the text area first."
            )
            return

        if self._worker and self._worker.isRunning():
            return   # already running

        self._total_chars = len(text)
        self._typed_chars = 0
        self._start_time  = time.time()
        self._is_paused   = False

        # Reset progress UI
        self.progress_bar.setValue(0)
        self.badge_typed.set_value("0")
        self.badge_remain.set_value(f"{self._total_chars:,}")
        self.badge_percent.set_value("0%")
        self.badge_speed.set_value("0 cps")
        self.badge_eta.set_value("—")

        self._update_ui_state("counting_down")
        self.status_bar.showMessage(
            f"Countdown started — click into target editor now! "
            f"({self.spin_countdown.value()} sec)"
        )

        self._worker = TypingWorker(
            text          = text,
            chars_per_sec = self.spin_cps.value(),
            human_like    = self.chk_human.isChecked(),
            countdown_secs = self.spin_countdown.value(),
        )
        self._worker.countdown_tick.connect(self._on_countdown_tick)
        self._worker.status_changed.connect(self._on_worker_status)
        self._worker.progress_changed.connect(self._on_progress)
        self._worker.finished.connect(self._on_finished)
        self._worker.start()

    def _on_stop(self):
        if self._worker and self._worker.isRunning():
            self._worker.stop()
            self._countdown_overlay.set_count(0)
            self._update_ui_state("stopped")
            self.status_bar.showMessage("Stopped by user.", 4000)

    def _on_pause_resume(self):
        if not self._worker or not self._worker.isRunning():
            return
        if self._is_paused:
            self._worker.resume()
            self._is_paused = False
            self._update_ui_state("typing")
            self.status_bar.showMessage("Resumed.", 3000)
        else:
            self._worker.pause()
            self._is_paused = True
            self._update_ui_state("paused")
            self.status_bar.showMessage("Paused — press F9 or Resume to continue.", 0)

    def _on_clipboard_type(self):
        """Load clipboard content and start typing immediately."""
        try:
            text = pyperclip.paste()
        except Exception as e:
            QMessageBox.warning(self, "Clipboard Error", str(e))
            return

        if not text:
            QMessageBox.information(self, "Empty Clipboard",
                                    "Your clipboard is empty.")
            return

        self.code_edit.setPlainText(text)
        self.status_bar.showMessage(
            f"Clipboard content loaded ({len(text):,} chars). Starting…", 3000
        )
        self._on_start()

    # ── Worker Signal Handlers ────────────────────────────────────

    def _on_countdown_tick(self, remaining: int):
        self._countdown_overlay.set_count(remaining)
        if remaining > 0:
            self.status_bar.showMessage(
                f"Starting in {remaining} second(s) — switch to target editor!"
            )

    def _on_worker_status(self, status: str):
        if status == "typing":
            self._update_ui_state("typing")
        elif status == "paused":
            self._update_ui_state("paused")
        elif status == "counting_down":
            self._update_ui_state("counting_down")

    def _on_progress(self, typed: int, total: int):
        self._typed_chars = typed
        pct = int(typed / total * 100) if total else 0

        self.progress_bar.setValue(pct)
        self.badge_typed.set_value(f"{typed:,}")
        self.badge_remain.set_value(f"{total - typed:,}")
        self.badge_percent.set_value(f"{pct}%")

        # Actual speed
        elapsed = time.time() - self._start_time
        if elapsed > 0:
            actual_cps = typed / elapsed
            self.badge_speed.set_value(f"{actual_cps:.0f} cps")

            remaining = total - typed
            if actual_cps > 0:
                eta_sec = remaining / actual_cps
                if eta_sec < 60:
                    eta_str = f"{eta_sec:.0f}s"
                else:
                    eta_str = f"{eta_sec/60:.1f}m"
                self.badge_eta.set_value(eta_str)

    def _on_finished(self, completed: bool):
        self._countdown_overlay.set_count(0)
        if completed:
            self._update_ui_state("finished")
            self.progress_bar.setValue(100)
            elapsed = time.time() - self._start_time
            self.status_bar.showMessage(
                f"✓ Done! Typed {self._total_chars:,} characters in "
                f"{elapsed:.1f} seconds "
                f"({self._total_chars/elapsed:.0f} cps avg).",
                0
            )
            # Reset to idle after a short delay
            QTimer.singleShot(3000, lambda: self._update_ui_state("idle"))
        else:
            self._update_ui_state("stopped")

    # ── Cleanup ───────────────────────────────────────────────────

    def closeEvent(self, event):
        """Ensure background threads are stopped on window close."""
        if self._worker and self._worker.isRunning():
            self._worker.stop()
            self._worker.wait(2000)

        if self._hotkey_listener:
            self._hotkey_listener.stop_listener()
            self._hotkey_listener.wait(2000)

        self._countdown_overlay.hide()
        event.accept()


# ─────────────────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def main():
    # High-DPI support
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setStyle("Fusion")

    window = CodeTyperWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
