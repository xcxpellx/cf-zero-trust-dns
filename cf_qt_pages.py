#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Страницы PySide6-приложения Cloudflare DNS Manager."""

import json
import time
from concurrent.futures import ThreadPoolExecutor

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QGuiApplication
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QDialog, QFileDialog, QFrame,
                               QGridLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                               QMessageBox, QPlainTextEdit, QPushButton, QScrollArea,
                               QSizePolicy, QTableWidget, QTableWidgetItem, QTabWidget,
                               QVBoxLayout, QWidget)

from cf_qt_style import C, GROUP_COLORS, Icon, paint_icon
from cf_qt_widgets import (Card, Equalizer, ProgressLine, Sparkline, StatCard, Task, Toggle,
                           copy_text)


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def L(text: str, obj: str = "", wrap: int = 0, bold_size: int = 0) -> QLabel:
    lbl = QLabel(text)
    if obj:
        lbl.setObjectName(obj)
    if wrap:
        lbl.setWordWrap(True)
        lbl.setMaximumWidth(wrap)
    if bold_size:
        f = lbl.font()
        f.setPointSize(bold_size)
        f.setBold(True)
        lbl.setFont(f)
    return lbl


def btn(text: str, kind: str = "secondary", slot=None, icon: str = "") -> QPushButton:
    b = QPushButton(text)
    b.setObjectName(kind)
    b.setCursor(Qt.PointingHandCursor)
    if icon:
        b.setIcon(Icon(icon, "#1d1206" if kind == "primary" else "#c9d4e4", 15).as_icon())
        b.setIconSize(QSize(15, 15))
    if slot:
        b.clicked.connect(slot)
    return b


def hline() -> QFrame:
    f = QFrame()
    f.setObjectName("hline")
    f.setFixedHeight(1)
    return f


def scroll_wrap(inner: QWidget) -> QScrollArea:
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.NoFrame)
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    area.setWidget(inner)
    return area


def table_base(cols) -> QTableWidget:
    t = QTableWidget(0, len(cols))
    t.setHorizontalHeaderLabels(cols)
    t.verticalHeader().setVisible(False)
    t.setShowGrid(False)
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setSelectionBehavior(QAbstractItemView.SelectRows)
    t.setSelectionMode(QAbstractItemView.SingleSelection)
    t.setFocusPolicy(Qt.NoFocus)
    t.verticalHeader().setDefaultSectionSize(44)
    hh = t.horizontalHeader()
    hh.setHighlightSections(False)
    hh.setSectionResizeMode(QHeaderView.Stretch)
    return t


def set_cols(t: QTableWidget, widths):
    """widths: None — растягиваемая колонка, число — фиксированная ширина."""
    hh = t.horizontalHeader()
    for i, w in enumerate(widths):
        if w is None:
            hh.setSectionResizeMode(i, QHeaderView.Stretch)
        else:
            hh.setSectionResizeMode(i, QHeaderView.Fixed)
            t.setColumnWidth(i, w)


def cell(text: str, obj: str = "", align=None, bold=False) -> QTableWidgetItem:
    it = QTableWidgetItem(text)
    if obj:
        it.setForeground(QColor(C["muted"] if obj == "muted" else C["text"]))
    if bold:
        f = it.font()
        f.setBold(True)
        it.setFont(f)
    if align is not None:
        it.setTextAlignment(align)
    it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
    return it


def hbox(*widgets, spacing=10, margins=(0, 0, 0, 0), stretch_last=False):
    lay = QHBoxLayout()
    lay.setSpacing(spacing)
    lay.setContentsMargins(*margins)
    for w in widgets:
        if w is None:
            lay.addStretch(1)
        elif isinstance(w, QWidget):
            lay.addWidget(w)
        else:
            lay.addLayout(w)
    if stretch_last:
        lay.addStretch(1)
    return lay


def vbox(*widgets, spacing=10, margins=(0, 0, 0, 0)):
    lay = QVBoxLayout()
    lay.setSpacing(spacing)
    lay.setContentsMargins(*margins)
    for w in widgets:
        if w is None:
            lay.addStretch(1)
        elif isinstance(w, QWidget):
            lay.addWidget(w)
        else:
            lay.addLayout(w)
    return lay


