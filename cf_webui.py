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
  color-scheme:dark;
  --bg:#0b0f14;
  --sidebar:#0e131a;
  --surface:#121a24;
  --surface-2:#17212d;
  --surface-3:#0e151e;
  --line:#263342;
  --line-soft:#202b38;
  --text:#edf2f7;
  --muted:#a0adbb;
  --dim:#7c8a99;
  --orange:#f48120;
  --orange-hover:#ff9638;
  --green:#29c36a;
  --red:#f16b72;
  --blue:#76a9fa;
  --radius:12px;
  --shadow:0 10px 28px rgba(0,0,0,.18);
}
*{box-sizing:border-box}
html,body{margin:0;min-height:100%;background:var(--bg)}
body{
  color:var(--text);
  font:14px/1.5 "Segoe UI Variable","Segoe UI",Inter,system-ui,-apple-system,sans-serif;
  -webkit-font-smoothing:antialiased;
}
button,input,select,textarea{font:inherit}
button{cursor:pointer}
button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{
  outline:2px solid var(--orange);outline-offset:2px
}
svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
code{background:#0b121a;padding:2px 6px;border-radius:5px;font-size:.92em;color:#c4d5ff;border:1px solid var(--line-soft);overflow-wrap:anywhere}
.muted{color:var(--muted)}.small{font-size:12px}.right{text-align:right}

.app{display:flex;min-height:100vh}
/* Sidebar */
.sidebar{
  width:244px;flex:0 0 244px;background:var(--sidebar);border-right:1px solid var(--line-soft);
  display:flex;flex-direction:column;position:sticky;top:0;height:100vh;min-height:560px;
}
.brand{display:flex;gap:13px;align-items:center;padding:25px 22px 28px}
.brand-logo{width:43px;height:32px;color:var(--orange);stroke:none;fill:var(--orange);flex:none}
.brand-name{font-size:16px;font-weight:700;line-height:1.3;letter-spacing:-.2px;color:#fff}
.brand-sub{font-size:11px;color:var(--dim);margin-top:5px;letter-spacing:.02em}
.nav{display:flex;flex-direction:column;gap:5px;padding:0 12px}
.nav-item{
  min-height:43px;display:flex;align-items:center;gap:12px;padding:10px 13px;
  border:1px solid transparent;border-radius:8px;background:transparent;color:var(--muted);
  font:inherit;font-weight:500;text-align:left;transition:background .15s,color .15s,border-color .15s;
}
.nav-item svg{width:18px;height:18px;flex:none;color:#94a3b8}
.nav-item:hover{background:#17212c;color:#f1f5f9}
.nav-item.active{background:#1b2632;border-color:#2b3948;color:#fff;font-weight:650;box-shadow:inset 3px 0 var(--orange)}
.nav-item.active svg{color:var(--orange)}
.sidebar-foot{margin-top:auto;padding:16px}
.foot-card{display:flex;gap:11px;align-items:center;background:#121a24;border:1px solid var(--line-soft);border-radius:9px;padding:12px}
.foot-ic{width:19px;height:19px;color:var(--muted);flex:none}
.foot-title{font-size:11px;color:#d4dde7;font-weight:600}.foot-ver{font-size:11px;color:var(--dim);margin-top:3px}

/* Main header */
.main{flex:1;min-width:0;padding:27px clamp(22px,3vw,44px) 40px;max-width:1800px;margin:0 auto}
.topbar{display:flex;align-items:center;justify-content:space-between;gap:20px;margin-bottom:26px;flex-wrap:wrap}
.topbar-left h1{margin:0;font-size:26px;line-height:1.2;font-weight:700;letter-spacing:-.55px;color:#f7f9fc}
.page-sub{margin:6px 0 0;color:var(--muted);font-size:13px}
.topbar-right{display:flex;align-items:center;gap:11px;flex-wrap:wrap}
.pill{display:inline-flex;align-items:center;gap:8px;min-height:34px;padding:6px 12px;border-radius:7px;border:1px solid var(--line);background:#131c26;color:var(--muted);font-size:12px;font-weight:650;white-space:nowrap}
.pill:before{content:"";width:7px;height:7px;border-radius:50%;background:#7c8a99}
.pill.ok{color:#70e3a0;border-color:#24583c;background:#10251a}.pill.ok:before{background:var(--green);box-shadow:0 0 7px #29c36a88}
.pill.bad{color:#ff9da2;border-color:#63323a;background:#29171b}.pill.bad:before{background:var(--red)}
.btn-orange,.btn-ghost{
  min-height:38px;display:inline-flex;align-items:center;justify-content:center;gap:8px;
  padding:9px 15px;border-radius:7px;font-size:12.5px;font-weight:650;white-space:nowrap;transition:.15s;
}
.btn-orange{border:1px solid #f58b31;color:#211307;background:var(--orange)}
.btn-orange:hover{background:var(--orange-hover);border-color:var(--orange-hover)}
.btn-orange:disabled{background:#49301d;border-color:#49301d;color:#9a8069;cursor:not-allowed}
.btn-orange .ic{width:16px;height:16px;stroke-width:2}
.btn-ghost{background:#18222e;border:1px solid #304052;color:#d2dbe5}
.btn-ghost:hover{background:#202d3b;border-color:#40546a;color:#fff}
.btn-ghost.danger{color:#ff9da2;border-color:#56313a;background:#24171c}
.btn-ghost.danger:hover{background:#321d24;border-color:#75414b}
.link{background:none;border:0;color:var(--blue);font-size:12.5px;font-weight:650;padding:4px 2px}
.link:hover{color:#a9c8ff;text-decoration:underline}

/* Pages and cards */
.page{display:none;animation:fade .14s ease}.page.active{display:block}
@keyframes fade{from{opacity:.5;transform:translateY(3px)}to{opacity:1;transform:none}}
.panel{min-width:0;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:19px 20px;margin-bottom:16px;box-shadow:var(--shadow)}
.panel.narrow{max-width:760px}
.panel-head{display:flex;align-items:center;gap:10px;margin-bottom:16px;min-height:22px}
.panel-head h2,.ld-title h2{margin:0;font-size:15px;line-height:1.3;font-weight:700;color:#f3f6fa}
.panel-head .ic-muted{color:var(--muted);width:18px;height:18px}
.panel-meta{margin-left:auto;color:var(--muted);font-size:12px;white-space:nowrap}

/* Dashboard stats */
.stats{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:13px;margin-bottom:16px}
.stat{display:flex;gap:13px;align-items:center;min-width:0;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:16px}
.stat-ic{width:42px;height:42px;border-radius:10px;display:grid;place-items:center;flex:none}
.stat-ic svg{width:21px;height:21px}
.ic-green{color:#5ee39a;background:#12291d;border:1px solid #24563a}
.ic-blue{color:#7db2ff;background:#14243a;border:1px solid #29496e}
.ic-indigo{color:#a5a8ff;background:#1d2040;border:1px solid #383d70}
.ic-violet{color:#c1a0ff;background:#281d3e;border:1px solid #4a356e}
.stat-label{font-size:11.5px;color:var(--muted);margin-bottom:4px;font-weight:550}
.stat-value{font-size:20px;line-height:1.2;font-weight:720;letter-spacing:-.35px;color:#f7f9fc;overflow-wrap:anywhere}
.v-green{color:#5ee39a}
.cols{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(300px,.9fr);gap:16px;align-items:start}
.cols .panel{margin-bottom:0}

/* Tables */
.panel:has(.table){overflow-x:auto}
.table{width:100%;border-collapse:collapse;min-width:560px}
.table th{text-align:left;font-size:10.5px;font-weight:700;letter-spacing:.055em;text-transform:uppercase;color:var(--dim);padding:0 10px 11px;border-bottom:1px solid var(--line);white-space:nowrap}
.table td{padding:12px 10px;border-bottom:1px solid var(--line-soft);font-size:12.5px;vertical-align:middle}
.table tbody tr:last-child td{border-bottom:0}
.table tbody tr:hover td{background:#182330}
.table td.empty{text-align:center;color:var(--muted);padding:30px 14px}
.g-name{display:flex;align-items:center;gap:10px;font-weight:600;min-width:170px}
.gdot{width:23px;height:23px;border-radius:6px;display:grid;place-items:center;flex:none;font-size:10.5px;color:#10151b;font-weight:800}
.mono{font-family:"Cascadia Code",Consolas,monospace;font-size:11.5px;color:#c2d0df;overflow-wrap:anywhere}
.ok{color:#5ee39a;font-weight:650}.bad{color:#ff858b;font-weight:650}
.tag{font-size:10.5px;background:#1b2733;border:1px solid #354454;color:#bdc9d6;border-radius:5px;padding:2px 7px}

/* Switch */
.switch{position:relative;width:40px;height:23px;flex:none;display:inline-block;vertical-align:middle}
.switch input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:pointer;z-index:2}
.slider{position:absolute;inset:0;background:#354252;border:1px solid #4a5969;border-radius:999px;transition:.16s}
.slider:before{content:"";position:absolute;width:15px;height:15px;border-radius:50%;left:3px;top:3px;background:#d7e0e9;transition:.16s}
.switch input:checked + .slider{background:#18884a;border-color:#29b765}
.switch input:checked + .slider:before{transform:translateX(17px);background:#fff}
.switch input:focus-visible + .slider{outline:2px solid var(--orange);outline-offset:3px}

/* Connection */
.field{margin-bottom:14px;min-width:0}.field label{display:block;font-size:12px;color:var(--muted);margin-bottom:6px;font-weight:550}
.copyrow{display:flex;gap:7px;min-width:0}
.copyrow input{flex:1;min-width:0;width:0;background:#0d141d;border:1px solid var(--line);border-radius:7px;padding:9px 10px;color:#c7d4e2;font-family:"Cascadia Code",Consolas,monospace;font-size:11.5px}
.copy{width:36px;flex:none;border-radius:7px;border:1px solid #304052;background:#1a2633;color:#b8c5d3;font-size:16px}
.copy:hover{color:#fff;background:#263647;border-color:#4b6178}
.sep{height:1px;background:var(--line-soft);margin:16px 0}
.conn-row{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:5px 0;font-size:12.5px}
.conn-row b{font-size:14px;font-weight:700;text-align:right}

/* Last diagnostics */
.lastdiag{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin-top:16px;padding:15px 18px}
.ld-title{display:flex;align-items:center;gap:9px;flex:none}.ld-title .ic-blue{color:#80adff;width:18px;height:18px}
.ld-items{display:flex;gap:18px 22px;flex-wrap:wrap;flex:1;min-width:220px}
.ld-item{display:flex;align-items:center;gap:8px;font-size:12px;white-space:nowrap}
.ld-badge{width:19px;height:19px;border-radius:5px;display:grid;place-items:center;flex:none;font-size:10px;font-weight:800}
.ld-ok{background:#153323;color:#70e3a0}.ld-bad{background:#351b20;color:#ff858b}
.ld-right{display:flex;align-items:center;gap:13px;margin-left:auto;flex-wrap:wrap}
.footnote{display:flex;align-items:center;gap:8px;color:var(--dim);font-size:11.5px;margin:14px 2px 0}.footnote svg{width:15px;height:15px}

/* Forms */
.row{display:flex;gap:9px;align-items:center;flex-wrap:wrap;margin-bottom:12px;min-width:0}
.row:last-child{margin-bottom:0}.row.end{justify-content:flex-end}
.grow{flex:1 1 240px;min-width:200px}.w220{width:220px;max-width:100%}
input,select,textarea{font:inherit;font-size:12.5px;color:var(--text);background:#0d141d;border:1px solid #304052;border-radius:7px;padding:9px 11px;min-width:0;max-width:100%;}
input::placeholder,textarea::placeholder{color:#718092;opacity:1}
input:focus,select:focus,textarea:focus{border-color:var(--orange);outline:none;box-shadow:0 0 0 3px #f481201c}
select{cursor:pointer}
#dom-group{flex:0 1 245px;min-width:180px}
#dom-input{flex:1 1 280px}
#cg-label{flex:1 1 160px}#cg-ip{flex:0 1 210px}#cg-domains{flex:2 1 260px}
#page-relays .table{min-width:680px}#page-relays .table td:nth-child(3){min-width:300px}
#page-relays .table select{width:min(230px,48%)}
#page-relays .table input{width:180px}
#page-profile .field input{width:100%}
#page-profile .row{margin-top:16px}
.chips{display:flex;flex-wrap:wrap;gap:7px;padding:12px;background:#0e151e;border:1px solid var(--line-soft);border-radius:8px;min-height:58px;margin-bottom:12px}
.chips.empty{color:var(--muted);align-items:center;justify-content:center;font-size:12.5px}
.chip{display:inline-flex;align-items:center;gap:7px;background:#1a2632;border:1px solid #344454;border-radius:6px;padding:5px 7px 5px 10px;font-size:11.5px;color:#d1dce7;overflow-wrap:anywhere}
.chip button{border:0;background:transparent;color:#9aa9b8;padding:0 3px;font-size:15px;line-height:1;border-radius:4px}
.chip button:hover{color:#ff858b;background:#ff858b1a}
.out{background:#0b121a;border:1px solid var(--line-soft);border-radius:8px;padding:13px;margin:12px 0 0;min-height:64px;max-height:300px;overflow:auto;font-family:"Cascadia Code",Consolas,monospace;font-size:11.5px;line-height:1.6;color:#c0cfde;white-space:pre-wrap;overflow-wrap:anywhere}
#page-settings .panel>p{max-width:1000px;line-height:1.65}

/* Log drawer */
.drawer{position:fixed;right:18px;bottom:18px;width:min(680px,calc(100vw - 36px));z-index:40;background:#101821;border:1px solid #344454;border-radius:12px;transform:translateY(calc(100% + 28px));transition:transform .2s ease;box-shadow:0 18px 55px #0009;overflow:hidden}
.drawer.open{transform:none}
.loghead{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line);font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#c7d2df}
.loghead-actions{display:flex;gap:14px;text-transform:none;letter-spacing:0}
#log{margin:0;padding:13px 16px;max-height:250px;overflow:auto;font-family:"Cascadia Code",Consolas,monospace;font-size:11.5px;line-height:1.6;color:#c3d0de;white-space:pre-wrap;overflow-wrap:anywhere}
.log-ok{color:#70e3a0}.log-bad{color:#ff858b}.log-info{color:#8db6ff}

@media(max-width:1250px){
  .main{padding-left:24px;padding-right:24px}
  .stats{grid-template-columns:repeat(2,minmax(0,1fr))}
  .cols{grid-template-columns:minmax(0,1fr)}
  .cols .panel{margin-bottom:16px}
}
@media(max-width:900px){
  .sidebar{width:210px;flex-basis:210px}
  .brand{padding-left:17px;padding-right:14px}
  .main{padding:22px 18px 32px}
  .topbar-left h1{font-size:23px}
}
@media(max-width:650px){
  .app{display:block}
  .sidebar{position:relative;width:100%;height:auto;min-height:0;border-right:0;border-bottom:1px solid var(--line-soft)}
  .brand{padding:12px 16px 10px;gap:10px}.brand-logo{width:34px;height:26px}.brand-name{font-size:14px}.brand-sub{font-size:10px;margin-top:2px}
  .nav{display:flex;flex-direction:row;gap:5px;padding:0 10px 10px;overflow-x:auto;scrollbar-width:thin}
  .nav-item{flex:0 0 auto;min-height:36px;padding:8px 10px;font-size:11.5px;gap:7px}
  .nav-item svg{width:15px;height:15px}.sidebar-foot{display:none}
  .main{padding:19px 13px 28px}
  .topbar{align-items:flex-start;margin-bottom:19px;gap:12px}
  .topbar-left h1{font-size:21px}.page-sub{font-size:12px}
  .topbar-right{width:100%;justify-content:space-between}
  .stats{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
  .stat{padding:12px;gap:9px}.stat-ic{width:34px;height:34px}.stat-ic svg{width:18px;height:18px}
  .stat-label{font-size:10.5px}.stat-value{font-size:17px}
  .panel{padding:15px 13px;margin-bottom:12px}
  .panel-head{margin-bottom:13px}
  .lastdiag{align-items:flex-start;gap:12px}.ld-items{flex-basis:100%;gap:10px 15px}.ld-right{margin-left:0;width:100%;justify-content:space-between}
  .row{align-items:stretch}.row>*{max-width:100%}.row .btn-orange,.row .btn-ghost{flex:0 0 auto}
  #dom-group,#dom-input,#cg-label,#cg-ip,#cg-domains{flex:1 1 100%;width:100%}
  #page-relays .table select{width:100%;max-width:220px}#page-relays .table input{width:140px}
  .panel-meta{font-size:11px}
}
@media(max-width:390px){
  .stats{grid-template-columns:1fr}
  .topbar-right{align-items:stretch;flex-direction:column}
  .topbar-right>*{justify-content:center}
  .nav-item span{display:inline}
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
