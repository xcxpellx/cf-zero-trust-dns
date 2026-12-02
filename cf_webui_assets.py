#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Встроенные статические ресурсы для локального веб-интерфейса.

Дизайн: тёмная панель, полностью синхронизированная по цветам, скруглениям
и акцентам с десктопным PySide6-приложением (cf_qt_style.py).
"""

INDEX_HTML = r"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cloudflare DNS Manager — Zero Trust DNS</title>
<link rel="stylesheet" href="/app.css">
</head>
<body>
<div class="app">

  <aside class="sidebar">
    <div class="brand">
      <svg class="brand-logo" viewBox="0 0 48 32" aria-hidden="true">
        <path d="M36.5 14.2c-.4 0-.8 0-1.2.1A9.6 9.6 0 0 0 16.9 12a7.6 7.6 0 0 0-9.6 6.6 6.3 6.3 0 0 0 1.1 12.5h28.1a7.9 7.9 0 0 0 0-15.8z"
              fill="currentColor"/>
      </svg>
      <div class="brand-text">
        <div class="brand-name">Cloudflare<br>DNS Manager</div>
        <div class="brand-sub">Zero Trust DNS</div>
      </div>
    </div>

    <nav class="nav" id="nav">
      <button class="nav-item active" data-page="overview">
        <svg viewBox="0 0 24 24"><path d="M3 10.5 12 3l9 7.5V21H3z"/></svg><span>Обзор</span>
      </button>
      <button class="nav-item" data-page="groups">
        <svg viewBox="0 0 24 24"><path d="M12 3 3 7.5l9 4.5 9-4.5L12 3z"/><path d="m3 12 9 4.5L21 12"/><path d="m3 16.5 9 4.5 9-4.5"/></svg><span>Доменные группы</span>
      </button>
      <button class="nav-item" data-page="relays">
        <svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/></svg><span>Relay IP</span>
      </button>
      <button class="nav-item" data-page="diag">
        <svg viewBox="0 0 24 24"><path d="M3 12h4l3-8 4 16 3-8h4"/></svg><span>Диагностика</span>
      </button>
      <button class="nav-item" data-page="profile">
        <svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg><span>Профиль</span>
      </button>
      <button class="nav-item" data-page="settings">
        <svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9 7 7M17 17l2.1 2.1M19.1 4.9 17 7M7 17l-2.1 2.1"/></svg><span>Настройки</span>
      </button>
    </nav>

    <div class="sidebar-foot">
      <div class="foot-card">
        <svg viewBox="0 0 24 24" class="foot-ic"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3z"/></svg>
        <div>
          <div class="foot-title">Cloudflare Zero Trust</div>
          <div class="foot-ver" id="side-ver">v—</div>
        </div>
      </div>
    </div>
  </aside>

  <main class="main">
    <header class="topbar">
      <div class="topbar-left">
        <h1 id="page-title">Состояние DNS</h1>
        <p class="page-sub" id="page-sub">Управление защищённым DNS-шлюзом Cloudflare</p>
      </div>
      <div class="topbar-right">
        <span id="conn" class="pill">проверка…</span>
        <button id="btn-apply" class="btn-orange">
          <svg viewBox="0 0 24 24" class="ic"><path d="M13 2 4 14h6l-1 8 9-12h-6l1-8z"/></svg>
          Быстрая настройка
        </button>
      </div>
    </header>

    <!-- ================= ОБЗОР ================= -->
    <section class="page active" id="page-overview">
      <div class="stats">
        <div class="stat">
          <div class="stat-ic ic-green"><svg viewBox="0 0 24 24"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3z"/><path d="m9 12 2 2 4-4"/></svg></div>
          <div><div class="stat-label">DNS Gateway</div><div class="stat-value" id="st-gateway">—</div></div>
        </div>
        <div class="stat">
          <div class="stat-ic ic-blue"><svg viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg></div>
          <div><div class="stat-label">Активные группы</div><div class="stat-value" id="st-groups">—</div></div>
        </div>
        <div class="stat">
          <div class="stat-ic ic-indigo"><svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><path d="M7 7.5h.01M7 16.5h.01"/></svg></div>
          <div><div class="stat-label">Relay IP</div><div class="stat-value" id="st-relays">—</div></div>
        </div>
        <div class="stat">
          <div class="stat-ic ic-violet"><svg viewBox="0 0 24 24"><path d="M17.5 18a4.5 4.5 0 0 0 .5-9 6 6 0 0 0-11.6 1.6A3.7 3.7 0 0 0 7 18z"/></svg></div>
          <div><div class="stat-label">Домены в правилах</div><div class="stat-value" id="st-rules">—</div></div>
        </div>
      </div>

      <div class="cols">
        <div class="panel">
          <div class="panel-head">
            <svg viewBox="0 0 24 24" class="ic-muted"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></svg>
            <h2>Доменные группы</h2>
            <span class="panel-meta" id="ov-groups-meta"></span>
          </div>
          <table class="table">
            <thead><tr><th>Группа</th><th>Домены</th><th>Relay IP</th><th class="right">Статус</th></tr></thead>
            <tbody id="ov-groups"></tbody>
          </table>
        </div>

        <div class="panel">
          <div class="panel-head">
            <svg viewBox="0 0 24 24" class="ic-muted"><path d="M5 12.5a10 10 0 0 1 14 0"/><path d="M8.5 16a5.5 5.5 0 0 1 7 0"/><path d="M12 19.5h.01"/></svg>
            <h2>Подключение</h2>
          </div>

          <div class="field">
            <label>DoH URL:</label>
            <div class="copyrow">
              <input id="ov-doh" readonly placeholder="—">
              <button class="copy" data-copy="ov-doh" title="Скопировать">⧉</button>
            </div>
          </div>
          <div class="field">
            <label>DoT хост:</label>
            <div class="copyrow">
              <input id="ov-dot" readonly placeholder="—">
              <button class="copy" data-copy="ov-dot" title="Скопировать">⧉</button>
            </div>
          </div>
          <div class="sep"></div>
          <div class="conn-row"><span class="muted">Отклик API:</span><b id="ov-lat" class="v-green">—</b></div>
          <div class="conn-row"><span class="muted">Статус:</span><b id="ov-status" class="v-green">—</b></div>
        </div>
      </div>

      <div class="panel lastdiag">
        <div class="ld-title">
          <svg viewBox="0 0 24 24" class="ic-blue"><path d="M3 12h4l3-8 4 16 3-8h4"/></svg>
          <h2>Последняя диагностика</h2>
        </div>
        <div class="ld-items" id="ld-items"></div>
        <div class="ld-right">
          <span class="muted" id="ld-updated">Обновлено: —</span>
          <button class="link" id="ld-open">Открыть журнал →</button>
        </div>
      </div>

      <p class="footnote">
        <svg viewBox="0 0 24 24" class="ic-muted"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>
        Изменения применяются к Cloudflare Gateway · © 2026 xcxpellx
      </p>
    </section>

    <!-- ================= ГРУППЫ ================= -->
    <section class="page" id="page-groups">
      <div class="panel">
        <div class="panel-head">
          <h2>Доменные группы</h2>
          <span class="panel-meta" id="grp-meta"></span>
        </div>
        <table class="table">
          <thead><tr><th>Группа</th><th>Домены</th><th>Relay IP</th><th class="right">Статус</th><th class="right">Действия</th></tr></thead>
          <tbody id="grp-tbody"></tbody>
        </table>
      </div>

      <div class="panel">
        <div class="panel-head"><h2>Домены группы</h2><span class="panel-meta" id="dom-meta"></span></div>
        <div class="row">
          <select id="dom-group"></select>
          <input id="dom-input" placeholder="site.com, site2.org — или по одному в строке" class="grow">
          <button id="dom-add" class="btn-orange">Добавить</button>
          <button id="dom-remove" class="btn-ghost">Удалить</button>
        </div>
        <div id="dom-list" class="chips"></div>
        <div class="row end">
          <button id="dom-reset" class="btn-ghost danger">Сбросить домены и тумблеры</button>
        </div>
      </div>

      <div class="panel">
        <div class="panel-head"><h2>Создать свою группу</h2></div>
        <div class="row">
          <input id="cg-label" placeholder="Название группы, напр. Work">
          <input id="cg-ip" placeholder="Relay IPv4 (необязательно)" class="w220">
          <input id="cg-domains" placeholder="Домены через запятую" class="grow">
          <button id="cg-create" class="btn-orange">Создать</button>
        </div>
      </div>
    </section>

    <!-- ================= RELAY IP ================= -->
    <section class="page" id="page-relays">
      <div class="row">
        <button id="relay-heal" class="btn-orange">
          <svg viewBox="0 0 24 24" class="ic"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3z"/><path d="m9 12 2 2 4-4"/></svg>
          Автозамена мёртвых релеев
        </button>
        <button id="relay-pool" class="btn-ghost">Обновить пул релеев</button>
        <button id="relay-reset" class="btn-ghost">Сбросить все IP к значениям по умолчанию</button>
      </div>

      <div class="panel">
        <div class="panel-head"><h2>Relay IP по группам</h2></div>
        <table class="table">
          <thead><tr><th>Группа</th><th>Текущий IP</th><th>Заменить на</th></tr></thead>
          <tbody id="relay-tbody"></tbody>
        </table>
        <datalist id="preset-ips"></datalist>
      </div>

      <div class="panel">
        <div class="panel-head"><h2>Массовая замена IP</h2></div>
        <div class="row">
          <input id="all-old" placeholder="Старый IP" class="w220">
          <input id="all-new" placeholder="Новый IP" class="w220" list="preset-ips">
          <button id="all-replace" class="btn-orange">Заменить во всех группах</button>
        </div>
      </div>
    </section>

    <!-- ================= ДИАГНОСТИКА ================= -->
    <section class="page" id="page-diag">
      <div class="row">
        <button id="diag-run" class="btn-orange">
          <svg viewBox="0 0 24 24" class="ic"><path d="M5 12h4l2-5 3 10 2-5h3"/></svg>
          Проверить все Relay IP
        </button>
        <span class="muted small">Проверка параллельная: TCP + TLS + HTTP-ответ до probe-домена группы.</span>
      </div>
      <div class="panel">
        <table class="table">
          <thead><tr><th>Состояние</th><th>Группа</th><th>Relay IP</th><th>Домен</th><th>Ответ</th></tr></thead>
          <tbody id="diag-tbody"><tr><td colspan="5" class="empty">Нажмите «Проверить все Relay IP»</td></tr></tbody>
        </table>
      </div>
    </section>

    <!-- ================= ПРОФИЛЬ ================= -->
    <section class="page" id="page-profile">
      <div class="panel narrow">
        <div class="panel-head"><h2>Account ID и API Token</h2></div>
        <p class="muted small">Токену нужны права <b>Account → Zero Trust → Edit</b>. Значения хранятся только локально.</p>
        <div class="field"><label>Account ID</label><input id="pf-account" placeholder="32 символа"></div>
        <div class="field"><label>API Token</label><input id="pf-token" type="password" autocomplete="off" placeholder="API Token"></div>
        <div class="row">
          <button id="pf-save" class="btn-orange">Сохранить и проверить</button>
          <button id="pf-verify" class="btn-ghost">Только проверить</button>
          <button id="pf-clear" class="btn-ghost danger">Удалить ключи с диска</button>
        </div>
        <p class="muted small" id="pf-status"></p>
        <p class="muted small">Файл профиля: <code id="pf-path"></code></p>
      </div>
    </section>

    <!-- ================= НАСТРОЙКИ ================= -->
    <section class="page" id="page-settings">
      <div class="panel">
        <div class="panel-head"><h2>Cloudflare Gateway</h2></div>
        <div class="row">
          <button id="cf-status" class="btn-orange">Показать статус</button>
          <button id="cf-cleanup" class="btn-ghost danger">Удалить все DNS-правила и списки</button>
          <span class="muted small">Точка DNS и адреса DoH/DoT сохраняются.</span>
        </div>
        <pre id="cf-out" class="out">Здесь появится вывод.</pre>
      </div>

      <div class="panel">
        <div class="panel-head"><h2>Данные: группы и Relay IP</h2><span class="panel-meta" id="data-meta"></span></div>
        <p class="muted small" style="margin-top:-6px">
          Списки групп и релеев лежат в репозитории отдельно от приложения (<code>data/groups.json</code>,
          <code>data/relays.json</code>) — их можно обновлять без пересборки <code>.exe</code>.
          Локальные правки доменов и релеев всегда важнее данных из репозитория.
        </p>
        <div class="row">
          <button id="data-sync" class="btn-orange">Загрузить последние данные из репозитория</button>
          <button id="data-export" class="btn-ghost">Экспортировать в JSON</button>
        </div>
        <pre id="data-out" class="out">Здесь появится результат.</pre>
      </div>

      <div class="panel">
        <div class="panel-head"><h2>Обновления</h2></div>
        <div class="row">
          <button id="upd-check" class="btn-orange">Проверить новый релиз</button>
          <button id="upd-sync" class="btn-ghost">Подтянуть домены и Relay IP из GitHub</button>
        </div>
        <pre id="upd-out" class="out">Здесь появится вывод.</pre>
        <p class="muted small">Сам .exe обновляется вручную — со страницы релизов GitHub.</p>
      </div>
    </section>

  </main>
</div>

<div id="logwrap" class="drawer">
  <div class="loghead">
    <span>Журнал</span>
    <span class="loghead-actions">
      <button id="log-clear" class="link">очистить</button>
      <button id="log-close" class="link">закрыть ✕</button>
    </span>
  </div>
  <pre id="log"></pre>
</div>

<script src="/app.js"></script>
</body>
</html>
"""