class Page(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.cfg = app.cfg
        self.build()

    def build(self):
        pass

    def refresh(self):
        pass

    # доступ к данным приложения
    @property
    def groups(self):
        return self.app.groups

    @property
    def conn(self):
        return self.app.conn


# ----------------------------------------------------------------------------
# ОБЗОР
# ----------------------------------------------------------------------------
class OverviewPage(Page):
    def build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(0, 0, 6, 16)
        lay.setSpacing(14)

        # статистика
        stats = QHBoxLayout()
        stats.setSpacing(14)
        self.card_gateway = StatCard("shield", C["green"], "DNS Gateway", "—", True, art="spark")
        self.card_groups = StatCard("layers", C["blue"], "Активные группы", "—", art="people")
        self.card_relays = StatCard("server", C["indigo"], "Relay IP", "—", art="bars")
        self.card_rules = StatCard("cloud", C["violet"], "Правила Cloudflare", "—", art="progress")
        for c in (self.card_gateway, self.card_groups, self.card_relays, self.card_rules):
            stats.addWidget(c, 1)
        lay.addLayout(stats)

        # активность + быстрые действия
        row1 = QHBoxLayout()
        row1.setSpacing(14)
        act = Card("Последняя активность", "activity", "2 мин. назад")
        self.act_box = QVBoxLayout()
        self.act_box.setSpacing(10)
        act.body().addLayout(self.act_box)
        row1.addWidget(act, 3)

        quick = Card("Быстрые действия", "bolt")
        qb = QVBoxLayout()
        qb.setSpacing(10)
        qb.addWidget(btn("Проверить статус", "primary", self.app.do_apply, "bolt"))
        qb.addWidget(btn("Открыть логи", "secondary", self.app.show_logs, "list"))
        qb.addWidget(btn("Настройки", "secondary", lambda: self.app.go("settings"), "gear"))
        quick.body().addLayout(qb)
        row1.addWidget(quick, 2)
        lay.addLayout(row1)

        # группы + подключение
        row2 = QHBoxLayout()
        row2.setSpacing(14)
        gcard = Card("Доменные группы", "layers", "—")
        self.ov_table = table_base(["Группа", "Домены", "Relay IP", "Статус"])
        set_cols(self.ov_table, [None, 84, 84, 84])
        self.ov_table.setFixedHeight(7 * 44 + 36)
        self.ov_table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.ov_table.cellDoubleClicked.connect(lambda r, c: self.app.go("groups"))
        gcard.body().addWidget(self.ov_table)
        row2.addWidget(gcard, 3)

        conn = Card("", "")
        trow = QHBoxLayout()
        trow.setSpacing(8)
        trow.addWidget(Icon("wifi", "#8b97ad", 19))
        trow.addWidget(L("Подключение", "cardTitle"))
        self.dot = QLabel("●")
        self.dot.setStyleSheet("color: #22c55e; font-size: 12px;")
        trow.addWidget(self.dot)
        trow.addStretch(1)
        conn.body().addLayout(trow)
        self.conn_body = QVBoxLayout()
        self.conn_body.setSpacing(10)
        conn.body().addLayout(self.conn_body)
        conn.body().addStretch(1)
        row2.addWidget(conn, 2)
        lay.addLayout(row2)

        # последняя диагностика
        strip = QFrame()
        strip.setObjectName("card")
        sl = QHBoxLayout(strip)
        sl.setContentsMargins(18, 14, 18, 14)
        sl.setSpacing(16)
        sl.addWidget(Icon("activity", "#60a5fa", 19))
        sl.addWidget(L("Последняя диагностика", "cardTitle"))
        self.strip_items = QHBoxLayout()
        self.strip_items.setSpacing(22)
        sl.addLayout(self.strip_items)
        sl.addStretch(1)
        self.strip_time = L("Обновлено: —", "muted")
        sl.addWidget(self.strip_time)
        link = btn("Открыть журнал →", "link", self.app.show_logs)
        sl.addWidget(link)
        lay.addWidget(strip)
        lay.addStretch(1)

        outer.addWidget(scroll_wrap(inner))

    # ---- динамика
    def refresh(self):
        groups = self.groups
        active = sum(1 for g in groups if g["default_enabled"])
        relay_ips = []
        for g in groups:
            for ip in g["override_ips"]:
                if ip not in relay_ips:
                    relay_ips.append(ip)
        total_domains = sum(len(g["domains"]) for g in groups)
        ok = bool(self.conn.get("api_ok"))

        self.card_gateway.set_value("Активен" if ok else "Не активен", ok)
        self.card_groups.set_value(f"{active} из {len(groups)}")
        self.card_relays.set_value(f"{len(relay_ips)} узла")
        self.card_rules.set_value(f"{total_domains} / 1000")
        self.card_rules.set_progress(min(1.0, total_domains / 1000.0))

        # активность
        while self.act_box.count():
            item = self.act_box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        checks = [
            ("Проверка DNS Gateway", ok),
            ("Проверка Relay IP", bool(self.app.last_diag and self.app.last_diag.get("ok"))),
            ("Проверка подключения к Cloudflare", ok),
        ]
        for text, good in checks:
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            rl.setSpacing(10)
            badge = QLabel("✓" if good else "!")
            badge.setFixedSize(20, 20)
            badge.setAlignment(Qt.AlignCenter)
            badge.setStyleSheet(
                "background: %s; color: %s; border-radius: 6px; font-weight: 700; font-size: 11px;"
                % ("#123024" if good else "#301517", "#4ade80" if good else "#f87171"))
            rl.addWidget(badge)
            rl.addWidget(L(text, "", bold_size=0))
            rl.addStretch(1)
            rl.addWidget(L("успешно" if good else "нет данных", "ok" if good else "bad"))
            self.act_box.addWidget(row)

        # таблица групп
        self.ov_table.setRowCount(0)
        for idx, g in enumerate(groups):
            r = self.ov_table.rowCount()
            self.ov_table.insertRow(r)
            name = QTableWidgetItem(g["label"])
            name.setForeground(QColor(C["text"]))
            f = name.font()
            f.setBold(True)
            name.setFont(f)
            self.ov_table.setItem(r, 0, name)
            self.ov_table.setItem(r, 1, cell(f"{len(g['domains'])} дом.", "muted"))
            self.ov_table.setItem(r, 2, cell(f"{len(g['override_ips'])} IP" if g["override_ips"] else "—", "muted"))
            holder = QWidget()
            hl = QHBoxLayout(holder)
            hl.setContentsMargins(0, 0, 8, 0)
            hl.addStretch(1)
            sw = Toggle(g["default_enabled"])
            sw.toggled.connect(lambda v, ln=g["list_name"]: self.app.toggle_group(ln, v))
            hl.addWidget(sw)
            self.ov_table.setCellWidget(r, 3, holder)
        gcard_meta = f"{active} из {len(groups)} активны"
        for card in self.findChildren(Card):
            if card.meta_lbl and card.meta_lbl.text() in ("—", gcard_meta):
                pass
        self._set_group_meta(gcard_meta)

        # подключение
        while self.conn_body.count():
            item = self.conn_body.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())
        self.conn_body.addWidget(self._conn_field("DoH URL:", self.conn.get("doh_url") or "—"))
        self.conn_body.addWidget(self._conn_field("DoT хост:", self.conn.get("dot_host") or "—"))
        self.conn_body.addWidget(hline())
        lat = self.conn.get("api_latency_ms")
        lat_row = QWidget()
        ll = QHBoxLayout(lat_row)
        ll.setContentsMargins(0, 0, 0, 0)
        ll.addWidget(L("Задержка:", "muted"))
        ll.addStretch(1)
        ll.addWidget(L(f"{lat} мс" if lat else "—", "bigOk"))
        self.conn_body.addWidget(lat_row)
        self.conn_body.addWidget(Equalizer())
        st_row = QWidget()
        sl2 = QHBoxLayout(st_row)
        sl2.setContentsMargins(0, 0, 0, 0)
        sl2.addWidget(L("Статус:", "muted"))
        sl2.addStretch(1)
        sl2.addWidget(L("Работает" if ok else "Нет связи", "ok" if ok else "bad"))
        self.conn_body.addWidget(st_row)
        for i in range(self.conn_body.count()):
            w = self.conn_body.itemAt(i).widget()
            if w is not None:
                w.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.dot.setStyleSheet("color: %s; font-size: 12px;" % ("#22c55e" if ok else "#ef5350"))

        # строка диагностики
        while self.strip_items.count():
            item = self.strip_items.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        ld = self.app.last_diag
        self.strip_items.addWidget(self._strip_item("Cloudflare API", ok))
        self.strip_items.addWidget(self._strip_item(
            "Диагностика", bool(ld), f"{ld['ok']} из {ld['total']} доступны" if ld else "не запускалась"))
        self.strip_time.setText("Обновлено: " + (ld["ts"] if ld else "—"))

    def _set_group_meta(self, text):
        for card in self.findChildren(Card):
            if card.head is not None and card.findChildren(QLabel):
                titles = [w.text() for w in card.findChildren(QLabel) if w.objectName() == "cardTitle"]
                if "Доменные группы" in titles:
                    card.set_meta(text)

    def _clear_layout(self, lay):
        while lay.count():
            item = lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self._clear_layout(item.layout())

    def _conn_field(self, label, value):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        lay.addWidget(L(label, "muted"))
        row = QHBoxLayout()
        row.setSpacing(8)
        edit = QLineEdit(value)
        edit.setReadOnly(True)
        row.addWidget(edit, 1)
        cp = QPushButton()
        cp.setObjectName("secondary")
        cp.setFixedSize(36, 34)
        cp.setIcon(Icon("copy", "#9db0c8", 15).as_icon())
        cp.setToolTip("Скопировать")
        cp.clicked.connect(lambda: (copy_text(self, value), self.app.log("Скопировано: " + value, "ok")))
        row.addWidget(cp)
        lay.addLayout(row)
        return w

    def _strip_item(self, label, good, value="Успешно"):
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        badge = QLabel("✓" if good else "!")
        badge.setFixedSize(19, 19)
        badge.setAlignment(Qt.AlignCenter)
        badge.setStyleSheet("background: %s; color: %s; border-radius: 6px; font-weight: 700; font-size: 10px;"
                            % ("#123024" if good else "#301517", "#4ade80" if good else "#f87171"))
        lay.addWidget(badge)
        lay.addWidget(L(label))
        lay.addWidget(L(value, "ok" if good else "bad"))
        return w

    # вызывается из MainWindow при обновлении заголовка
    def after_header(self):
        pass


