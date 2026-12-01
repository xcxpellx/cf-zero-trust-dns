#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Стиль PySide6-приложения: единая палитра, QSS и векторные иконки."""

import math
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QWidget

C = {
    "bg": "#0b1118",
    "bg2": "#101923",
    "sidebar": "#090f16",
    "panel": "#121c27",
    "panel2": "#0f1822",
    "line": "#2a3948",
    "line2": "#202e3c",
    "text": "#f1f5f9",
    "muted": "#a7b4c3",
    "dim": "#8291a2",
    "orange": "#f48120",
    "orange2": "#ff9638",
    "green": "#29c36a",
    "green_soft": "#5ee39a",
    "blue": "#68a7ff",
    "indigo": "#818cf8",
    "violet": "#a78bfa",
    "red": "#fb8188",
    "amber": "#f6c46a",
    "row": "#14202c",
    "input": "#0d151e",
}

GROUP_COLORS = [
    "#8b5cf6", "#6366f1", "#22c55e", "#f59e0b", "#0ea5e9",
    "#ec4899", "#14b8a6", "#a3e635", "#f97316",
]


QSS = """
/* Base */
* { outline: none; }
QWidget {
  color: #f1f5f9;
  font-family: "Segoe UI Variable", "Segoe UI", "Inter", sans-serif;
  font-size: 13px;
  selection-background-color: #314760;
  selection-color: #ffffff;
}
QMainWindow, #root, QStackedWidget, QStackedWidget > QWidget { background: #0b1118; }
/* Фон страниц: через свойство, а не через голый setStyleSheet (он каскадом портил кнопки и комбобоксы) */
*[pageBg="true"] { background: #0b1118; }
*[clear="true"] { background: transparent; }

/* Sidebar and navigation */
#sidebar { background: #090f16; border-right: 1px solid #263442; }
#brandTitle { font-size: 18px; font-weight: 700; color: #ffffff; letter-spacing: 0.1px; }
#brandSub { font-size: 11px; color: #8291a2; }
QPushButton#nav {
  text-align: left; padding: 10px 14px; border: 1px solid transparent;
  border-radius: 9px; color: #a7b4c3; font-size: 13.5px;
  font-weight: 550; background: transparent;
}
QPushButton#nav:hover { background: #15212d; color: #f1f5f9; }
QPushButton#nav:checked {
  background: #1a2836; color: #ffffff; font-weight: 650;
  border: 1px solid #2b3d4e; border-left: 3px solid #f48120; padding-left: 12px;
}
#navFoot { background: #101923; border: 1px solid #263442; border-radius: 11px; }
#footTitle { font-size: 12px; font-weight: 650; color: #e2eaf2; }
#footVer { font-size: 11px; color: #8291a2; }

/* Page headings and connection badge */
#pageTitle { font-size: 25px; font-weight: 750; color: #ffffff; letter-spacing: -0.25px; }
#pageSub { font-size: 13px; color: #a7b4c3; }
#pill { border-radius: 9px; padding: 6px 13px; font-size: 12px; font-weight: 650; }
#pill[ok="true"] { background: #10291d; color: #72e6a3; border: 1px solid #286044; }
#pill[ok="false"] { background: #2a171b; color: #ffabb0; border: 1px solid #6b3940; }
#pill[ok="none"] { background: #17212c; color: #b6c2cf; border: 1px solid #344454; }

/* Buttons */
QPushButton#primary {
  background: #f48120; color: #241405; border: 1px solid #ff9a42;
  border-radius: 9px; padding: 9px 17px; min-height: 18px;
  font-size: 13px; font-weight: 750;
}
QPushButton#primary:hover { background: #ff9638; border-color: #ffb06a; color: #211204; }
QPushButton#primary:pressed { background: #d96d12; border-color: #d96d12; color: #fff7ed; }
QPushButton#primary:disabled {
  /* Disabled action remains readable; dark text/icon keep sufficient contrast. */
  background: #bf7835; color: #241405; border: 1px solid #d59a61;
}
QPushButton#secondary {
  background: #182431; border: 1px solid #344657; border-radius: 9px;
  padding: 8px 15px; min-height: 18px; color: #e1e9f1; font-size: 13px; font-weight: 600;
}
QPushButton#secondary:hover { background: #223344; border-color: #536b82; color: #ffffff; }
QPushButton#secondary:pressed { background: #111b25; border-color: #3a5268; }
QPushButton#secondary:disabled { background: #121a23; border-color: #293744; color: #8291a2; }
QPushButton#link {
  background: transparent; border: none; border-radius: 6px;
  padding: 5px 7px; color: #8db7ff; font-size: 12px; font-weight: 650;
}
QPushButton#link:hover { color: #c1d8ff; background: rgba(141, 183, 255, 0.11); }
QPushButton#link:pressed { color: #e4efff; }
QPushButton#rowAction {
  background: #172431; border: 1px solid #304354; border-radius: 7px;
  color: #bac8d6; font-size: 17px; font-weight: 700; padding: 0;
}
QPushButton#rowAction:hover { background: #263b4e; border-color: #5a7187; color: #ffffff; }
QPushButton#rowAction:pressed { background: #101923; }
QPushButton#danger {
  background: #28191e; border: 1px solid #633640; border-radius: 9px;
  padding: 8px 15px; color: #ffb0b5; font-size: 13px; font-weight: 650;
}
QPushButton#danger:hover { background: #382027; border-color: #884650; color: #ffd2d5; }
QPushButton#danger:pressed { background: #1e1216; }
QPushButton#danger:disabled { background: #1a1519; border-color: #3b2b30; color: #8e7379; }

/* Menus and dialogs */
QMenu { background: #14202c; border: 1px solid #344657; border-radius: 9px; padding: 6px; color: #f1f5f9; }
QMenu::item { background: transparent; padding: 8px 14px; border-radius: 6px; color: #e1e9f1; font-size: 13px; }
QMenu::item:selected { background: #263b51; color: #ffffff; }
QMenu::item:disabled { color: #8291a2; }
QMenu::separator { height: 1px; background: #2a3948; margin: 4px 8px; }
QMessageBox, QInputDialog { background: #121c27; color: #f1f5f9; border: 1px solid #344657; }
QMessageBox QLabel, QInputDialog QLabel { color: #f1f5f9; background: transparent; }
QMessageBox QPushButton, QInputDialog QPushButton {
  background: #1b2936; color: #e7eef5; border: 1px solid #3a4c5d;
  border-radius: 8px; padding: 7px 16px; min-width: 76px;
}
QMessageBox QPushButton:hover, QInputDialog QPushButton:hover {
  background: #26394b; border-color: #5a7187; color: #ffffff;
}

/* Cards */
QFrame#card { background: #121c27; border: 1px solid #2a3948; border-radius: 13px; }
QFrame#cardAlt { background: #0f1822; border: 1px solid #263543; border-radius: 13px; }
QFrame#cardStat { background: #121c27; border: 1px solid #2a3948; border-radius: 13px; }
QFrame#inner { background: #0e1721; border: 1px solid #263543; border-radius: 9px; }
QFrame#hline { background: #2a3948; max-height: 1px; border: none; }
#cardTitle { font-size: 15px; font-weight: 700; color: #f7f9fc; }
#cardMeta { font-size: 12px; color: #a7b4c3; }
#statLabel { font-size: 11.5px; color: #a7b4c3; font-weight: 550; }
#statValue { font-size: 18px; font-weight: 750; color: #f7f9fc; }
#statValueOk { font-size: 18px; font-weight: 750; color: #5ee39a; }
#mono { font-family: "Cascadia Mono", "Consolas", monospace; font-size: 12px; color: #d0dbe6; }
#muted { color: #a7b4c3; font-size: 12px; }
#dim { color: #8291a2; font-size: 11px; }
#ok { color: #5ee39a; font-weight: 650; }
#bad { color: #ff858b; font-weight: 650; }
#warn { color: #f6c46a; font-weight: 650; }
#bigOk { color: #5ee39a; font-size: 18px; font-weight: 750; }

/* Inputs and combo boxes */
QLineEdit, QComboBox {
  background: #0e1721; border: 1px solid #344657; border-radius: 8px;
  padding: 8px 11px; color: #e7eef5; font-size: 13px;
  selection-background-color: #314760; selection-color: #ffffff;
}
QLineEdit:hover, QComboBox:hover { border-color: #50677d; background: #111d29; }
QLineEdit:focus, QComboBox:focus { border-color: #f48120; }
QLineEdit[readOnly="true"] { color: #c5d2df; background: #101a25; }
QLineEdit:disabled, QComboBox:disabled { color: #8291a2; background: #111923; border-color: #263442; }
QComboBox { min-height: 20px; }
QComboBox[compact="true"] { padding: 5px 10px; min-height: 20px; }
QComboBox::drop-down { border: none; width: 28px; }
QComboBox QAbstractItemView {
  background: #14202c; border: 1px solid #344657; color: #e7eef5; outline: 0;
  selection-background-color: #2b435a; selection-color: #ffffff; padding: 4px;
}
QComboBox QAbstractItemView::item {
  min-height: 26px; padding: 2px 8px; border-radius: 5px;
  background: transparent; color: #e7eef5;
}
QComboBox QAbstractItemView::item:hover,
QComboBox QAbstractItemView::item:selected { background: #2b435a; color: #ffffff; }

/* Tables — including explicit selected text color to avoid black-on-blue rows */
QTableWidget {
  background: #121c27; alternate-background-color: #15202b;
  border: none; gridline-color: transparent; color: #edf2f7;
  selection-background-color: #28435b; selection-color: #ffffff;
}
QTableWidget::item { padding: 7px 6px 7px 12px; border-bottom: 1px solid #202e3c; color: #e7eef5; }
QTableWidget::item:hover { background: #1b2b39; color: #ffffff; }
QTableWidget::item:selected { background: #28435b; color: #ffffff; }
QTableWidget::item:selected:active { background: #28435b; color: #ffffff; }
QTableWidget::item:selected:!active { background: #22394e; color: #ffffff; }
QHeaderView { background: #121c27; }
QHeaderView::section {
  background: #172330; color: #a5b2c0; border: none;
  border-bottom: 1px solid #344657; padding: 10px 6px 10px 12px;
  font-size: 11px; font-weight: 700;
}
QTableCornerButton::section { background: #172330; border: none; }

/* Scrolling */
QScrollArea { background: #0b1118; border: none; }
QScrollArea > QWidget > QWidget { background: #0b1118; }
QScrollBar:vertical { background: transparent; width: 9px; margin: 2px; }
QScrollBar::handle:vertical { background: #35485b; border-radius: 4px; min-height: 34px; }
QScrollBar::handle:vertical:hover { background: #50677d; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar:horizontal { background: transparent; height: 9px; }
QScrollBar::handle:horizontal { background: #35485b; border-radius: 4px; min-width: 34px; }

/* Tabs and output */
QTabBar::tab {
  background: transparent; color: #a7b4c3; padding: 9px 16px;
  border: none; border-bottom: 2px solid transparent; font-size: 13px; font-weight: 650;
}
QTabBar::tab:hover { color: #f1f5f9; }
QTabBar::tab:selected { color: #ff9638; border-bottom: 2px solid #f48120; }
QTabWidget::pane { border: none; background: #0b1118; top: -1px; }
QTabWidget::tab-bar { left: 0px; }
QTextEdit, QPlainTextEdit {
  background: #0c141d; border: 1px solid #263543; border-radius: 9px;
  color: #cbd7e3; font-family: "Cascadia Mono", "Consolas", monospace;
  font-size: 12px; padding: 10px; selection-background-color: #314760;
  selection-color: #ffffff;
}
QToolTip { background: #182532; color: #f1f5f9; border: 1px solid #43586b; padding: 5px 8px; border-radius: 6px; }
"""