APP_CSS = r"""
:root{
  --bg:#0a0f18; --sidebar:#070b12; --panel:#101826; --panel2:#0d1420;
  --line:#1d283b; --line2:#162030;
  --text:#e9eef8; --muted:#8b98ae; --dim:#5b687e;
  --orange:#f6821f; --orange2:#ff9636;
  --green:#22c55e; --green-soft:#34d399; --blue:#3b82f6; --indigo:#6366f1; --violet:#8b5cf6;
  --radius:14px;
}
*{box-sizing:border-box}
html,body{margin:0;height:100%}
body{
  background:var(--bg); color:var(--text);
  font:14px/1.55 "Segoe UI",Inter,system-ui,-apple-system,sans-serif;
  -webkit-font-smoothing:antialiased;
}
code{background:#0b111c;padding:2px 6px;border-radius:6px;font-size:.92em;color:#a5b4fc;border:1px solid var(--line2)}
.muted{color:var(--muted)}
.small{font-size:12.5px}
.right{text-align:right}

.app{display:flex;min-height:100vh}
svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;
  stroke-linecap:round;stroke-linejoin:round}

/* ---------------- sidebar ---------------- */
.sidebar{
  width:252px;flex:none;background:var(--sidebar);
  border-right:1px solid #1b2434;
  display:flex;flex-direction:column;
  position:sticky;top:0;height:100vh;
}
.brand{display:flex;gap:12px;align-items:flex-start;padding:24px 20px 20px}
.brand-logo{width:46px;height:32px;color:var(--orange);stroke:none;fill:var(--orange);flex:none}
.brand-name{font-size:18px;font-weight:700;line-height:1.18;letter-spacing:.2px;color:#fff}
.brand-sub{font-size:11.5px;color:var(--muted);margin-top:4px}

.nav{display:flex;flex-direction:column;gap:4px;padding:6px 12px}
.nav-item{
  display:flex;align-items:center;gap:12px;
  padding:10px 14px;border:none;border-left:3px solid transparent;
  background:transparent;color:var(--muted);font:inherit;font-weight:500;
  cursor:pointer;text-align:left;border-radius:10px;transition:.14s;
}
.nav-item svg{width:18px;height:18px;flex:none;opacity:.9}
.nav-item:hover{background:#0f1724;color:#dbe6f5}
.nav-item.active{
  background:linear-gradient(90deg, rgba(246,130,31,.20) 0%, #131c2b 65%, #101826 100%);
  color:#fff;font-weight:600;border-left-color:var(--orange);
}
.nav-item.active svg{color:var(--orange);opacity:1}

.sidebar-foot{margin-top:auto;padding:16px}
.foot-card{
  display:flex;gap:11px;align-items:center;
  background:#0b111c;border:1px solid #1a2333;border-radius:12px;
  padding:11px 13px;
}
.foot-ic{width:20px;height:20px;color:var(--muted);flex:none}
.foot-title{font-size:12px;color:#cbd5e6;font-weight:600}
.foot-ver{font-size:11px;color:var(--dim);margin-top:2px}

/* ---------------- main ---------------- */
.main{flex:1;min-width:0;padding:24px 28px 36px}
.topbar{display:flex;align-items:flex-start;justify-content:space-between;gap:18px;margin-bottom:22px;flex-wrap:wrap}
.topbar-left h1{margin:0;font-size:25px;font-weight:700;letter-spacing:-.2px;color:#fff}
.page-sub{margin:4px 0 0;color:var(--muted);font-size:13px}
.topbar-right{display:flex;align-items:center;gap:12px;flex-wrap:wrap}

.pill{
  display:inline-flex;align-items:center;gap:7px;
  font-size:12px;font-weight:600;padding:6px 14px;border-radius:13px;
  border:1px solid var(--line);background:var(--panel);color:var(--muted);
}
.pill::before{content:"";width:7px;height:7px;border-radius:50%;background:#64748b}
.pill.ok{color:var(--green-soft);border-color:#1b4730;background:#0d2418}
.pill.ok::before{background:var(--green);box-shadow:0 0 8px rgba(34,197,94,.75)}
.pill.bad{color:#fca5a5;border-color:#521d22;background:#261013}
.pill.bad::before{background:#f87171}

button{font:inherit;cursor:pointer}
.btn-orange{
  display:inline-flex;align-items:center;gap:8px;
  padding:9px 18px;border:none;border-radius:10px;font-weight:700;font-size:13px;
  color:#1c1106;background:linear-gradient(135deg,var(--orange2),var(--orange));
  transition:.15s;
}
.btn-orange:hover{background:linear-gradient(135deg,#ffa64d,#ff8c29)}
.btn-orange:disabled{background:#332415;color:#7e6b58;cursor:not-allowed}
.btn-orange .ic{width:16px;height:16px;stroke-width:2}
.btn-ghost{
  padding:8px 15px;border-radius:10px;font-weight:600;font-size:13px;
  background:#131c2b;border:1px solid #202d42;color:#cbd5e6;transition:.14s;
}
.btn-ghost:hover{background:#182336;border-color:#2c3c56;color:#fff}
.btn-ghost.danger{color:#fca5a5;border-color:#4a1e24;background:#1f1014}
.btn-ghost.danger:hover{background:#2b1419;border-color:#662730}
.link{background:none;border:none;color:#7aa2ff;font-size:12.5px;font-weight:600;padding:0}
.link:hover{color:#a8c2ff;text-decoration:underline}

/* ---------------- pages ---------------- */
.page{display:none;animation:fade .16s ease}
.page.active{display:block}
@keyframes fade{from{opacity:0;transform:translateY(3px)}to{opacity:1;transform:none}}

/* ---------------- stats ---------------- */
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:18px}
.stat{
  display:flex;gap:14px;align-items:center;
  background:var(--panel);
  border:1px solid var(--line);border-radius:var(--radius);padding:15px 16px;
}
.stat-ic{
  width:46px;height:46px;border-radius:12px;display:grid;place-items:center;flex:none;
}
.stat-ic svg{width:22px;height:22px}
.ic-green{color:#22c55e;background:#0e261a;border:1px solid #18422c}
.ic-blue{color:#3b82f6;background:#0f1e36;border:1px solid #1b345c}
.ic-indigo{color:#6366f1;background:#141834;border:1px solid #242b59}
.ic-violet{color:#8b5cf6;background:#1b1332;border:1px solid #312259}
.stat-label{font-size:12px;color:var(--muted);margin-bottom:3px;font-weight:500}
.stat-value{font-size:20px;font-weight:700;letter-spacing:-.2px;color:#fff}
.v-green{color:var(--green-soft)}

/* ---------------- panels ---------------- */
.panel{
  background:var(--panel);
  border:1px solid var(--line);border-radius:var(--radius);
  padding:16px 18px;margin-bottom:18px;
}
.panel.narrow{max-width:640px}
.panel-head{display:flex;align-items:center;gap:10px;margin-bottom:12px}
.panel-head h2{margin:0;font-size:15px;font-weight:700;color:#fff}
.panel-head .ic-muted{color:var(--muted);width:18px;height:18px}
.panel-meta{margin-left:auto;color:var(--muted);font-size:12px}

.cols{display:grid;grid-template-columns:1.6fr 1fr;gap:16px;align-items:start}
.cols .panel{margin-bottom:0}

/* ---------------- table ---------------- */
.table{width:100%;border-collapse:collapse}
.table th{
  text-align:left;font-size:11px;font-weight:600;letter-spacing:.04em;
  text-transform:uppercase;color:var(--dim);
  padding:0 10px 9px;border-bottom:1px solid #1a2436;
}
.table td{padding:11px 10px;border-bottom:1px solid var(--line2);font-size:13px;vertical-align:middle}
.table tbody tr:last-child td{border-bottom:none}
.table tbody tr:hover td{background:#152134}
.table td.empty{text-align:center;color:var(--muted);padding:26px}
.g-name{display:flex;align-items:center;gap:10px;font-weight:600}
.gdot{width:22px;height:22px;border-radius:6px;display:grid;place-items:center;flex:none;font-size:10.5px;color:#0a0f18;font-weight:800}
.mono{font-family:"Cascadia Mono",Consolas,monospace;font-size:12px;color:#bccbe0}
.ok{color:var(--green-soft);font-weight:600}
.bad{color:#f87171;font-weight:600}
.tag{font-size:11px;background:#0b111c;border:1px solid var(--line);color:#9db0c8;border-radius:6px;padding:2px 7px}

/* toggle */
.switch{position:relative;width:42px;height:24px;flex:none;display:inline-block}
.switch input{opacity:0;width:0;height:0}
.slider{position:absolute;inset:0;background:#253042;border-radius:999px;cursor:pointer;transition:.16s}
.slider:before{content:"";position:absolute;width:18px;height:18px;border-radius:50%;left:3px;top:3px;background:#fff;transition:.16s}
.switch input:checked + .slider{background:var(--green)}
.switch input:checked + .slider:before{transform:translateX(18px)}

/* ---------------- connection panel ---------------- */
.field{margin-bottom:12px}
.field label{display:block;font-size:12px;color:var(--muted);margin-bottom:5px}
.copyrow{display:flex;gap:8px}
.copyrow input{
  flex:1;min-width:0;background:#0c1320;border:1px solid var(--line);border-radius:9px;
  padding:8px 11px;color:#b5c6de;font-family:"Cascadia Mono",Consolas,monospace;font-size:12px;outline:none;
}
.copy{
  width:36px;flex:none;border-radius:9px;border:1px solid #202d42;background:#131c2b;
  color:#9db0c8;font-size:14px;
}
.copy:hover{color:#fff;background:#182336;border-color:#2c3c56}
.sep{height:1px;background:var(--line2);margin:14px 0}
.conn-row{display:flex;justify-content:space-between;align-items:center;padding:4px 0;font-size:13px}
.conn-row b{font-size:16px;font-weight:700}

/* ---------------- last diag strip ---------------- */
.lastdiag{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin-top:16px;padding:14px 18px}
.ld-title{display:flex;align-items:center;gap:10px;flex:none}
.ld-title h2{margin:0;font-size:15px;font-weight:700}
.ld-title .ic-blue{color:#3b82f6;width:18px;height:18px}
.ld-items{display:flex;gap:22px;flex-wrap:wrap;flex:1}
.ld-item{display:flex;align-items:center;gap:8px;font-size:13px}
.ld-badge{width:19px;height:19px;border-radius:6px;display:grid;place-items:center;flex:none;font-size:10.5px;font-weight:800}
.ld-ok{background:#0e261a;color:var(--green-soft)}
.ld-bad{background:#261013;color:#f87171}
.ld-right{display:flex;align-items:center;gap:16px;margin-left:auto}

.footnote{display:flex;align-items:center;gap:8px;color:var(--dim);font-size:12px;margin:14px 2px 0}
.footnote svg{width:15px;height:15px}

/* ---------------- forms / chips ---------------- */
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:12px}
.row:last-child{margin-bottom:0}
.row.end{justify-content:flex-end}
.grow{flex:1;min-width:220px}
.w220{width:230px}
input,select,textarea{
  font:inherit;font-size:13px;color:var(--text);
  background:#0a101b;border:1px solid var(--line);border-radius:9px;
  padding:8px 11px;outline:none;min-width:180px;
}
input:focus,select:focus,textarea:focus{border-color:var(--orange)}
select{cursor:pointer}
.chips{display:flex;flex-wrap:wrap;gap:7px;padding:12px;background:#0b111c;
  border:1px solid var(--line2);border-radius:10px;min-height:60px;margin-bottom:12px}
.chips.empty{color:var(--muted);align-items:center;justify-content:center;font-size:13px}
.chip{display:inline-flex;align-items:center;gap:6px;background:#131c2b;border:1px solid var(--line);
  border-radius:999px;padding:4px 6px 4px 11px;font-size:12px;color:#cbd5e6}
.chip button{border:none;background:transparent;color:var(--muted);padding:0 4px;font-size:14px;line-height:1;border-radius:50%}
.chip button:hover{color:#f87171;background:rgba(248,113,113,.14)}
.out{
  background:#080d16;border:1px solid var(--line2);border-radius:10px;
  padding:12px;margin:12px 0 0;min-height:80px;max-height:360px;overflow:auto;
  font-family:"Cascadia Mono",Consolas,monospace;font-size:12px;line-height:1.55;
  color:#b5c6de;white-space:pre-wrap;
}

/* ---------------- log drawer ---------------- */
.drawer{
  position:fixed;right:0;bottom:0;width:min(680px,100%);z-index:40;
  background:rgba(7,11,18,.97);border-left:1px solid var(--line);border-top:1px solid var(--line);
  transform:translateY(100%);transition:transform .2s ease;
  box-shadow:-10px -10px 30px rgba(0,0,0,.45);
}
.drawer.open{transform:none}
.loghead{display:flex;justify-content:space-between;align-items:center;
  padding:9px 18px;font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--dim)}
.loghead-actions{display:flex;gap:14px;text-transform:none;letter-spacing:0}
#log{margin:0;padding:0 18px 16px;max-height:230px;overflow:auto;
  font-family:"Cascadia Mono",Consolas,monospace;font-size:12px;line-height:1.5;
  color:#b5c6de;white-space:pre-wrap}
.log-ok{color:#34d399}.log-bad{color:#f87171}.log-info{color:#7aa2ff}

@media(max-width:1180px){
  .stats{grid-template-columns:repeat(2,1fr)}
  .cols{grid-template-columns:1fr}
}
@media(max-width:860px){
  .sidebar{width:74px}
  .brand-text,.nav-item span,.sidebar-foot{display:none}
  .brand{justify-content:center;padding:20px 0}
  .nav-item{justify-content:center;border-radius:0}
  .main{padding:18px}
  .stats{grid-template-columns:1fr}
}
"""