# ----------------------------------------------------------------------------
# ДОМЕННЫЕ ГРУППЫ
# ----------------------------------------------------------------------------
class GroupsPage(Page):
    def build(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(14)

        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 6, 16)
        card = Card("", "", "")
        card.root.setContentsMargins(4, 4, 4, 4)
        self.table = table_base(["Группа", "Домены", "Relay IP", "Статус", ""])
        set_cols(self.table, [None, 96, 150, 90, 44])
        self.table.itemSelectionChanged.connect(self._selection)
        card.body().addWidget(self.table)
        ll.addWidget(card)
        ll.addStretch(1)
        outer.addWidget(scroll_wrap(left), 3)

        # правая панель «Информация»
        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(0, 0, 6, 16)
        info = Card("Информация", "list")
        self.info_body = QVBoxLayout()
        self.info_body.setSpacing(10)
        info.body().addLayout(self.info_body)
        self.i_name = self._info_row("Название группы", "—", bold=True)
        self.i_domains = self._info_row("Доменов в группе", "—")
        self.i_relay = self._info_row("Relay IP", "—")
        self.i_desc = L("", "muted", wrap=300)
        for w in (self.i_name, self.i_domains, self.i_relay):
            self.info_body.addWidget(w)
        self.info_body.addWidget(hline())
        self.info_body.addWidget(L("Описание", "muted"))
        self.info_body.addWidget(self.i_desc)
        self.info_body.addStretch(1)
        self.info_edit = btn("Редактировать", "secondary", self._edit_selected, "settings_slider")
        info.body().addWidget(self.info_edit)
        rl.addWidget(info)
        rl.addStretch(1)
        outer.addWidget(scroll_wrap(right), 2)

    def refresh(self):
        self.table.setRowCount(0)
        for idx, g in enumerate(self.groups):
            r = self.table.rowCount()
            self.table.insertRow(r)
            item = QTableWidgetItem("  " + g["label"])
            item.setForeground(QColor(C["text"]))
            f = item.font()
            f.setBold(True)
            item.setFont(f)
            item.setData(Qt.UserRole, g["list_name"])
            item.setIcon(self._badge(idx))
            self.table.setItem(r, 0, item)
            self.table.setItem(r, 1, cell(f"{len(g['domains'])} дом.", "muted"))
            self.table.setItem(r, 2, cell(", ".join(g["override_ips"]) or "—", "muted"))
            holder = QWidget()
            hl = QHBoxLayout(holder)
            hl.setContentsMargins(0, 0, 8, 0)
            hl.addStretch(1)
            sw = Toggle(g["default_enabled"])
            sw.toggled.connect(lambda v, ln=g["list_name"]: self.app.toggle_group(ln, v))
            hl.addWidget(sw)
            self.table.setCellWidget(r, 3, holder)
            dots = QPushButton()
            dots.setObjectName("link")
            dots.setText("⋯")
            dots.setCursor(Qt.PointingHandCursor)
            dots.clicked.connect(lambda _=False, ln=g["list_name"]: self.app.group_menu(ln))
            self.table.setCellWidget(r, 4, dots)
        self.table.setFixedHeight(max(1, self.table.rowCount()) * 44 + 36)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        if self.table.rowCount() and not self.table.selectedItems():
            self.table.selectRow(0)
        self._selection()

    def _badge(self, idx):
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QIcon, QPainter, QPixmap

        pm = QPixmap(22, 22)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(GROUP_COLORS[idx % len(GROUP_COLORS)]))
        p.drawRoundedRect(QRectF(0, 0, 22, 22), 6, 6)
        p.setPen(QColor("#0b1119"))
        f = QFont("Segoe UI")
        f.setPointSize(9)
        f.setBold(True)
        p.setFont(f)
        label = (self.groups[idx]["label"][:1] or "?").upper()
        p.drawText(QRectF(0, 0, 22, 22), Qt.AlignCenter, label)
        p.end()
        return QIcon(pm)

    def _selected(self):
        items = self.table.selectedItems()
        if not items:
            return None
        name = self.table.item(items[0].row(), 0).data(Qt.UserRole)
        return next((g for g in self.groups if g["list_name"] == name), None)

    def _selection(self):
        g = self._selected()
        if not g:
            return
        self.i_name._value.setText(g["label"])
        self.i_domains._value.setText(str(len(g["domains"])))
        self.i_relay._value.setText(", ".join(g["override_ips"]) or "—")
        self.i_desc.setText(
            f"Группа «{g['label']}»: {len(g['domains'])} доменов маршрутизируются через "
            f"{', '.join(g['override_ips']) or '—'}."
            + ("  Пользовательская группа." if g.get("custom") else ""))

    def _info_row(self, key, value, bold=False):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(3)
        lay.addWidget(L(key, "muted"))
        lbl = L(value)
        if bold:
            lbl.setStyleSheet("font-size: 15px; font-weight: 700; color: #ffffff;")
        lay.addWidget(lbl)
        w._value = lbl
        return w

    def _edit_selected(self):
        g = self._selected()
        if g:
            self.app.edit_group(g["list_name"])


