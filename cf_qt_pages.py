#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Страницы PySide6-приложения Cloudflare DNS Manager."""

import time
from PySide6.QtCore import QRectF, QSize, Qt, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QFont, QFontMetrics, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QFrame, QHBoxLayout,
                               QHeaderView, QInputDialog, QLabel, QLineEdit, QGridLayout,
                               QPlainTextEdit, QPushButton, QScrollArea, QSizePolicy,
                               QTableWidget, QTableWidgetItem, QTabWidget, QVBoxLayout,
                               QWidget)

from PySide6.QtWidgets import QListView
from cf_qt_style import C, GROUP_COLORS, Icon
from cf_qt_widgets import Card, Equalizer, Sparkline, StatCard, Toggle, copy_text


# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------
def page_bg(w: QWidget) -> QWidget:
    """Фон страницы без каскада на дочерние виджеты."""
    w.setAttribute(Qt.WA_StyledBackground, True)
    w.setProperty("pageBg", True)
    return w


def clear_bg(w: QWidget) -> QWidget:
    w.setAttribute(Qt.WA_StyledBackground, True)
    w.setProperty("clear", True)
    return w


def make_combo(items=(), compact=False) -> QComboBox:
    c = QComboBox()
    c.setView(QListView())  # QSS для popup применяется надёжно
    c.setMaxVisibleItems(10)
    if compact:
        c.setProperty("compact", True)
    c.addItems(list(items))
    return c


def L(text: str, obj: str = "", wrap: int = 0, bold_size: int = 0) -> QLabel:
    lbl = QLabel(text)
    if obj:
        lbl.setObjectName(obj)
    if wrap:
        lbl.setWordWrap(True)
        lbl.setMaximumWidth(wrap)
        lbl.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.MinimumExpanding)
    if bold_size:
        f = lbl.font()
        f.setPointSize(bold_size)
        f.setBold(True)
        lbl.setFont(f)
    return lbl


def btn(text: str, kind: str = "secondary", slot=None, icon: str = "") -> QPushButton:
    b = QPushButton(("  " + text) if icon else text)
    b.setObjectName(kind)
    b.setCursor(Qt.PointingHandCursor)
    if icon:
        b.setIcon(Icon(icon, "#1c1106" if kind == "primary" else "#cbd5e6", 15).as_icon())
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
    page_bg(inner)
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.NoFrame)
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
    area.setStyleSheet("QScrollArea { background: #0b1118; border: none; }")
    page_bg(area.viewport())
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
    t.setAlternatingRowColors(True)
    t.setWordWrap(False)
    t.setTextElideMode(Qt.ElideRight)
    t.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
    t.setHorizontalScrollMode(QAbstractItemView.ScrollPerPixel)
    t.setMouseTracking(True)
    t.verticalHeader().setDefaultSectionSize(46)
    hh = t.horizontalHeader()
    hh.setHighlightSections(False)
    hh.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    hh.setSectionResizeMode(QHeaderView.Stretch)
    return t


def set_cols(t: QTableWidget, widths):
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
        color_map = {"muted": C["muted"], "ok": C["green_soft"], "bad": C["red"]}
        it.setForeground(QColor(color_map.get(obj, C["text"])))
    if bold:
        f = it.font()
        f.setBold(True)
        it.setFont(f)
    if align is not None:
        it.setTextAlignment(align)
    it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
    return it


def _plural_nodes(n: int) -> str:
    if n % 10 == 1 and n % 100 != 11:
        return f"{n} узел"
    if 2 <= n % 10 <= 4 and not (12 <= n % 100 <= 14):
        return f"{n} узла"
    return f"{n} узлов"


