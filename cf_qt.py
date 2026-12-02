#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Главное окно PySide6-приложения Cloudflare DNS Manager (Zero Trust DNS)."""

import importlib
import json
import sys
import time
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QColor, QDesktopServices, QFont, QIcon, QPixmap
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import (QApplication, QComboBox, QDialog, QFileDialog, QFrame, QHBoxLayout,
                               QInputDialog, QLabel, QLineEdit, QMainWindow, QMessageBox, QMenu,
                               QPlainTextEdit, QPushButton, QSizePolicy, QStackedWidget, QVBoxLayout,
                               QWidget)

from cf_qt_style import C, QSS, Icon, build_qss
from cf_qt_widgets import Task, Toggle, copy_text
import cf_qt_pages as pages

PAGE_DEFS = [
    ("overview", "Обзор", "home"),
    ("groups", "Доменные группы", "layers"),
    ("relays", "Relay IP", "server"),
    ("diag", "Диагностика", "activity"),
    ("profile", "Профиль", "user"),
    ("settings", "Настройки", "settings_slider"),
]

TITLES = {
    "overview": ("Состояние DNS", "Мониторинг Cloudflare Gateway, доменных групп и Relay IP"),
    "groups": ("Доменные группы", "Управление группами доменов"),
    "relays": ("Relay IP", "Адреса зарубежных узлов для DNS Override"),
    "diag": ("Диагностика", "Проверка работы Relay IP и DNS"),
    "profile": ("Профиль", "Аккаунт и API Token Cloudflare Zero Trust"),
    "settings": ("Настройки", "Настройка приложения и обновления"),
}


def _load_core():
    mod = sys.modules.get("__main__")
    if mod is not None and hasattr(mod, "CloudflareGatewaySetup") and hasattr(mod, "AppConfig"):
        return mod
    return importlib.import_module("setup_cf_dns")


class LogsDialog(QDialog):
    def __init__(self, parent, lines):
        super().__init__(parent)
        self.setWindowTitle("Журнал")
        self.resize(760, 420)
        lay = QVBoxLayout(self)
        self.view = QPlainTextEdit()
        self.view.setReadOnly(True)
        self.view.setPlainText("\n".join(lines))
        lay.addWidget(self.view)
        row = QHBoxLayout()
        row.addStretch(1)
        clr = QPushButton("Очистить")
        clr.setObjectName("secondary")
        clr.clicked.connect(self._clear)
        row.addWidget(clr)
        lay.addLayout(row)

    def _clear(self):
        self.view.clear()

    def append(self, text):
        self.view.appendPlainText(text)
        self.view.verticalScrollBar().setValue(self.view.verticalScrollBar().maximum())