# ----------------------------------------------------------------------------
# RELAY IP
# ----------------------------------------------------------------------------
class RelaysPage(Page):
    def build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 6, 16)
        outer.setSpacing(12)

        bar = QHBoxLayout()
        bar.setSpacing(10)
        bar.addWidget(btn("Автозамена мёртвых релеев", "primary", self.app.do_heal, "shield"))
        self.par_sw = Toggle(True)
        par = QWidget()
        pl = QHBoxLayout(par)
        pl.setContentsMargins(0, 0, 0, 0)
        pl.setSpacing(8)
        pl.addWidget(self.par_sw)
        pl.addWidget(L("Проверка параллельная: TCP + TLS", "muted"))
        bar.addWidget(par)
        bar.addStretch(1)
        outer.addLayout(bar)

        card = Card("", "", "")
        card.root.setContentsMargins(4, 4, 4, 4)
        self.table = table_base(["Группа", "Текущий IP", "Заменить на", "Статус", ""])
        set_cols(self.table, [None, 150, 210, 80, 34])
        card.body().addWidget(self.table)
        outer.addWidget(card, 1)

        bottom = QHBoxLayout()
        bottom.addWidget(btn("Свой IP для группы…", "secondary", self._custom_ip))
        bottom.addStretch(1)
        outer.addLayout(bottom)

    def refresh(self):
        presets = [p["ip"] for p in self.app.core.RELAY_PRESETS]
        self.table.setRowCount(0)
        for g in self.groups:
            r = self.table.rowCount()
            self.table.insertRow(r)
            item = QTableWidgetItem(g["label"])
            item.setForeground(QColor(C["text"]))
            f = item.font()
            f.setBold(True)
            item.setFont(f)
            self.table.setItem(r, 0, item)
            self.table.setItem(r, 1, cell(", ".join(g["override_ips"]) or "—", "muted"))
            combo = QComboBox()
            combo.addItems(presets)
            cur = g["override_ips"][0] if g["override_ips"] else ""
            if cur in presets:
                combo.setCurrentIndex(presets.index(cur))
            else:
                combo.insertItem(0, cur or "—")
                combo.setCurrentIndex(0)
            combo.currentTextChanged.connect(
                lambda text, ln=g["list_name"], cb=combo: self._on_combo(ln, text, cb))
            self.table.setCellWidget(r, 2, combo)
            self.table.setItem(r, 3, cell("OK", "ok"))
            arrow = QLabel("›")
            arrow.setAlignment(Qt.AlignCenter)
            arrow.setStyleSheet("color: #6b7a92; font-size: 16px;")
            self.table.setCellWidget(r, 4, arrow)

    def _on_combo(self, list_name, text, combo):
        if not text or text == "—":
            return
        if not self.app.core.is_valid_ipv4(text):
            self.app.alert("Relay IP", "Некорректный IPv4-адрес")
            return
        self.cfg.relay_overrides[list_name] = [text]
        self.cfg.save()
        self.app.log(f"{list_name} → {text}", "ok")

    def _custom_ip(self):
        g = self.app.pick_group("Свой Relay IP")
        if not g:
            return
        from PySide6.QtWidgets import QInputDialog
        ip, okk = QInputDialog.getText(self, "Свой Relay IP", f"IPv4 для «{g['label']}»:")
        if okk and ip.strip():
            self.app.set_relay(g["list_name"], ip.strip())