def _pen(color: str, w: float = 1.7) -> QPen:
    p = QPen(QColor(color))
    p.setWidthF(w)
    p.setCapStyle(Qt.RoundCap)
    p.setJoinStyle(Qt.RoundJoin)
    return p


def paint_icon(p: QPainter, kind: str, r: QRectF, color: str = "#8b98ae", w: float = 1.7):
    """Рисует векторную иконку в прямоугольнике r."""
    p.save()
    p.setPen(_pen(color, w))
    p.setBrush(Qt.NoBrush)
    x, y, s = r.x(), r.y(), min(r.width(), r.height())

    def P(a, b):
        return QPointF(x + a * s, y + b * s)

    if kind == "home":
        path = QPainterPath(P(0.10, 0.52))
        path.lineTo(P(0.50, 0.16))
        path.lineTo(P(0.90, 0.52))
        p.drawPath(path)
        p.drawPolyline([P(0.22, 0.48), P(0.22, 0.86), P(0.78, 0.86), P(0.78, 0.48)])
    elif kind == "layers":
        for dy, closed in ((0.0, True), (0.22, False), (0.42, False)):
            path = QPainterPath(P(0.50, 0.10 + dy))
            path.lineTo(P(0.90, 0.30 + dy))
            path.lineTo(P(0.50, 0.50 + dy))
            path.lineTo(P(0.10, 0.30 + dy))
            if closed:
                path.closeSubpath()
            p.drawPath(path)
    elif kind == "list":
        for yy in (0.26, 0.5, 0.74):
            p.drawLine(P(0.34, yy), P(0.92, yy))
            p.setBrush(QColor(color))
            p.drawEllipse(P(0.10, yy - 0.055), 0.055 * s, 0.055 * s)
            p.setBrush(Qt.NoBrush)
    elif kind == "server":
        p.drawRoundedRect(QRectF(P(0.10, 0.14), P(0.90, 0.44)), 2, 2)
        p.drawRoundedRect(QRectF(P(0.10, 0.56), P(0.90, 0.86)), 2, 2)
        p.setBrush(QColor(color))
        p.drawEllipse(P(0.17, 0.24), 0.05 * s, 0.05 * s)
        p.drawEllipse(P(0.17, 0.66), 0.05 * s, 0.05 * s)
        p.setBrush(Qt.NoBrush)
    elif kind == "activity":
        p.drawPolyline([P(0.06, 0.55), P(0.28, 0.55), P(0.40, 0.18),
                        P(0.60, 0.86), P(0.72, 0.55), P(0.94, 0.55)])
    elif kind == "user":
        p.drawEllipse(P(0.32, 0.10), 0.17 * s, 0.17 * s)
        path = QPainterPath(P(0.14, 0.92))
        path.arcTo(QRectF(P(0.14, 0.50), P(0.86, 1.10)), 0, 180)
        p.drawPath(path)
    elif kind == "gear":
        p.drawEllipse(P(0.36, 0.36), 0.14 * s, 0.14 * s)
        for i in range(8):
            ang = math.radians(i * 45)
            r1, r2 = 0.30, 0.44
            p.drawLine(QPointF(x + s * (0.5 + r1 * math.cos(ang)), y + s * (0.5 + r1 * math.sin(ang))),
                       QPointF(x + s * (0.5 + r2 * math.cos(ang)), y + s * (0.5 + r2 * math.sin(ang))))
    elif kind == "shield":
        path = QPainterPath(P(0.50, 0.08))
        path.lineTo(P(0.88, 0.26))
        path.lineTo(P(0.88, 0.55))
        path.quadTo(P(0.86, 0.84), P(0.50, 0.94))
        path.quadTo(P(0.14, 0.84), P(0.12, 0.55))
        path.lineTo(P(0.12, 0.26))
        path.closeSubpath()
        p.drawPath(path)
        p.drawPolyline([P(0.33, 0.49), P(0.45, 0.62), P(0.69, 0.37)])
    elif kind == "cloud":
        path = QPainterPath(P(0.30, 0.74))
        path.cubicTo(P(0.06, 0.74), P(0.04, 0.44), P(0.26, 0.40))
        path.cubicTo(P(0.30, 0.16), P(0.66, 0.12), P(0.72, 0.38))
        path.cubicTo(P(0.94, 0.38), P(0.96, 0.74), P(0.72, 0.74))
        path.closeSubpath()
        p.drawPath(path)
    elif kind == "wifi":
        for rr, start, span in ((0.94, 45, 90), (0.66, 45, 90)):
            path = QPainterPath()
            rect = QRectF(P(0.5 - rr / 2, 0.5 - rr / 2), P(0.5 + rr / 2, 0.5 + rr / 2))
            path.arcMoveTo(rect, start)
            path.arcTo(rect, start, span)
            p.drawPath(path)
        p.setBrush(QColor(color))
        p.drawEllipse(P(0.44, 0.72), 0.06 * s, 0.06 * s)
        p.setBrush(Qt.NoBrush)
    elif kind == "bolt":
        path = QPainterPath(P(0.56, 0.06))
        path.lineTo(P(0.22, 0.56))
        path.lineTo(P(0.46, 0.56))
        path.lineTo(P(0.42, 0.94))
        path.lineTo(P(0.78, 0.42))
        path.lineTo(P(0.53, 0.42))
        path.closeSubpath()
        p.setBrush(QColor(color))
        p.drawPath(path)
    elif kind == "refresh":
        path = QPainterPath()
        path.arcMoveTo(QRectF(P(0.14, 0.14), P(0.86, 0.86)), 40)
        path.arcTo(QRectF(P(0.14, 0.14), P(0.86, 0.86)), 40, 280)
        p.drawPath(path)
        p.drawPolyline([P(0.72, 0.06), P(0.86, 0.20), P(0.68, 0.24)])
    elif kind == "plus":
        p.drawLine(P(0.5, 0.18), P(0.5, 0.82))
        p.drawLine(P(0.18, 0.5), P(0.82, 0.5))
    elif kind == "chevron":
        p.drawPolyline([P(0.34, 0.24), P(0.62, 0.5), P(0.34, 0.76)])
    elif kind == "chevron_down":
        p.drawPolyline([P(0.24, 0.36), P(0.5, 0.62), P(0.76, 0.36)])
    elif kind == "check":
        p.drawPolyline([P(0.20, 0.53), P(0.42, 0.74), P(0.80, 0.28)])
    elif kind == "clock":
        p.drawEllipse(P(0.12, 0.12), 0.38 * s, 0.38 * s)
        p.drawPolyline([P(0.50, 0.30), P(0.50, 0.52), P(0.66, 0.62)])
    elif kind == "copy":
        p.drawRoundedRect(QRectF(P(0.16, 0.16), P(0.66, 0.66)), 2, 2)
        p.drawPolyline([P(0.34, 0.66), P(0.34, 0.84), P(0.84, 0.84), P(0.84, 0.34), P(0.66, 0.34)])
    elif kind == "eye":
        path = QPainterPath(P(0.08, 0.50))
        path.cubicTo(P(0.30, 0.16), P(0.70, 0.16), P(0.92, 0.50))
        path.cubicTo(P(0.70, 0.84), P(0.30, 0.84), P(0.08, 0.50))
        p.drawPath(path)
        p.drawEllipse(P(0.40, 0.40), 0.10 * s, 0.10 * s)
    elif kind == "external":
        p.drawPolyline([P(0.56, 0.14), P(0.86, 0.14), P(0.86, 0.44)])
        p.drawLine(P(0.86, 0.14), P(0.50, 0.50))
        path = QPainterPath(P(0.72, 0.60))
        path.lineTo(P(0.72, 0.86))
        path.lineTo(P(0.14, 0.86))
        path.lineTo(P(0.14, 0.28))
        path.lineTo(P(0.40, 0.28))
        p.drawPath(path)
    elif kind == "dots":
        p.setBrush(QColor(color))
        for yy in (0.24, 0.5, 0.76):
            p.drawEllipse(P(0.44, yy - 0.06), 0.06 * s, 0.06 * s)
        p.setBrush(Qt.NoBrush)
    elif kind == "settings_slider":
        for yy, xx in ((0.28, 0.62), (0.72, 0.38)):
            p.drawLine(P(0.10, yy), P(0.90, yy))
            p.setBrush(QColor("#0a101b"))
            p.drawEllipse(P(xx - 0.08, yy - 0.10), 0.08 * s, 0.08 * s)
            p.setBrush(Qt.NoBrush)
    p.restore()