class Page(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.cfg = app.cfg
        self.setAttribute(Qt.WA_StyledBackground, True)
        page_bg(self)
        self.build()

    def build(self):
        pass

    def refresh(self):
        pass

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
        stats.setSpacing(12)
        self.card_gateway = StatCard("shield", C["green"], "Gateway", "—", True)
        self.card_groups = StatCard("layers", C["blue"], "Активные группы", "—")
        self.card_relays = StatCard("server", C["indigo"], "Relay IP", "—")
        self.card_rules = StatCard("cloud", C["violet"], "Домены", "—", art="progress")
        for c in (self.card_gateway, self.card_groups, self.card_relays, self.card_rules):
            c.setMinimumWidth(150)
            stats.addWidget(c, 1)
        lay.addLayout(stats)

        # активность + быстрые действия
        row1 = QHBoxLayout()
        row1.setSpacing(14)
        self.act_card = Card("Состояние компонентов", "activity", "—")
        self.act_card.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.act_box = QVBoxLayout()
        self.act_box.setSpacing(10)
        self.act_card.body().addLayout(self.act_box)
        row1.addWidget(self.act_card, 3)

        quick = Card("Быстрые действия", "bolt")
        quick.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        qb = QVBoxLayout()
        qb.setSpacing(9)
        qb.addWidget(self.app.track("apply", btn("Применить конфигурацию", "primary", self.app.do_apply, "bolt")))
        qb.addWidget(self.app.track("diag", btn("Проверить Relay IP", "secondary", self.app.do_diagnose, "activity")))
        qb.addWidget(btn("Открыть журнал", "secondary", self.app.show_logs, "list"))
        quick.body().addLayout(qb)
        row1.addWidget(quick, 2)
        lay.addLayout(row1)

        # группы + подключение
        row2 = QHBoxLayout()
        row2.setSpacing(14)
        self.gcard = Card("Доменные группы", "layers", "—")
        self.gcard.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.ov_table = table_base(["Группа", "Домены", "Relay IP", "Статус"])
        set_cols(self.ov_table, [None, 70, 104, 70])
        self.ov_table.setMinimumHeight(6 * 46 + 36)
        self.ov_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.ov_table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.ov_table.cellDoubleClicked.connect(lambda r, c: self.app.go("groups"))
        self.gcard.body().addWidget(self.ov_table)
        row2.addWidget(self.gcard, 4)

        conn = Card("", "")
        trow = QHBoxLayout()
        trow.setSpacing(8)
        trow.addWidget(Icon("wifi", "#8b98ae", 18))
        trow.addWidget(L("Подключение", "cardTitle"))
        self.dot = QLabel("●")
        self.dot.setStyleSheet("color: #22c55e; font-size: 12px;")
        trow.addWidget(self.dot)
        trow.addStretch(1)
        conn.body().addLayout(trow)
        self.conn_body = QVBoxLayout()
        self.conn_body.setSpacing(10)
        conn.body().addLayout(self.conn_body)
        conn.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
        row2.addWidget(conn, 2, Qt.AlignTop)
        lay.addLayout(row2, 1)

        # последняя диагностика
        strip = QFrame()
        strip.setObjectName("card")
        sl = QHBoxLayout(strip)
        sl.setContentsMargins(18, 14, 18, 14)
        sl.setSpacing(16)
        sl.addWidget(Icon("activity", "#3b82f6", 18))
        sl.addWidget(L("Последняя диагностика", "cardTitle"))
        self.strip_items = QHBoxLayout()
        self.strip_items.setSpacing(22)
        self.strip_card = QWidget()
        self.strip_card.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self.strip_card.setLayout(self.strip_items)
        sl.addWidget(self.strip_card, 1)
        self.strip_time = L("Обновлено: —", "muted")
        sl.addWidget(self.strip_time)
        link = btn("Открыть журнал →", "link", self.app.show_logs)
        sl.addWidget(link)
        lay.addWidget(strip)

        outer.addWidget(scroll_wrap(inner))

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
        ld = self.app.last_diag

        self.card_gateway.set_value("Активен" if ok else "Не активен", ok)
        self.card_groups.set_value(f"{active} из {len(groups)}")
        self.card_relays.set_value(_plural_nodes(len(relay_ips)))
        self.card_rules.set_value(f"{total_domains} / 1000")
        self.card_rules.set_progress(min(1.0, total_domains / 1000.0))

        self.act_card.set_meta(f"проверено в {ld['ts']}" if ld else time.strftime("обновлено в %H:%M"))

        while self.act_box.count():
            item = self.act_box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        diag_ok = bool(ld) and ld.get("ok") == ld.get("total")
        diag_label = (f"{ld['ok']} из {ld['total']} OK" if ld else "не проверялось")
        checks = [
            ("Cloudflare Zero Trust API", ok, "подключено" if ok else "нет связи"),
            ("Шлюз DoH / DoT", bool(self.conn.get("doh_url")), "настроен" if self.conn.get("doh_url") else "не задан"),
            ("Доступность Relay IP", diag_ok, diag_label),
        ]
        for text, good, status_txt in checks:
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 2, 0, 2)
            rl.setSpacing(10)
            badge = QLabel("✓" if good else "!")
            badge.setFixedSize(20, 20)
            badge.setAlignment(Qt.AlignCenter)
            badge.setStyleSheet(
                "background: %s; color: %s; border-radius: 6px; font-weight: 700; font-size: 11px;"
                % ("#0e261a" if good else "#261013", "#34d399" if good else "#f87171")
            )
            rl.addWidget(badge)
            rl.addWidget(L(text))
            rl.addStretch(1)
            rl.addWidget(L(status_txt, "ok" if good else "muted"))
            self.act_box.addWidget(row)

        # таблица групп
        self.ov_table.setRowCount(0)
        for g in groups:
            r = self.ov_table.rowCount()
            self.ov_table.insertRow(r)
            name = QTableWidgetItem(g["label"])
            name.setForeground(QColor(C["text"]))
            f = name.font()
            f.setBold(True)
            name.setFont(f)
            self.ov_table.setItem(r, 0, name)
            self.ov_table.setItem(r, 1, cell(f"{len(g['domains'])} дом.", "muted"))
            ip_txt = g["override_ips"][0] if g["override_ips"] else "—"
            self.ov_table.setItem(r, 2, cell(ip_txt, "muted"))
            holder = QWidget()
            clear_bg(holder)
            hl = QHBoxLayout(holder)
            hl.setContentsMargins(0, 0, 8, 0)
            hl.addStretch(1)
            sw = Toggle(g["default_enabled"])
            sw.toggled.connect(lambda v, ln=g["list_name"]: self.app.toggle_group(ln, v))
            hl.addWidget(sw)
            self.ov_table.setCellWidget(r, 3, holder)
        self.gcard.set_meta(f"{active} из {len(groups)} активны")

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
        ll.addWidget(L("Отклик API:", "muted"))
        ll.addStretch(1)
        ll.addWidget(L(f"{lat} мс" if lat else "—", "bigOk" if lat else "muted"))
        self.conn_body.addWidget(lat_row)
        eq = Equalizer(self.app.latency_history)
        self.conn_body.addWidget(eq)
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
        self.dot.setStyleSheet("color: %s; font-size: 12px;" % ("#22c55e" if ok else "#f87171"))

        # строка диагностики
        while self.strip_items.count():
            item = self.strip_items.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.strip_items.addWidget(self._strip_item("Cloudflare API", ok, "Успешно" if ok else "Не подключено"))
        self.strip_items.addWidget(self._strip_item(
            "Диагностика релеев", diag_ok, f"{ld['ok']} из {ld['total']} доступны" if ld else "не запускалась"))
        self.strip_items.addWidget(self._strip_item(
            "Правила Cloudflare",
            bool(self.app.cf_rules),
            f"{len(self.app.cf_rules)} правил · {self.app.cf_total_items} доменов"
            if self.app.cf_rules else "нет данных"))
        self.strip_time.setText("Обновлено: " + (ld["ts"] if ld else "—"))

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
        w.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(8)
        badge = QLabel("✓" if good else "!")
        badge.setFixedSize(19, 19)
        badge.setAlignment(Qt.AlignCenter)
        badge.setStyleSheet(
            "background: %s; color: %s; border-radius: 6px; font-weight: 700; font-size: 10px;"
            % ("#0e261a" if good else "#261013", "#34d399" if good else "#f87171")
        )
        lay.addWidget(badge)
        lay.addWidget(L(label))
        lay.addWidget(L(value, "ok" if good else "muted"))
        return w


