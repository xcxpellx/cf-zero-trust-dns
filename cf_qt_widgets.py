#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Переиспользуемые виджеты PySide6-приложения."""

import contextlib
import io
import threading
import traceback

from PySide6.QtCore import (QEasingCurve, QObject, QPointF, QPropertyAnimation, QRectF,
                            QSize, Qt, Property, Signal)
from PySide6.QtGui import (QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen,
                           QPolygonF)
from PySide6.QtWidgets import (QAbstractButton, QFrame, QHBoxLayout, QLabel, QSizePolicy,
                               QVBoxLayout, QWidget)

from cf_qt_style import C, Icon, paint_icon


# ----------------------------------------------------------------------------
# Тумблер
# ----------------------------------------------------------------------------
class Toggle(QAbstractButton):
    def __init__(self, checked: bool = False, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setChecked(bool(checked))
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(42, 24)
        self._pos = 1.0 if checked else 0.0
        self._anim = QPropertyAnimation(self, b"knob", self)
        self._anim.setDuration(140)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self.toggled.connect(self._animate)

    def _animate(self, on):
        self._anim.stop()
        self._anim.setStartValue(self._pos)
        self._anim.setEndValue(1.0 if on else 0.0)
        self._anim.start()

    def get_knob(self):
        return self._pos

    def set_knob(self, v):
        self._pos = float(v)
        self.update()

    knob = Property(float, get_knob, set_knob)

    def sizeHint(self) -> QSize:
        return QSize(42, 24)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        r = h / 2
        track_on = QColor(C["green"])
        track_off = QColor("#2a3446")
        track = QColor(
            int(track_off.red() + (track_on.red() - track_off.red()) * self._pos),
            int(track_off.green() + (track_on.green() - track_off.green()) * self._pos),
            int(track_off.blue() + (track_on.blue() - track_off.blue()) * self._pos),
        )
        p.setPen(Qt.NoPen)
        p.setBrush(track)
        p.drawRoundedRect(QRectF(0, 0, w, h), r, r)
        knob_r = r - 3
        cx = (r + 2) + self._pos * (w - 2 * r - 4)
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QPointF(cx + knob_r, h / 2), knob_r, knob_r)


# ----------------------------------------------------------------------------
# Мини-графики
# ----------------------------------------------------------------------------
class Sparkline(QWidget):
    def __init__(self, data=None, color: str = "#a855f7", fill: bool = True, parent=None):
        super().__init__(parent)
        self.data = list(data or [12, 18, 14, 26, 22, 34, 28, 40, 33, 46, 38, 52])
        self.color = color
        self.fill = fill
        self.setMinimumHeight(46)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_data(self, data):
        self.data = list(data or [])
        self.update()

    def paintEvent(self, _e):
        if len(self.data) < 2:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        pad = 3
        lo, hi = min(self.data), max(self.data)
        span = (hi - lo) or 1
        pts = []
        for i, v in enumerate(self.data):
            x = pad + (w - 2 * pad) * i / (len(self.data) - 1)
            y = h - pad - (h - 2 * pad) * (v - lo) / span
            pts.append(QPointF(x, y))
        path = QPainterPath(pts[0])
        for pt in pts[1:]:
            path.lineTo(pt)
        if self.fill:
            area = QPainterPath(path)
            area.lineTo(QPointF(pts[-1].x(), h))
            area.lineTo(QPointF(pts[0].x(), h))
            area.closeSubpath()
            grad = QLinearGradient(0, 0, 0, h)
            c1 = QColor(self.color)
            c1.setAlpha(70)
            c2 = QColor(self.color)
            c2.setAlpha(0)
            grad.setColorAt(0, c1)
            grad.setColorAt(1, c2)
            p.fillPath(area, QBrush(grad))
        pen = QPen(QColor(self.color))
        pen.setWidthF(1.8)
        pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen)
        p.drawPath(path)


class Equalizer(QWidget):
    """Небольшой «эквалайзер» из зелёных столбиков (декор карточки задержки)."""

    def __init__(self, bars=None, color: str = "#22c55e", parent=None):
        super().__init__(parent)
        self.bars = bars or [8, 12, 18, 10, 22, 14, 26, 12, 20, 16, 24, 11, 19, 13]
        self.color = color
        self.setMinimumHeight(26)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        n = len(self.bars)
        gap = 3
        bw = max(2.0, (w - gap * (n - 1)) / n)
        col = QColor(self.color)
        for i, v in enumerate(self.bars):
            bh = h * v / max(self.bars)
            col.setAlpha(150 + int(90 * v / max(self.bars)))
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            x = i * (bw + gap)
            p.drawRoundedRect(QRectF(x, h - bh, bw, bh), 1.2, 1.2)


class ProgressLine(QWidget):
    def __init__(self, value: float = 0.14, color: str = "#8b5cf6", parent=None):
        super().__init__(parent)
        self.value = value
        self.color = color
        self.setFixedHeight(6)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#22304a"))
        p.drawRoundedRect(QRectF(0, 0, w, h), h / 2, h / 2)
        p.setBrush(QColor(self.color))
        p.drawRoundedRect(QRectF(0, 0, max(h, w * min(1.0, self.value)), h), h / 2, h / 2)