# ----------------------------------------------------------------------------
# ДИАГНОСТИКА
# ----------------------------------------------------------------------------
class DiagPage(Page):
    def build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 6, 16)
        outer.setSpacing(12)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)

        # вкладка Проверка
        check = QWidget()
        cl = QHBoxLayout(check)
        cl.setContentsMargins(0, 12, 0, 0)
        cl.setSpacing(14)
        left = QVBoxLayout()
        left.setSpacing(12)
        self.check_card = Card("", "", "")
        self.check_body = QVBoxLayout()
        self.check_body.setSpacing(10)
        self.check_card.body().addLayout(self.check_body)
        self.check_card.body().addStretch(1)
        left.addWidget(self.check_card)
        self.done_card = QFrame()
        self.done_card.setObjectName("card")
        dl = QHBoxLayout(self.done_card)
        dl.setContentsMargins(18, 16, 18, 16)
        badge = QLabel("✓")
        badge.setFixedSize(42, 42)
        badge.setAlignment(Qt.AlignCenter)
        badge.setStyleSheet("background: #123024; color: #34d399; border-radius: 21px; font-size: 20px; font-weight: 700;")
        dl.addWidget(badge)
        box = QVBoxLayout()
        box.setSpacing(2)
        box.addWidget(L("Все проверки пройдены!", "bigOk"))
        box.addWidget(L("Система работает корректно", "muted"))
        dl.addLayout(box)
        dl.addStretch(1)
        left.addWidget(self.done_card)
        left.addWidget(btn("Повторить проверку", "primary", self.app.do_diagnose, "refresh"))
        left.addStretch(1)
        cl.addLayout(left, 3)

        right = QVBoxLayout()
        right.setSpacing(12)
        res = Card("Результаты", "activity")
        self.res_body = QVBoxLayout()
        self.res_body.setSpacing(8)
        res.body().addLayout(self.res_body)
        right.addWidget(res)
        chart = Card("Задержка (мс)", "activity")
        self.chart = Sparkline(color="#8b5cf6")
        self.chart.setFixedHeight(116)
        chart.body().addWidget(self.chart)
        self.chart_axis = QHBoxLayout()
        for t in ("19:30", "19:32", "19:34", "19:36"):
            self.chart_axis.addWidget(L(t, "dim"))
            self.chart_axis.addStretch(1)
        chart.body().addLayout(self.chart_axis)
        right.addWidget(chart)
        right.addStretch(1)
        cl.addLayout(right, 2)

        self.tabs.addTab(check, "Проверка")

        # вкладка Логи
        logs = QWidget()
        ll = QVBoxLayout(logs)
        ll.setContentsMargins(0, 12, 0, 0)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        ll.addWidget(self.log_view)
        self.tabs.addTab(logs, "Логи")

        # вкладка Графики
        graphs = QWidget()
        gl = QVBoxLayout(graphs)
        gl.setContentsMargins(0, 12, 0, 0)
        gcard = Card("Задержка по проверкам", "activity")
        self.big_chart = Sparkline(color="#22c55e")
        self.big_chart.setMinimumHeight(240)
        gcard.body().addWidget(self.big_chart)
        gl.addWidget(gcard)
        gl.addStretch(1)
        self.tabs.addTab(graphs, "Графики")

        self.tabs.currentChanged.connect(self._tab_changed)
        outer.addWidget(self.tabs)

    def _tab_changed(self, idx):
        if idx == 1:
            self.log_view.setPlainText("\n".join(self.app.log_lines))
            self.log_view.verticalScrollBar().setValue(self.log_view.verticalScrollBar().maximum())

    def refresh(self):
        while self.check_body.count():
            it = self.check_body.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        results = self.app.diag_results or []
        if not results:
            self.check_body.addWidget(L("Проверка ещё не запускалась", "muted"))
        else:
            for r in results:
                row = QWidget()
                rl = QHBoxLayout(row)
                rl.setContentsMargins(0, 0, 0, 0)
                rl.setSpacing(10)
                badge = QLabel("✓" if r["ok"] else "!")
                badge.setFixedSize(24, 24)
                badge.setAlignment(Qt.AlignCenter)
                badge.setStyleSheet(
                    "background: %s; color: %s; border-radius: 12px; font-weight: 700; font-size: 12px;"
                    % ("#123024" if r["ok"] else "#301517", "#34d399" if r["ok"] else "#f87171"))
                rl.addWidget(badge)
                rl.addWidget(L(f"{r['label']} — {r['ip']}"), 1)
                rl.addWidget(L(r["host"] or "—", "dim"))
                self.check_body.addWidget(row)

        while self.res_body.count():
            it = self.res_body.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        ok = bool(self.conn.get("api_ok"))
        ld = self.app.last_diag or {}
        rows = [
            ("DNS Gateway", "Доступен" if ok else "Недоступен", ok),
            ("Relay IP", (f"{ld.get('ok', 0)} из {ld.get('total', 0)} доступны" if ld else "нет данных"),
             bool(ld) and ld.get("ok") == ld.get("total")),
            ("Средняя задержка", (f"{self.conn.get('api_latency_ms')} мс"
                                  if self.conn.get("api_latency_ms") else "—"), ok),
            ("Статус Cloudflare", "Работает" if ok else "Нет связи", ok),
        ]
        for label, value, good in rows:
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 2, 0, 2)
            rl.addWidget(L(label, "muted"))
            rl.addStretch(1)
            rl.addWidget(L(value, "ok" if good else "bad"))
            self.res_body.addWidget(row)

        done = bool(results) and all(r["ok"] for r in results)
        self.done_card.setVisible(bool(results))
        self.done_card.setStyleSheet("QFrame#card { background: #0e1f19; border: 1px solid #1b3c2c; border-radius: 14px; }")
        if results:
            lat = self.app.latency_history or []
            self.chart.set_data(lat or [12, 20, 16, 28, 22, 30, 24, 34])
            self.big_chart.set_data(lat or [12, 20, 16, 28, 22, 30, 24, 34])


