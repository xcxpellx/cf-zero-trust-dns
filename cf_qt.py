#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Главное окно PySide6-приложения Cloudflare DNS Manager (Zero Trust DNS)."""

import importlib
import json
import sys
import time
from pathlib import Path

from PySide6.QtCore import QSize, Qt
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
        self._ui = self._load_ui_settings()

        self.setWindowTitle("Cloudflare DNS Manager — Zero Trust DNS")
        self.resize(1380, 900)
        self.setMinimumSize(1080, 700)
        self._build()
        self.go(self.page)
        self.refresh_all()
        self.verify_connection()
        self._tick_header()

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
        tbox.addWidget(self.title)
        tbox.addWidget(self.subtitle)
        head.addLayout(tbox)
        head.addStretch(1)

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
            self.actions.addWidget(mk("Обновить", "secondary", self.refresh_connection_and_data, "refresh"))
            self.actions.addWidget(mk("Быстрая настройка", "primary", self.do_apply, "bolt"))
        elif key == "groups":
            self.actions.addWidget(mk("Добавить группу", "primary", self.add_group, "plus"))
        elif key == "relays":
            self.actions.addWidget(mk("Проверить все IP", "secondary", self.do_diagnose, "activity"))
        elif key == "profile":
            self.actions.addWidget(mk("Проверить подключение", "secondary", self.verify_connection, "refresh"))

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
        def work():
            if not self.cfg.account_id or not self.cfg.api_token:
                return {"doh_url": "", "dot_host": "", "api_latency_ms": None, "api_ok": False}
            last = None
            for attempt in range(3):
                try:
                    t0 = time.time()
                    client = self.core.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token, timeout=8.0)
                    client.verify_token()
                    latency = int((time.time() - t0) * 1000)
                    doh = ""
                    try:
                        doh = client.get_existing_doh_url()
                    except Exception:
                        pass
                    dot = doh.split("//", 1)[1].split("/")[0] if doh else ""
                    return {"doh_url": doh, "dot_host": dot, "api_latency_ms": latency, "api_ok": True}
                except Exception as exc:  # noqa: BLE001
                    last = exc
                    if attempt < 2:
                        time.sleep(1.0)
            print(f"Подключение не подтверждено: {last}")
            return {"doh_url": "", "dot_host": "", "api_latency_ms": None, "api_ok": False}

        def done(info):
            self.conn = info
            self._tick_header()
            self.refresh_all()

        Task(work, done, log_sink=self.log).start()

    def refresh_connection_and_data(self):
        self.verify_connection()
        self.refresh_all()

    def do_heal(self):
        def work():
            groups = self.cfg.build_groups()
            return self.core.auto_heal_relays(groups, self.cfg)

        def done(changed):
            if changed:
                self.log(f"Мёртвые релеи заменены в {changed} группе(ах)", "ok")
            else:
                self.log("Все Relay IP отвечают — замены не требуются", "ok")
            self.refresh_all()

        self.log("Автозамена мёртвых релеев…", "info")
        Task(work, done, log_sink=self.log).start()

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
            self.log(f"Диагностика: {ok}/{len(results)} релеев отвечают", "ok" if ok == len(results) else "bad")
            self.refresh_all()
            self.go("diag")

        self.log("Проверяю Relay IP…", "info")
        Task(work, done, log_sink=self.log).start()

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
            QMessageBox.information(
                self, "Готово",
                "Правила применены.\n\nDoH:\n" + (self.conn.get("doh_url") or "—") +
                "\n\nDoT:\n" + (self.conn.get("dot_host") or "—"))

        self.log("Быстрая настройка…", "info")
        Task(work, done, self._err, log_sink=self.log).start()

    def _err(self, message):
        self.log("Ошибка: " + message, "bad")
        QMessageBox.critical(self, "Ошибка", message)

    def check_updates(self):
        def work():
            return self.core.fetch_latest_release_info(timeout=8)

        def done(rel):
            tag = rel.get("tag_name") or "?"
            has = self.core.parse_version(tag) > self.core.parse_version(self.core.APP_VERSION)
            lines = [f"Установлено: v{self.core.APP_VERSION}", f"Последний релиз: {tag}",
                     "→ Доступно обновление" if has else "→ У вас актуальная версия"]
            for asset in rel.get("assets") or []:
                if (asset.get("name") or "").lower().endswith(".exe"):
                    lines.append("Скачать: " + (asset.get("browser_download_url") or ""))
                    break
            body = (rel.get("body") or "").strip()
            if body:
                lines += ["", "Что нового:"] + ["  " + ln for ln in body.splitlines()[:10]]
            text = "\n".join(lines)
            self.log(("Доступна версия " + tag) if has else "Обновлений нет", "ok" if has else "info")
            page = self.pages["settings"]
            if hasattr(page, "upd_out"):
                page.upd_out.setPlainText(text)

        self.log("Проверяю релизы…", "info")
        Task(work, done, lambda m: self.log("Ошибка обновлений: " + m, "bad"), log_sink=self.log).start()

    def sync_data(self):
        def work():
            return self.core.refresh_data_from_repo(timeout=12.0)

        def done(info):
            msg = (f"Обновлено из репозитория:\nгрупп: {info['groups']}\nRelay IP: {info['presets']}"
                   + (f"\nверсия данных: {info['updated']}" if info.get("updated") else "")
                   + "\n\nЛокальные правки сохранены и приоритетнее.")
            self.log(f"Данные из репозитория: {info['groups']} групп", "ok")
            self.refresh_all()
            QMessageBox.information(self, "Данные", msg)

        self.log("Загружаю data/*.json…", "info")
        Task(work, done, self._err, log_sink=self.log).start()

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
            client = self.core.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token)
            client.print_status()

        self.log("Запрашиваю статус Cloudflare…", "info")
        Task(work, None, self._err, log_sink=self.log).start()

    def cf_cleanup(self):
        if not self.confirm("Очистка", "Удалить все DNS-правила и списки доменов?\n"
                                       "Точка DNS и адреса DoH/DoT сохранятся."):
            return

        def work():
            self.core.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token).cleanup_existing_settings()

        Task(work, lambda r: (self.log("Очистка выполнена", "ok"), self.refresh_all()),
             self._err, log_sink=self.log).start()


from concurrent.futures import ThreadPoolExecutor  # noqa: E402


def run_qt() -> None:
    QApplication.setApplicationName("Cloudflare DNS Manager")
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(build_qss())
    win = MainWindow()
    win.show()
    sys.exit(app.exec())
