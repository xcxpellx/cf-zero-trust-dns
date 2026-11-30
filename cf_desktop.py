#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Десктоп-интерфейс Cloudflare DNS Manager (Tkinter, только стандартная библиотека).

Полноценное окно приложения: сайдбар с навигацией, карточки состояния,
таблица доменных групп с тумблерами, панель подключения (DoH/DoT),
диагностика, профиль и настройки. Сетевые операции выполняются в фоне,
интерфейс не блокируется.
"""

import contextlib
import io
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk

# ----------------------------------------------------------------------------
# Палитра и метрики
# ----------------------------------------------------------------------------
C = {
    "bg": "#0b1119",
    "sidebar": "#080d15",
    "panel": "#111a26",
    "panel2": "#0e1622",
    "line": "#1d2836",
    "line2": "#16202c",
    "text": "#e8edf5",
    "muted": "#8a97ab",
    "dim": "#5f6c80",
    "orange": "#f6821f",
    "orange_h": "#ff9a3c",
    "green": "#22c55e",
    "red": "#ef5350",
    "blue": "#3b82f6",
    "indigo": "#6366f1",
    "violet": "#a855f7",
    "row": "#0f1926",
    "input": "#0a1220",
}
FONT = "Segoe UI"
GROUP_COLORS = ["#8b5cf6", "#6366f1", "#22c55e", "#f59e0b", "#0ea5e9",
                "#ec4899", "#14b8a6", "#a3e635", "#f97316"]

PAGES = [
    ("overview", "Обзор", "Состояние DNS", "Управление защищённым DNS-шлюзом Cloudflare"),
    ("groups", "Доменные группы", "Доменные группы", "Состав групп, домены и включение правил"),
    ("relays", "Relay IP", "Relay IP", "Адреса зарубежных узлов для DNS Override"),
    ("diag", "Диагностика", "Диагностика", "Живая проверка доступности Relay IP и шлюза"),
    ("profile", "Профиль", "Профиль", "Account ID и API Token Cloudflare Zero Trust"),
    ("settings", "Настройки", "Настройки", "Состояние аккаунта, данные и обновления"),
]


def _load_core():
    mod = sys.modules.get("__main__")
    if mod is not None and hasattr(mod, "CloudflareGatewaySetup") and hasattr(mod, "AppConfig"):
        return mod
    import importlib
    return importlib.import_module("setup_cf_dns")


CORE = _load_core()

# stdout перехватывается только на время фоновой операции (по одному).
_CAPTURE_LOCK = threading.Lock()


# ----------------------------------------------------------------------------
# Мелкие помощники рисования
# ----------------------------------------------------------------------------
def _rounded(canvas, x1, y1, x2, y2, r, **kw):
    points = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
        x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kw)


class Switch:
    """Рисованный тумблер в стиле макета."""

    def __init__(self, parent, value, command, bg):
        self.value = bool(value)
        self.command = command
        self.cv = tk.Canvas(parent, width=40, height=23, bg=bg, highlightthickness=0, cursor="hand2")
        self.cv.bind("<Button-1>", self._toggle)
        self._draw()

    def _draw(self):
        self.cv.delete("all")
        track = C["green"] if self.value else "#26313f"
        _rounded(self.cv, 1, 1, 39, 22, 10, fill=track, outline="")
        x = 26 if self.value else 4
        self.cv.create_oval(x, 4, x + 15, 19, fill="#ffffff" if self.value else "#8ea0b6", outline="")

    def _toggle(self, _evt=None):
        self.value = not self.value
        self._draw()
        if self.command:
            self.command(self.value)

    def set(self, value):
        self.value = bool(value)
        self._draw()


def flat_button(parent, text, command, kind="ghost", width=None, font_size=10, padx=14, pady=7):
    if kind == "primary":
        bg, fg, hover = C["orange"], "#22160a", C["orange_h"]
    elif kind == "danger":
        bg, fg, hover = "#1b1013", "#fca5a5", "#261417"
    else:
        bg, fg, hover = "#111b28", "#c6d2e2", "#16222f"
    btn = tk.Button(
        parent, text=text, command=command, bg=bg, fg=fg,
        activebackground=hover, activeforeground=fg,
        relief="flat", bd=0, cursor="hand2",
        font=(FONT, font_size, "bold" if kind == "primary" else "normal"),
        padx=padx, pady=pady, width=width if width else 0,
        highlightthickness=1, highlightbackground=C["line"], highlightcolor=C["line"],
    )
    btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
    btn.bind("<Leave>", lambda e: btn.configure(bg=bg))
    return btn


def link_button(parent, text, command, bg, color="#7aa2ff"):
    lbl = tk.Label(parent, text=text, bg=bg, fg=color, cursor="hand2",
                   font=(FONT, 9, "bold"))
    lbl.bind("<Button-1>", lambda e: command())
    lbl.bind("<Enter>", lambda e: lbl.configure(fg="#a8c2ff"))
    lbl.bind("<Leave>", lambda e: lbl.configure(fg=color))
    return lbl


def draw_icon(canvas, kind, color, size=18, width=1.6):
    """Рисует простые иконки примитивами (шрифтовые глифы на Windows ненадёжны)."""
    s = size
    p = lambda *v: [round(x * s, 1) for x in v]
    shp = dict(fill="", outline=color, width=width)
    ln = dict(fill=color, width=width, capstyle="round", joinstyle="round")
    if kind == "shield":
        canvas.create_polygon(p(0.5, 0.12, 0.88, 0.28, 0.88, 0.55, 0.5, 0.9, 0.12, 0.55, 0.12, 0.28), **shp)
        canvas.create_line(p(0.32, 0.5, 0.45, 0.63, 0.7, 0.38), **ln)
    elif kind == "grid":
        for x, y in ((0.12, 0.12), (0.56, 0.12), (0.12, 0.56), (0.56, 0.56)):
            canvas.create_rectangle(p(x, y, x + 0.32, y + 0.32), **shp)
    elif kind == "server":
        canvas.create_rectangle(p(0.1, 0.12, 0.9, 0.44), **shp)
        canvas.create_rectangle(p(0.1, 0.56, 0.9, 0.88), **shp)
        canvas.create_oval(p(0.18, 0.24, 0.26, 0.32), fill=color, outline="")
        canvas.create_oval(p(0.18, 0.68, 0.26, 0.76), fill=color, outline="")
    elif kind == "cloud":
        canvas.create_oval(p(0.18, 0.36, 0.58, 0.72), **shp)
        canvas.create_oval(p(0.4, 0.22, 0.78, 0.62), **shp)
        canvas.create_oval(p(0.58, 0.4, 0.9, 0.72), **shp)
        canvas.create_line(p(0.28, 0.72, 0.82, 0.72), **ln)
    elif kind == "home":
        canvas.create_line(p(0.12, 0.52, 0.5, 0.16, 0.88, 0.52), **ln)
        canvas.create_line(p(0.24, 0.48, 0.24, 0.86, 0.76, 0.86, 0.76, 0.48), **ln)
    elif kind == "layers":
        canvas.create_line(p(0.12, 0.34, 0.5, 0.14, 0.88, 0.34, 0.5, 0.54, 0.12, 0.34), **ln)
        canvas.create_line(p(0.12, 0.58, 0.5, 0.78, 0.88, 0.58), **ln)
        canvas.create_line(p(0.12, 0.78, 0.5, 0.94, 0.88, 0.78), **ln)
    elif kind == "activity":
        canvas.create_line(p(0.08, 0.55, 0.3, 0.55, 0.42, 0.2, 0.6, 0.85, 0.72, 0.55, 0.92, 0.55), **ln)
    elif kind == "user":
        canvas.create_oval(p(0.34, 0.12, 0.66, 0.44), **shp)
        canvas.create_arc(p(0.14, 0.52, 0.86, 1.1), start=0, extent=180, style="arc", **shp)
    elif kind == "gear":
        canvas.create_oval(p(0.34, 0.34, 0.66, 0.66), **shp)
        for a in ((0.5, 0.06, 0.5, 0.2), (0.5, 0.8, 0.5, 0.94), (0.06, 0.5, 0.2, 0.5), (0.8, 0.5, 0.94, 0.5)):
            canvas.create_line(p(*a), **ln)
    elif kind == "list":
        for y in (0.24, 0.5, 0.76):
            canvas.create_line(p(0.32, y, 0.92, y), **ln)
            canvas.create_oval(p(0.08, y - 0.06, 0.18, y + 0.04), fill=color, outline="")
    elif kind == "wifi":
        canvas.create_arc(p(0.08, 0.2, 0.92, 1.0), start=45, extent=90, style="arc", **shp)
        canvas.create_arc(p(0.26, 0.4, 0.74, 0.92), start=45, extent=90, style="arc", **shp)
        canvas.create_oval(p(0.44, 0.76, 0.56, 0.88), fill=color, outline="")


class ScrollFrame(tk.Frame):
    """Прокручиваемый контейнер для страницы."""

    def __init__(self, parent, bg):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        self.vbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.body = tk.Frame(self.canvas, bg=bg)
        self._win = self.canvas.create_window((0, 0), window=self.body, anchor="nw")
        self.canvas.configure(yscrollcommand=self.vbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.body.bind("<Configure>", self._on_body)
        self.canvas.bind("<Configure>", self._on_canvas)
        self.canvas.bind("<Enter>", lambda e: self.canvas.bind_all("<MouseWheel>", self._wheel))
        self.canvas.bind("<Leave>", lambda e: self.canvas.unbind_all("<MouseWheel>"))

    def _on_body(self, _e=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas(self, evt):
        self.canvas.itemconfigure(self._win, width=evt.width)

    def _wheel(self, evt):
        self.canvas.yview_scroll(int(-1 * (evt.delta / 120)), "units")


# ----------------------------------------------------------------------------
# Приложение
# ----------------------------------------------------------------------------
class DesktopApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.cfg = CORE.AppConfig()
        self.groups = []
        self.conn = {"doh_url": "", "dot_host": "", "api_latency_ms": None, "api_ok": False}
        self.last_diag = None
        self.diag_results = []
        self.page = "overview"
        self.log_lines = []
        self.log_visible = False
        self.sel_group = None
        self.busy = 0

        self._init_window()
        self._init_fonts()
        self._build_shell()
        self.refresh(rebuild=True)
        self._load_connection_async()

    # ---------------- окно ----------------
    def _init_window(self):
        self.root.title("Cloudflare DNS Manager — Zero Trust DNS")
        self.root.configure(bg=C["bg"])
        w, h = 1240, 840
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{max(0,(sw-w)//2)}+{max(0,(sh-h)//2-20)}")
        self.root.minsize(1020, 660)
        try:
            self.root.tk.call("tk", "scaling", 1.25)
        except Exception:
            pass

    def _init_fonts(self):
        self.f_title = (FONT, 19, "bold")
        self.f_sub = (FONT, 10)
        self.f_h2 = (FONT, 11, "bold")
        self.f_body = (FONT, 10)
        self.f_small = (FONT, 9)
        self.f_tiny = (FONT, 8)
        self.f_num = (FONT, 16, "bold")
        self.f_mono = ("Consolas", 9)

    # ---------------- каркас ----------------
    def _build_shell(self):
        self.sidebar = tk.Frame(self.root, bg=C["sidebar"], width=252)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        right = tk.Frame(self.root, bg=C["bg"])
        right.pack(side="left", fill="both", expand=True)

        self.header = tk.Frame(right, bg=C["bg"])
        self.header.pack(fill="x", padx=26, pady=(20, 12))
        self._build_header()

        self.content = tk.Frame(right, bg=C["bg"])
        self.content.pack(fill="both", expand=True, padx=26, pady=(0, 6))

        self.log_frame = tk.Frame(right, bg="#070c13", height=132)
        self.log_text = tk.Text(self.log_frame, bg="#070c13", fg="#9fb0c8", bd=0,
                                font=("Consolas", 9), height=7, wrap="word")
        self.log_text.pack(side="left", fill="both", expand=True, padx=(16, 0), pady=8)

    def _build_sidebar(self):
        brand = tk.Frame(self.sidebar, bg=C["sidebar"])
        brand.pack(fill="x", padx=20, pady=(24, 20))
        logo = tk.Canvas(brand, width=44, height=32, bg=C["sidebar"], highlightthickness=0)
        logo.pack(side="left", padx=(0, 12))
        logo.create_oval(2, 12, 30, 30, fill=C["orange"], outline="")
        logo.create_oval(14, 6, 36, 26, fill=C["orange"], outline="")
        logo.create_oval(22, 14, 42, 30, fill=C["orange"], outline="")
        txt = tk.Frame(brand, bg=C["sidebar"])
        txt.pack(side="left")
        tk.Label(txt, text="Cloudflare", bg=C["sidebar"], fg=C["text"],
                 font=(FONT, 12, "bold")).pack(anchor="w")
        tk.Label(txt, text="DNS Manager", bg=C["sidebar"], fg=C["text"],
                 font=(FONT, 12, "bold")).pack(anchor="w")
        tk.Label(txt, text="Zero Trust DNS", bg=C["sidebar"], fg=C["muted"],
                 font=self.f_tiny).pack(anchor="w", pady=(4, 0))

        nav = tk.Frame(self.sidebar, bg=C["sidebar"])
        nav.pack(fill="x", padx=10, pady=(4, 0))
        self.nav_items = {}
        icons = {"overview": "home", "groups": "layers", "relays": "server",
                 "diag": "activity", "profile": "user", "settings": "gear"}
        for key, label, _t, _s in PAGES:
            row = tk.Frame(nav, bg=C["sidebar"], cursor="hand2")
            row.pack(fill="x", pady=1)
            bar = tk.Frame(row, bg=C["sidebar"], width=3)
            bar.pack(side="left", fill="y")
            inner = tk.Frame(row, bg=C["sidebar"])
            inner.pack(side="left", fill="x", expand=True)
            ic = tk.Canvas(inner, width=19, height=19, bg=C["sidebar"], highlightthickness=0)
            ic.pack(side="left", padx=(12, 10), pady=9)
            draw_icon(ic, icons.get(key, "list"), "#9aa8bd", size=19)
            lbl = tk.Label(inner, text=label, bg=C["sidebar"], fg="#9aa8bd", font=self.f_body)
            lbl.pack(side="left", pady=9)
            self.nav_items[key] = (row, bar, inner, ic, lbl)
            for widget in (row, inner, lbl):
                widget.bind("<Button-1>", lambda e, k=key: self.go(k))
            ic.bind("<Button-1>", lambda e, k=key: self.go(k))
            row.bind("<Enter>", lambda e, k=key: self._nav_hover(k, True))
            row.bind("<Leave>", lambda e, k=key: self._nav_hover(k, False))

        foot = tk.Frame(self.sidebar, bg=C["sidebar"])
        foot.pack(side="bottom", fill="x", padx=16, pady=16)
        card = tk.Frame(foot, bg="#0c1420", highlightthickness=1, highlightbackground=C["line2"])
        card.pack(fill="x")
        shield = tk.Canvas(card, width=17, height=17, bg="#0c1420", highlightthickness=0)
        shield.pack(side="left", padx=(12, 9), pady=10)
        draw_icon(shield, "shield", "#8a97ab", size=17)
        box = tk.Frame(card, bg="#0c1420")
        box.pack(side="left", pady=9)
        tk.Label(box, text="Cloudflare Zero Trust", bg="#0c1420", fg="#b8c4d6",
                 font=self.f_tiny).pack(anchor="w")
        self.ver_lbl = tk.Label(box, text="v" + CORE.APP_VERSION, bg="#0c1420",
                                fg=C["dim"], font=self.f_tiny)
        self.ver_lbl.pack(anchor="w")

    def _nav_hover(self, key, on):
        if key == self.page:
            return
        bg = "#0e1723" if on else C["sidebar"]
        row, bar, inner, ic, lbl = self.nav_items[key]
        for widget in (row, inner, lbl):
            widget.configure(bg=bg)
        ic.configure(bg=bg)
        ic.delete("all")
        icons = {"overview": "home", "groups": "layers", "relays": "server",
                 "diag": "activity", "profile": "user", "settings": "gear"}
        draw_icon(ic, icons.get(key, "list"), "#cdd7e6" if on else "#9aa8bd", size=19)

    def _nav_style(self):
        icons = {"overview": "home", "groups": "layers", "relays": "server",
                 "diag": "activity", "profile": "user", "settings": "gear"}
        for key, (row, bar, inner, ic, lbl) in self.nav_items.items():
            active = key == self.page
            bg = "#141e2d" if active else C["sidebar"]
            for widget in (row, inner, lbl):
                widget.configure(bg=bg)
            bar.configure(bg=C["orange"] if active else bg)
            lbl.configure(fg="#ffffff" if active else "#9aa8bd")
            ic.configure(bg=bg)
            ic.delete("all")
            draw_icon(ic, icons.get(key, "list"),
                      C["orange"] if active else "#9aa8bd", size=19)

    def _build_header(self):
        left = tk.Frame(self.header, bg=C["bg"])
        left.pack(side="left", anchor="w")
        self.title_lbl = tk.Label(left, text="Состояние DNS", bg=C["bg"], fg=C["text"],
                                  font=self.f_title)
        self.title_lbl.pack(anchor="w")
        self.sub_lbl = tk.Label(left, text="", bg=C["bg"], fg=C["muted"], font=self.f_sub)
        self.sub_lbl.pack(anchor="w", pady=(2, 0))

        right = tk.Frame(self.header, bg=C["bg"])
        right.pack(side="right", anchor="e")
        self.pill = tk.Label(right, text="проверка…", bg="#0f1825", fg=C["muted"],
                             font=(FONT, 9, "bold"), padx=14, pady=5,
                             highlightthickness=1, highlightbackground=C["line"])
        self.pill.pack(side="left", padx=(0, 14))
        self.apply_btn = flat_button(right, "Быстрая настройка", self.do_apply,
                                     kind="primary", font_size=10, padx=18, pady=8)
        self.apply_btn.pack(side="left")

    # ---------------- навигация ----------------
    def go(self, key):
        self.page = key
        self._nav_style()
        for p in PAGES:
            if p[0] == key:
                self.title_lbl.configure(text=p[2])
                self.sub_lbl.configure(text=p[3])
        self.refresh(rebuild=True)

    # ---------------- данные ----------------
    def refresh(self, rebuild=True):
        self.groups = self.cfg.build_groups()
        self._render_header()
        if rebuild:
            self._render_page()

    def _render_header(self):
        conn_ok = bool(self.conn.get("api_ok"))
        has = bool(self.cfg.api_token)
        if conn_ok:
            self.pill.configure(text="● Подключено", fg="#86efac", bg="#0d2016",
                                highlightbackground="#1c4a2c")
        elif has:
            self.pill.configure(text="● Не подключено", fg="#fca5a5", bg="#20100f",
                                highlightbackground="#5b1d1d")
        else:
            self.pill.configure(text="● Ключи не заданы", fg=C["muted"], bg="#0f1825",
                                highlightbackground=C["line"])

    def _page_frame(self):
        for child in self.content.winfo_children():
            child.destroy()
        scroller = ScrollFrame(self.content, C["bg"])
        scroller.pack(fill="both", expand=True)
        return scroller.body

    def _render_page(self):
        handler = {
            "overview": self._page_overview,
            "groups": self._page_groups,
            "relays": self._page_relays,
            "diag": self._page_diag,
            "profile": self._page_profile,
            "settings": self._page_settings,
        }.get(self.page)
        body = self._page_frame()
        if handler:
            handler(body)

    # ---------------- виджеты-панели ----------------
    def _panel(self, parent, expand=True):
        f = tk.Frame(parent, bg=C["panel"], highlightthickness=1,
                     highlightbackground=C["line"])
        f.pack(fill="x", pady=(0, 14))
        return f

    def _panel_head(self, panel, title, meta=""):
        head = tk.Frame(panel, bg=C["panel"])
        head.pack(fill="x", padx=16, pady=(13, 9))
        tk.Label(head, text=title, bg=C["panel"], fg=C["text"], font=self.f_h2).pack(side="left")
        if meta:
            lbl = tk.Label(head, text=meta, bg=C["panel"], fg=C["muted"], font=self.f_small)
            lbl.pack(side="right")
            return lbl
        return None

    # ---------------- ОБЗОР ----------------
    def _page_overview(self, body):
        active = sum(1 for g in self.groups if g["default_enabled"])
        relay_ips = []
        for g in self.groups:
            for ip in g["override_ips"]:
                if ip not in relay_ips:
                    relay_ips.append(ip)
        total_domains = sum(len(g["domains"]) for g in self.groups)

        stats = tk.Frame(body, bg=C["bg"])
        stats.pack(fill="x", pady=(0, 14))
        cards = [
            ("shield", C["green"], "#0f2419", "DNS Gateway",
             "Активен" if self.conn.get("api_ok") else "Не активен", C["green"]),
            ("grid", C["blue"], "#101c30", "Активные группы", f"{active} из {len(self.groups)}", None),
            ("server", C["indigo"], "#141529", "Relay IP", f"{len(relay_ips)} узла", None),
            ("cloud", C["violet"], "#1c1230", "Правила Cloudflare", f"{total_domains} / 1000", None),
        ]
        for i, (icon, ic_fg, ic_bg, label, value, value_fg) in enumerate(cards):
            card = tk.Frame(stats, bg="#121b28", highlightthickness=1, highlightbackground=C["line"])
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            stats.grid_columnconfigure(i, weight=1, uniform="stat")
            sq = tk.Canvas(card, width=46, height=46, bg=ic_bg, highlightthickness=0)
            sq.pack(side="left", padx=12, pady=12)
            draw_icon(sq, icon, ic_fg, size=24)
            box = tk.Frame(card, bg="#121b28")
            box.pack(side="left", pady=12)
            tk.Label(box, text=label, bg="#121b28", fg=C["muted"], font=self.f_small).pack(anchor="w")
            tk.Label(box, text=value, bg="#121b28", fg=value_fg or C["text"],
                     font=self.f_num).pack(anchor="w")

        cols = tk.Frame(body, bg=C["bg"])
        cols.pack(fill="x")
        cols.grid_columnconfigure(0, weight=3)
        cols.grid_columnconfigure(1, weight=2)

        left = tk.Frame(cols, bg=C["bg"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        right = tk.Frame(cols, bg=C["bg"])
        right.grid(row=0, column=1, sticky="nsew")

        panel = tk.Frame(left, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        panel.pack(fill="x")
        self._panel_head(panel, "Доменные группы", f"{active} из {len(self.groups)} активны")

        head = tk.Frame(panel, bg=C["panel"])
        head.pack(fill="x", padx=16)
        for text, weight in (("Группа", 5), ("Домены", 2), ("Relay IP", 2), ("Статус", 2)):
            tk.Label(head, text=text, bg=C["panel"], fg=C["dim"], font=self.f_tiny,
                     anchor="w" if text == "Группа" else "e").grid(
                row=0, column=len(head.grid_slaves()), sticky="ew")
        head.grid_columnconfigure(0, weight=5)
        head.grid_columnconfigure(1, weight=2)
        head.grid_columnconfigure(2, weight=2)
        head.grid_columnconfigure(3, weight=2)

        for idx, g in enumerate(self.groups):
            self._group_row(panel, g, idx)

        # панель подключения
        cp = tk.Frame(right, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        cp.pack(fill="x")
        self._panel_head(cp, "Подключение")
        self._conn_row(cp, "DoH URL:", self.conn.get("doh_url") or "—")
        self._conn_row(cp, "DoT хост:", self.conn.get("dot_host") or "—")
        tk.Frame(cp, bg=C["line2"], height=1).pack(fill="x", padx=16, pady=8)
        lat = self.conn.get("api_latency_ms")
        self._kv(cp, "Задержка:", (f"{lat} мс" if lat else "—"), C["green"])
        self._kv(cp, "Статус:", "Работает" if self.conn.get("api_ok") else "Нет связи",
                 C["green"] if self.conn.get("api_ok") else C["red"])
        tk.Frame(cp, bg=C["panel"], height=6).pack(fill="x")

        # последняя диагностика
        ld = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        ld.pack(fill="x", pady=(14, 0))
        inner = tk.Frame(ld, bg=C["panel"])
        inner.pack(fill="x", padx=16, pady=12)
        tk.Label(inner, text="Последняя диагностика", bg=C["panel"], fg=C["text"],
                 font=self.f_h2).pack(side="left")

        items = tk.Frame(inner, bg=C["panel"])
        items.pack(side="left", padx=24)
        api_ok = bool(self.conn.get("api_ok"))
        self._diag_badge(items, "Cloudflare API", "Успешно" if api_ok else "Ошибка", api_ok)
        if self.last_diag:
            self._diag_badge(items, "Relay IP",
                             f"{self.last_diag['ok']} из {self.last_diag['total']} доступны",
                             self.last_diag["ok"] == self.last_diag["total"])
        else:
            self._diag_badge(items, "Диагностика", "не запускалась", False)

        rightbox = tk.Frame(inner, bg=C["panel"])
        rightbox.pack(side="right")
        stamp = self.last_diag["ts"] if self.last_diag else "—"
        tk.Label(rightbox, text=f"Обновлено: {stamp}", bg=C["panel"], fg=C["muted"],
                 font=self.f_small).pack(side="left", padx=(0, 16))
        link_button(rightbox, "Открыть журнал →", self.toggle_log, C["panel"]).pack(side="left")

        tk.Label(body, text="i   Изменения применяются к Cloudflare Gateway",
                 bg=C["bg"], fg=C["dim"], font=self.f_small).pack(anchor="w", pady=(12, 20))

    def _group_row(self, parent, g, idx):
        row = tk.Frame(parent, bg=C["panel"])
        row.pack(fill="x", padx=16)
        tk.Frame(row, bg=C["line2"], height=1).pack(side="top", fill="x")
        inner = tk.Frame(row, bg=C["panel"])
        inner.pack(fill="x", pady=7)
        inner.grid_columnconfigure(0, weight=5)
        inner.grid_columnconfigure(1, weight=2)
        inner.grid_columnconfigure(2, weight=2)
        inner.grid_columnconfigure(3, weight=2)

        name = tk.Frame(inner, bg=C["panel"])
        name.grid(row=0, column=0, sticky="w")
        dot = tk.Label(name, text=(g["label"][:1] or "?").upper(), bg=GROUP_COLORS[idx % len(GROUP_COLORS)],
                       fg="#0b1119", font=(FONT, 8, "bold"), width=2, height=1)
        dot.pack(side="left", padx=(0, 8))
        tk.Label(name, text=g["label"], bg=C["panel"], fg=C["text"], font=self.f_body).pack(side="left")

        tk.Label(inner, text=f"{len(g['domains'])} дом.", bg=C["panel"], fg=C["muted"],
                 font=self.f_small).grid(row=0, column=1, sticky="e")
        tk.Label(inner, text=f"{len(g['override_ips'])} IP" if g["override_ips"] else "—",
                 bg=C["panel"], fg=C["muted"], font=self.f_small).grid(row=0, column=2, sticky="e")
        SW = tk.Frame(inner, bg=C["panel"])
        SW.grid(row=0, column=3, sticky="e")
        Switch(SW, g["default_enabled"], lambda v, ln=g["list_name"]: self._toggle_group(ln, v),
               C["panel"]).cv.pack()

    def _conn_row(self, parent, label, value):
        box = tk.Frame(parent, bg=C["panel"])
        box.pack(fill="x", padx=16, pady=(0, 8))
        tk.Label(box, text=label, bg=C["panel"], fg=C["muted"], font=self.f_small).pack(anchor="w")
        line = tk.Frame(box, bg=C["panel"])
        line.pack(fill="x", pady=(3, 0))
        ent = tk.Entry(line, bg=C["input"], fg="#bcd2f0", relief="flat", font=self.f_mono,
                       highlightthickness=1, highlightbackground=C["line2"], insertwidth=0,
                       readonlybackground=C["input"], disabledbackground=C["input"])
        ent.pack(side="left", fill="x", expand=True, ipady=4)
        ent.insert(0, value)
        ent.configure(state="readonly")
        copy = tk.Label(line, text="⧉", bg="#101b28", fg="#8fa2ba", font=(FONT, 10),
                        padx=9, pady=2, cursor="hand2")
        copy.pack(side="left", padx=(6, 0))
        copy.bind("<Button-1>", lambda e, v=value: self._copy(v))

    def _kv(self, parent, key, value, color):
        box = tk.Frame(parent, bg=C["panel"])
        box.pack(fill="x", padx=16, pady=2)
        tk.Label(box, text=key, bg=C["panel"], fg=C["muted"], font=self.f_small).pack(side="left")
        tk.Label(box, text=value, bg=C["panel"], fg=color, font=(FONT, 11, "bold")).pack(side="right")

    def _diag_badge(self, parent, label, value, ok):
        box = tk.Frame(parent, bg=C["panel"])
        box.pack(side="left", padx=(0, 22))
        tk.Label(box, text="✓" if ok else "!", bg="#123024" if ok else "#301517",
                 fg="#4ade80" if ok else "#f87171", font=(FONT, 8, "bold"),
                 width=2).pack(side="left", padx=(0, 6))
        tk.Label(box, text=label, bg=C["panel"], fg=C["text"], font=self.f_small).pack(side="left")
        tk.Label(box, text=value, bg=C["panel"], fg=C["green"] if ok else C["red"],
                 font=(FONT, 9, "bold")).pack(side="left", padx=(6, 0))

    # ---------------- ГРУППЫ ----------------
    def _page_groups(self, body):
        active = sum(1 for g in self.groups if g["default_enabled"])
        panel = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        panel.pack(fill="x")
        self._panel_head(panel, "Доменные группы", f"Активных: {active} / {len(self.groups)}")

        for idx, g in enumerate(self.groups):
            row = tk.Frame(panel, bg=C["panel"])
            row.pack(fill="x", padx=16)
            tk.Frame(row, bg=C["line2"], height=1).pack(side="top", fill="x")
            inner = tk.Frame(row, bg=C["panel"])
            inner.pack(fill="x", pady=6)
            inner.grid_columnconfigure(0, weight=5)
            inner.grid_columnconfigure(1, weight=2)
            inner.grid_columnconfigure(2, weight=3)
            inner.grid_columnconfigure(3, weight=3)

            name = tk.Frame(inner, bg=C["panel"])
            name.grid(row=0, column=0, sticky="w")
            tk.Label(name, text=(g["label"][:1] or "?").upper(),
                     bg=GROUP_COLORS[idx % len(GROUP_COLORS)], fg="#0b1119",
                     font=(FONT, 8, "bold"), width=2).pack(side="left", padx=(0, 8))
            tk.Label(name, text=g["label"], bg=C["panel"], fg=C["text"],
                     font=self.f_body).pack(side="left")
            if g.get("custom"):
                tk.Label(name, text="своя", bg="#0f1926", fg="#9db0c8", font=self.f_tiny,
                         padx=5).pack(side="left", padx=8)

            tk.Label(inner, text=f"{len(g['domains'])} дом.", bg=C["panel"], fg=C["muted"],
                     font=self.f_small).grid(row=0, column=1, sticky="e")
            tk.Label(inner, text=", ".join(g["override_ips"]) or "—", bg=C["panel"],
                     fg="#b9c6da", font=self.f_mono).grid(row=0, column=2, sticky="w", padx=10)

            right = tk.Frame(inner, bg=C["panel"])
            right.grid(row=0, column=3, sticky="e")
            Switch(right, g["default_enabled"], lambda v, ln=g["list_name"]: self._toggle_group(ln, v),
                   C["panel"]).cv.pack(side="left", padx=(0, 12))
            link_button(right, "Домены", lambda ln=g["list_name"]: self._open_domains(ln),
                        C["panel"]).pack(side="left", padx=6)
            link_button(right, "Relay", lambda: self.go("relays"), C["panel"]).pack(side="left", padx=6)
            if g.get("custom"):
                link_button(right, "Удалить", lambda ln=g["list_name"]: self._delete_group(ln),
                            C["panel"], color="#f87171").pack(side="left", padx=6)

        # редактор доменов
        dpanel = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        dpanel.pack(fill="x", pady=(14, 0))
        if not self.sel_group:
            self.sel_group = self.groups[0]["list_name"] if self.groups else None
        group = next((g for g in self.groups if g["list_name"] == self.sel_group), None)
        meta = f"{len(group['domains'])} домен(ов)" if group else ""
        self._panel_head(dpanel, "Домены группы", meta)

        row = tk.Frame(dpanel, bg=C["panel"])
        row.pack(fill="x", padx=16, pady=(0, 8))
        names = [f"{g['label']} ({len(g['domains'])})" for g in self.groups]
        combo = ttk.Combobox(row, values=names, state="readonly", width=34, font=self.f_body)
        idx = next((i for i, g in enumerate(self.groups) if g["list_name"] == self.sel_group), 0)
        combo.current(idx)
        combo.pack(side="left")
        combo.bind("<<ComboboxSelected>>",
                   lambda e: self._select_group(self.groups[combo.current()]["list_name"]))

        self.dom_entry = tk.Entry(row, bg=C["input"], fg=C["text"], relief="flat",
                                  font=self.f_body, highlightthickness=1,
                                  highlightbackground=C["line2"])
        self.dom_entry.pack(side="left", fill="x", expand=True, padx=10, ipady=4)
        flat_button(row, "Добавить", self._dom_add, kind="primary", font_size=9).pack(side="left")
        flat_button(row, "Удалить", self._dom_remove, font_size=9).pack(side="left", padx=6)
        flat_button(row, "Сбросить", self._dom_reset, kind="danger", font_size=9).pack(side="left")

        chips_box = tk.Frame(dpanel, bg=C["input"], highlightthickness=1,
                             highlightbackground=C["line2"])
        chips_box.pack(fill="x", padx=16, pady=(0, 14))
        if group and group["domains"]:
            wrap = tk.Frame(chips_box, bg=C["input"])
            wrap.pack(fill="x", padx=8, pady=8)
            col = 0
            for dom in group["domains"]:
                chip = tk.Frame(wrap, bg="#101b28", highlightthickness=1,
                                highlightbackground=C["line2"])
                chip.grid(row=col // 6, column=col % 6, sticky="w", padx=(0, 6), pady=3)
                tk.Label(chip, text=dom, bg="#101b28", fg="#c3d2e6",
                         font=self.f_small).pack(side="left", padx=(8, 2), pady=2)
                x = tk.Label(chip, text="×", bg="#101b28", fg="#6f8098", font=self.f_small,
                             cursor="hand2", padx=4)
                x.pack(side="left")
                x.bind("<Button-1>", lambda e, d=dom: self._dom_delete_one(d))
                col += 1
        else:
            tk.Label(chips_box, text="Список пуст", bg=C["input"], fg=C["muted"],
                     font=self.f_small).pack(pady=18)

        # создание группы
        cpanel = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        cpanel.pack(fill="x", pady=(14, 20))
        self._panel_head(cpanel, "Создать свою группу")
        row2 = tk.Frame(cpanel, bg=C["panel"])
        row2.pack(fill="x", padx=16, pady=(0, 12))
        self.cg_label = tk.Entry(row2, bg=C["input"], fg=C["text"], relief="flat",
                                 font=self.f_body, highlightthickness=1,
                                 highlightbackground=C["line2"], width=22)
        self.cg_label.pack(side="left", ipady=4)
        self.cg_ip = tk.Entry(row2, bg=C["input"], fg=C["text"], relief="flat",
                              font=self.f_body, highlightthickness=1,
                              highlightbackground=C["line2"], width=18)
        self.cg_ip.pack(side="left", padx=8, ipady=4)
        self.cg_dom = tk.Entry(row2, bg=C["input"], fg=C["text"], relief="flat",
                               font=self.f_body, highlightthickness=1,
                               highlightbackground=C["line2"])
        self.cg_dom.pack(side="left", fill="x", expand=True, padx=(0, 8), ipady=4)
        flat_button(row2, "Создать", self._create_group, kind="primary", font_size=9).pack(side="left")
        tk.Label(row2, text="название / IP / домены", bg=C["panel"], fg=C["dim"],
                 font=self.f_tiny).pack(side="left", padx=8)

    # ---------------- RELAY IP ----------------
    def _page_relays(self, body):
        bar = tk.Frame(body, bg=C["bg"])
        bar.pack(fill="x", pady=(0, 12))
        flat_button(bar, "Автозамена мёртвых релеев", self.do_heal,
                    kind="primary", font_size=10).pack(side="left")
        flat_button(bar, "Сбросить все IP к значениям по умолчанию", self._relays_reset,
                    font_size=9).pack(side="left", padx=10)

        panel = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        panel.pack(fill="x")
        self._panel_head(panel, "Relay IP по группам")

        head = tk.Frame(panel, bg=C["panel"])
        head.pack(fill="x", padx=16, pady=(0, 4))
        for i, text in enumerate(("Группа", "Текущий IP", "Заменить на")):
            tk.Label(head, text=text.upper(), bg=C["panel"], fg=C["dim"],
                     font=self.f_tiny).grid(row=0, column=i, sticky="w")
        head.grid_columnconfigure(0, weight=3)
        head.grid_columnconfigure(1, weight=3)
        head.grid_columnconfigure(2, weight=4)

        presets = [p["ip"] for p in CORE.RELAY_PRESETS]
        for g in self.groups:
            row = tk.Frame(panel, bg=C["panel"])
            row.pack(fill="x", padx=16)
            tk.Frame(row, bg=C["line2"], height=1).pack(side="top", fill="x")
            inner = tk.Frame(row, bg=C["panel"])
            inner.pack(fill="x", pady=6)
            inner.grid_columnconfigure(0, weight=3)
            inner.grid_columnconfigure(1, weight=3)
            inner.grid_columnconfigure(2, weight=4)

            box = tk.Frame(inner, bg=C["panel"])
            box.grid(row=0, column=0, sticky="w")
            tk.Label(box, text=g["label"], bg=C["panel"], fg=C["text"],
                     font=self.f_body).pack(anchor="w")
            tk.Label(box, text=g["list_name"], bg=C["panel"], fg=C["dim"],
                     font=self.f_tiny).pack(anchor="w")

            tk.Label(inner, text=", ".join(g["override_ips"]) or "—", bg=C["panel"],
                     fg="#b9c6da", font=self.f_mono).grid(row=0, column=1, sticky="w")

            ctl = tk.Frame(inner, bg=C["panel"])
            ctl.grid(row=0, column=2, sticky="e")
            combo = ttk.Combobox(ctl, values=presets, width=17, font=self.f_small, state="readonly")
            cur = g["override_ips"][0] if g["override_ips"] else ""
            if cur in presets:
                combo.current(presets.index(cur))
            combo.pack(side="left")
            combo.bind("<<ComboboxSelected>>",
                       lambda e, ln=g["list_name"], cb=combo: self._set_relay(ln, cb.get()))
            ent = tk.Entry(ctl, bg=C["input"], fg=C["text"], relief="flat", font=self.f_small,
                           highlightthickness=1, highlightbackground=C["line2"], width=15)
            ent.pack(side="left", padx=6, ipady=3)
            ent.insert(0, "")
            flat_button(ctl, "OK", lambda ln=g["list_name"], e=ent: self._set_relay(ln, e.get().strip()),
                        font_size=8, padx=8, pady=3).pack(side="left")

        bulk = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        bulk.pack(fill="x", pady=(14, 20))
        self._panel_head(bulk, "Массовая замена IP")
        row = tk.Frame(bulk, bg=C["panel"])
        row.pack(fill="x", padx=16, pady=(0, 12))
        self.all_old = tk.Entry(row, bg=C["input"], fg=C["text"], relief="flat", width=22,
                                font=self.f_body, highlightthickness=1,
                                highlightbackground=C["line2"])
        self.all_old.pack(side="left", ipady=4)
        self.all_new = tk.Entry(row, bg=C["input"], fg=C["text"], relief="flat", width=22,
                                font=self.f_body, highlightthickness=1,
                                highlightbackground=C["line2"])
        self.all_new.pack(side="left", padx=8, ipady=4)
        flat_button(row, "Заменить во всех группах", self._relays_bulk,
                    kind="primary", font_size=9).pack(side="left")

    # ---------------- ДИАГНОСТИКА ----------------
    def _page_diag(self, body):
        bar = tk.Frame(body, bg=C["bg"])
        bar.pack(fill="x", pady=(0, 12))
        self.diag_btn = flat_button(bar, "Проверить все Relay IP", self.do_diagnose,
                                    kind="primary", font_size=10)
        self.diag_btn.pack(side="left")
        tk.Label(bar, text="Проверка параллельная: TCP + TLS + HTTP-ответ до probe-домена группы.",
                 bg=C["bg"], fg=C["muted"], font=self.f_small).pack(side="left", padx=14)

        panel = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        panel.pack(fill="x", pady=(0, 20))
        self.diag_table = tk.Frame(panel, bg=C["panel"])
        self.diag_table.pack(fill="x", padx=16, pady=12)
        self._render_diag_table()

    def _render_diag_table(self):
        for child in self.diag_table.winfo_children():
            child.destroy()
        head = tk.Frame(self.diag_table, bg=C["panel"])
        head.pack(fill="x")
        for i, text in enumerate(("СОСТОЯНИЕ", "ГРУППА", "RELAY IP", "ДОМЕН", "ОТВЕТ")):
            tk.Label(head, text=text, bg=C["panel"], fg=C["dim"], font=self.f_tiny).grid(
                row=0, column=i, sticky="w")
        for i, w in enumerate((2, 4, 3, 4, 6)):
            head.grid_columnconfigure(i, weight=w)

        if not self.diag_results:
            tk.Label(self.diag_table, text="Нажмите «Проверить все Relay IP»",
                     bg=C["panel"], fg=C["muted"], font=self.f_small).pack(pady=22)
            return

        for r in self.diag_results:
            row = tk.Frame(self.diag_table, bg=C["panel"])
            row.pack(fill="x", pady=1)
            for i, w in enumerate((2, 4, 3, 4, 6)):
                row.grid_columnconfigure(i, weight=w)
            tk.Label(row, text="✓ отвечает" if r["ok"] else "✗ нет ответа",
                     bg=C["panel"], fg=C["green"] if r["ok"] else C["red"],
                     font=(FONT, 9, "bold")).grid(row=0, column=0, sticky="w")
            tk.Label(row, text=r["label"], bg=C["panel"], fg=C["text"],
                     font=self.f_small).grid(row=0, column=1, sticky="w")
            tk.Label(row, text=r["ip"], bg=C["panel"], fg="#b9c6da",
                     font=self.f_mono).grid(row=0, column=2, sticky="w")
            tk.Label(row, text=r["host"], bg=C["panel"], fg="#b9c6da",
                     font=self.f_mono).grid(row=0, column=3, sticky="w")
            tk.Label(row, text=r["info"], bg=C["panel"], fg=C["muted"], font=self.f_tiny,
                     anchor="w", justify="left").grid(row=0, column=4, sticky="w")

    # ---------------- ПРОФИЛЬ ----------------
    def _page_profile(self, body):
        panel = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        panel.pack(fill="x")
        self._panel_head(panel, "Account ID и API Token")
        tk.Label(panel, text="Токену нужны права Account → Zero Trust → Edit. Значения хранятся только локально.",
                 bg=C["panel"], fg=C["muted"], font=self.f_small).pack(anchor="w", padx=16)
        tk.Label(panel, text="Account ID", bg=C["panel"], fg=C["muted"],
                 font=self.f_small).pack(anchor="w", padx=16, pady=(12, 2))
        self.pf_account = tk.Entry(panel, bg=C["input"], fg=C["text"], relief="flat",
                                   font=self.f_mono, highlightthickness=1,
                                   highlightbackground=C["line2"])
        self.pf_account.pack(fill="x", padx=16, ipady=5)
        tk.Label(panel, text="API Token", bg=C["panel"], fg=C["muted"],
                 font=self.f_small).pack(anchor="w", padx=16, pady=(10, 2))
        self.pf_token = tk.Entry(panel, bg=C["input"], fg=C["text"], relief="flat",
                                 font=self.f_mono, show="•", highlightthickness=1,
                                 highlightbackground=C["line2"])
        self.pf_token.pack(fill="x", padx=16, ipady=5)
        row = tk.Frame(panel, bg=C["panel"])
        row.pack(fill="x", padx=16, pady=12)
        flat_button(row, "Сохранить и проверить", self._profile_save,
                    kind="primary", font_size=9).pack(side="left")
        flat_button(row, "Только проверить", self._profile_verify, font_size=9).pack(side="left", padx=8)
        flat_button(row, "Удалить ключи с диска", self._profile_clear,
                    kind="danger", font_size=9).pack(side="left")
        self.pf_status = tk.Label(panel, text="", bg=C["panel"], fg=C["muted"], font=self.f_small)
        self.pf_status.pack(anchor="w", padx=16)
        tk.Label(panel, text=f"Файл профиля: {self.cfg.path}", bg=C["panel"], fg=C["dim"],
                 font=self.f_tiny).pack(anchor="w", padx=16, pady=(6, 14))

    # ---------------- НАСТРОЙКИ ----------------
    def _page_settings(self, body):
        dpanel = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        dpanel.pack(fill="x")
        st = CORE.get_data_status()
        meta = ("данные из репозитория · " + (st.get("updated") or "")) if st["source"] == "repo" \
            else "встроенные значения"
        self._panel_head(dpanel, "Данные: группы и Relay IP", meta)
        tk.Label(dpanel, text="Списки лежат в репозитории отдельно (data/groups.json, data/relays.json) — "
                              "их можно обновлять без пересборки .exe. Локальные правки приоритетнее.",
                 bg=C["panel"], fg=C["muted"], font=self.f_small, justify="left",
                 wraplength=900).pack(anchor="w", padx=16)
        row = tk.Frame(dpanel, bg=C["panel"])
        row.pack(fill="x", padx=16, pady=12)
        flat_button(row, "Загрузить последние данные из репозитория", self._data_sync,
                    kind="primary", font_size=9).pack(side="left")
        flat_button(row, "Экспортировать в JSON", self._data_export, font_size=9).pack(side="left", padx=8)

        cpanel = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        cpanel.pack(fill="x", pady=(14, 0))
        self._panel_head(cpanel, "Cloudflare Gateway")
        row = tk.Frame(cpanel, bg=C["panel"])
        row.pack(fill="x", padx=16, pady=(0, 12))
        flat_button(row, "Показать статус", self._cf_status, kind="primary", font_size=9).pack(side="left")
        flat_button(row, "Удалить все DNS-правила и списки", self._cf_cleanup,
                    kind="danger", font_size=9).pack(side="left", padx=8)
        self.cf_out = tk.Text(cpanel, bg="#080f19", fg="#b9c6da", relief="flat",
                              font=("Consolas", 9), height=8, wrap="word",
                              highlightthickness=1, highlightbackground=C["line2"])
        self.cf_out.pack(fill="x", padx=16, pady=(0, 14))

        upanel = tk.Frame(body, bg=C["panel"], highlightthickness=1, highlightbackground=C["line"])
        upanel.pack(fill="x", pady=(14, 20))
        self._panel_head(upanel, "Обновления приложения")
        row = tk.Frame(upanel, bg=C["panel"])
        row.pack(fill="x", padx=16, pady=(0, 12))
        flat_button(row, "Проверить новый релиз", self._upd_check,
                    kind="primary", font_size=9).pack(side="left")
        self.upd_out = tk.Text(upanel, bg="#080f19", fg="#b9c6da", relief="flat",
                               font=("Consolas", 9), height=7, wrap="word",
                               highlightthickness=1, highlightbackground=C["line2"])
        self.upd_out.pack(fill="x", padx=16, pady=(0, 14))

    # ------------------------------------------------------------------------
    # Журнал и фоновые задачи
    # ------------------------------------------------------------------------
    def log(self, text, kind="info"):
        stamp = time.strftime("%H:%M:%S")
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"[{stamp}] {text}\n", kind)
        self.log_text.tag_configure("ok", foreground="#86efac")
        self.log_text.tag_configure("bad", foreground="#fca5a5")
        self.log_text.tag_configure("info", foreground="#93c5fd")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def toggle_log(self):
        self.log_visible = not self.log_visible
        if self.log_visible:
            self.log_frame.pack(side="bottom", fill="x")
        else:
            self.log_frame.pack_forget()

    def _copy(self, value):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(value or "")
            self.log("Скопировано: " + (value or ""), "ok")
        except Exception as e:
            self.log(f"Буфер обмена недоступен: {e}", "bad")

    def run_task(self, work, done=None, err=None, busy_text=None):
        if busy_text:
            self.log(busy_text, "info")

        def runner():
            buf = io.StringIO()
            try:
                with _CAPTURE_LOCK:
                    with contextlib.redirect_stdout(buf):
                        result = work()
            except Exception as exc:
                captured = buf.getvalue()
                self.root.after(0, lambda: self._task_error(exc, captured, err))
                return
            captured = buf.getvalue()
            self.root.after(0, lambda: self._task_done(result, captured, done))

        threading.Thread(target=runner, daemon=True).start()

    def _task_done(self, result, captured, done):
        if captured.strip():
            for line in captured.strip().splitlines():
                self.log(line, "info")
        if done:
            try:
                done(result)
            except Exception as exc:
                self.log(f"Ошибка интерфейса: {exc}", "bad")

    def _task_error(self, exc, captured, err):
        if captured.strip():
            for line in captured.strip().splitlines():
                self.log(line, "info")
        message = str(exc)
        self.log("Ошибка: " + message, "bad")
        if err:
            try:
                err(exc)
            except Exception:
                pass

    # ------------------------------------------------------------------------
    # Действия
    # ------------------------------------------------------------------------
    def _toggle_group(self, list_name, value):
        self.cfg.enabled_overrides[list_name] = bool(value)
        self.cfg.save()
        self.log(("Включена" if value else "Выключена") + " группа " + list_name, "ok")
        self.refresh(rebuild=True)

    def _select_group(self, list_name):
        self.sel_group = list_name
        self.refresh(rebuild=True)

    def _open_domains(self, list_name):
        self.sel_group = list_name
        self.go("groups")

    def _dom_add(self):
        if not self.sel_group:
            return
        text = self.dom_entry.get()
        valid, invalid = CORE.parse_domain_batch(text)
        group = next(g for g in self.groups if g["list_name"] == self.sel_group)
        doms = list(group["domains"])
        added = [d for d in valid if d not in doms]
        doms.extend(added)
        if added:
            self.cfg.domain_overrides[self.sel_group] = doms
            self.cfg.save()
            self.log(f"Добавлено доменов: {len(added)}", "ok")
        if invalid:
            self.log("Некорректные: " + ", ".join(invalid[:8]), "bad")
        if not added and not invalid:
            self.log("Ничего не добавлено", "info")
        self.refresh(rebuild=True)

    def _dom_remove(self):
        if not self.sel_group:
            return
        text = self.dom_entry.get()
        valid, invalid = CORE.parse_domain_batch(text)
        targets = set(valid) | {t.strip().lower() for t in invalid}
        group = next(g for g in self.groups if g["list_name"] == self.sel_group)
        kept = [d for d in group["domains"] if d not in targets]
        removed = len(group["domains"]) - len(kept)
        if removed:
            self.cfg.domain_overrides[self.sel_group] = kept
            self.cfg.save()
            self.log(f"Удалено доменов: {removed}", "ok")
        else:
            self.log("Совпадений не найдено", "bad")
        self.refresh(rebuild=True)

    def _dom_delete_one(self, dom):
        group = next(g for g in self.groups if g["list_name"] == self.sel_group)
        kept = [d for d in group["domains"] if d != dom]
        self.cfg.domain_overrides[self.sel_group] = kept
        self.cfg.save()
        self.log("Удалён домен " + dom, "ok")
        self.refresh(rebuild=True)

    def _dom_reset(self):
        if not messagebox.askyesno("Сброс", "Сбросить домены и тумблеры к встроенным значениям?\n"
                                             "Свои группы сохранятся."):
            return
        self.cfg.domain_overrides = {}
        self.cfg.enabled_overrides = {}
        self.cfg.save()
        self.log("Домены и тумблеры сброшены", "ok")
        self.refresh(rebuild=True)

    def _create_group(self):
        label = self.cg_label.get().strip()
        if not label:
            messagebox.showwarning("Группа", "Введите название группы")
            return
        valid, invalid = CORE.parse_domain_batch(self.cg_dom.get())
        if not valid:
            messagebox.showwarning("Группа", "Не найдено ни одного корректного домена")
            return
        ip = self.cg_ip.get().strip()
        if ip and not CORE.is_valid_ipv4(ip):
            messagebox.showwarning("Группа", "Некорректный IPv4-адрес релея")
            return
        ip = ip or CORE.RELAY_PRESETS[0]["ip"]

        existing = {g["list_name"] for g in self.groups}
        slug = CORE.make_safe_slug(label)
        list_name = f"Custom_{slug}_Domains"
        n = 2
        while list_name in existing:
            list_name = f"Custom_{slug}_{n}_Domains"
            n += 1
        self.cfg.custom_groups.append({
            "list_name": list_name,
            "rule_name": f"Custom {slug} Override",
            "label": label,
            "domains": valid,
            "override_ips": [ip],
            "default_enabled": True,
            "probe_domain": valid[0],
            "custom": True,
        })
        self.cfg.enabled_overrides[list_name] = True
        self.cfg.relay_overrides[list_name] = [ip]
        self.cfg.domain_overrides[list_name] = list(valid)
        self.cfg.save()
        self.log(f"Создана группа {label} ({len(valid)} дом.) → {ip}", "ok")
        self.sel_group = list_name
        self.refresh(rebuild=True)

    def _delete_group(self, list_name):
        if not messagebox.askyesno("Удаление", "Удалить группу?"):
            return
        self.cfg.custom_groups = [g for g in self.cfg.custom_groups if g.get("list_name") != list_name]
        for store in (self.cfg.enabled_overrides, self.cfg.relay_overrides, self.cfg.domain_overrides):
            store.pop(list_name, None)
        self.cfg.save()
        self.log("Группа удалена: " + list_name, "ok")
        self.refresh(rebuild=True)

    def _set_relay(self, list_name, ip):
        ip = (ip or "").strip()
        if not CORE.is_valid_ipv4(ip):
            messagebox.showwarning("Relay IP", "Некорректный IPv4-адрес")
            return
        self.cfg.relay_overrides[list_name] = [ip]
        self.cfg.save()
        self.log(f"{list_name} → {ip}", "ok")
        self.refresh(rebuild=True)

    def _relays_reset(self):
        if not messagebox.askyesno("Relay IP", "Сбросить все Relay IP к значениям по умолчанию?"):
            return
        self.cfg.relay_overrides = {}
        self.cfg.save()
        self.log("Relay IP сброшены по умолчанию", "ok")
        self.refresh(rebuild=True)

    def _relays_bulk(self):
        old_ip = self.all_old.get().strip()
        new_ip = self.all_new.get().strip()
        if not CORE.is_valid_ipv4(new_ip):
            messagebox.showwarning("Relay IP", "Некорректный новый IPv4-адрес")
            return
        count = 0
        for g in self.groups:
            if old_ip in g["override_ips"]:
                self.cfg.relay_overrides[g["list_name"]] = [new_ip]
                count += 1
        if count:
            self.cfg.save()
        self.log(f"Заменено в группах: {count}", "ok")
        self.refresh(rebuild=True)

    def do_heal(self):
        def work():
            groups = self.cfg.build_groups()
            return CORE.auto_heal_relays(groups, self.cfg)

        def done(changed):
            if changed:
                self.log(f"Мёртвые релеи заменены в {changed} группе(ах)", "ok")
            else:
                self.log("Все текущие Relay IP отвечают — замены не требуются", "ok")
            self.refresh(rebuild=True)

        self.toggle_log_on()
        self.run_task(work, done, busy_text="Автозамена мёртвых релеев…")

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
                ok, info = CORE.probe_tls_endpoint(ip, host, 3.0)
                return {"label": label, "ip": ip, "host": host, "ok": ok, "info": info}
            with ThreadPoolExecutor(max_workers=12) as pool:
                return list(pool.map(probe, tasks))

        def done(results):
            self.diag_results = results
            ok = sum(1 for r in results if r["ok"])
            self.last_diag = {"ts": time.strftime("%H:%M:%S"), "ok": ok, "total": len(results)}
            self.log(f"Диагностика: {ok}/{len(results)} релеев отвечают", "ok" if ok == len(results) else "bad")
            self.refresh(rebuild=True)
            self.go("diag")
            self._render_diag_table()

        self.toggle_log_on()
        self.run_task(work, done, busy_text="Проверяю Relay IP…")

    def do_apply(self):
        if not self.cfg.account_id or not self.cfg.api_token:
            messagebox.showwarning("Профиль", "Сначала укажите Account ID и API Token во вкладке «Профиль».")
            self.go("profile")
            return

        def work():
            client = CORE.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token)
            groups = self.cfg.build_groups()
            healed = CORE.auto_heal_relays(groups, self.cfg)
            if healed:
                groups = self.cfg.build_groups()
            client.run(groups=groups, interactive_groups=False, interactive_cleanup=False)
            location = client.get_or_create_location("home")
            return {"healed": healed, "location": location or {}}

        def done(result):
            loc = result.get("location") or {}
            sub = loc.get("doh_subdomain") or ""
            if sub:
                self.conn["doh_url"] = f"https://{sub}.cloudflare-gateway.com/dns-query"
                self.conn["dot_host"] = f"{sub}.cloudflare-gateway.com"
                self.conn["api_ok"] = True
            self.log("Готово. DoH: " + (self.conn.get("doh_url") or "—"), "ok")
            messagebox.showinfo("Готово",
                                "Правила применены.\n\nDoH:\n" + (self.conn.get("doh_url") or "—") +
                                "\n\nDoT:\n" + (self.conn.get("dot_host") or "—"))
            self.refresh(rebuild=True)

        def err(exc):
            messagebox.showerror("Ошибка", str(exc))

        self.toggle_log_on()
        self.apply_btn.configure(state="disabled")
        self.run_task(work, lambda r: (self.apply_btn.configure(state="normal"), done(r)),
                      lambda e: (self.apply_btn.configure(state="normal"), err(e)),
                      busy_text="Быстрая настройка…")

    def toggle_log_on(self):
        if not self.log_visible:
            self.toggle_log()

    def _load_connection_async(self):
        def work():
            if not self.cfg.account_id or not self.cfg.api_token:
                return {"doh_url": "", "dot_host": "", "api_latency_ms": None, "api_ok": False}
            last_exc = None
            for attempt in range(3):
                try:
                    t0 = time.time()
                    client = CORE.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token, timeout=8.0)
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
                    last_exc = exc
                    if attempt < 2:
                        time.sleep(1.0)
            print(f"Подключение не подтверждено: {last_exc}")
            return {"doh_url": "", "dot_host": "", "api_latency_ms": None, "api_ok": False}

        def done(info):
            self.conn = info
            self._render_header()
            if self.page == "overview":
                self.refresh(rebuild=True)

        self.run_task(work, done)

    # --- профиль ---
    def _profile_save(self):
        aid = self.pf_account.get().strip()
        tok = self.pf_token.get().strip()
        if not aid or not tok:
            messagebox.showwarning("Профиль", "Заполните оба поля")
            return
        self.cfg.account_id = aid
        self.cfg.api_token = tok
        self.cfg.save()

        def work():
            CORE.CloudflareGatewaySetup(aid, tok, timeout=10.0).verify_token()

        def done(_):
            self.pf_status.configure(text="✓ Ключи сохранены, подключение подтверждено", fg=C["green"])
            self.log("Профиль сохранён", "ok")
            self._load_connection_async()

        def err(exc):
            self.pf_status.configure(text="✗ Ключи сохранены, проверка не прошла: " + str(exc), fg=C["red"])
            self.log("Проверка не прошла: " + str(exc), "bad")

        self.run_task(work, done, err, busy_text="Проверяю подключение…")

    def _profile_verify(self):
        def work():
            CORE.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token, timeout=10.0).verify_token()

        self.run_task(work,
                      lambda r: (self.pf_status.configure(text="✓ Подключение активно", fg=C["green"]),
                                 self.log("Подключение активно", "ok")),
                      lambda e: (self.pf_status.configure(text="✗ " + str(e), fg=C["red"]),
                                 self.log(str(e), "bad")),
                      busy_text="Проверяю…")

    def _profile_clear(self):
        if not messagebox.askyesno("Профиль", "Удалить сохранённые Account ID и API Token с диска?"):
            return
        self.cfg.clear_credentials()
        self.conn = {"doh_url": "", "dot_host": "", "api_latency_ms": None, "api_ok": False}
        self.pf_status.configure(text="Ключи удалены", fg=C["muted"])
        self.log("Ключи удалены", "ok")
        self.refresh(rebuild=True)

    # --- данные ---
    def _data_sync(self):
        def work():
            return CORE.refresh_data_from_repo(timeout=12.0)

        def done(info):
            messagebox.showinfo("Данные",
                                f"Обновлено из репозитория:\nгрупп: {info['groups']}\nRelay IP: {info['presets']}"
                                + (f"\nверсия данных: {info['updated']}" if info.get("updated") else "")
                                + "\n\nЛокальные правки сохранены и приоритетнее.")
            self.log(f"Данные из репозитория: {info['groups']} групп, {info['presets']} релеев", "ok")
            self.refresh(rebuild=True)

        self.toggle_log_on()
        self.run_task(work, done, lambda e: messagebox.showerror("Данные", str(e)),
                      busy_text="Загружаю data/*.json…")

    def _data_export(self):
        from tkinter import filedialog
        payload = CORE.export_data_payload()
        path = filedialog.asksaveasfilename(
            title="Экспорт данных",
            initialfile=f"cf-data-{payload['updated']}.json",
            defaultextension=".json",
            filetypes=[("JSON", "*.json")])
        if not path:
            return
        import json
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)
        self.log("Данные экспортированы: " + path, "ok")
        messagebox.showinfo("Экспорт",
                            "Файл сохранён.\n\nРазделите его на data/groups.json (поле groups) "
                            "и data/relays.json (поле presets) при коммите.")

    # --- Cloudflare ---
    def _cf_status(self):
        def work():
            client = CORE.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token)
            client.print_status()

        def done(_):
            pass

        self.toggle_log_on()
        self.run_task(work, done, lambda e: messagebox.showerror("Cloudflare", str(e)),
                      busy_text="Запрашиваю статус…")

    def _cf_cleanup(self):
        if not messagebox.askyesno("Очистка",
                                   "Удалить все DNS-правила и списки доменов?\n"
                                   "Точка DNS и адреса DoH/DoT сохранятся."):
            return

        def work():
            CORE.CloudflareGatewaySetup(self.cfg.account_id, self.cfg.api_token).cleanup_existing_settings()

        self.toggle_log_on()
        self.run_task(work, lambda r: self.log("Очистка выполнена", "ok"),
                      lambda e: messagebox.showerror("Очистка", str(e)),
                      busy_text="Удаляю правила и списки…")

    def _upd_check(self):
        def work():
            rel = CORE.fetch_latest_release_info(timeout=8)
            return rel

        def done(rel):
            tag = rel.get("tag_name") or "?"
            has = CORE.parse_version(tag) > CORE.parse_version(CORE.APP_VERSION)
            url = ""
            for asset in rel.get("assets") or []:
                if (asset.get("name") or "").lower().endswith(".exe"):
                    url = asset.get("browser_download_url") or ""
                    break
            lines = [f"Установлено: v{CORE.APP_VERSION}", f"Последний релиз: {tag}",
                     "→ Доступно обновление." if has else "→ У вас актуальная версия."]
            if url:
                lines.append("Скачать: " + url)
            body = (rel.get("body") or "").strip()
            if body:
                lines += ["", "Что нового:"] + ["  " + l for l in body.splitlines()[:12]]
            self.upd_out.delete("1.0", "end")
            self.upd_out.insert("1.0", "\n".join(lines))
            self.log(("Доступна версия " + tag) if has else "Обновлений нет", "ok" if has else "info")

        self.run_task(work, done, lambda e: messagebox.showerror("Обновления", str(e)),
                      busy_text="Проверяю релизы…")


def _enable_dpi():
    if os.name == "nt":
        try:
            import ctypes
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(1)
            except Exception:
                ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def _log_crash(text):
    """Пишет traceback в ~/.cloudflare_dns_setup/crash.log (для оконной сборки без консоли)."""
    try:
        path = CORE.get_default_config_path().parent / "crash.log"
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(time.strftime("[%Y-%m-%d %H:%M:%S]\n") + (text or "") + "\n\n")
        return str(path)
    except Exception:
        return ""


def run_desktop() -> None:
    """Запускает окно приложения (блокируется до закрытия)."""
    import traceback

    _enable_dpi()
    try:
        root = tk.Tk()
    except Exception:
        _log_crash(traceback.format_exc())
        raise

    def _report(exc_type, exc_value, exc_tb):
        text = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        path = _log_crash(text)
        try:
            app.log("Ошибка интерфейса: " + str(exc_value) + (f" (лог: {path})" if path else ""), "bad")
        except Exception:
            pass

    root.report_callback_exception = _report
    try:
        app = DesktopApp(root)
    except Exception:
        path = _log_crash(traceback.format_exc())
        raise RuntimeError(f"Ошибка запуска интерфейса. Подробности в {path}") from None
    app.log(f"Cloudflare DNS Manager v{CORE.APP_VERSION} — готово", "ok")
    root.mainloop()