# ----------------------------------------------------------------------------
# ПРОФИЛЬ
# ----------------------------------------------------------------------------
class ProfilePage(Page):
    def build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 6, 16)
        outer.setSpacing(12)

        row = QHBoxLayout()
        row.setSpacing(14)

        acc = Card("Информация об аккаунте", "user")
        head = QHBoxLayout()
        head.setSpacing(12)
        logo = QLabel()
        logo.setPixmap(Icon("cloud", C["orange"], 40).pixmap())
        head.addWidget(logo)
        names = QVBoxLayout()
        names.setSpacing(2)
        self.acc_name = L("Zero Trust User", "cardTitle")
        names.addWidget(self.acc_name)
        names.addWidget(L("Cloudflare Zero Trust", "muted"))
        head.addLayout(names)
        head.addStretch(1)
        acc.body().addLayout(head)
        acc.body().addWidget(hline())
        self.acc_id = self._row("Account ID", "—")
        acc.body().addWidget(self.acc_id)
        acc.body().addWidget(self._row("План", "Free"))
        acc.body().addStretch(1)
        link = btn("Перейти в панель Cloudflare ↗", "link", self._open_panel)
        acc.body().addWidget(link)
        row.addWidget(acc, 1)

        tok = Card("API Token", "shield")
        tok.body().addWidget(L("Токен нужен для доступа к вашему аккаунту в Cloudflare Zero Trust.", "muted", wrap=320))
        rowt = QHBoxLayout()
        rowt.setSpacing(8)
        self.token_edit = QLineEdit()
        self.token_edit.setEchoMode(QLineEdit.Password)
        self.token_edit.setPlaceholderText("Вставьте API Token")
        rowt.addWidget(self.token_edit, 1)
        self.eye = QPushButton()
        self.eye.setObjectName("secondary")
        self.eye.setFixedSize(36, 34)
        self.eye.setIcon(Icon("eye", "#9db0c8", 15).as_icon())
        self.eye.clicked.connect(self._toggle_eye)
        rowt.addWidget(self.eye)
        tok.body().addLayout(rowt)
        brows = QHBoxLayout()
        brows.setSpacing(8)
        brows.addWidget(btn("Сохранить", "primary", self._save))
        brows.addWidget(btn("Проверить", "secondary", self._verify))
        brows.addWidget(btn("Сбросить", "secondary", self._reset))
        tok.body().addLayout(brows)
        tok.body().addStretch(1)
        row.addWidget(tok, 1)
        outer.addLayout(row)

        note = QFrame()
        note.setObjectName("card")
        nl = QHBoxLayout(note)
        nl.setContentsMargins(16, 12, 16, 12)
        nl.setSpacing(10)
        nl.addWidget(Icon("shield", "#60a5fa", 17))
        nl.addWidget(L("Храните токен в безопасном месте. Никогда не делитесь им с другими.", "muted"))
        nl.addStretch(1)
        outer.addWidget(note)
        outer.addStretch(1)

    def _row(self, key, value):
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 4, 0, 4)
        lay.addWidget(L(key, "muted"))
        lay.addStretch(1)
        lbl = L(value)
        lbl.setStyleSheet("font-family: 'Cascadia Mono','Consolas',monospace; color: #dbe6f5;")
        lay.addWidget(lbl)
        w._value = lbl
        return w

    def _toggle_eye(self):
        mode = QLineEdit.Normal if self.token_edit.echoMode() == QLineEdit.Password else QLineEdit.Password
        self.token_edit.setEchoMode(mode)

    def _open_panel(self):
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtCore import QUrl
        QDesktopServices.openUrl(QUrl("https://one.dash.cloudflare.com/"))

    def _save(self):
        token = self.token_edit.text().strip()
        account = self.cfg.account_id.strip()
        if not token:
            self.app.alert("Профиль", "Вставьте API Token")
            return
        if not account:
            from PySide6.QtWidgets import QInputDialog
            account, okk = QInputDialog.getText(self, "Account ID", "Account ID (32 символа):")
            if not okk or not account.strip():
                return
            account = account.strip()
        self.cfg.account_id = account
        self.cfg.api_token = token
        self.cfg.save()
        self.token_edit.clear()
        self.app.log("Профиль сохранён", "ok")
        self.app.verify_connection()

    def _verify(self):
        self.app.verify_connection()

    def _reset(self):
        if self.app.confirm("Сброс", "Удалить сохранённые Account ID и API Token с диска?"):
            self.cfg.clear_credentials()
            self.app.conn = {"doh_url": "", "dot_host": "", "api_latency_ms": None, "api_ok": False}
            self.app.log("Ключи удалены", "ok")
            self.app.refresh_all()

    def refresh(self):
        acc = self.cfg.account_id or ""
        masked = (acc[:6] + "…" + acc[-4:]) if len(acc) > 12 else (acc or "—")
        self.acc_id._value.setText(masked)
        if self.cfg.api_token:
            self.token_edit.setPlaceholderText("••••••••••••  (сохранён)")
        else:
            self.token_edit.setPlaceholderText("Вставьте API Token")