class Icon(QWidget):
    """Простой виджет-иконка."""

    def __init__(self, kind: str, color: str = "#8b98ae", size: int = 18, width: float = 1.7, parent=None):
        super().__init__(parent)
        self.kind = kind
        self.color = color
        self._lw = width
        self.setFixedSize(size, size)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, True)

    def set_color(self, color: str):
        self.color = color
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        paint_icon(p, self.kind, QRectF(0, 0, self.width(), self.height()), self.color, self._lw)

    def pixmap(self) -> QPixmap:
        pm = QPixmap(self.width(), self.height())
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing, True)
        paint_icon(p, self.kind, QRectF(0, 0, self.width(), self.height()), self.color, self._lw)
        p.end()
        return pm

    def as_icon(self) -> QIcon:
        return QIcon(self.pixmap())


def build_qss() -> str:
    """QSS + стрелка комбобокса (рисуется кодом, файл кладётся во временную папку)."""
    import tempfile
    from pathlib import Path
    try:
        pm = QPixmap(24, 24)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing, True)
        paint_icon(p, "chevron_down", QRectF(0, 0, 24, 24), "#a7b4c3", 2.2)
        p.end()
        path = Path(tempfile.gettempdir()) / "cf_dns_arrow_down.png"
        pm.save(str(path), "PNG")
        arrow = ("QComboBox::down-arrow { image: url(%s); width: 12px; height: 12px; }\n"
                 % path.as_posix())
    except Exception:
        arrow = ""
    return QSS + arrow
