#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Переиспользуемые виджеты PySide6-приложения."""

import contextlib
import io
import threading
import traceback

from PySide6.QtCore import (QEasingCurve, QObject, QPointF, QPropertyAnimation, QRectF,
                            QSize, Qt, Property, Signal)
from PySide6.QtGui import (QBrush, QColor, QGuiApplication, QLinearGradient, QPainter,
                           QPainterPath, QPen)
from PySide6.QtWidgets import (QAbstractButton, QFrame, QHBoxLayout, QLabel, QSizePolicy,
                               QVBoxLayout, QWidget)

from cf_qt_style import C, Icon


# ----------------------------------------------------------------------------
# Тумблер
# ----------------------------------------------------------------------------
class Toggle(QAbstractButton):
    def __init__(self, checked: bool = False, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setChecked(bool(checked))
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(44, 24)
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
        return QSize(44, 24)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = float(self.width()), float(self.height())
        r = h / 2.0
        track_on = QColor(C["green"])
        track_off = QColor("#263246")
        track = QColor(
            int(track_off.red() + (track_on.red() - track_off.red()) * self._pos),
            int(track_off.green() + (track_on.green() - track_off.green()) * self._pos),
            int(track_off.blue() + (track_on.blue() - track_off.blue()) * self._pos),
        )
        p.setPen(Qt.NoPen)
        p.setBrush(track)
        p.drawRoundedRect(QRectF(0.0, 0.0, w, h), r, r)

        margin = 3.0
        knob_r = r - margin
        min_cx = margin + knob_r
        max_cx = w - margin - knob_r
        cx = min_cx + self._pos * (max_cx - min_cx)
        p.setBrush(QColor("#ffffff"))
        p.drawEllipse(QPointF(cx, h / 2.0), knob_r, knob_r)


# ----------------------------------------------------------------------------
# Мини-графики
# ----------------------------------------------------------------------------
class Sparkline(QWidget):
    def __init__(self, data=None, color: str = "#8b5cf6", fill: bool = True, parent=None):
        super().__init__(parent)
        self.data = list(data or [])
        self.color = color
        self.fill = fill
        self.setMinimumHeight(46)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_data(self, data):
        self.data = list(data or [])
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = float(self.width()), float(self.height())
        # Лёгкая сетка помогает считывать динамику, не перегружая график.
        grid_pen = QPen(QColor("#263747"))
        grid_pen.setWidthF(1.0)
        p.setPen(grid_pen)
        for frac in (0.25, 0.5, 0.75):
            yy = h * frac
            p.drawLine(QPointF(4.0, yy), QPointF(w - 4.0, yy))

        if len(self.data) < 2:
            pen = QPen(QColor("#526274"))
            pen.setWidthF(1.4)
            pen.setStyle(Qt.DashLine)
            p.setPen(pen)
            p.drawLine(QPointF(6.0, h / 2.0), QPointF(w - 6.0, h / 2.0))
            return

        pad = 7.0
        lo, hi = min(self.data), max(self.data)
        span = (hi - lo) or 1.0
        pts = []
        for i, v in enumerate(self.data):
            x = pad + (w - 2.0 * pad) * i / (len(self.data) - 1)
            y = h - pad - (h - 2.0 * pad) * (v - lo) / span
            pts.append(QPointF(x, y))
        path = QPainterPath(pts[0])
        for pt in pts[1:]:
            path.lineTo(pt)
        if self.fill:
            area = QPainterPath(path)
            area.lineTo(QPointF(pts[-1].x(), h))
            area.lineTo(QPointF(pts[0].x(), h))
            area.closeSubpath()
            grad = QLinearGradient(0.0, 0.0, 0.0, h)
            c1 = QColor(self.color)
            c1.setAlpha(65)
            c2 = QColor(self.color)
            c2.setAlpha(0)
            grad.setColorAt(0.0, c1)
            grad.setColorAt(1.0, c2)
            p.fillPath(area, QBrush(grad))
        pen = QPen(QColor(self.color))
        pen.setWidthF(2.0)
        pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen)
        p.drawPath(path)


class Equalizer(QWidget):
    """Индикатор стабильности отклика (полоски задержки)."""

    def __init__(self, bars=None, color: str = "#22c55e", parent=None):
        super().__init__(parent)
        self.bars = list(bars or [])
        self.color = color
        self.setMinimumHeight(24)

    def set_bars(self, bars):
        self.bars = list(bars or [])
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = float(self.width()), float(self.height())
        # No probe history means no network activity data. Draw a quiet baseline
        # instead of decorative bars that could be mistaken for real measurements.
        if not self.bars:
            pen = QPen(QColor("#344657"))
            pen.setWidthF(1.2)
            pen.setStyle(Qt.DashLine)
            p.setPen(pen)
            p.drawLine(QPointF(2.0, h - 4.0), QPointF(w - 2.0, h - 4.0))
            return

        values = self.bars
        n = len(values)
        gap = 4.0
        bw = max(3.0, (w - gap * (n - 1)) / n)
        col = QColor(self.color)
        mx = max(values) or 1
        for i, v in enumerate(values):
            bh = max(4.0, h * v / mx)
            if self.bars:
                col.setAlpha(140 + int(100 * v / mx))
            p.setPen(Qt.NoPen)
            p.setBrush(col)
            x = i * (bw + gap)
            p.drawRoundedRect(QRectF(x, h - bh, bw, bh), 1.5, 1.5)