# ----------------------------------------------------------------------------
# Карточка-статистика с декором
# ----------------------------------------------------------------------------
class StatCard(QFrame):
    def __init__(self, icon: str, tint: str, label: str, value: str, value_ok: bool = False,
                 art: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("cardStat")
        self._tint = tint
        self._art = art
        self._art_value = 0.14
        self.setMinimumHeight(104)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(14)

        chip = QFrame()
        chip.setFixedSize(48, 48)
        chip.setStyleSheet(
            f"background: {self._tint_soft(tint)}; border-radius: 12px;")
        cl = QVBoxLayout(chip)
        cl.setContentsMargins(0, 0, 0, 0)
        ic = Icon(icon, tint, 24, 1.7)
        cl.addWidget(ic, 0, Qt.AlignCenter)
        lay.addWidget(chip, 0, Qt.AlignTop)

        box = QVBoxLayout()
        box.setContentsMargins(0, 2, 0, 0)
        box.setSpacing(4)
        self.lbl = QLabel(label)
        self.lbl.setObjectName("statLabel")
        self.val = QLabel(value)
        self.val.setObjectName("statValueOk" if value_ok else "statValue")
        box.addWidget(self.lbl)
        box.addWidget(self.val)
        box.addStretch(1)
        lay.addLayout(box, 1)

    @staticmethod
    def _tint_soft(tint: str) -> str:
        mapping = {"#22c55e": "#0f2a1c", "#3b82f6": "#101f36",
                   "#6366f1": "#141a35", "#8b5cf6": "#1c1430"}
        return mapping.get(tint, "#141c2b")

    def set_value(self, text: str, ok: bool = None):
        self.val.setText(text)
        if ok is not None:
            self.val.setObjectName("statValueOk" if ok else "statValue")
            self.val.style().unpolish(self.val)
            self.val.style().polish(self.val)

    def set_progress(self, value: float):
        self._art_value = value
        self.update()

    def paintEvent(self, e):
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = self.width(), self.height()
        r = QRectF(1.5, 1.5, w - 3, h - 3)

        if self._art == "spark":
            path = QPainterPath(QPointF(w * 0.55, h * 0.78))
            for i, (dx, dy) in enumerate(((0.60, 0.72), (0.66, 0.76), (0.72, 0.62),
                                          (0.78, 0.66), (0.84, 0.50), (0.90, 0.56), (0.96, 0.40))):
                path.lineTo(QPointF(w * dx, h * dy))
            pen = QPen(QColor(34, 197, 94, 90))
            pen.setWidthF(2)
            p.setPen(pen)
            p.drawPath(path)
        elif self._art == "people":
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(59, 130, 246, 34))
            for cx, cy, rr in ((0.72, 0.62, 13), (0.83, 0.70, 11), (0.62, 0.72, 10)):
                p.drawEllipse(QPointF(w * cx, h * cy), rr, rr)
                p.drawRoundedRect(QRectF(w * cx - rr * 1.5, h * cy + rr * 0.6, rr * 3, rr * 2.2), 5, 5)
        elif self._art == "bars":
            p.setPen(Qt.NoPen)
            for i, v in enumerate((0.30, 0.48, 0.36, 0.62, 0.44, 0.78)):
                hh = h * v * 0.7
                p.setBrush(QColor(99, 102, 241, 60 + i * 8))
                p.drawRoundedRect(QRectF(w * (0.66 + i * 0.05), h - 18 - hh * 0.4, 7, hh * 0.4), 2, 2)
        elif self._art == "progress":
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#1f2b42"))
            p.drawRoundedRect(QRectF(w * 0.55, h - 22, w * 0.38, 5), 2.5, 2.5)
            p.setBrush(QColor(self._tint))
            p.drawRoundedRect(QRectF(w * 0.55, h - 22, w * 0.38 * self._art_value, 5), 2.5, 2.5)


# ----------------------------------------------------------------------------
# Карточка с заголовком
# ----------------------------------------------------------------------------
class Card(QFrame):
    def __init__(self, title: str = "", icon: str = "", meta: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Maximum)
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(18, 16, 18, 16)
        self.root.setSpacing(12)
        self.head = None
        self.meta_lbl = None
        if title:
            self.head = QHBoxLayout()
            self.head.setSpacing(10)
            if icon:
                self.head.addWidget(Icon(icon, "#8b97ad", 19))
            lbl = QLabel(title)
            lbl.setObjectName("cardTitle")
            self.head.addWidget(lbl)
            self.head.addStretch(1)
            self.meta_lbl = QLabel(meta)
            self.meta_lbl.setObjectName("cardMeta")
            self.head.addWidget(self.meta_lbl)
            self.root.addLayout(self.head)

    def body(self) -> QVBoxLayout:
        return self.root

    def set_meta(self, text: str):
        if self.meta_lbl:
            self.meta_lbl.setText(text)


# ----------------------------------------------------------------------------
# Фоновые задачи
# ----------------------------------------------------------------------------
class TaskSignals(QObject):
    done = Signal(object)
    failed = Signal(str)
    log = Signal(str)


class Task(QObject):
    """Запускает функцию в отдельном потоке и отдаёт результат в GUI-поток."""

    def __init__(self, fn, on_done=None, on_error=None, log_sink=None, parent=None):
        super().__init__(parent)
        self.fn = fn
        self.on_done = on_done
        self.on_error = on_error
        self.log = log_sink
        self.signals = TaskSignals()
        self.signals.done.connect(self._done)
        self.signals.failed.connect(self._failed)
        if log_sink:
            self.signals.log.connect(log_sink)

    def start(self):
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                result = self.fn()
        except Exception as exc:  # noqa: BLE001
            text = buf.getvalue().strip()
            if text and self.log:
                self.signals.log.emit(text)
            self.signals.failed.emit(str(exc) or traceback.format_exc().splitlines()[-1])
            return
        text = buf.getvalue().strip()
        if text and self.log:
            self.signals.log.emit(text)
        self.signals.done.emit(result)

    def _done(self, result):
        if self.on_done:
            self.on_done(result)

    def _failed(self, message):
        if self.on_error:
            self.on_error(message)


def copy_text(widget: QWidget, text: str):
    from PySide6.QtGui import QGuiApplication
    QGuiApplication.clipboard().setText(text or "")
