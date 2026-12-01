#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Стиль PySide6-приложения: единая палитра, QSS и векторные иконки."""

import math
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QWidget

C = {
    "bg": "#0a0f18",
    "bg2": "#0d131f",
    "sidebar": "#070b12",
    "panel": "#101826",
    "panel2": "#0d1420",
    "line": "#1d283b",
    "line2": "#162030",
    "text": "#e9eef8",
    "muted": "#8b98ae",
    "dim": "#5b687e",
    "orange": "#f6821f",
    "orange2": "#ff9636",
    "green": "#22c55e",
    "green_soft": "#34d399",
    "blue": "#3b82f6",
    "indigo": "#6366f1",
    "violet": "#8b5cf6",
    "red": "#f87171",
    "amber": "#fbbf24",
    "row": "#0f1724",
    "input": "#0a101b",
}

GROUP_COLORS = [
    "#8b5cf6", "#6366f1", "#22c55e", "#f59e0b", "#0ea5e9",
    "#ec4899", "#14b8a6", "#a3e635", "#f97316",
]


QSS = """
* { outline: none; }
QWidget { color: #e9eef8; font-family: "Segoe UI", "Inter", sans-serif; font-size: 13px; }
QMainWindow, #root { background: #0a0f18; }

#sidebar { background: #070b12; border-right: 1px solid #1b2434; }
#brandTitle { font-size: 18px; font-weight: 700; color: #ffffff; letter-spacing: 0.2px; }
#brandSub { font-size: 11px; color: #8b98ae; }

QPushButton#nav {
  text-align: left; padding: 10px 14px; border: none; border-radius: 10px;
  color: #8b98ae; font-size: 13.5px; font-weight: 500; background: transparent;
}
QPushButton#nav:hover { background: #0f1724; color: #dbe6f5; }
QPushButton#nav:checked {
  background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
              stop:0 rgba(246, 130, 31, 0.20), stop:0.65 #131c2b, stop:1 #101826);
  color: #ffffff; font-weight: 600;
  border-left: 3px solid #f6821f; padding-left: 11px;
}

#navFoot { background: #0b111c; border: 1px solid #1a2333; border-radius: 12px; }
#footTitle { font-size: 12px; font-weight: 600; color: #cbd5e6; }
#footVer { font-size: 11px; color: #5b687e; }

#pageTitle { font-size: 25px; font-weight: 700; color: #ffffff; letter-spacing: -0.2px; }
#pageSub { font-size: 13px; color: #8b98ae; }

#pill { border-radius: 13px; padding: 6px 14px; font-size: 12px; font-weight: 600; }
#pill[ok="true"] { background: #0d2418; color: #34d399; border: 1px solid #1b4730; }
#pill[ok="false"] { background: #261013; color: #fca5a5; border: 1px solid #521d22; }
#pill[ok="none"] { background: #101826; color: #8b98ae; border: 1px solid #1d283b; }

QPushButton#primary {
  background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #ff9636, stop:1 #f6821f);
  color: #1c1106; border: none; border-radius: 10px; padding: 9px 18px;
  font-size: 13px; font-weight: 700;
}
QPushButton#primary:hover {
  background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #ffa64d, stop:1 #ff8c29);
}
QPushButton#primary:disabled { background: #332415; color: #7e6b58; }

QPushButton#secondary {
  background: #131c2b; border: 1px solid #202d42; border-radius: 10px;
  padding: 8px 15px; color: #cbd5e6; font-size: 13px; font-weight: 600;
}
QPushButton#secondary:hover { background: #182336; border-color: #2c3c56; color: #ffffff; }

QPushButton#link { background: transparent; border: none; color: #7aa2ff; font-size: 12px; font-weight: 600; }
QPushButton#link:hover { color: #a8c2ff; }
QPushButton#danger {
  background: #1f1014; border: 1px solid #4a1e24; border-radius: 10px;
  padding: 8px 15px; color: #fca5a5; font-size: 13px; font-weight: 600;
}
QPushButton#danger:hover { background: #2b1419; border-color: #662730; }

QFrame#card { background: #101826; border: 1px solid #1d283b; border-radius: 14px; }
QFrame#cardAlt { background: #0d1420; border: 1px solid #192334; border-radius: 14px; }
QFrame#cardStat { background: #101826; border: 1px solid #1d283b; border-radius: 14px; }
QFrame#inner { background: #0b111c; border: 1px solid #192334; border-radius: 10px; }
QFrame#hline { background: #192334; max-height: 1px; border: none; }

#cardTitle { font-size: 15px; font-weight: 700; color: #ffffff; }
#cardMeta { font-size: 12px; color: #8b98ae; }
#statLabel { font-size: 12px; color: #8b98ae; font-weight: 500; }
#statValue { font-size: 20px; font-weight: 700; color: #ffffff; }
#statValueOk { font-size: 20px; font-weight: 700; color: #34d399; }
#mono { font-family: "Cascadia Mono", "Consolas", monospace; font-size: 12px; color: #bccbe0; }
#muted { color: #8b98ae; font-size: 12px; }
#dim { color: #5b687e; font-size: 11px; }
#ok { color: #34d399; font-weight: 600; }
#bad { color: #f87171; font-weight: 600; }
#warn { color: #fbbf24; font-weight: 600; }
#bigOk { color: #34d399; font-size: 18px; font-weight: 700; }

QLineEdit, QComboBox {
  background: #0a101b; border: 1px solid #1d283b; border-radius: 9px;
  padding: 8px 11px; color: #dbe6f5; font-size: 13px; selection-background-color: #243b59;
}
QLineEdit:focus, QComboBox:focus { border-color: #f6821f; }
QLineEdit[readOnly="true"] { color: #b5c6de; background: #0c1320; }
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView {
  background: #101826; border: 1px solid #24334a; color: #dbe6f5;
  selection-background-color: #1b2940; padding: 4px;
}

QTableWidget { background: transparent; border: none; gridline-color: transparent; }
QTableWidget::item { padding: 6px 4px; border-bottom: 1px solid #162030; }
QTableWidget::item:selected { background: #152134; }
QHeaderView { background: transparent; }
QHeaderView::section {
  background: #101826; color: #5b687e; border: none; border-bottom: 1px solid #1a2436;
  padding: 8px 4px; font-size: 11px; font-weight: 600; text-transform: uppercase;
}
QTableCornerButton::section { background: #101826; border: none; }
QComboBox::down-arrow {
  image: none; width: 0; height: 0; margin-right: 9px;
  border-left: 4px solid transparent; border-right: 4px solid transparent;
  border-top: 5px solid #8b98ae;
}

QScrollArea { background: transparent; border: none; }
QScrollBar:vertical { background: transparent; width: 8px; margin: 2px; }
QScrollBar::handle:vertical { background: #233046; border-radius: 4px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: #31425e; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar:horizontal { background: transparent; height: 8px; }
QScrollBar::handle:horizontal { background: #233046; border-radius: 4px; }

QTabBar::tab {
  background: transparent; color: #8b98ae; padding: 8px 16px; border: none;
  border-bottom: 2px solid transparent; font-size: 13px; font-weight: 600;
}
QTabBar::tab:hover { color: #dbe6f5; }
QTabBar::tab:selected { color: #ff9636; border-bottom: 2px solid #f6821f; }
QTabWidget::pane { border: none; }

QTextEdit, QPlainTextEdit {
  background: #080d16; border: 1px solid #192334; border-radius: 10px;
  color: #b5c6de; font-family: "Cascadia Mono", "Consolas", monospace; font-size: 12px;
  padding: 10px;
}
QToolTip { background: #131c2b; color: #e9eef8; border: 1px solid #24334a; padding: 5px 8px; border-radius: 6px; }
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