class ProgressLine(QWidget):
    def __init__(self, value: float = 0.0, color: str = "#8b5cf6", parent=None):
        super().__init__(parent)
        self.value = value
        self.color = color
        self.setFixedHeight(6)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing, True)
        w, h = float(self.width()), float(self.height())
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#1e293d"))
        p.drawRoundedRect(QRectF(0.0, 0.0, w, h), h / 2.0, h / 2.0)
        if self.value > 0:
            p.setBrush(QColor(self.color))
            p.drawRoundedRect(QRectF(0.0, 0.0, max(h, w * min(1.0, self.value)), h), h / 2.0, h / 2.0)


# ----------------------------------------------------------------------------
# Карточка-статистика
# ----------------------------------------------------------------------------
class StatCard(QFrame):
    def __init__(self, icon: str, tint: str, label: str, value: str, value_ok: bool = False,
                 art: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("cardStat")
        self._tint = tint
        self._art = art
        self._art_value = 0.0
        self.setMinimumHeight(104)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 15, 16, 15)
        lay.setSpacing(14)

        chip = QFrame()
        chip.setFixedSize(46, 46)
        chip.setStyleSheet(
            f"background: {self._tint_soft(tint)}; border: 1px solid {self._tint_border(tint)}; border-radius: 12px;"
        )
        cl = QVBoxLayout(chip)
        cl.setContentsMargins(0, 0, 0, 0)
        ic = Icon(icon, tint, 22, 1.8)
        cl.addWidget(ic, 0, Qt.AlignCenter)
        lay.addWidget(chip, 0, Qt.AlignVCenter)

        box = QVBoxLayout()
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(4)
        self.lbl = QLabel(label)
        self.lbl.setObjectName("statLabel")
        self.val = QLabel(value)
        self.val.setObjectName("statValueOk" if value_ok else "statValue")
        box.addWidget(self.lbl)
        box.addWidget(self.val)

        if self._art == "progress":
            self._prog = ProgressLine(0.0, tint)
            box.addWidget(self._prog)
        else:
            self._prog = None

        lay.addLayout(box, 1)

    @staticmethod
    def _tint_soft(tint: str) -> str:
        mapping = {
            "#22c55e": "#0e261a",
            "#3b82f6": "#0f1e36",
            "#6366f1": "#141834",
            "#8b5cf6": "#1b1332",
        }
        return mapping.get(tint, "#131c2b")

    @staticmethod
    def _tint_border(tint: str) -> str:
        mapping = {
            "#22c55e": "#18422c",
            "#3b82f6": "#1b345c",
            "#6366f1": "#242b59",
            "#8b5cf6": "#312259",
        }
        return mapping.get(tint, "#1d283b")

    def set_value(self, text: str, ok: bool = None):
        self.val.setText(text)
        if ok is not None:
            self.val.setObjectName("statValueOk" if ok else "statValue")
            self.val.style().unpolish(self.val)
            self.val.style().polish(self.val)

    def set_progress(self, value: float):
        self._art_value = max(0.0, min(1.0, float(value)))
        if self._prog is not None:
            self._prog.value = self._art_value
            self._prog.update()


# ----------------------------------------------------------------------------
# Карточка с заголовком
# ----------------------------------------------------------------------------
class Card(QFrame):
    def __init__(self, title: str = "", icon: str = "", meta: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(18, 16, 18, 16)
        self.root.setSpacing(12)
        self.head = None
        self.meta_lbl = None
        if title:
            self.head = QHBoxLayout()
            self.head.setSpacing(10)
            if icon:
                self.head.addWidget(Icon(icon, "#8b98ae", 18))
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


# Держим ссылки на запущенные задачи: иначе Python соберёт Task сборщиком мусора
# сразу после start(), и сигнал результата уйдёт «в никуда» (кнопка «не работает»).
_ALIVE = set()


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
        _ALIVE.add(self)
        threading.Thread(target=self._run, daemon=True).start()
        return self

    def _run(self):
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                result = self.fn()
        except Exception as exc:  # noqa: BLE001
            text = buf.getvalue().strip()
            if text and self.log:
                self.signals.log.emit(text)
            detail = str(exc) or traceback.format_exc().splitlines()[-1]
            self.signals.failed.emit(detail)
            return
        text = buf.getvalue().strip()
        if text and self.log:
            self.signals.log.emit(text)
        self.signals.done.emit(result)

    def _done(self, result):
        try:
            if self.on_done:
                self.on_done(result)
        finally:
            _ALIVE.discard(self)

    def _failed(self, message):
        try:
            if self.on_error:
                self.on_error(message)
        finally:
            _ALIVE.discard(self)


def copy_text(widget: QWidget, text: str):
    QGuiApplication.clipboard().setText(text or "")