class GroupDialog(QDialog):
    """Редактирование/создание группы: имя, Relay IP, домены списком."""

    def __init__(self, parent, core, group=None, presets=None):
        super().__init__(parent)
        self.core = core
        self.group = group
        self.setWindowTitle(("Группа: " + group["label"]) if group else "Новая группа")
        self.resize(560, 520)
        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        lay.addWidget(QLabel("Название группы"))
        self.name = QLineEdit(group["label"] if group else "")
        if group and not group.get("custom"):
            self.name.setReadOnly(True)
        lay.addWidget(self.name)

        lay.addWidget(QLabel("Relay IP"))
        row = QHBoxLayout()
        self.combo = QComboBox()
        ips = [p["ip"] for p in (presets or [])]
        self.combo.addItems(ips)
        cur = (group["override_ips"][0] if group and group["override_ips"] else "")
        if cur and cur in ips:
            self.combo.setCurrentText(cur)
        self.custom = QLineEdit()
        self.custom.setPlaceholderText("или свой IPv4")
        if cur and cur not in ips:
            self.custom.setText(cur)
        row.addWidget(self.combo, 1)
        row.addWidget(self.custom, 1)
        lay.addLayout(row)

        lay.addWidget(QLabel("Домены (по одному в строке)"))
        self.domains = QPlainTextEdit()
        self.domains.setPlainText("\n".join(group["domains"]) if group else "")
        lay.addWidget(self.domains, 1)

        row2 = QHBoxLayout()
        row2.addStretch(1)
        cancel = QPushButton("Отмена")
        cancel.setObjectName("secondary")
        cancel.clicked.connect(self.reject)
        ok = QPushButton("Сохранить")
        ok.setObjectName("primary")
        ok.clicked.connect(self.accept)
        row2.addWidget(cancel)
        row2.addWidget(ok)
        lay.addLayout(row2)

    def relay_ip(self) -> str:
        if self.custom.text().strip():
            return self.custom.text().strip()
        return self.combo.currentText().strip()

    def domains_list(self):
        return self.core.parse_domain_batch(self.domains.toPlainText())


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.core = _load_core()
        self.cfg = self.core.AppConfig()
        self.groups = []
        self.conn = {"doh_url": "", "dot_host": "", "api_latency_ms": None, "api_ok": False}
        self.last_diag = None
        self.diag_results = []
        self.latency_history = []
        self.log_lines = []
        self.logs_dialog = None
        self.page = "overview"
        self._busy = {}
        self.cf_rules = []
        self.cf_lists = []
        self.cf_total_items = 0
        self.cf_rules_total = 0
        self._ui = self._load_ui_settings()

        self.setWindowTitle("Cloudflare DNS Manager — Zero Trust DNS")
        self.setMinimumSize(900, 600)
        self._fit_to_screen()
        self._build()
        self.go(self.page)
        self.refresh_all()
        self.verify_connection()
        self._tick_header()
        QTimer.singleShot(2000, self._maybe_refresh_pool)

    # ---------------------------------------------------------------- ui
    def _build(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        h = QHBoxLayout(root)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        # ---- сайдбар
        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(252)
        self.side = side
        sl = QVBoxLayout(side)
        sl.setContentsMargins(16, 22, 16, 16)
        sl.setSpacing(6)

        brand = QHBoxLayout()
        brand.setSpacing(12)
        logo = QLabel()
        logo.setPixmap(Icon("cloud", C["orange"], 42).pixmap())
        brand.addWidget(logo, 0, Qt.AlignTop)
        btext = QVBoxLayout()
        btext.setSpacing(1)
        btext.addWidget(self._lbl("Cloudflare", "brandTitle"))
        btext.addWidget(self._lbl("DNS Manager", "brandTitle"))
        sub = self._lbl("Zero Trust DNS · v" + self.core.APP_VERSION, "brandSub")
        btext.addWidget(sub)
        brand.addLayout(btext)
        brand.addStretch(1)
        sl.addLayout(brand)
        sl.addSpacing(18)

        self.nav_buttons = {}
        for key, label, icon in PAGE_DEFS:
            b = QPushButton("  " + label)
            b.setObjectName("nav")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setMinimumHeight(40)
            b.clicked.connect(lambda _=False, k=key: self.go(k))
            sl.addWidget(b)
            self.nav_buttons[key] = (b, icon)
        sl.addStretch(1)

        foot = QFrame()
        foot.setObjectName("navFoot")
        fl = QHBoxLayout(foot)
        fl.setContentsMargins(12, 10, 12, 10)
        fl.setSpacing(10)
        fl.addWidget(Icon("shield", "#8b97ad", 20))
        fbox = QVBoxLayout()
        fbox.setSpacing(1)
        fbox.addWidget(self._lbl("Cloudflare Zero Trust", "footTitle"))
        fbox.addWidget(self._lbl("v" + self.core.APP_VERSION, "footVer"))
        fl.addLayout(fbox)
        fl.addStretch(1)
        sl.addWidget(foot)
        h.addWidget(side)

        # ---- правая часть
        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(26, 20, 26, 16)
        rl.setSpacing(14)

        head = QHBoxLayout()
        head.setSpacing(14)
        tbox = QVBoxLayout()
        tbox.setSpacing(3)
        self.title = self._lbl("Состояние DNS", "pageTitle")
        self.subtitle = self._lbl("", "pageSub")
        self.subtitle.setWordWrap(True)
        self.subtitle.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        tbox.addWidget(self.title)
        tbox.addWidget(self.subtitle)
        head.addLayout(tbox, 1)

        self.pill = QLabel("проверка…")
        self.pill.setObjectName("pill")
        self.pill.setProperty("ok", "none")
        head.addWidget(self.pill, 0, Qt.AlignVCenter)

        self.actions = QHBoxLayout()
        self.actions.setSpacing(10)
        head.addLayout(self.actions)
        rl.addLayout(head)

        self.stack = QStackedWidget()
        rl.addWidget(self.stack, 1)
        h.addWidget(right, 1)

        self.pages = {
            "overview": pages.OverviewPage(self),
            "groups": pages.GroupsPage(self),
            "relays": pages.RelaysPage(self),
            "diag": pages.DiagPage(self),
            "profile": pages.ProfilePage(self),
            "settings": pages.SettingsPage(self),
        }
        for key, _l, _i in PAGE_DEFS:
            self.stack.addWidget(self.pages[key])

    def _fit_to_screen(self):
        screen = QApplication.primaryScreen()
        avail = screen.availableGeometry() if screen else None
        width = min(1380, int(avail.width() * 0.92)) if avail else 1380
        height = min(900, int(avail.height() * 0.9)) if avail else 900
        self.resize(max(900, width), max(600, height))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        side = getattr(self, "side", None)
        if side is not None:
            side.setFixedWidth(210 if self.width() < 1150 else 252)

    @staticmethod
    def _lbl(text, obj=""):
        lbl = QLabel(text)
        if obj:
            lbl.setObjectName(obj)
        return lbl

    # ---------------------------------------------------------------- nav
    def go(self, key):
        self.page = key
        self.stack.setCurrentWidget(self.pages[key])
        for k, (b, icon) in self.nav_buttons.items():
            active = k == key
            b.setChecked(active)
            color = C["orange"] if active else "#93a0b6"
            b.setIcon(Icon(icon, color, 17).as_icon())
            b.setIconSize(QSize(17, 17))
        title, sub = TITLES[key]
        self.title.setText(title)
        self.subtitle.setText(sub)
        self._build_actions(key)
        self.pages[key].refresh()
        self._tick_header()

    def _build_actions(self, key):
        while self.actions.count():
            it = self.actions.takeAt(0)
            w = it.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()
        self.pill.setVisible(key == "overview")

        def mk(text, kind, slot, icon=""):
            b = QPushButton(("  " + text) if icon else text)
            b.setObjectName(kind)
            b.setCursor(Qt.PointingHandCursor)
            if icon:
                b.setIcon(Icon(icon, "#1d1206" if kind == "primary" else "#c9d4e4", 15).as_icon())
                b.setIconSize(QSize(15, 15))
            b.clicked.connect(slot)
            return b

        if key == "overview":
            self.actions.addWidget(self.track(
                "refresh", mk("Обновить", "secondary", self.refresh_connection_and_data, "refresh")))
            self.actions.addWidget(self.track(
                "apply", mk("Быстрая настройка", "primary", self.do_apply, "bolt")))
        elif key == "groups":
            self.actions.addWidget(mk("Добавить группу", "primary", self.add_group, "plus"))
        elif key == "relays":
            self.actions.addWidget(self.track(
                "diag", mk("Проверить все IP", "secondary", self.do_diagnose, "activity")))
        elif key == "profile":
            self.actions.addWidget(self.track(
                "verify", mk("Проверить подключение", "secondary", self.verify_connection, "refresh")))

    def _tick_header(self):
        ok = bool(self.conn.get("api_ok"))
        has = bool(self.cfg.api_token)
        self.pill.setProperty("ok", "true" if ok else ("false" if has else "none"))
        self.pill.setText("● Подключено" if ok else ("● Не подключено" if has else "● Ключи не заданы"))
        self.pill.style().unpolish(self.pill)
        self.pill.style().polish(self.pill)
        if self.page == "overview":
            if ok:
                self.subtitle.setText("Подключение к Cloudflare Zero Trust установлено")
            elif has:
                self.subtitle.setText("Ключи сохранены, но подключение не подтверждено — проверьте профиль")
            else:
                self.subtitle.setText("Добавьте Account ID и API Token в разделе «Профиль» для настройки DNS")

    # ---------------------------------------------------------------- данные
    def refresh_all(self):
        self.groups = self.cfg.build_groups()
        for p in self.pages.values():
            try:
                p.refresh()
            except Exception as exc:  # noqa: BLE001
                self.log(f"Ошибка обновления страницы: {exc}", "bad")
        self._tick_header()

    # ---------------------------------------------------------------- busy UI
    def _busy_set(self, key, on, text=""):
        """Помечает кнопку занятой: блокирует и показывает подпись."""
        entry = self._busy.get(key)
        if not entry:
            return
        widget, original = entry
        try:
            widget.setEnabled(not on)
            if on and text:
                widget.setText("  " + text)
            elif not on:
                widget.setText(original)
        except RuntimeError:
            self._busy.pop(key, None)

    def track(self, key, widget):
        """Регистрирует кнопку для индикации занятости."""
        self._busy[key] = (widget, widget.text())
        return widget

    def run_async(self, key, work, on_done=None, on_error=None, busy_text="Выполняется…",
                  dialog_errors=True):
        """Единая обёртка: занятость кнопки, журнал, диалог ошибки."""
        self._busy_set(key, True, busy_text)

        def finish():
            self._busy_set(key, False)

        def ok(result):
            finish()
            if on_done:
                on_done(result)

        def bad(message):
            finish()
            self.log("Ошибка: " + message, "bad")
            if on_error:
                on_error(message)
            if dialog_errors:
                QMessageBox.critical(self, "Ошибка", message)

        Task(work, ok, bad, log_sink=self.log).start()

    # ---------------------------------------------------------------- cloudflare data
    def load_cloudflare_state(self, on_done=None):
        """Читает с Cloudflare: точку DNS (DoH/DoT), правила и списки доменов."""

        def work():
            if not self.cfg.account_id or not self.cfg.api_token:
                return None
            client = self.core.CloudflareGatewaySetup(
                self.cfg.account_id, self.cfg.api_token, timeout=10.0)
            t0 = time.time()
            client.verify_token()
            latency = int((time.time() - t0) * 1000)

            locations = client._api_call("locations").get("result") or []
            rules = client._api_call("rules").get("result") or []
            lists = client._api_call("lists").get("result") or []

            doh = ""
            if locations and locations[0].get("doh_subdomain"):
                doh = f"https://{locations[0]['doh_subdomain']}.cloudflare-gateway.com/dns-query"
            dot = doh.split("//", 1)[1].split("/")[0] if doh else ""

            override_rules = []
            for r in rules:
                if r.get("action") != "override":
                    continue
                override_rules.append({
                    "name": r.get("name"),
                    "enabled": bool(r.get("enabled")),
                    "ips": (r.get("rule_settings") or {}).get("override_ips") or [],
                })
            domain_lists = [
                {"name": lst.get("name"), "count": int(lst.get("count") or 0)}
                for lst in lists if lst.get("type") == "DOMAIN"
            ]
            return {
                "conn": {"doh_url": doh, "dot_host": dot,
                         "api_latency_ms": latency, "api_ok": True},
                "rules": override_rules,
                "lists": domain_lists,
                "total_items": sum(x["count"] for x in domain_lists),
                "rules_total": len(rules),
                "doh_ok": None,
            }

        def done(info):
            if info:
                self.conn = info["conn"]
                self.cf_rules = info["rules"]
                self.cf_lists = info["lists"]
                self.cf_total_items = info["total_items"]
                self.cf_rules_total = info["rules_total"]
                self.log(f"Cloudflare: правил {len(self.cf_rules)}, "
                         f"доменов {self.cf_total_items}, DoH получен", "ok")
            else:
                self.log("Cloudflare: ключи не заданы", "bad")
            self._tick_header()
            self.refresh_all()
            if on_done:
                on_done(info)

        def bad(message):
            self.conn = {"doh_url": "", "dot_host": "", "api_latency_ms": None, "api_ok": False}
            self.log("Cloudflare недоступен: " + message, "bad")
            self._tick_header()
            self.refresh_all()
            if on_done:
                on_done(None)

        Task(work, done, bad, log_sink=self.log).start()

    def _load_ui_settings(self):
        try:
            path = self.cfg.path.parent / "ui.json"
            if path.exists():
                return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
        return {}

    def setting(self, key, default=True):
        return self._ui.get(key, default)

    def set_setting(self, key, value):
        self._ui[key] = value
        try:
            path = self.cfg.path.parent / "ui.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(self._ui, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    # ---------------------------------------------------------------- dialogs
    def alert(self, title, message):
        QMessageBox.warning(self, title, message)

    def confirm(self, title, message) -> bool:
        return QMessageBox.question(self, title, message) == QMessageBox.Yes

    def pick_group(self, title):
        labels = [g["label"] for g in self.groups]
        if not labels:
            return None
        item, ok = QInputDialog.getItem(self, title, "Группа:", labels, 0, False)
        if not ok:
            return None
        return next((g for g in self.groups if g["label"] == item), None)

    # ---------------------------------------------------------------- логи
    def log(self, text, kind="info"):
        stamp = time.strftime("%H:%M:%S")
        line = f"[{stamp}] {text}"
        self.log_lines.append(line)
        if self.logs_dialog is not None:
            self.logs_dialog.append(line)

    def show_logs(self):
        if self.logs_dialog is None:
            self.logs_dialog = LogsDialog(self, self.log_lines)
        self.logs_dialog.show()
        self.logs_dialog.raise_()
        self.logs_dialog.activateWindow()

    # ---------------------------------------------------------------- действия
    def toggle_group(self, list_name, value):
        self.cfg.enabled_overrides[list_name] = bool(value)
        self.cfg.save()
        self.log(("Включена" if value else "Выключена") + " группа " + list_name, "ok")
        self.refresh_all()

    def set_relay(self, list_name, ip):
        if not self.core.is_valid_ipv4(ip):
            self.alert("Relay IP", "Некорректный IPv4-адрес")
            return False
        self.cfg.relay_overrides[list_name] = [ip]
        self.cfg.save()
        self.log(f"{list_name} → {ip}", "ok")
        self.refresh_all()
        return True

    def group_menu(self, list_name):
        g = next((x for x in self.groups if x["list_name"] == list_name), None)
        if not g:
            return
        menu = QMenu(self)
        menu.addAction("Редактировать домены", lambda: self.edit_group(list_name))
        menu.addAction("Изменить Relay IP", lambda: self._ask_relay(list_name))
        menu.addSeparator()
        if g.get("custom"):
            menu.addAction("Удалить группу", lambda: self.delete_group(list_name))
        menu.exec(self.cursor().pos())

    def _ask_relay(self, list_name):
        ip, ok = QInputDialog.getText(self, "Relay IP", "IPv4-адрес:")
        if ok and ip.strip():
            self.set_relay(list_name, ip.strip())

    def edit_group(self, list_name):
        g = next((x for x in self.groups if x["list_name"] == list_name), None)
        if not g:
            return
        dlg = GroupDialog(self, self.core, group=g, presets=self.core.RELAY_PRESETS)
        if dlg.exec() != QDialog.Accepted:
            return
        ip = dlg.relay_ip()
        if not self.core.is_valid_ipv4(ip):
            self.alert("Relay IP", "Некорректный IPv4-адрес")
            return
        domains, invalid = dlg.domains_list()
        if not domains:
            self.alert("Домены", "Не найдено ни одного корректного домена")
            return
        self.cfg.domain_overrides[list_name] = domains
        self.cfg.relay_overrides[list_name] = [ip]
        if g.get("custom"):
            for item in self.cfg.custom_groups:
                if item.get("list_name") == list_name:
                    item["label"] = dlg.name.text().strip() or item.get("label")
                    item["domains"] = domains
                    item["override_ips"] = [ip]
                    item["probe_domain"] = domains[0]
        self.cfg.save()
        self.log(f"Группа {g['label']} обновлена ({len(domains)} дом., {ip})", "ok")
        self.refresh_all()

    def add_group(self):
        dlg = GroupDialog(self, self.core, group=None, presets=self.core.RELAY_PRESETS)
        if dlg.exec() != QDialog.Accepted:
            return
        label = dlg.name.text().strip()
        if not label:
            self.alert("Группа", "Введите название группы")
            return
        domains, invalid = dlg.domains_list()
        if not domains:
            self.alert("Группа", "Не найдено ни одного корректного домена")
            return
        ip = dlg.relay_ip()
        if not self.core.is_valid_ipv4(ip):
            self.alert("Relay IP", "Некорректный IPv4-адрес")
            return
        existing = {g["list_name"] for g in self.groups}
        slug = self.core.make_safe_slug(label)
        list_name = f"Custom_{slug}_Domains"
        n = 2
        while list_name in existing:
            list_name = f"Custom_{slug}_{n}_Domains"
            n += 1
        self.cfg.custom_groups.append({
            "list_name": list_name, "rule_name": f"Custom {slug} Override",
            "label": label, "domains": domains, "override_ips": [ip],
            "default_enabled": True, "probe_domain": domains[0], "custom": True,
        })
        self.cfg.enabled_overrides[list_name] = True
        self.cfg.relay_overrides[list_name] = [ip]
        self.cfg.domain_overrides[list_name] = list(domains)
        self.cfg.save()
        self.log(f"Создана группа {label} ({len(domains)} дом.)", "ok")
        self.refresh_all()

    def delete_group(self, list_name):
        if not self.confirm("Удаление", "Удалить группу?"):
            return
        self.cfg.custom_groups = [g for g in self.cfg.custom_groups if g.get("list_name") != list_name]
        for store in (self.cfg.enabled_overrides, self.cfg.relay_overrides, self.cfg.domain_overrides):
            store.pop(list_name, None)
        self.cfg.save()
        self.log("Группа удалена: " + list_name, "ok")
        self.refresh_all()

    # --- сеть
    def verify_connection(self):
        self.load_cloudflare_state()

    def refresh_connection_and_data(self):
        self.load_cloudflare_state()

    def do_heal(self):
        def work():
            groups = self.cfg.build_groups()
            return self.core.auto_heal_relays(groups, self.cfg)

        def done(changed):
            if changed:
                self.log(f"Мёртвые релеи заменены в {changed} группе(ах)", "ok")
                QMessageBox.information(
                    self, "Автозамена",
                    f"Заменено групп: {changed}.\n\nПримените изменения кнопкой «Применить конфигурацию».")
            else:
                self.log("Все Relay IP отвечают — замены не требуются", "ok")
                QMessageBox.information(self, "Автозамена",
                                        "Все текущие Relay IP отвечают — замены не требуются.")
            self.refresh_all()

        self.run_async("heal", work, done, busy_text="Проверяю узлы…")

    def do_refresh_pool(self):
        import cf_relays

        def work():
            return cf_relays.refresh_and_apply(self.core)

        def done(info):
            presets = info.get("presets") or []
            checked = info.get("candidates") or 0
            self.log(f"Пул релеев: живых {len(presets)} из {checked} проверенных", "ok" if presets else "bad")
            self.refresh_all()
            if not presets:
                QMessageBox.warning(self, "Пул релеев",
                                    "Живых узлов не нашлось. Прежние адреса оставлены.")
            else:
                QMessageBox.information(
                    self, "Пул релеев",
                    f"Живых адресов: {len(presets)}.\n\n"
                    "Примените конфигурацию, чтобы Cloudflare начал использовать новые IP.")

        self.run_async("pool", work, done, busy_text="Собираю пул…")

    def _maybe_refresh_pool(self):
        try:
            import cf_relays
            age = cf_relays.pool_age_hours()
        except Exception:  # noqa: BLE001
            return
        if age is not None and age < cf_relays.MAX_AGE_HOURS:
            cf_relays.apply_pool_to_core(self.core)
            self.refresh_all()
            return
        if not self.cfg.account_id and age is None:
            return

        def work():
            return cf_relays.refresh_and_apply(self.core)

        def done(info):
            self.log(f"Пул релеев обновлён: живых {len(info.get('presets') or [])}", "ok")
            self.refresh_all()

        self.run_async("pool", work, done, busy_text="Проверяю пул…", dialog_errors=False)

    def do_diagnose(self):
        groups = self.cfg.build_groups()
        tasks = []
        for g in groups:
            host = g.get("probe_domain") or (g["domains"][0] if g["domains"] else "")
            for ip in g["override_ips"]:
                tasks.append((g["label"], ip, host))

        def work():
            def probe(task):
                label, ip, host = task
                if not host:
                    return {"label": label, "ip": ip, "host": "", "ok": False, "info": "нет probe-домена"}
                t0 = time.time()
                ok, info = self.core.probe_tls_endpoint(ip, host, 3.0)
                return {"label": label, "ip": ip, "host": host, "ok": ok, "info": info,
                        "ms": int((time.time() - t0) * 1000)}
            with ThreadPoolExecutor(max_workers=12) as pool:
                return list(pool.map(probe, tasks))

        def done(results):
            self.diag_results = results
            ok = sum(1 for r in results if r["ok"])
            self.last_diag = {"ts": time.strftime("%H:%M:%S"), "ok": ok, "total": len(results)}
            self.latency_history = [r["ms"] for r in results if r["ok"]] or self.latency_history
            self.log(f"Диагностика: {ok}/{len(results)} релеев отвечают",
                     "ok" if ok == len(results) else "bad")
            self.refresh_all()
            self.go("diag")
            self.pages["diag"].refresh()

        self.run_async("diag", work, done, busy_text="Проверяю…")

    def do_diagnose_and_go(self):
        self.do_diagnose()

    def do_apply(self):
        if not self.cfg.account_id or not self.cfg.api_token:
            self.alert("Профиль", "Сначала укажите Account ID и API Token в разделе «Профиль».")
            self.go("profile")
            return

        def work():
            client = self.core.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token)
            groups = self.cfg.build_groups()
            healed = self.core.auto_heal_relays(groups, self.cfg)
            if healed:
                groups = self.cfg.build_groups()
            client.run(groups=groups, interactive_groups=False, interactive_cleanup=False)
            loc = client.get_or_create_location("home")
            return {"healed": healed, "location": loc or {}}

        def done(result):
            loc = result.get("location") or {}
            sub = loc.get("doh_subdomain") or ""
            if sub:
                self.conn["doh_url"] = f"https://{sub}.cloudflare-gateway.com/dns-query"
                self.conn["dot_host"] = f"{sub}.cloudflare-gateway.com"
                self.conn["api_ok"] = True
            self.log("Готово. DoH: " + (self.conn.get("doh_url") or "—"), "ok")
            self.refresh_all()
            self.load_cloudflare_state()
            QMessageBox.information(
                self, "Готово",
                "Правила применены.\n\nDoH:\n" + (self.conn.get("doh_url") or "—") +
                "\n\nDoT:\n" + (self.conn.get("dot_host") or "—"))

        self.run_async("apply", work, done, busy_text="Применяю…")

    def _err(self, message):
        self.log("Ошибка: " + message, "bad")
        QMessageBox.critical(self, "Ошибка", message)

    def check_updates(self):
        def work():
            return self.core.fetch_latest_release_info(timeout=10)

        def done(rel):
            tag = rel.get("tag_name") or "?"
            current = self.core.parse_version(self.core.APP_VERSION)
            latest = self.core.parse_version(tag)
            has = latest > current
            lines = [f"Установлено:  v{self.core.APP_VERSION}",
                     f"Последний релиз: {tag}",
                     ""]
            if has:
                lines.append("→ Доступно обновление.")
            else:
                lines.append("→ У вас актуальная версия.")
            for asset in rel.get("assets") or []:
                if (asset.get("name") or "").lower().endswith(".exe"):
                    lines += ["", "Скачать:",
                              asset.get("browser_download_url") or ""]
                    break
            body = (rel.get("body") or "").strip()
            if body:
                lines += ["", "Что нового:"] + ["  " + ln for ln in body.splitlines()[:14]]
            text = "\n".join(lines)
            page = self.pages["settings"]
            if hasattr(page, "upd_out"):
                page.upd_out.setPlainText(text)
            self.log(("Доступна версия " + tag) if has else "Обновлений нет", "ok" if has else "info")

        self.run_async("updates", work, done, busy_text="Проверяю…")

    def sync_data(self):
        def work():
            return self.core.refresh_data_from_repo(timeout=15.0)

        def done(info):
            msg = (f"Обновлено из репозитория:\nгрупп: {info['groups']}\nRelay IP: {info['presets']}"
                   + (f"\nверсия данных: {info['updated']}" if info.get("updated") else "")
                   + "\n\nЛокальные правки сохранены и приоритетнее.")
            self.log(f"Данные из репозитория: {info['groups']} групп", "ok")
            self.refresh_all()
            QMessageBox.information(self, "Данные", msg)

        self.run_async("sync", work, done, busy_text="Загружаю…")

    def export_data(self):
        payload = self.core.export_data_payload()
        path, _ = QFileDialog.getSaveFileName(
            self, "Экспорт данных", f"cf-data-{payload['updated']}.json", "JSON (*.json)")
        if not path:
            return
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)
        self.log("Данные экспортированы: " + path, "ok")
        QMessageBox.information(self, "Экспорт",
                                "Файл сохранён.\n\nРазделите его на data/groups.json (groups) "
                                "и data/relays.json (presets) при коммите.")

    def cf_status(self):
        def work():
            client = self.core.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token, timeout=12.0)
            rules = sorted(client._api_call("rules").get("result") or [],
                           key=lambda r: r.get("precedence") or 0)
            lists = client._api_call("lists").get("result") or []
            locs = client._api_call("locations").get("result") or []

            out = []
            total = sum(int(l.get("count") or 0) for l in lists if l.get("type") == "DOMAIN")
            out.append(f"Списки доменов: занято {total} из 1000 записей")
            for lst in lists:
                if lst.get("type") == "DOMAIN":
                    out.append(f"  • {lst.get('name')} — {lst.get('count', 0)} дом.")
            out.append("")
            out.append(f"Правила Gateway ({len(rules)}):")
            for r in rules:
                ips = (r.get("rule_settings") or {}).get("override_ips") or []
                info = ", ".join(ips) if ips else str(r.get("action"))
                state = "ВКЛ" if r.get("enabled") else "ВЫКЛ"
                out.append(f"  [{r.get('precedence', '-')}] [{state}] {r.get('name')} → {info}")
            if locs:
                sub = locs[0].get("doh_subdomain")
                out.append("")
                out.append(f"Точка DNS: {locs[0].get('name')}")
                out.append(f"  DoH: https://{sub}.cloudflare-gateway.com/dns-query")
                out.append(f"  DoT: {sub}.cloudflare-gateway.com")
            return "\n".join(out)

        def done(text):
            self.pages["settings"].show_cf_output(text)
            self.log("Статус Cloudflare получен", "ok")

        self.run_async("cfstatus", work, done, busy_text="Запрашиваю…")

    def cf_cleanup(self):
        if not self.confirm("Очистка", "Удалить все DNS-правила и списки доменов?\n"
                                       "Точка DNS и адреса DoH/DoT сохранятся."):
            return

        def work():
            self.core.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token).cleanup_existing_settings()
            return "Готово."

        def done(_):
            self.log("Очистка выполнена", "ok")
            self.refresh_all()
            self.load_cloudflare_state()

        self.run_async("cfcleanup", work, done, busy_text="Удаляю…")

    def set_autostart(self, enabled: bool):
        """Автозапуск при входе в Windows (HKCU\\...\\Run)."""
        if os.name != "nt":
            self.log("Автозапуск поддерживается только в Windows", "bad")
            return False
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                                 r"Software\Microsoft\Windows\CurrentVersion\Run",
                                 0, winreg.KEY_SET_VALUE)
            name = "CloudflareDNSManager"
            try:
                if enabled:
                    target = sys.executable
                    if getattr(sys, "frozen", False):
                        cmd = f'"{target}"'
                    else:
                        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "setup_cf_dns.py")
                        cmd = f'"{target}" "{script}"'
                    winreg.SetValueEx(key, name, 0, winreg.REG_SZ, cmd)
                    self.log("Автозапуск включён", "ok")
                else:
                    try:
                        winreg.DeleteValue(key, name)
                        self.log("Автозапуск выключен", "ok")
                    except FileNotFoundError:
                        pass
            finally:
                winreg.CloseKey(key)
            return True
        except Exception as exc:  # noqa: BLE001
            self.log(f"Автозапуск: {exc}", "bad")
            return False


from concurrent.futures import ThreadPoolExecutor  # noqa: E402


def run_qt() -> None:
    QApplication.setApplicationName("Cloudflare DNS Manager")
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(build_qss())
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