# ----------------------------------------------------------------------------
# ДОМЕННЫЕ ГРУППЫ
# ----------------------------------------------------------------------------
class GroupsPage(Page):
    """Список групп с подробностями и быстрым просмотром доменов."""

    def build(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        inner = QWidget()
        page_lay = QVBoxLayout(inner)
        page_lay.setContentsMargins(0, 0, 6, 16)
        page_lay.setSpacing(14)

        # Верхняя таблица занимает всю доступную ширину: длинные имена
        # групп и IP-адреса больше не сжимаются из-за узкой левой колонки.
        table_card = Card("Группы маршрутизации", "layers", "")
        self.table = table_base(["Группа", "Домены", "Relay IP", "Статус", ""])
        set_cols(self.table, [None, 104, 170, 94, 44])
        header = self.table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        for col in (1, 2, 3):
            item = self.table.horizontalHeaderItem(col)
            if item:
                item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
        self.table.horizontalHeaderItem(4).setText("")
        self.table.itemSelectionChanged.connect(self._selection)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        table_card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        table_card.body().addWidget(self.table, 1)
        page_lay.addWidget(table_card, 1)

        # Нижняя зона: краткая информация и реальный состав выбранной группы.
        bottom = QHBoxLayout()
        bottom.setSpacing(14)

        info = Card("Информация о группе", "list")
        self.info_body = QVBoxLayout()
        self.info_body.setSpacing(10)
        info.body().addLayout(self.info_body)

        self.i_name = self._info_row("Название группы", "—", bold=True, multiline=True)
        self.i_domains = self._info_row("Доменов в группе", "—")
        self.i_relay = self._info_row("Relay IP", "—")
        self.i_desc = L("Выберите группу в таблице.", "muted")
        self.i_desc.setWordWrap(True)
        self.i_desc.setMinimumHeight(34)
        for w in (self.i_name, self.i_domains, self.i_relay):
            self.info_body.addWidget(w)
        self.info_body.addWidget(hline())
        self.info_body.addWidget(L("Описание", "muted"))
        self.info_body.addWidget(self.i_desc)
        self.info_body.addStretch(1)
        bottom.addWidget(info, 1)

        domains_card = Card("Состав выбранной группы", "globe", "—")
        self.domains_card = domains_card
        self.domain_grid = QGridLayout()
        self.domain_grid.setContentsMargins(0, 0, 0, 0)
        self.domain_grid.setHorizontalSpacing(9)
        self.domain_grid.setVerticalSpacing(8)
        self.domain_grid.setColumnStretch(0, 1)
        self.domain_grid.setColumnStretch(1, 1)
        domains_card.body().addLayout(self.domain_grid)

        footer = QHBoxLayout()
        footer.setSpacing(10)
        self.domains_hint = L("Домены доступны для просмотра; изменения — через редактор.", "muted")
        self.domains_hint.setWordWrap(True)
        footer.addWidget(self.domains_hint, 1)
        self.info_edit = btn("Редактировать состав", "secondary", self._edit_selected, "settings_slider")
        footer.addWidget(self.info_edit)
        domains_card.body().addLayout(footer)
        bottom.addWidget(domains_card, 2)

        page_lay.addLayout(bottom)
        outer.addWidget(scroll_wrap(inner))

    def refresh(self):
        selected_name = None
        selected = self._selected()
        if selected:
            selected_name = selected.get("list_name")

        self.table.setRowCount(0)
        selected_row = -1
        for idx, g in enumerate(self.groups):
            r = self.table.rowCount()
            self.table.insertRow(r)
            item = QTableWidgetItem(g["label"])
            item.setForeground(QColor(C["text"]))
            f = item.font()
            f.setBold(True)
            item.setFont(f)
            item.setData(Qt.UserRole, g["list_name"])
            item.setToolTip(g["label"])
            item.setIcon(self._badge(idx))
            self.table.setItem(r, 0, item)

            count_item = cell(f"{len(g['domains'])} дом.", "muted", Qt.AlignCenter)
            count_item.setToolTip("Доменов в группе: " + str(len(g["domains"])))
            self.table.setItem(r, 1, count_item)

            relay_text = ", ".join(g["override_ips"]) or "—"
            relay_item = cell(relay_text, "muted", Qt.AlignCenter)
            relay_item.setToolTip(relay_text)
            self.table.setItem(r, 2, relay_item)

            holder = QWidget()
            holder.setAttribute(Qt.WA_StyledBackground, True)
            clear_bg(holder)
            hl = QHBoxLayout(holder)
            hl.setContentsMargins(0, 0, 6, 0)
            hl.addStretch(1)
            sw = Toggle(g["default_enabled"])
            sw.setToolTip("Отключить группу" if g["default_enabled"] else "Включить группу")
            sw.toggled.connect(lambda v, ln=g["list_name"]: self.app.toggle_group(ln, v))
            hl.addWidget(sw)
            self.table.setCellWidget(r, 3, holder)

            dots = QPushButton("⋯")
            dots.setObjectName("rowAction")
            dots.setFixedSize(30, 30)
            dots.setToolTip("Действия с группой")
            dots.setCursor(Qt.PointingHandCursor)
            dots.clicked.connect(lambda _=False, ln=g["list_name"]: self.app.group_menu(ln))
            self.table.setCellWidget(r, 4, dots)

            if selected_name and g["list_name"] == selected_name:
                selected_row = r

        self.table.setMinimumHeight(3 * 46 + 38)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        if self.table.rowCount():
            self.table.selectRow(selected_row if selected_row >= 0 else 0)
        self._selection()

    def _badge(self, idx):
        pm = QPixmap(22, 22)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing, True)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(GROUP_COLORS[idx % len(GROUP_COLORS)]))
        p.drawRoundedRect(QRectF(0, 0, 22, 22), 6, 6)
        p.setPen(QColor("#0a0f18"))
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
            self.i_name._value.setText("—")
            self.i_domains._value.setText("—")
            self.i_relay._value.setText("—")
            self.i_desc.setText("Выберите группу в таблице.")
            self.domains_card.set_meta("—")
            self._render_domain_preview([])
            self.info_edit.setEnabled(False)
            return

        self.info_edit.setEnabled(True)
        self.i_name._value.setText(g["label"])
        self.i_domains._value.setText(str(len(g["domains"])))
        self.i_relay._value.setText(", ".join(g["override_ips"]) or "—")
        self.i_desc.setText(
            f"Группа «{g['label']}»: {len(g['domains'])} доменов маршрутизируются через "
            f"{', '.join(g['override_ips']) or '—'}."
            + (" Пользовательская группа." if g.get("custom") else "")
        )
        self.domains_card.set_meta(f"{len(g['domains'])} дом.")
        self._render_domain_preview(g.get("domains") or [])

    def _render_domain_preview(self, domains):
        while self.domain_grid.count():
            item = self.domain_grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        if not domains:
            empty = L("В этой группе пока нет доменов.", "muted")
            self.domain_grid.addWidget(empty, 0, 0, 1, 2)
            return

        limit = 12
        for index, domain in enumerate(domains[:limit]):
            chip = QFrame()
            chip.setObjectName("domainChip")
            chip.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            chip.setFixedHeight(32)
            row = QHBoxLayout(chip)
            row.setContentsMargins(9, 0, 9, 0)
            row.setSpacing(7)
            marker = QLabel("•")
            marker.setStyleSheet("color: #82aef5; font-size: 15px; font-weight: 700;")
            row.addWidget(marker)
            text = QLabel(QFontMetrics(self.font()).elidedText(str(domain), Qt.ElideMiddle, 260))
            text.setObjectName("domainChipText")
            text.setToolTip(str(domain))
            text.setTextInteractionFlags(Qt.TextSelectableByMouse)
            text.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
            row.addWidget(text, 1)
            self.domain_grid.addWidget(chip, index // 2, index % 2)

        if len(domains) > limit:
            more = L(f"И ещё {len(domains) - limit} доменов — откройте редактор для полного списка.", "muted")
            more.setWordWrap(True)
            self.domain_grid.addWidget(more, (limit + 1) // 2, 0, 1, 2)

    def _info_row(self, key, value, bold=False, multiline=False):
        w = QWidget()
        w.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        lay.addWidget(L(key, "muted"))
        lbl = L(value)
        if multiline:
            lbl.setWordWrap(True)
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
        outer.setContentsMargins(0, 0, 0, 0)
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(0, 0, 6, 16)
        lay.setSpacing(14)

        bar = QHBoxLayout()
        bar.setSpacing(10)
        bar.addWidget(self.app.track(
            "heal", btn("Автозамена мёртвых релеев", "primary", self.app.do_heal, "shield")))
        bar.addWidget(self.app.track(
            "pool", btn("Обновить пул релеев", "secondary", self.app.do_refresh_pool, "refresh")))
        bar.addWidget(btn("Свой IP для группы…", "secondary", self._custom_ip))
        bar.addStretch(1)
        lay.addLayout(bar)

        self.pool_lbl = L("", "muted")
        self.pool_lbl.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        lay.addWidget(self.pool_lbl)

        card = Card("", "", "")
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        card.root.setContentsMargins(4, 4, 4, 4)
        self.table = table_base(["Группа", "Текущий IP", "Выбор пресета", "Статус"])
        set_cols(self.table, [None, 150, 240, 132])
        self.table.verticalHeader().setDefaultSectionSize(50)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        card.body().addWidget(self.table, 1)
        lay.addWidget(card, 1)

        outer.addWidget(scroll_wrap(inner))

    def refresh(self):
        presets = [p["ip"] for p in self.app.core.RELAY_PRESETS]
        diag_map = {r["ip"]: r["ok"] for r in (self.app.diag_results or [])}
        self._update_pool_label(len(presets))
        self.table.setRowCount(0)
        for g in self.groups:
            r = self.table.rowCount()
            self.table.insertRow(r)
            item = QTableWidgetItem(g["label"])
            item.setForeground(QColor(C["text"]))
            item.setToolTip(g["label"])
            f = item.font()
            f.setBold(True)
            item.setFont(f)
            self.table.setItem(r, 0, item)
            cur = g["override_ips"][0] if g["override_ips"] else ""
            self.table.setItem(r, 1, cell(", ".join(g["override_ips"]) or "—", "muted"))

            holder = QWidget()
            clear_bg(holder)
            hl = QHBoxLayout(holder)
            hl.setContentsMargins(0, 0, 10, 0)
            combo = make_combo(compact=True)
            combo.addItems(presets)
            if cur in presets:
                combo.setCurrentIndex(presets.index(cur))
            else:
                combo.insertItem(0, cur or "—")
                combo.setCurrentIndex(0)
            combo.currentTextChanged.connect(
                lambda text, ln=g["list_name"]: self._on_combo(ln, text))
            hl.addWidget(combo, 1, Qt.AlignVCenter)
            self.table.setCellWidget(r, 2, holder)

            if cur in diag_map:
                ok_st = diag_map[cur]
                self.table.setItem(r, 3, cell("OK" if ok_st else "Недоступен", "ok" if ok_st else "bad"))
            else:
                self.table.setItem(r, 3, cell("Не проверялся", "muted"))

        self.table.setMinimumHeight(3 * 50 + 38)

    def _update_pool_label(self, count: int):
        try:
            import cf_relays
            age = cf_relays.pool_age_hours()
        except Exception:  # noqa: BLE001
            age = None
        if age is None:
            text = "пул ещё не собран"
        elif age < 1:
            text = f"пул: {count} адресов, проверен только что"
        else:
            text = f"пул: {count} адресов, проверен {int(age)} ч назад"
        self.pool_lbl.setText(text)
        self.pool_lbl.setToolTip(text + " · параллельная проверка TCP + TLS")

    def _on_combo(self, list_name, text):
        if not text or text == "—":
            return
        self.app.set_relay(list_name, text)

    def _custom_ip(self):
        g = self.app.pick_group("Свой Relay IP")
        if not g:
            return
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
        self.tabs.tabBar().setDrawBase(False)

        # вкладка Проверка
        check = QWidget()
        page_bg(check)
        cl = QHBoxLayout(check)
        cl.setContentsMargins(0, 12, 0, 0)
        cl.setSpacing(14)
        left = QVBoxLayout()
        left.setSpacing(12)
        self.check_card = Card("Состояние узлов", "server")
        self.check_body = QVBoxLayout()
        self.check_body.setSpacing(10)
        self.check_card.body().addLayout(self.check_body)
        self.check_card.body().addStretch(1)
        left.addWidget(self.check_card)

        self.done_card = QFrame()
        self.done_card.setObjectName("card")
        dl = QHBoxLayout(self.done_card)
        dl.setContentsMargins(18, 14, 18, 14)
        self.done_badge = QLabel("✓")
        self.done_badge.setFixedSize(40, 40)
        self.done_badge.setAlignment(Qt.AlignCenter)
        dl.addWidget(self.done_badge)
        box = QVBoxLayout()
        box.setSpacing(2)
        self.done_title = L("Все проверки пройдены", "bigOk")
        self.done_sub = L("Система работает корректно", "muted")
        box.addWidget(self.done_title)
        box.addWidget(self.done_sub)
        dl.addLayout(box)
        dl.addStretch(1)
        left.addWidget(self.done_card)
        left.addWidget(self.app.track(
            "diag", btn("Запустить проверку", "primary", self.app.do_diagnose, "refresh")))
        left.addStretch(1)
        cl.addLayout(left, 3)

        right = QVBoxLayout()
        right.setSpacing(12)
        res = Card("Сводка", "activity")
        self.res_body = QVBoxLayout()
        self.res_body.setSpacing(8)
        res.body().addLayout(self.res_body)
        right.addWidget(res)

        chart = Card("Задержка отклика (мс)", "activity")
        self.chart = Sparkline(color="#8b5cf6")
        self.chart.setFixedHeight(116)
        chart.body().addWidget(self.chart)
        self.chart_meta = L("Запустите проверку для построения графика", "dim")
        chart.body().addWidget(self.chart_meta)
        right.addWidget(chart)
        right.addStretch(1)
        cl.addLayout(right, 2)

        self.tabs.addTab(check, "Проверка")

        # вкладка Логи
        logs = QWidget()
        page_bg(logs)
        ll = QVBoxLayout(logs)
        ll.setContentsMargins(0, 12, 0, 0)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        ll.addWidget(self.log_view)
        self.tabs.addTab(logs, "Логи")

        # вкладка Графики
        graphs = QWidget()
        page_bg(graphs)
        gl = QVBoxLayout(graphs)
        gl.setContentsMargins(0, 12, 0, 0)
        gcard = Card("Динамика задержки по узлам (мс)", "activity")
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
            self.check_body.addWidget(L("Проверка ещё не запускалась — нажмите «Запустить проверку»", "muted"))
        else:
            for r in results:
                row = QWidget()
                rl = QHBoxLayout(row)
                rl.setContentsMargins(0, 2, 0, 2)
                rl.setSpacing(10)
                badge = QLabel("✓" if r["ok"] else "!")
                badge.setFixedSize(22, 22)
                badge.setAlignment(Qt.AlignCenter)
                badge.setStyleSheet(
                    "background: %s; color: %s; border-radius: 11px; font-weight: 700; font-size: 11px;"
                    % ("#0e261a" if r["ok"] else "#261013", "#34d399" if r["ok"] else "#f87171")
                )
                rl.addWidget(badge)
                rl.addWidget(L(f"{r['label']} — {r['ip']}"), 1)
                ms_txt = f"{r['ms']} мс · {r['host']}" if r.get("ok") and "ms" in r else (r["host"] or "—")
                rl.addWidget(L(ms_txt, "dim"))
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
            ("Отклик API", (f"{self.conn.get('api_latency_ms')} мс"
                            if self.conn.get("api_latency_ms") else "—"), ok),
            ("Статус Cloudflare", "Работает" if ok else "Нет связи", ok),
        ]
        for label, value, good in rows:
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 2, 0, 2)
            rl.addWidget(L(label, "muted"))
            rl.addStretch(1)
            rl.addWidget(L(value, "ok" if good else "muted"))
            self.res_body.addWidget(row)

        all_good = bool(results) and all(r["ok"] for r in results)
        self.done_card.setVisible(bool(results))
        if results:
            if all_good:
                self.done_badge.setText("✓")
                self.done_badge.setStyleSheet(
                    "background: #0e261a; color: #34d399; border-radius: 20px; font-size: 18px; font-weight: 700;"
                )
                self.done_title.setText("Все проверки пройдены")
                self.done_title.setObjectName("bigOk")
                self.done_sub.setText("Все активные Relay IP отвечают штатно")
                self.done_card.setStyleSheet(
                    "QFrame#card { background: #0d1f18; border: 1px solid #1b4230; border-radius: 14px; }"
                )
            else:
                self.done_badge.setText("!")
                self.done_badge.setStyleSheet(
                    "background: #261013; color: #f87171; border-radius: 20px; font-size: 18px; font-weight: 700;"
                )
                self.done_title.setText("Обнаружены недоступные узлы")
                self.done_title.setObjectName("bad")
                self.done_sub.setText("Выполните автозамену мёртвых релеев в разделе «Relay IP»")
                self.done_card.setStyleSheet(
                    "QFrame#card { background: #201014; border: 1px solid #4a1e24; border-radius: 14px; }"
                )
            self.done_title.style().unpolish(self.done_title)
            self.done_title.style().polish(self.done_title)

            lat = self.app.latency_history or []
            self.chart.set_data(lat)
            self.big_chart.set_data(lat)
            if lat:
                self.chart_meta.setText(f"Мин: {min(lat)} мс · Среднее: {sum(lat)//len(lat)} мс · Макс: {max(lat)} мс")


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
        logo.setPixmap(Icon("cloud", C["orange"], 38).pixmap())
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
        acc.body().addWidget(self._row("Тарифный план", "Free"))
        acc.body().addStretch(1)
        link = btn("Открыть панель Cloudflare ↗", "link", self._open_panel)
        acc.body().addWidget(link)
        row.addWidget(acc, 1)

        tok = Card("API Token", "shield")
        tok.body().addWidget(L("Токену требуются права Account → Zero Trust → Edit.", "muted", wrap=340))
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
        brows.addWidget(self.app.track("psave", btn("Сохранить", "primary", self._save)))
        brows.addWidget(self.app.track("pverify", btn("Проверить", "secondary", self._verify)))
        brows.addWidget(btn("Сбросить", "danger", self._reset))
        tok.body().addLayout(brows)
        self.profile_status = L("", "muted")
        tok.body().addWidget(self.profile_status)
        tok.body().addStretch(1)
        row.addWidget(tok, 1)
        outer.addLayout(row)

        note = QFrame()
        note.setObjectName("card")
        nl = QHBoxLayout(note)
        nl.setContentsMargins(16, 12, 16, 12)
        nl.setSpacing(10)
        nl.addWidget(Icon("shield", "#3b82f6", 17))
        nl.addWidget(L("Ключи хранятся локально в ~/.cloudflare_dns_setup/config.json и никуда не передаются, кроме API Cloudflare.", "muted"))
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
        QDesktopServices.openUrl(QUrl("https://one.dash.cloudflare.com/"))

    def _save(self):
        token = self.token_edit.text().strip()
        account = self.cfg.account_id.strip()
        if not token:
            self.app.alert("Профиль", "Вставьте API Token")
            return
        if not account:
            account, okk = QInputDialog.getText(self, "Account ID", "Account ID (32 символа):")
            if not okk or not account.strip():
                return
            account = account.strip()
        self.cfg.account_id = account
        self.cfg.api_token = token
        self.cfg.save()
        self.token_edit.clear()
        self.app.log("Профиль сохранён", "ok")
        self.profile_status.setText("Ключи сохранены, проверяю подключение…")
        self.app.load_cloudflare_state()

    def _verify(self):
        self.profile_status.setText("Проверяю подключение…")
        self.app.load_cloudflare_state()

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
        ok = bool(self.app.conn.get("api_ok"))
        lat = self.app.conn.get("api_latency_ms")
        if ok:
            self.profile_status.setText(
                "✓ Cloudflare API отвечает" + (f" · {lat} мс" if lat else ""))
            self.profile_status.setObjectName("ok")
        elif self.cfg.api_token:
            self.profile_status.setText("✗ Подключение не подтверждено — проверьте токен и права")
            self.profile_status.setObjectName("bad")
        else:
            self.profile_status.setText("Ключи не заданы")
            self.profile_status.setObjectName("muted")
        self.profile_status.style().unpolish(self.profile_status)
        self.profile_status.style().polish(self.profile_status)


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
        self.tabs.tabBar().setDrawBase(False)
        self.tabs.addTab(self._general_tab(), "Общие")
        self.tabs.addTab(self._updates_tab(), "Обновления")
        self.tabs.addTab(self._data_tab(), "Данные")
        self.tabs.addTab(self._extra_tab(), "Дополнительно")
        outer.addWidget(self.tabs, 3)

        side = QVBoxLayout()
        side.setSpacing(12)
        about = Card("", "", "")
        about.body().addWidget(Icon("cloud", C["orange"], 44), 0, Qt.AlignHCenter)
        t = L("Cloudflare DNS Manager", "cardTitle")
        t.setAlignment(Qt.AlignCenter)
        about.body().addWidget(t)
        sub = L("Zero Trust DNS", "muted")
        sub.setAlignment(Qt.AlignCenter)
        about.body().addWidget(sub)
        self.ver_lbl = L("Версия: —", "muted")
        self.ver_lbl.setAlignment(Qt.AlignCenter)
        about.body().addWidget(self.ver_lbl)
        c = L("© 2026 xcxpellx", "dim")
        c.setAlignment(Qt.AlignCenter)
        about.body().addWidget(c)
        about.body().addWidget(self.app.track(
            "updates", btn("Проверить обновления", "secondary", self.app.check_updates, "refresh")))
        side.addWidget(about)
        side.addStretch(1)
        outer.addLayout(side, 1)

    def _toggle_row(self, title, subtitle, key, default=True, on_change=None):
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
        if on_change:
            sw.toggled.connect(lambda v: on_change(v))
        else:
            sw.toggled.connect(lambda v, k=key: self.app.set_setting(k, v))
        lay.addWidget(sw)
        return w

    def _general_tab(self):
        w = QWidget()
        page_bg(w)
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 12, 0, 0)
        lay.setSpacing(4)
        card = Card("", "", "")
        card.body().addWidget(self._toggle_row(
            "Автозапуск приложения", "Запускать вместе с Windows", "autostart",
            on_change=self._autostart))
        card.body().addWidget(hline())
        card.body().addWidget(self._toggle_row(
            "Проверять обновления при запуске", "Показывать баннер о новом релизе", "check_updates",
            on_change=lambda v: self.app.set_setting("check_updates", v)))
        lay.addWidget(card)
        lay.addWidget(L("Язык интерфейса — русский. Локализация появится в следующих версиях.",
                        "dim"))
        lay.addStretch(1)
        return w

    def _autostart(self, value):
        okk = self.app.set_autostart(bool(value))
        if okk:
            self.app.set_setting("autostart", bool(value))

    def _updates_tab(self):
        w = QWidget()
        page_bg(w)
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
        page_bg(w)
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
        r.addWidget(self.app.track(
            "sync", btn("Загрузить из репозитория", "primary", self.app.sync_data, "refresh")))
        r.addWidget(btn("Экспортировать в JSON", "secondary", self.app.export_data, "copy"))
        r.addStretch(1)
        card.body().addLayout(r)
        lay.addWidget(card)
        lay.addStretch(1)
        return w

    def _extra_tab(self):
        w = QWidget()
        page_bg(w)
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 12, 0, 0)
        lay.setSpacing(10)
        cf = Card("Cloudflare Gateway", "cloud")
        r = QHBoxLayout()
        r.setSpacing(8)
        r.addWidget(self.app.track(
            "cfstatus", btn("Показать статус", "secondary", self.app.cf_status, "list")))
        r.addWidget(self.app.track(
            "cfcleanup", btn("Удалить правила и списки", "danger", self.app.cf_cleanup)))
        r.addStretch(1)
        cf.body().addLayout(r)
        self.cf_out = QPlainTextEdit()
        self.cf_out.setReadOnly(True)
        self.cf_out.setFixedHeight(220)
        self.cf_out.setPlainText("Нажмите «Показать статус» — здесь появятся правила, "
                                 "списки доменов и адреса DoH/DoT из вашего аккаунта.")
        cf.body().addWidget(self.cf_out)
        lay.addWidget(cf)
        lay.addWidget(btn("Открыть журнал", "secondary", self.app.show_logs, "list"))
        lay.addStretch(1)
        return w

    def show_cf_output(self, text: str):
        self.cf_out.setPlainText(text)

    def refresh(self):
        self.ver_lbl.setText("Версия: " + self.app.core.APP_VERSION)
        st = self.app.core.get_data_status()
        self.data_meta.setText(
            ("данные из репозитория · " + (st.get("updated") or "") + (f" · скачано {st['fetched_at']}" if st.get("fetched_at") else ""))
            if st.get("source") == "repo" else "встроенные значения")