# ----------------------------------------------------------------------------
# НАСТРОЙКИ
# ----------------------------------------------------------------------------
class SettingsPage(Page):
    def build(self):
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 6, 16)
        outer.setSpacing(14)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.addTab(self._general_tab(), "Общие")
        self.tabs.addTab(self._updates_tab(), "Обновления")
        self.tabs.addTab(self._data_tab(), "Данные")
        self.tabs.addTab(self._extra_tab(), "Дополнительно")
        outer.addWidget(self.tabs, 3)

        side = QVBoxLayout()
        side.setSpacing(12)
        about = Card("", "", "")
        about.body().addWidget(Icon("cloud", C["orange"], 48), 0, Qt.AlignHCenter)
        t = L("Cloudflare DNS Manager", "cardTitle")
        t.setAlignment(Qt.AlignCenter)
        about.body().addWidget(t)
        sub = L("Zero Trust DNS", "muted")
        sub.setAlignment(Qt.AlignCenter)
        about.body().addWidget(sub)
        self.ver_lbl = L("Версия: —", "muted")
        self.ver_lbl.setAlignment(Qt.AlignCenter)
        about.body().addWidget(self.ver_lbl)
        c = L("© 2025", "dim")
        c.setAlignment(Qt.AlignCenter)
        about.body().addWidget(c)
        about.body().addWidget(btn("Проверить обновления", "secondary", self.app.check_updates, "refresh"))
        side.addWidget(about)
        side.addStretch(1)
        outer.addLayout(side, 1)

    def _toggle_row(self, title, subtitle, key, default=True):
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 6, 0, 6)
        box = QVBoxLayout()
        box.setSpacing(2)
        box.addWidget(L(title))
        if subtitle:
            box.addWidget(L(subtitle, "muted"))
        lay.addLayout(box, 1)
        sw = Toggle(self.app.setting(key, default))
        sw.toggled.connect(lambda v, k=key: self.app.set_setting(k, v))
        lay.addWidget(sw)
        return w

    def _general_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 12, 0, 0)
        lay.setSpacing(4)
        card = Card("", "", "")
        row = QWidget()
        rl = QHBoxLayout(row)
        rl.setContentsMargins(0, 6, 0, 6)
        rl.addWidget(L("Язык интерфейса"))
        rl.addStretch(1)
        combo = QComboBox()
        combo.addItems(["Русский", "English"])
        combo.setFixedWidth(160)
        rl.addWidget(combo)
        card.body().addWidget(row)
        card.body().addWidget(hline())
        card.body().addWidget(self._toggle_row("Автозапуск приложения", "Запускать вместе с Windows", "autostart"))
        card.body().addWidget(hline())
        card.body().addWidget(self._toggle_row("Проверять обновления", "При запуске искать новый релиз", "check_updates"))
        card.body().addWidget(hline())
        card.body().addWidget(self._toggle_row("Уведомления в системе", "Показывать статус проверок", "notifications"))
        lay.addWidget(card)
        lay.addStretch(1)
        return w

    def _updates_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 12, 0, 0)
        lay.setSpacing(10)
        card = Card("Обновления приложения", "refresh")
        self.upd_out = QPlainTextEdit()
        self.upd_out.setReadOnly(True)
        self.upd_out.setPlainText("Нажмите «Проверить обновления».")
        card.body().addWidget(self.upd_out)
        lay.addWidget(card)
        lay.addStretch(1)
        return w

    def _data_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 12, 0, 0)
        lay.setSpacing(10)
        card = Card("Группы и Relay IP", "layers")
        self.data_meta = L("—", "muted")
        card.body().addWidget(self.data_meta)
        card.body().addWidget(L("Списки лежат в репозитории в data/groups.json и data/relays.json — "
                                "обновляются без пересборки .exe. Локальные правки приоритетнее.", "muted", wrap=560))
        r = QHBoxLayout()
        r.setSpacing(8)
        r.addWidget(btn("Загрузить из репозитория", "primary", self.app.sync_data, "refresh"))
        r.addWidget(btn("Экспортировать в JSON", "secondary", self.app.export_data, "copy"))
        r.addStretch(1)
        card.body().addLayout(r)
        lay.addWidget(card)
        lay.addStretch(1)
        return w

    def _extra_tab(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 12, 0, 0)
        lay.setSpacing(10)
        cf = Card("Cloudflare Gateway", "cloud")
        r = QHBoxLayout()
        r.setSpacing(8)
        r.addWidget(btn("Показать статус", "secondary", self.app.cf_status, "list"))
        r.addWidget(btn("Удалить правила и списки", "danger", self.app.cf_cleanup))
        r.addStretch(1)
        cf.body().addLayout(r)
        self.cf_out = QPlainTextEdit()
        self.cf_out.setReadOnly(True)
        self.cf_out.setFixedHeight(150)
        cf.body().addWidget(self.cf_out)
        lay.addWidget(cf)
        lay.addWidget(btn("Открыть журнал", "secondary", self.app.show_logs, "list"))
        lay.addStretch(1)
        return w

    def refresh(self):
        self.ver_lbl.setText("Версия: " + self.app.core.APP_VERSION)
        st = self.app.core.get_data_status()
        self.data_meta.setText(
            ("данные из репозитория · " + (st.get("updated") or "") + (f" · скачано {st['fetched_at']}" if st.get("fetched_at") else ""))
            if st.get("source") == "repo" else "встроенные значения")
