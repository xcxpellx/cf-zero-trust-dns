#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Пул живых Relay IP: сбор кандидатов из открытых источников, проверка
по probe-домену группы и запись в data/relays.json только отвечающих узлов.

Модуль использует только стандартную библиотеку и ядро setup_cf_dns.py,
поэтому его можно вызывать из CLI, из окна и из планировщика Windows.
"""

import importlib
import json
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MAX_AGE_HOURS = 24
PROBE_TIMEOUT = 4.0
RETRY_TIMEOUT = 6.0
WORKERS = 32
MIN_LIVE_PRESETS = 2

SOURCES = [
    {"name": "geohide-ru", "type": "hosts",
     "url": "https://raw.githubusercontent.com/Internet-Helper/GeoHideDNS/main/hosts/hosts"},
    {"name": "geohide-eu", "type": "hosts",
     "url": "https://raw.githubusercontent.com/Internet-Helper/GeoHideDNS/main/hosts/eu/hosts"},
    {"name": "geohide-us", "type": "hosts",
     "url": "https://raw.githubusercontent.com/Internet-Helper/GeoHideDNS/main/hosts/us/hosts"},
    {"name": "rfl-geohide", "type": "hosts",
     "url": "https://raw.githubusercontent.com/Noktomezo/RussiaFancyLists/main/lists/hosts/geohide.hosts"},
    {"name": "rfl-geohide-adguard", "type": "adguard",
     "url": "https://raw.githubusercontent.com/Noktomezo/RussiaFancyLists/main/lists/hosts/geohide-no-crutch.adguard.txt"},
    {"name": "malw", "type": "hosts", "url": "https://info.dns.malw.link/hosts"},
    {"name": "mafioznik", "type": "hosts", "url": "https://freedom.mafioznik.xyz/file/hosts"},
]

IPV4_RE = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}$")
ADGUARD_RE = re.compile(r"^\|\|([a-z0-9._\-]+)\^\$dnsrewrite=NOERROR;A;(\d{1,3}(?:\.\d{1,3}){3})", re.I)


def _load_core():
    mod = sys.modules.get("__main__")
    if mod is not None and hasattr(mod, "probe_tls_endpoint") and hasattr(mod, "AppConfig"):
        return mod
    return importlib.import_module("setup_cf_dns")


def pool_path() -> Path:
    return Path.home() / ".cloudflare_dns_setup" / "relay_pool.json"


def load_pool() -> dict:
    path = pool_path()
    if not path.exists():
        return {"entries": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data.get("entries"), dict):
            return data
    except Exception:
        pass
    return {"entries": {}}


def save_pool(pool: dict) -> None:
    path = pool_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    pool["updated"] = int(time.time())
    path.write_text(json.dumps(pool, indent=2, ensure_ascii=False), encoding="utf-8")


def parse_hosts(text: str) -> list:
    pairs = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) < 2 or not IPV4_RE.match(parts[0]):
            continue
        ip = parts[0]
        for dom in parts[1:]:
            dom = dom.lower().strip(".")
            if dom and "." in dom:
                pairs.append((ip, dom))
    return pairs


def parse_adguard(text: str) -> list:
    pairs = []
    for line in text.splitlines():
        m = ADGUARD_RE.match(line.strip())
        if m:
            pairs.append((m.group(2), m.group(1).lower()))
    return pairs


def fetch_source(source: dict, timeout: float = 20.0) -> list:
    req = urllib.request.Request(source["url"], headers={"User-Agent": "CloudflareDNS-RelayPool/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        text = resp.read().decode("utf-8", errors="replace")
    if source["type"] == "adguard":
        return parse_adguard(text)
    return parse_hosts(text)


def _matches(domain: str, group_domains) -> bool:
    return any(domain == gd or domain.endswith("." + gd) for gd in group_domains)


def collect(groups: list, sources=None, existing_presets=None) -> tuple:
    """Возвращает (пары к проверке, отчёт по источникам)."""
    sources = sources or SOURCES
    report = []
    candidates = {}
    for src in sources:
        try:
            pairs = fetch_source(src)
            report.append({"name": src["name"], "ok": True, "pairs": len(pairs),
                           "ips": len({p[0] for p in pairs})})
        except Exception as exc:
            report.append({"name": src["name"], "ok": False, "error": f"{type(exc).__name__}: {exc}"[:80]})
            continue
        for ip, dom in pairs:
            for grp in groups:
                if _matches(dom, grp["domains"]):
                    host = grp.get("probe_domain") or grp["domains"][0]
                    candidates[(ip, host)] = {"label": grp["label"], "kind": "sni"}
                    break

    # Текущие пресеты проверяем по всем probe-доменам: они универсальные.
    for preset in (existing_presets or []):
        ip = str(preset.get("ip") or "").strip()
        if not IPV4_RE.match(ip):
            continue
        label = str(preset.get("label") or ip)
        kind = str(preset.get("kind") or "sni")
        for grp in groups:
            host = grp.get("probe_domain") or grp["domains"][0]
            candidates.setdefault((ip, host), {"label": label, "kind": kind})

    return candidates, report


def probe_pairs(candidates: dict) -> list:
    core = _load_core()

    def work(item):
        (ip, host), meta = item
        label = meta.get("label") or host
        kind = meta.get("kind") or "sni"
        ok, info = core.probe_tls_endpoint(ip, host, PROBE_TIMEOUT)
        if not ok:
            ok, info = core.probe_tls_endpoint(ip, host, RETRY_TIMEOUT)
        ms = None
        m = re.search(r"\((\d+)\s*мс\)", info or "")
        if m:
            ms = int(m.group(1))
        return {"ip": ip, "host": host, "label": label, "kind": kind,
                "ok": bool(ok), "info": info, "ms": ms}

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        return list(pool.map(work, candidates.items()))


def update_pool(pool: dict, results: list) -> dict:
    now = int(time.time())
    entries = pool.setdefault("entries", {})
    for r in results:
        entry = entries.setdefault(r["ip"], {"ok_hosts": {}, "fails": 0})
        entry["last_check"] = now
        if r["ok"]:
            entry["ok_hosts"][r["host"]] = {"ms": r["ms"], "ts": now,
                                            "label": r["label"], "kind": r.get("kind", "sni")}
            entry["fails"] = 0
        else:
            entry["fails"] = int(entry.get("fails", 0)) + 1
            entry["last_error"] = r["info"][:80]
    return pool


def live_presets(pool: dict, max_age_hours: int = MAX_AGE_HOURS) -> list:
    cutoff = int(time.time()) - max_age_hours * 3600
    presets = []
    for ip, entry in (pool.get("entries") or {}).items():
        fresh = [(host, meta) for host, meta in (entry.get("ok_hosts") or {}).items()
                 if int(meta.get("ts", 0)) >= cutoff]
        if not fresh:
            continue
        host, meta = min(fresh, key=lambda x: x[1].get("ms") or 9999)
        label = meta.get("label") or host
        ms = meta.get("ms")
        presets.append({
            "ip": ip,
            "label": f"{label} · {ms} мс" if ms else label,
            "kind": meta.get("kind") or "sni",
            "_ms": ms or 9999,
        })
    presets.sort(key=lambda p: p["_ms"])
    for p in presets:
        p.pop("_ms", None)
    return presets


def write_relays_json(path: Path, presets: list) -> bool:
    if len(presets) < MIN_LIVE_PRESETS:
        return False
    payload = {
        "schema": 1,
        "updated": time.strftime("%Y-%m-%d"),
        "checked_at": time.strftime("%Y-%m-%d %H:%M"),
        "presets": presets,
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def pool_age_hours() -> float | None:
    """Сколько часов назад пул проверялся. None, если пула ещё нет."""
    pool = load_pool()
    updated = pool.get("updated")
    if not updated:
        return None
    return max(0.0, (time.time() - float(updated)) / 3600.0)


def apply_pool_to_core(core=None, max_age_hours: int = MAX_AGE_HOURS) -> int:
    """Переносит живые адреса из локального пула в RELAY_PRESETS без сети."""
    core = core or _load_core()
    presets = live_presets(load_pool(), max_age_hours)
    valid = [p for p in (core._valid_preset_item(x) for x in presets) if p]
    if len(valid) >= MIN_LIVE_PRESETS:
        core.RELAY_PRESETS[:] = valid
    return len(valid)


def refresh_and_apply(core=None, max_age_hours: int = MAX_AGE_HOURS) -> dict:
    """Обновляет пул из источников и сразу подставляет живые адреса в ядро."""
    core = core or _load_core()
    info = refresh(groups=core.AppConfig().build_groups(), write=False, verbose=False)
    applied = apply_pool_to_core(core, max_age_hours)
    info["applied"] = applied
    return info


def refresh(groups: list | None = None, write: bool = True, verbose: bool = True) -> dict:
    core = _load_core()
    if groups is None:
        groups = core.AppConfig().build_groups()

    candidates, report = collect(list(groups or []), existing_presets=list(core.RELAY_PRESETS))
    if verbose:
        for src in report:
            if src["ok"]:
                print(f"  [src] {src['name']}: {src['pairs']} пар, {src['ips']} IP")
            else:
                print(f"  [src] {src['name']}: ошибка {src['error']}")
        print(f"  [*] К проверке: {len(candidates)} пар (IP + probe-домен)")

    results = probe_pairs(candidates)
    ok = [r for r in results if r["ok"]]
    if verbose:
        print(f"  [*] Отвечают: {len(ok)} из {len(results)}")

    pool = update_pool(load_pool(), results)
    save_pool(pool)
    presets = live_presets(pool)

    written = False
    if write:
        target = Path(__file__).resolve().parent / "data" / "relays.json"
        written = write_relays_json(target, presets)
        if verbose:
            if written:
                print(f"  [+] data/relays.json: {len(presets)} живых IP")
            else:
                print(f"  [!] Живых меньше {MIN_LIVE_PRESETS}, файл не тронут")

    if verbose:
        for p in presets:
            print(f"      {p['ip']:16} {p['label']}")

    return {"candidates": len(candidates), "results": results, "ok": len(ok),
            "presets": presets, "written": written, "sources": report}


def main() -> int:
    print("=" * 68)
    print("  Пул Relay IP: сбор, проверка, запись живых")
    print("=" * 68)
    frozen = bool(getattr(sys, "frozen", False))
    if frozen:
        print("  [i] Запуск из .exe: файл data/relays.json не пишется, пул сохранён локально")
    t0 = time.time()
    info = refresh(write=not frozen)
    print(f"  [*] Готово за {round(time.time() - t0, 1)} с")
    return 0 if (info["written"] or frozen) else 1


if __name__ == "__main__":
    raise SystemExit(main())
