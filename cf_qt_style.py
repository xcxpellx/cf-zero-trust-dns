#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Стиль PySide6-приложения: палитра, QSS и векторные иконки."""

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QWidget

C = {
    "bg": "#0a0e18",
    "bg2": "#0c1120",
    "sidebar": "#080c15",
    "panel": "#121a29",
    "panel2": "#0f1624",
    "line": "#1e2739",
    "line2": "#18202f",
    "text": "#e9eef8",
    "muted": "#8b97ad",
    "dim": "#5d6a80",
    "orange": "#ff7a1a",
    "orange2": "#ff9838",
    "green": "#22c55e",
    "green_soft": "#4ade80",
    "blue": "#3b82f6",
    "indigo": "#6366f1",
    "violet": "#8b5cf6",
    "red": "#ef5350",
    "row": "#0f1725",
    "input": "#0b1220",
}

GROUP_COLORS = ["#8b5cf6", "#6366f1", "#22c55e", "#f59e0b", "#0ea5e9",
                "#ec4899", "#14b8a6", "#a3e635", "#f97316"]


QSS = """
* { outline: none; }
QWidget { color: #e9eef8; font-family: "Segoe UI"; font-size: 13px; }
QMainWindow, #root { background: #0a0e18; }

#sidebar { background: #080c15; border-right: 1px solid #1e2739; }
#brandTitle { font-size: 19px; font-weight: 700; color: #ffffff; }
#brandSub { font-size: 11px; color: #8b97ad; }

QPushButton#nav {
  text-align: left; padding: 11px 14px; border: none; border-radius: 10px;
  color: #93a0b6; font-size: 14px; background: transparent;
}
QPushButton#nav:hover { background: #101828; color: #d6dfee; }
QPushButton#nav:checked {
  background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
              stop:0 #2a1d0d, stop:0.5 #141b29, stop:1 #0f1624);
  color: #ffffff;
}
QPushButton#nav:checked { border-left: 3px solid #ff7a1a; padding-left: 11px; }

#navFoot { background: #0c1220; border: 1px solid #1b2434; border-radius: 11px; }
#footTitle { font-size: 12px; color: #c7d2e0; }
#footVer { font-size: 11px; color: #5d6a80; }

#pageTitle { font-size: 27px; font-weight: 700; color: #ffffff; }
#pageSub { font-size: 13px; color: #8b97ad; }

#pill { border-radius: 13px; padding: 6px 14px; font-size: 12px; font-weight: 600; }
#pill[ok="true"] { background: #0e2a1b; color: #4ade80; border: 1px solid #1c4a2c; }
#pill[ok="false"] { background: #2a1113; color: #fca5a5; border: 1px solid #5b1d1d; }
#pill[ok="none"] { background: #101828; color: #8b97ad; border: 1px solid #1e2739; }

QPushButton#primary {
  background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #ff9838, stop:1 #f2701a);
  color: #1d1206; border: none; border-radius: 10px; padding: 10px 20px;
  font-size: 13px; font-weight: 700;
}
QPushButton#primary:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #ffa94f, stop:1 #ff7f2a); }
QPushButton#primary:disabled { background: #3a2a17; color: #8a7460; }

QPushButton#secondary {
  background: #141c2b; border: 1px solid #202a3c; border-radius: 10px;
  padding: 9px 16px; color: #c9d4e4; font-size: 13px; font-weight: 600;
}
QPushButton#secondary:hover { background: #182234; border-color: #2b3648; }

QPushButton#link { background: transparent; border: none; color: #7aa2ff; font-size: 12px; font-weight: 600; }
QPushButton#link:hover { color: #a8c2ff; }
QPushButton#danger { background: #1e1013; border: 1px solid #4a2020; border-radius: 10px;
                     padding: 9px 16px; color: #fca5a5; font-size: 13px; font-weight: 600; }
QPushButton#danger:hover { background: #2a1417; }

QFrame#card { background: #121a29; border: 1px solid #1e2739; border-radius: 14px; }
QFrame#cardAlt { background: #0f1624; border: 1px solid #1a2233; border-radius: 14px; }
QFrame#cardStat { border: 1px solid #1e2739; border-radius: 14px; }
QFrame#inner { background: #0e1522; border: 1px solid #1a2233; border-radius: 10px; }
QFrame#hline { background: #1a2233; max-height: 1px; border: none; }

#cardTitle { font-size: 15px; font-weight: 700; color: #ffffff; }
#cardMeta { font-size: 12px; color: #8b97ad; }
#statLabel { font-size: 12px; color: #8b97ad; }
#statValue { font-size: 21px; font-weight: 700; color: #ffffff; }
#statValueOk { font-size: 21px; font-weight: 700; color: #34d399; }
#mono { font-family: "Cascadia Mono", "Consolas", monospace; font-size: 12px; color: #bccbe0; }
#muted { color: #8b97ad; font-size: 12px; }
#dim { color: #5d6a80; font-size: 11px; }
#ok { color: #4ade80; font-weight: 600; }
#bad { color: #f87171; font-weight: 600; }
#warn { color: #fbbf24; font-weight: 600; }
#bigOk { color: #34d399; font-size: 19px; font-weight: 700; }

QLineEdit, QComboBox {
  background: #0b1220; border: 1px solid #1c2536; border-radius: 9px;
  padding: 8px 11px; color: #dbe6f5; font-size: 13px; selection-background-color: #23405f;
}
QLineEdit:focus, QComboBox:focus { border-color: #35557d; }
QLineEdit[readOnly="true"] { color: #a9bdd8; }
QComboBox::drop-down { border: none; width: 22px; }
QComboBox QAbstractItemView {
  background: #0f1726; border: 1px solid #223048; color: #dbe6f5;
  selection-background-color: #1b2b42; padding: 4px;
}

QTableWidget { background: transparent; border: none; gridline-color: transparent; }
QTableWidget::item { padding: 6px 4px; border-bottom: 1px solid #161e2c; }
QTableWidget::item:selected { background: #142033; }
QHeaderView { background: transparent; }
QHeaderView::section {
  background: #121a29; color: #5d6a80; border: none; border-bottom: 1px solid #1a2233;
  padding: 8px 4px; font-size: 11px; font-weight: 600;
}
QTableCornerButton::section { background: #121a29; border: none; }
QComboBox::down-arrow {
  image: none; width: 0; height: 0; margin-right: 9px;
  border-left: 4px solid transparent; border-right: 4px solid transparent;
  border-top: 5px solid #8b97ad;
}

QScrollArea { background: transparent; border: none; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #263145; border-radius: 5px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: #33405a; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QScrollBar:horizontal { background: transparent; height: 10px; }
QScrollBar::handle:horizontal { background: #263145; border-radius: 5px; }

QTabBar::tab {
  background: transparent; color: #8b97ad; padding: 8px 16px; border: none;
  border-bottom: 2px solid transparent; font-size: 13px; font-weight: 600;
}
QTabBar::tab:selected { color: #ff9838; border-bottom: 2px solid #ff7a1a; }
QTabWidget::pane { border: none; }

QTextEdit, QPlainTextEdit {
  background: #080e18; border: 1px solid #18202f; border-radius: 10px;
  color: #a9bdd8; font-family: "Cascadia Mono", "Consolas", monospace; font-size: 12px;
  padding: 8px;
}
QToolTip { background: #141c2b; color: #dbe6f5; border: 1px solid #223048; padding: 4px; }
"""


def _pen(color: str, w: float = 1.7) -> QPen:
    p = QPen(QColor(color))
    p.setWidthF(w)
    p.setCapStyle(Qt.RoundCap)
    p.setJoinStyle(Qt.RoundJoin)
    return p


def paint_icon(p: QPainter, kind: str, r: QRectF, color: str = "#93a0b6", w: float = 1.7):
    """Рисует иконку в прямоугольнике r."""
    p.save()
    p.setPen(_pen(color, w))
    p.setBrush(Qt.NoBrush)
    x, y, s = r.x(), r.y(), min(r.width(), r.height())

    def X(v):
        return QPointF(x + v * s, y + 0 * s)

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
        import math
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
            p.setBrush(QColor("#0b1220"))
            p.drawEllipse(P(xx - 0.08, yy - 0.10), 0.08 * s, 0.08 * s)
            p.setBrush(Qt.NoBrush)
    p.restore()


class Icon(QWidget):
    """Простой виджет-иконка."""

    def __init__(self, kind: str, color: str = "#93a0b6", size: int = 18, width: float = 1.7, parent=None):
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