APP_JS = r"""
"use strict";
const S = { state: null, diag: [], busy: 0 };
const TITLES = {
  overview: ["Состояние DNS", "Управление защищённым DNS-шлюзом Cloudflare"],
  groups:   ["Доменные группы", "Состав групп, домены и включение правил"],
  relays:   ["Relay IP", "Адреса зарубежных узлов для DNS Override"],
  diag:     ["Диагностика", "Живая проверка доступности Relay IP и шлюза"],
  profile:  ["Профиль", "Account ID и API Token Cloudflare Zero Trust"],
  settings: ["Настройки", "Состояние аккаунта, очистка и обновления"]
};
const GROUP_COLORS = ["#8b5cf6","#6366f1","#22c55e","#f59e0b","#0ea5e9","#ec4899","#14b8a6","#a3e635","#f97316"];

function $(id){ return document.getElementById(id); }
function el(tag, cls, text){
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text !== undefined && text !== null) n.textContent = text;
  return n;
}

function log(msg, kind){
  const pre = $("log");
  const line = document.createElement("span");
  line.className = "log-" + (kind || "info");
  const t = new Date().toLocaleTimeString("ru-RU", {hour12:false});
  line.textContent = "[" + t + "] " + msg + "\n";
  pre.appendChild(line);
  pre.scrollTop = pre.scrollHeight;
}
function openLog(){ $("logwrap").classList.add("open"); }
function closeLog(){ $("logwrap").classList.remove("open"); }

async function api(path, body){
  S.busy++;
  try{
    const r = await fetch(path, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(body || {})
    });
    let data;
    try { data = await r.json(); } catch(e){ data = {error: "Некорректный ответ сервера"}; }
    if (!r.ok || data.error) throw new Error(data.error || ("HTTP " + r.status));
    return data;
  } finally { S.busy--; }
}
function fail(e){ log("Ошибка: " + (e && e.message ? e.message : e), "bad"); }

function pluralNodes(n){
  if (n % 10 === 1 && n % 100 !== 11) return n + " узел";
  if (n % 10 >= 2 && n % 10 <= 4 && !(n % 100 >= 12 && n % 100 <= 14)) return n + " узла";
  return n + " узлов";
}

/* ---------------- navigation ---------------- */
function go(page){
  document.querySelectorAll(".nav-item").forEach(b => b.classList.toggle("active", b.dataset.page === page));
  document.querySelectorAll(".page").forEach(p => p.classList.toggle("active", p.id === "page-" + page));
  const t = TITLES[page] || TITLES.overview;
  $("page-title").textContent = t[0];
  $("page-sub").textContent = t[1];
  location.hash = page;
}

/* ---------------- state ---------------- */
async function refresh(){
  S.state = await api("/api/state");
  renderAll();
}

function renderAll(){
  const st = S.state;
  if (!st) return;
  $("side-ver").textContent = "v" + st.version;

  const groups = st.groups || [];
  const active = groups.filter(g => g.enabled).length;
  const relaySet = new Set();
  groups.forEach(g => (g.override_ips || []).forEach(ip => relaySet.add(ip)));

  // header pill
  const p = st.profile, conn = $("conn");
  conn.className = "pill " + (p.connected ? "ok" : (p.has_token ? "bad" : ""));
  conn.textContent = p.connected ? "Подключено" : (p.has_token ? "Не подключено" : "Ключи не заданы");

  // stats
  $("st-gateway").textContent = p.connected ? "Активен" : "Не активен";
  $("st-gateway").className = "stat-value " + (p.connected ? "v-green" : "");
  $("st-groups").textContent = active + " из " + groups.length;
  $("st-relays").textContent = pluralNodes(relaySet.size);
  $("st-rules").textContent = st.limits.domains_used + " / " + st.limits.domains_limit;

  // connection panel
  const c = st.connection || {};
  $("ov-doh").value = c.doh_url || "";
  $("ov-dot").value = c.dot_host || "";
  $("ov-lat").textContent = (c.api_latency_ms != null ? c.api_latency_ms + " мс" : "—");
  $("ov-status").textContent = p.connected ? "Работает" : "Нет связи";
  $("ov-status").style.color = p.connected ? "var(--green-soft)" : "#f87171";

  renderOverviewGroups(groups, active);
  renderGroupsTable(groups, active);
  renderDomSelect(groups);
  renderDomains();
  renderRelays(groups, st.presets || []);
  renderLastDiag(st.last_diag);
  renderDataStatus(st);
  renderProfile(st.profile);
}

function renderOverviewGroups(groups, active){
  $("ov-groups-meta").textContent = active + " из " + groups.length + " активны";
  const tb = $("ov-groups");
  tb.innerHTML = "";
  groups.forEach((g, i) => {
    const tr = el("tr");
    const td1 = el("td");
    const wrap = el("div", "g-name");
    const dot = el("span", "gdot");
    dot.textContent = (g.label || "?").trim().charAt(0).toUpperCase();
    dot.style.background = GROUP_COLORS[i % GROUP_COLORS.length];
    wrap.appendChild(dot);
    wrap.appendChild(el("span", "", g.label));
    td1.appendChild(wrap);
    tr.appendChild(td1);
    tr.appendChild(el("td", "muted", g.domains_count + (g.domains_count === 1 ? " домен" : " доменов")));
    tr.appendChild(el("td", "mono", (g.override_ips && g.override_ips[0]) ? g.override_ips[0] : "—"));
    const td4 = el("td", "right");
    td4.appendChild(makeSwitch(g));
    tr.appendChild(td4);
    tb.appendChild(tr);
  });
}

function makeSwitch(g){
  const wrap = el("label", "switch");
  const cb = document.createElement("input");
  cb.type = "checkbox"; cb.checked = !!g.enabled;
  cb.addEventListener("change", async () => {
    try{
      await api("/api/groups/toggle", {list_name: g.list_name, enabled: cb.checked});
      log((cb.checked ? "Включена" : "Выключена") + " группа " + g.label, "ok");
      await refresh();
    }catch(e){ cb.checked = !cb.checked; fail(e); }
  });
  wrap.appendChild(cb);
  wrap.appendChild(el("span", "slider"));
  return wrap;
}

function renderGroupsTable(groups, active){
  $("grp-meta").textContent = "Активных: " + active + " / " + groups.length;
  const tb = $("grp-tbody");
  tb.innerHTML = "";
  groups.forEach((g, i) => {
    const tr = el("tr");
    const td1 = el("td");
    const wrap = el("div", "g-name");
    const dot = el("span", "gdot");
    dot.textContent = (g.label || "?").trim().charAt(0).toUpperCase();
    dot.style.background = GROUP_COLORS[i % GROUP_COLORS.length];
    wrap.appendChild(dot);
    wrap.appendChild(el("span", "", g.label));
    if (g.custom){
      const tag = el("span", "tag", "своя");
      tag.style.marginLeft = "8px";
      wrap.appendChild(tag);
    }
    td1.appendChild(wrap);
    tr.appendChild(td1);
    tr.appendChild(el("td", "muted", String(g.domains_count)));
    tr.appendChild(el("td", "mono", (g.override_ips || []).join(", ") || "—"));
    const td4 = el("td", "right");
    td4.appendChild(makeSwitch(g));
    tr.appendChild(td4);
    const td5 = el("td", "right");
    const b1 = el("button", "link", "Домены");
    b1.addEventListener("click", () => { $("dom-group").value = g.list_name; go("groups"); renderDomains(); });
    const b2 = el("button", "link", "Relay");
    b2.style.marginLeft = "12px";
    b2.addEventListener("click", () => go("relays"));
    td5.appendChild(b1); td5.appendChild(b2);
    if (g.custom){
      const b3 = el("button", "link", "Удалить");
      b3.style.marginLeft = "12px"; b3.style.color = "#f87171";
      b3.addEventListener("click", async () => {
        if (!confirm("Удалить группу " + g.label + "?")) return;
        try{ await api("/api/groups/delete", {list_name: g.list_name}); log("Группа удалена: " + g.label, "ok"); await refresh(); }
        catch(e){ fail(e); }
      });
      td5.appendChild(b3);
    }
    tr.appendChild(td5);
    tb.appendChild(tr);
  });
}

function renderDomSelect(groups){
  const sel = $("dom-group"), prev = sel.value;
  sel.innerHTML = "";
  (groups || []).forEach(g => {
    const o = document.createElement("option");
    o.value = g.list_name;
    o.textContent = g.label + " (" + g.domains_count + ")";
    sel.appendChild(o);
  });
  if (prev && (groups || []).some(g => g.list_name === prev)) sel.value = prev;
}

function currentGroup(){
  const ln = $("dom-group").value;
  return (S.state.groups || []).find(g => g.list_name === ln) || null;
}

function renderDomains(){
  const g = currentGroup(), box = $("dom-list");
  box.innerHTML = "";
  if (!g){ box.className = "chips empty"; box.textContent = "Нет групп"; $("dom-meta").textContent = ""; return; }
  $("dom-meta").textContent = g.domains_count + " домен(ов)";
  if (!g.domains.length){ box.className = "chips empty"; box.textContent = "Список пуст"; return; }
  box.className = "chips";
  g.domains.forEach(d => {
    const chip = el("span", "chip", d);
    const x = el("button", "", "×");
    x.title = "Удалить " + d;
    x.addEventListener("click", async () => {
      try{ await api("/api/domains/remove", {list_name: g.list_name, text: d}); log("Удалён домен " + d, "ok"); await refresh(); }
      catch(e){ fail(e); }
    });
    chip.appendChild(x);
    box.appendChild(chip);
  });
}

function renderRelays(groups, presets){
  const dl = $("preset-ips");
  dl.innerHTML = "";
  presets.forEach(p => {
    const o = document.createElement("option");
    o.value = p.ip; o.label = p.ip + " — " + p.label;
    dl.appendChild(o);
  });

  const tb = $("relay-tbody");
  tb.innerHTML = "";
  (groups || []).forEach(g => {
    const tr = el("tr");
    const td1 = el("td");
    td1.appendChild(el("div", "", g.label));
    td1.appendChild(el("div", "muted small", g.list_name));
    tr.appendChild(td1);
    tr.appendChild(el("td", "mono", (g.override_ips || []).join(", ") || "—"));

    const td3 = el("td");
    const sel = document.createElement("select");
    const empty = document.createElement("option");
    empty.value = ""; empty.textContent = "— выбрать пресет —";
    sel.appendChild(empty);
    presets.forEach(p => {
      const o = document.createElement("option");
      o.value = p.ip;
      o.textContent = p.ip + " · " + (p.kind === "cloudfront" ? "CloudFront" : "SNI");
      if ((g.override_ips || []).indexOf(p.ip) >= 0) o.selected = true;
      sel.appendChild(o);
    });
    sel.addEventListener("change", async () => {
      if (!sel.value) return;
      try{ await api("/api/relays/set", {list_name: g.list_name, ip: sel.value}); log(g.label + " → " + sel.value, "ok"); await refresh(); }
      catch(e){ fail(e); }
    });
    const inp = document.createElement("input");
    inp.className = "w220"; inp.placeholder = "свой IPv4";
    inp.style.marginLeft = "8px";
    inp.addEventListener("keydown", async ev => {
      if (ev.key !== "Enter") return;
      const ip = inp.value.trim(); if (!ip) return;
      try{ await api("/api/relays/set", {list_name: g.list_name, ip}); log(g.label + " → " + ip, "ok"); await refresh(); }
      catch(e){ fail(e); }
    });
    td3.appendChild(sel); td3.appendChild(inp);
    tr.appendChild(td3);
    tb.appendChild(tr);
  });
}

function renderLastDiag(ld){
  const box = $("ld-items");
  box.innerHTML = "";
  const items = [];
  const p = S.state.profile;
  items.push({label: "Cloudflare API", value: p.connected ? "Успешно" : "Ошибка", ok: !!p.connected});
  if (ld && ld.total){
    items.push({label: "Relay IP", value: ld.ok + " из " + ld.total + " доступны", ok: ld.ok === ld.total});
    if (ld.doh_ok !== undefined && ld.doh_ok !== null) {
      items.push({label: "DoH Gateway", value: ld.doh_ok ? "Отвечает" : "Не отвечает", ok: !!ld.doh_ok});
    }
  } else {
    items.push({label: "Диагностика", value: "не запускалась", ok: false});
  }
  items.forEach(it => {
    const d = el("div", "ld-item");
    const b = el("span", "ld-badge " + (it.ok ? "ld-ok" : "ld-bad"), it.ok ? "✓" : "!");
    d.appendChild(b);
    d.appendChild(el("span", "", it.label));
    d.appendChild(el("span", it.ok ? "ok" : "bad", it.value));
    box.appendChild(d);
  });
  $("ld-updated").textContent = "Обновлено: " + (ld && ld.ts ? ld.ts : "—");
}

function renderProfile(pr){
  $("pf-account").placeholder = pr.has_account_id ? ("Сохранён: " + pr.account_id_masked) : "32 символа";
  $("pf-token").placeholder = pr.has_token ? ("Сохранён: " + pr.token_masked) : "API Token";
  $("pf-path").textContent = pr.config_path;
}

function renderDiag(){
  const tb = $("diag-tbody");
  tb.innerHTML = "";
  if (!S.diag.length){
    const tr = el("tr");
    const td = el("td", "empty", "Нажмите «Проверить все Relay IP»");
    td.colSpan = 5; tr.appendChild(td); tb.appendChild(tr); return;
  }
  S.diag.forEach(r => {
    const tr = el("tr");
    const st = el("td", r.ok ? "ok" : "bad", r.ok ? "✓ отвечает" : "✗ нет ответа");
    tr.appendChild(st);
    tr.appendChild(el("td", "", r.label));
    tr.appendChild(el("td", "mono", r.ip));
    tr.appendChild(el("td", "mono", r.host || "—"));
    tr.appendChild(el("td", "muted", r.info));
    tb.appendChild(tr);
  });
}

/* ---------------- actions ---------------- */
async function doApply(){
  const btn = $("btn-apply");
  btn.disabled = true;
  openLog();
  log("Запуск быстрой настройки…", "info");
  try{
    const r = await api("/api/apply");
    log("Готово." + (r.healed ? (" Автозаменено мёртвых релеев: " + r.healed + " групп.") : ""), "ok");
    log("DoH: " + r.doh_url, "ok");
    await refresh();
  }catch(e){ fail(e); alert("Ошибка: " + (e.message || e)); }
  finally{ btn.disabled = false; }
}

async function doHeal(){
  openLog();
  log("Автозамена мёртвых релеев…", "info");
  try{
    const r = await api("/api/relays/heal");
    if (r.changed){
      log("Заменено групп: " + r.changed, "ok");
      (r.details || []).forEach(d => log("  " + d, "ok"));
    } else {
      log("Все текущие Relay IP отвечают — замены не требуются.", "ok");
    }
    await refresh();
  }catch(e){ fail(e); }
}

async function doDiagnose(){
  const btn = $("diag-run"), old = btn.textContent;
  btn.disabled = true; btn.textContent = "Проверяю…";
  try{
    const r = await api("/api/diagnose");
    S.diag = r.results || [];
    renderDiag();
    const okN = S.diag.filter(x => x.ok).length;
    log("Диагностика: " + okN + "/" + S.diag.length + " релеев отвечают", okN === S.diag.length ? "ok" : "bad");
    await refresh();
  }catch(e){ fail(e); }
  finally{ btn.disabled = false; btn.textContent = old; }
}

async function doCfStatus(){
  $("cf-out").textContent = "Загрузка…";
  try{ $("cf-out").textContent = (await api("/api/cloudflare/status")).text || "(пусто)"; log("Статус Cloudflare получен", "ok"); }
  catch(e){ $("cf-out").textContent = "Ошибка: " + (e.message || e); fail(e); }
}

async function doCfCleanup(){
  if (!confirm("Удалить все DNS-правила и списки доменов? Точка DNS и DoH/DoT сохранятся.")) return;
  $("cf-out").textContent = "Очистка…";
  try{ $("cf-out").textContent = (await api("/api/cloudflare/cleanup")).text || "(готово)"; log("Очистка выполнена", "ok"); await refresh(); }
  catch(e){ $("cf-out").textContent = "Ошибка: " + (e.message || e); fail(e); }
}

/* ---------------- wiring ---------------- */
document.querySelectorAll(".nav-item").forEach(b => b.addEventListener("click", () => go(b.dataset.page)));
$("btn-apply").addEventListener("click", doApply);
$("relay-heal").addEventListener("click", doHeal);
$("relay-pool").addEventListener("click", async () => {
  const btn = $("relay-pool"), old = btn.textContent;
  btn.disabled = true; btn.textContent = "Собираю пул…";
  openLog();
  try{
    const r = await api("/api/relays/refresh");
    log("Пул релеев: живых " + (r.presets || 0) + " из " + (r.candidates || 0) + " проверенных",
        (r.presets ? "ok" : "bad"));
    if (!r.presets) alert("Живых узлов не нашлось. Прежние адреса оставлены.");
    await refresh();
  }catch(e){ fail(e); }
  finally{ btn.disabled = false; btn.textContent = old; }
});
$("relay-reset").addEventListener("click", async () => {
  if (!confirm("Сбросить все Relay IP к значениям по умолчанию?")) return;
  try{ await api("/api/relays/reset"); log("Relay IP сброшены", "ok"); await refresh(); }catch(e){ fail(e); }
});
$("all-replace").addEventListener("click", async () => {
  const oldIp = $("all-old").value.trim(), newIp = $("all-new").value.trim();
  if (!oldIp || !newIp){ alert("Укажите старый и новый IP"); return; }
  try{ const r = await api("/api/relays/set_all", {old_ip: oldIp, new_ip: newIp});
       log("Заменено в группах: " + r.count, "ok"); $("all-old").value=""; $("all-new").value=""; await refresh(); }
  catch(e){ fail(e); }
});
$("diag-run").addEventListener("click", doDiagnose);
$("cf-status").addEventListener("click", doCfStatus);
$("cf-cleanup").addEventListener("click", doCfCleanup);
$("ld-open").addEventListener("click", openLog);
$("log-close").addEventListener("click", closeLog);
$("log-clear").addEventListener("click", () => { $("log").textContent = ""; });

document.addEventListener("click", ev => {
  const btn = ev.target.closest("[data-copy]");
  if (!btn) return;
  const inp = $(btn.dataset.copy);
  if (!inp || !inp.value) return;
  navigator.clipboard.writeText(inp.value).then(() => {
    const old = btn.textContent; btn.textContent = "✓";
    setTimeout(() => { btn.textContent = old; }, 1200);
    log("Скопировано: " + inp.value, "ok");
  }).catch(() => { inp.select(); });
});

$("dom-group").addEventListener("change", renderDomains);

$("dom-add").addEventListener("click", async () => {
  const g = currentGroup(); if (!g) return;
  try{
    const r = await api("/api/domains/add", {list_name: g.list_name, text: $("dom-input").value});
    log("Добавлено: " + (r.added||[]).length + ", уже были: " + (r.skipped||[]).length + ", некорректных: " + (r.invalid||[]).length, "ok");
    $("dom-input").value = ""; await refresh();
  }catch(e){ fail(e); }
});
$("dom-remove").addEventListener("click", async () => {
  const g = currentGroup(); if (!g) return;
  try{
    const r = await api("/api/domains/remove", {list_name: g.list_name, text: $("dom-input").value});
    log("Удалено: " + (r.removed||[]).length + ", не найдено: " + (r.not_found||[]).length, "ok");
    $("dom-input").value = ""; await refresh();
  }catch(e){ fail(e); }
});
$("dom-reset").addEventListener("click", async () => {
  if (!confirm("Сбросить домены и тумблеры к встроенным значениям? Свои группы сохранятся.")) return;
  try{ await api("/api/domains/reset"); log("Домены и тумблеры сброшены", "ok"); await refresh(); }catch(e){ fail(e); }
});
$("cg-create").addEventListener("click", async () => {
  const label = $("cg-label").value.trim();
  if (!label){ alert("Введите название группы"); return; }
  try{
    const r = await api("/api/groups/create", {label, text: $("cg-domains").value, ip: $("cg-ip").value.trim()});
    log("Создана группа " + r.label + " (" + r.count + " дом.) → " + r.ip, "ok");
    $("cg-label").value=""; $("cg-domains").value=""; $("cg-ip").value="";
    await refresh();
  }catch(e){ fail(e); alert("Ошибка: " + (e.message || e)); }
});

$("pf-save").addEventListener("click", async () => {
  const aid = $("pf-account").value.trim(), tok = $("pf-token").value.trim();
  if (!aid || !tok){ alert("Введите Account ID и API Token"); return; }
  $("pf-status").textContent = "Сохранение и проверка…";
  try{
    const r = await api("/api/profile/save", {account_id: aid, api_token: tok});
    $("pf-status").textContent = r.ok ? "✓ Ключи сохранены, подключение подтверждено" : ("✗ " + r.error);
    log(r.ok ? "Профиль сохранён" : ("Проверка не прошла: " + r.error), r.ok ? "ok" : "bad");
    $("pf-token").value = ""; await refresh();
  }catch(e){ $("pf-status").textContent = "Ошибка: " + (e.message || e); fail(e); }
});
$("pf-verify").addEventListener("click", async () => {
  $("pf-status").textContent = "Проверка…";
  try{
    const r = await api("/api/profile/verify");
    $("pf-status").textContent = r.ok ? "✓ Подключение активно" : ("✗ " + r.error);
    await refresh();
  }catch(e){ $("pf-status").textContent = "Ошибка: " + (e.message || e); }
});
$("pf-clear").addEventListener("click", async () => {
  if (!confirm("Удалить сохранённые Account ID и API Token с диска?")) return;
  try{ await api("/api/profile/clear"); log("Ключи удалены", "ok"); $("pf-status").textContent = ""; await refresh(); }
  catch(e){ fail(e); }
});

$("upd-check").addEventListener("click", async () => {
  $("upd-out").textContent = "Проверка…";
  try{
    const r = await api("/api/updates/check");
    $("upd-out").textContent = r.text;
    log(r.has_update ? ("Доступна версия " + r.tag) : "Обновлений нет", r.has_update ? "ok" : "info");
  }catch(e){ $("upd-out").textContent = "Ошибка: " + (e.message || e); fail(e); }
});
$("upd-sync").addEventListener("click", async () => {
  $("upd-out").textContent = "Синхронизация…";
  try{
    const r = await api("/api/updates/sync");
    $("upd-out").textContent = "Синхронизировано групп: " + r.count + ", Relay IP: " + r.presets +
      (r.updated ? (" (версия от " + r.updated + ")") : "");
    log("Списки синхронизированы: " + r.count + " групп", "ok");
    await refresh();
  }catch(e){ $("upd-out").textContent = "Ошибка: " + (e.message || e); fail(e); }
});

function renderDataStatus(st){
  const d = st.data_status || {};
  const el2 = $("data-meta");
  if (!el2) return;
  if (d.source === "repo") {
    el2.textContent = "данные из репозитория" + (d.updated ? (" · " + d.updated) : "") +
      (d.fetched_at ? (" · скачано " + d.fetched_at) : "");
  } else {
    el2.textContent = "встроенные значения";
  }
}

$("data-sync").addEventListener("click", async () => {
  $("data-out").textContent = "Загрузка data/groups.json и data/relays.json…";
  openLog();
  try{
    const r = await api("/api/updates/sync");
    $("data-out").textContent =
      "✓ Данные обновлены из репозитория\n" +
      "  групп: " + r.count + "\n  Relay IP: " + r.presets + "\n" +
      (r.updated ? "  версия данных: " + r.updated + "\n" : "") +
      "\nЛокальные правки доменов и релеев сохранены — они приоритетнее.\n" +
      "Примените изменения к Cloudflare кнопкой «Быстрая настройка».";
    log("Данные из репозитория: " + r.count + " групп, " + r.presets + " релеев", "ok");
    await refresh();
  }catch(e){ $("data-out").textContent = "Ошибка: " + (e.message || e); fail(e); }
});

$("data-export").addEventListener("click", async () => {
  try{
    const r = await api("/api/data/export");
    const payload = r.payload;
    const groups = JSON.stringify({schema: payload.schema, updated: payload.updated, groups: payload.groups}, null, 2);
    const relays = JSON.stringify({schema: payload.schema, updated: payload.updated, presets: payload.presets}, null, 2);
    const blob = new Blob(
      ["## data/groups.json\n```json\n" + groups + "\n```\n\n## data/relays.json\n```json\n" + relays + "\n```\n"],
      {type: "text/markdown"});
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "cf-data-" + (payload.updated || "export") + ".md";
    document.body.appendChild(a); a.click(); a.remove();
    $("data-out").textContent = "✓ Экспортировано групп: " + payload.groups.length +
      ", Relay IP: " + payload.presets.length + "\nФайл скачан: " + a.download +
      "\nСкопируйте блоки в data/groups.json и data/relays.json репозитория.";
    log("Данные экспортированы", "ok");
  }catch(e){ $("data-out").textContent = "Ошибка: " + (e.message || e); fail(e); }
});

const startPage = (location.hash || "").replace("#", "") || "overview";
go(TITLES[startPage] ? startPage : "overview");
log("Панель загружена", "info");
refresh().catch(e => log("Не удалось загрузить состояние: " + (e.message || e), "bad"));
"""
