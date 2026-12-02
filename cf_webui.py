#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Локальный веб-интерфейс для CloudflareDNS Setup.

Только стандартная библиотека: http.server + встроенные HTML/CSS/JS.
Сервер слушает 127.0.0.1 на случайном (или заданном) порту и общается
с браузером по простому JSON-API. Все операции выполняются тем же кодом,
что и консольное меню (setup_cf_dns.py), поэтому поведение идентично.
"""

import contextlib
import importlib
import io
import json
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from cf_webui_assets import APP_CSS, APP_JS, INDEX_HTML


def _load_core():
    """Возвращает модуль ядра — __main__ (при запуске скриптом) или setup_cf_dns."""
    mod = sys.modules.get("__main__")
    if mod is not None and hasattr(mod, "CloudflareGatewaySetup") and hasattr(mod, "AppConfig"):
        return mod
    return importlib.import_module("setup_cf_dns")


CORE = _load_core()
CFG = CORE.AppConfig()
LOCK = threading.RLock()

# Кэш сведений о подключении (DoH/DoT, задержка API) — чтобы не дёргать
# Cloudflare API на каждое обновление страницы.
_CONN_TTL = 45.0
_CONN = {"ts": 0.0, "account": "", "data": {}}

# Результат последней диагностики (для строки «Последняя диагностика» на обзоре).
LAST_DIAG = None


# ------------------------------------------------------------------------------
# Вспомогательные функции
# ------------------------------------------------------------------------------

class ApiError(Exception):
    """Ожидаемая ошибка, которую надо показать пользователю в интерфейсе."""


@contextlib.contextmanager
def _capture():
    """Перехватывает stdout, чтобы показать вывод операций в интерфейсе."""
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            yield buf
    finally:
        pass


def _tail(text: str, limit: int = 6000) -> str:
    text = (text or "").strip()
    return text if len(text) <= limit else "…\n" + text[-limit:]


def _require_credentials():
    if not CFG.account_id or not CFG.api_token:
        raise ApiError("Сначала укажите Account ID и API Token во вкладке «Профиль».")
    return CFG.account_id, CFG.api_token


def _client():
    aid, tok = _require_credentials()
    return CORE.CloudflareGatewaySetup(aid, tok)


def _client_soft(timeout: float = 5.0):
    """Клиент для необязательных проверок: возвращает (client, error_text)."""
    if not CFG.account_id or not CFG.api_token:
        return None, "ключи не заданы"
    client = CORE.CloudflareGatewaySetup(CFG.account_id, CFG.api_token, timeout=timeout)
    try:
        client.verify_token()
        return client, ""
    except Exception as exc:  # noqa: BLE001
        return None, str(exc)


def _connection_info(force: bool = False) -> dict:
    """
    Сведения о подключении для панели «Подключение»: DoH/DoT и задержка API.
    Результат кэшируется на _CONN_TTL секунд.
    """
    data = {"doh_url": "", "dot_host": "", "api_latency_ms": None, "api_ok": False}
    if not CFG.account_id or not CFG.api_token:
        return data

    now = time.time()
    if (not force and _CONN.get("data") and _CONN.get("account") == CFG.account_id
            and now - _CONN.get("ts", 0.0) < _CONN_TTL):
        return dict(_CONN["data"])

    try:
        t0 = time.time()
        client = CORE.CloudflareGatewaySetup(CFG.account_id, CFG.api_token, timeout=6.0)
        client.verify_token()
        data["api_latency_ms"] = int((time.time() - t0) * 1000)
        data["api_ok"] = True
        try:
            url = client.get_existing_doh_url()
            if url:
                data["doh_url"] = url
                data["dot_host"] = url.split("//", 1)[1].split("/")[0]
        except Exception:  # noqa: BLE001
            pass
    except Exception:  # noqa: BLE001
        pass

    _CONN.update({"ts": now, "account": CFG.account_id, "data": dict(data)})
    return data


def _invalidate_connection_cache() -> None:
    _CONN["ts"] = 0.0


# ------------------------------------------------------------------------------
# Состояние
# ------------------------------------------------------------------------------

def _state_payload() -> dict:
    groups = CFG.build_groups()
    connection = _connection_info()
    connected = bool(connection.get("api_ok"))

    payload_groups = []
    total = 0
    for grp in groups:
        total += len(grp["domains"])
        payload_groups.append({
            "list_name": grp["list_name"],
            "label": grp.get("label") or grp["list_name"],
            "rule_name": grp.get("rule_name") or grp["list_name"],
            "enabled": bool(grp.get("default_enabled", True)),
            "domains_count": len(grp["domains"]),
            "domains": list(grp["domains"]),
            "override_ips": list(grp["override_ips"]),
            "probe_domain": grp.get("probe_domain") or (grp["domains"][0] if grp["domains"] else ""),
            "custom": bool(grp.get("custom")),
        })

    return {
        "version": CORE.APP_VERSION,
        "profile": {
            "has_account_id": bool(CFG.account_id),
            "has_token": bool(CFG.api_token),
            "account_id_masked": CORE.mask_secret(CFG.account_id, 6, 4) if CFG.account_id else "",
            "token_masked": CORE.mask_secret(CFG.api_token, 6, 4) if CFG.api_token else "",
            "connected": connected,
            "config_path": str(CFG.path),
        },
        "groups": payload_groups,
        "presets": [dict(p) for p in CORE.RELAY_PRESETS],
        "connection": {
            "doh_url": connection.get("doh_url", ""),
            "dot_host": connection.get("dot_host", ""),
            "api_latency_ms": connection.get("api_latency_ms"),
            "api_ok": bool(connection.get("api_ok")),
        },
        "last_diag": dict(LAST_DIAG) if LAST_DIAG else None,
        "data_status": CORE.get_data_status(),
        "limits": {"domains_used": total, "domains_limit": 1000},
    }


# ------------------------------------------------------------------------------
# Обработчики API
# ------------------------------------------------------------------------------

def api_state(_payload):
    return _state_payload()


def api_group_toggle(payload):
    list_name = (payload.get("list_name") or "").strip()
    if not list_name:
        raise ApiError("Не указана группа")
    with LOCK:
        CFG.enabled_overrides[list_name] = bool(payload.get("enabled"))
        CFG.save()
    return {"ok": True}


def api_group_delete(payload):
    list_name = (payload.get("list_name") or "").strip()
    with LOCK:
        idx = next((i for i, g in enumerate(CFG.custom_groups) if g.get("list_name") == list_name), None)
        if idx is None:
            raise ApiError("Своя группа не найдена")
        CFG.custom_groups.pop(idx)
        CFG.enabled_overrides.pop(list_name, None)
        CFG.relay_overrides.pop(list_name, None)
        CFG.domain_overrides.pop(list_name, None)
        CFG.save()
    return {"ok": True}


def api_group_create(payload):
    label = (payload.get("label") or "").strip()
    if not label:
        raise ApiError("Введите название группы")
    domains, invalid = CORE.parse_domain_batch(payload.get("text") or "")
    if not domains:
        raise ApiError("Не найдено ни одного корректного домена")

    ip = (payload.get("ip") or "").strip()
    if ip:
        if not CORE.is_valid_ipv4(ip):
            raise ApiError("Некорректный IPv4-адрес релея")
    else:
        ip = CORE.RELAY_PRESETS[0]["ip"]

    with LOCK:
        groups = CFG.build_groups()
        existing = {g["list_name"] for g in groups}
        slug = CORE.make_safe_slug(label)
        list_name = f"Custom_{slug}_Domains"
        suffix = 2
        while list_name in existing:
            list_name = f"Custom_{slug}_{suffix}_Domains"
            suffix += 1

        new_group = {
            "list_name": list_name,
            "rule_name": f"Custom {slug} Override",
            "label": label,
            "domains": domains,
            "override_ips": [ip],
            "default_enabled": True,
            "probe_domain": domains[0],
            "custom": True,
        }
        CFG.custom_groups.append(new_group)
        CFG.enabled_overrides[list_name] = True
        CFG.relay_overrides[list_name] = [ip]
        CFG.domain_overrides[list_name] = list(domains)
        CFG.save()

    return {"ok": True, "label": label, "list_name": list_name, "count": len(domains), "ip": ip,
            "invalid": invalid[:20]}


def _find_group(list_name: str) -> dict:
    for grp in CFG.build_groups():
        if grp["list_name"] == list_name:
            return grp
    raise ApiError("Группа не найдена")


def api_domains_add(payload):
    list_name = (payload.get("list_name") or "").strip()
    grp = _find_group(list_name)
    valid, invalid = CORE.parse_domain_batch(payload.get("text") or "")
    doms = list(grp["domains"])
    added, skipped = [], []
    for dom in valid:
        if dom in doms:
            skipped.append(dom)
        else:
            doms.append(dom)
            added.append(dom)
    if added:
        with LOCK:
            CFG.domain_overrides[list_name] = doms
            CFG.save()
    return {"ok": True, "added": added, "skipped": skipped, "invalid": invalid[:20],
            "total": len(doms)}


def api_domains_remove(payload):
    list_name = (payload.get("list_name") or "").strip()
    grp = _find_group(list_name)
    valid, invalid = CORE.parse_domain_batch(payload.get("text") or "")
    targets = set(valid)
    for raw in invalid:
        targets.add((raw or "").strip().lower())
    doms = list(grp["domains"])
    removed = [d for d in doms if d in targets]
    not_found = [t for t in targets if t not in doms]
    if removed:
        with LOCK:
            CFG.domain_overrides[list_name] = [d for d in doms if d not in targets]
            CFG.save()
    return {"ok": True, "removed": removed, "not_found": not_found[:20]}


def api_domains_reset(_payload):
    with LOCK:
        CFG.domain_overrides = {}
        CFG.enabled_overrides = {}
        CFG.save()
    return {"ok": True}


def api_relays_set(payload):
    list_name = (payload.get("list_name") or "").strip()
    ip = (payload.get("ip") or "").strip()
    if not CORE.is_valid_ipv4(ip):
        raise ApiError("Некорректный IPv4-адрес")
    _find_group(list_name)
    with LOCK:
        CFG.relay_overrides[list_name] = [ip]
        CFG.save()
    return {"ok": True}


def api_relays_set_all(payload):
    old_ip = (payload.get("old_ip") or "").strip()
    new_ip = (payload.get("new_ip") or "").strip()
    if not CORE.is_valid_ipv4(new_ip):
        raise ApiError("Некорректный новый IPv4-адрес")
    if not old_ip:
        raise ApiError("Укажите старый IP")
    count = 0
    with LOCK:
        for grp in CFG.build_groups():
            if old_ip in grp["override_ips"]:
                CFG.relay_overrides[grp["list_name"]] = [new_ip]
                count += 1
        if count:
            CFG.save()
    return {"ok": True, "count": count}


def api_relays_reset(_payload):
    with LOCK:
        CFG.relay_overrides = {}
        CFG.save()
    return {"ok": True}


def api_relays_heal(_payload):
    with LOCK:
        groups = CFG.build_groups()
        with _capture() as buf:
            changed = CORE.auto_heal_relays(groups, CFG)
        text = buf.getvalue()
    details = [ln.strip(" ✓✗-") for ln in text.splitlines() if ln.strip()][:40]
    return {"ok": True, "changed": changed, "details": details, "log": _tail(text)}


def api_relays_refresh(_payload):
    try:
        import cf_relays
    except Exception as exc:  # noqa: BLE001
        raise ApiError(f"Модуль пула недоступен: {exc}")
    info = cf_relays.refresh_and_apply(CORE)
    return {"ok": True, "candidates": info.get("candidates", 0),
            "presets": len(info.get("presets") or [])}


def api_diagnose(_payload):
    groups = CFG.build_groups()
    tasks = []
    for grp in groups:
        host = grp.get("probe_domain") or (grp["domains"][0] if grp["domains"] else "")
        for ip in grp["override_ips"]:
            tasks.append((grp["list_name"], grp.get("label") or grp["list_name"], ip, host,
                          bool(grp.get("default_enabled", True))))

    def work(task):
        list_name, label, ip, host, enabled = task
        if not host:
            return {"list_name": list_name, "label": label, "ip": ip, "host": host,
                    "enabled": enabled, "ok": False, "info": "нет probe-домена"}
        ok, info = CORE.probe_tls_endpoint(ip, host, 3.0)
        return {"list_name": list_name, "label": label, "ip": ip, "host": host,
                "enabled": enabled, "ok": ok, "info": info}

    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(work, tasks))

    # Запоминаем сводку для строки «Последняя диагностика» на обзоре.
    global LAST_DIAG
    ok_count = sum(1 for r in results if r["ok"])
    doh_ok = None
    conn = _connection_info()
    host_for_doh = next((r["host"] for r in results if r.get("host")), "")
    if conn.get("doh_url") and host_for_doh:
        try:
            doh_ok = bool(CORE.query_doh_ip(conn["doh_url"], host_for_doh))
        except Exception:  # noqa: BLE001
            doh_ok = False
    LAST_DIAG = {
        "ts": time.strftime("%H:%M:%S"),
        "ok": ok_count,
        "total": len(results),
        "doh_ok": doh_ok,
        "items": [{"label": r["label"], "ip": r["ip"], "ok": r["ok"]} for r in results[:6]],
    }
    return {"ok": True, "results": results}


def api_apply(_payload):
    client = _client()
    healed = 0
    with LOCK:
        groups = CFG.build_groups()
        with _capture() as buf:
            healed = CORE.auto_heal_relays(groups, CFG)
            if healed:
                groups = CFG.build_groups()
            client.run(groups=groups, interactive_groups=False, interactive_cleanup=False)
            loc = client.get_or_create_location("home")
        text = buf.getvalue()

    sub = (loc or {}).get("doh_subdomain") or ""
    doh_url = f"https://{sub}.cloudflare-gateway.com/dns-query" if sub else ""
    dot_host = f"{sub}.cloudflare-gateway.com" if sub else ""
    _invalidate_connection_cache()
    return {"ok": True, "healed": healed, "doh_url": doh_url, "dot_host": dot_host,
            "ipv4": (loc or {}).get("ipv4_destination", ""), "log": _tail(text)}


def api_cf_status(_payload):
    client = _client()
    with _capture() as buf:
        client.print_status()
    return {"ok": True, "text": _tail(buf.getvalue(), 20000)}


def api_cf_cleanup(_payload):
    client = _client()
    with _capture() as buf:
        client.cleanup_existing_settings()
    return {"ok": True, "text": _tail(buf.getvalue(), 20000)}


def api_profile_save(payload):
    account_id = (payload.get("account_id") or "").strip()
    api_token = (payload.get("api_token") or "").strip()
    if not account_id or not api_token:
        raise ApiError("Заполните оба поля")
    with LOCK:
        CFG.account_id = account_id
        CFG.api_token = api_token
        CFG.save()
    _invalidate_connection_cache()
    if len(account_id) != 32:
        return {"ok": False, "error": "Account ID обычно состоит из 32 символов — проверьте значение"}
    try:
        CORE.CloudflareGatewaySetup(account_id, api_token, timeout=10.0).verify_token()
        return {"ok": True}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(exc)}


def api_profile_verify(_payload):
    if not CFG.account_id or not CFG.api_token:
        return {"ok": False, "error": "ключи не заданы"}
    try:
        CORE.CloudflareGatewaySetup(CFG.account_id, CFG.api_token, timeout=10.0).verify_token()
        return {"ok": True}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": str(exc)}


def api_profile_clear(_payload):
    global LAST_DIAG
    with LOCK:
        CFG.clear_credentials()
    _invalidate_connection_cache()
    LAST_DIAG = None
    return {"ok": True}


def api_updates_check(_payload):
    try:
        rel = CORE.fetch_latest_release_info(timeout=8)
    except Exception as exc:  # noqa: BLE001
        raise ApiError(f"Не удалось получить релизы GitHub: {exc}")

    tag = rel.get("tag_name") or "?"
    body = (rel.get("body") or "").strip()
    has_update = CORE.parse_version(tag) > CORE.parse_version(CORE.APP_VERSION)
    exe_url = ""
    for asset in rel.get("assets") or []:
        if (asset.get("name") or "").lower().endswith(".exe"):
            exe_url = asset.get("browser_download_url") or ""
            break

    lines = [f"Установлено: v{CORE.APP_VERSION}", f"Последний релиз: {tag}"]
    lines.append("↳ Доступно обновление." if has_update else "↳ У вас актуальная версия.")
    if exe_url:
        lines.append(f"Скачать .exe: {exe_url}")
    if body:
        lines.append("")
        lines.append("Что нового:")
        lines.extend("  " + ln for ln in body.splitlines()[:12])
    return {"ok": True, "tag": tag, "has_update": has_update, "exe_url": exe_url,
            "text": "\n".join(lines)}


def api_updates_sync(_payload):
    try:
        info = CORE.refresh_data_from_repo(timeout=12.0)
    except Exception as exc:  # noqa: BLE001
        raise ApiError(f"Ошибка синхронизации: {exc}")
    return {"ok": True, "count": int(info.get("groups", 0)),
            "presets": int(info.get("presets", 0)),
            "updated": str(info.get("updated") or "")}


def api_data_export(_payload):
    payload = CORE.export_data_payload()
    return {"ok": True, "payload": payload}


ROUTES = {
    "/api/state": api_state,
    "/api/groups/toggle": api_group_toggle,
    "/api/groups/delete": api_group_delete,
    "/api/groups/create": api_group_create,
    "/api/domains/add": api_domains_add,
    "/api/domains/remove": api_domains_remove,
    "/api/domains/reset": api_domains_reset,
    "/api/relays/set": api_relays_set,
    "/api/relays/set_all": api_relays_set_all,
    "/api/relays/reset": api_relays_reset,
    "/api/relays/heal": api_relays_heal,
    "/api/relays/refresh": api_relays_refresh,
    "/api/diagnose": api_diagnose,
    "/api/apply": api_apply,
    "/api/cloudflare/status": api_cf_status,
    "/api/cloudflare/cleanup": api_cf_cleanup,
    "/api/profile/save": api_profile_save,
    "/api/profile/verify": api_profile_verify,
    "/api/profile/clear": api_profile_clear,
    "/api/updates/check": api_updates_check,
    "/api/updates/sync": api_updates_sync,
    "/api/data/export": api_data_export,
}


# ------------------------------------------------------------------------------
# HTTP-сервер
# ------------------------------------------------------------------------------

class _Handler(BaseHTTPRequestHandler):
    server_version = "CloudflareDNS-WebUI/" + str(getattr(CORE, "APP_VERSION", "?"))

    def log_message(self, fmt, *args):  # глушим стандартный лог в консоль
        pass

    def _send(self, code: int, body: bytes, content_type: str):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, code: int, payload: dict):
        self._send(code, json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8")

    def do_GET(self):  # noqa: N802
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self._send(200, INDEX_HTML.encode("utf-8"), "text/html; charset=utf-8")
        if path == "/app.css":
            return self._send(200, APP_CSS.encode("utf-8"), "text/css; charset=utf-8")
        if path == "/app.js":
            return self._send(200, APP_JS.encode("utf-8"), "application/javascript; charset=utf-8")
        if path == "/api/state":
            try:
                return self._send_json(200, api_state({}))
            except Exception as exc:  # noqa: BLE001
                return self._send_json(500, {"error": str(exc)})
        if path == "/favicon.ico":
            return self._send(204, b"", "image/x-icon")
        return self._send_json(404, {"error": "not found"})

    def do_POST(self):  # noqa: N802
        path = self.path.split("?")[0]
        handler = ROUTES.get(path)
        if handler is None:
            return self._send_json(404, {"error": "not found"})

        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
            if not isinstance(payload, dict):
                payload = {}
        except Exception:  # noqa: BLE001
            payload = {}

        try:
            result = handler(payload)
            return self._send_json(200, result)
        except ApiError as exc:
            return self._send_json(400, {"error": str(exc)})
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            return self._send_json(500, {"error": f"{type(exc).__name__}: {exc}"})


def run_webui(port: int = 0, open_browser: bool = True) -> None:
    """Запускает локальный веб-интерфейс и блокируется до Ctrl+C."""
    server = ThreadingHTTPServer(("127.0.0.1", int(port)), _Handler)
    server.daemon_threads = True
    actual_port = server.server_address[1]
    url = f"http://127.0.0.1:{actual_port}/"

    print("=" * 68)
    print(f"  Cloudflare Zero Trust DNS — веб-панель (v{getattr(CORE, 'APP_VERSION', '?')})")
    print("=" * 68)
    print(f"  Адрес:        {url}")
    print(f"  Файл профиля: {CFG.path}")
    print("  Остановка:    Ctrl+C в этом окне (или закройте окно)")
    print("=" * 68)

    if open_browser:
        threading.Timer(0.6, lambda: _open_browser(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Остановка веб-панели…")
    finally:
        server.shutdown()
        server.server_close()


def _open_browser(url: str) -> None:
    try:
        import webbrowser
        webbrowser.open(url)
    except Exception:  # noqa: BLE001
        pass
