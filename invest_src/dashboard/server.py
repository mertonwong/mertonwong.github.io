#!/usr/bin/env python3
"""Local investment watchlist dashboard — stdlib only."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse
HOST = "127.0.0.1"
PORT = 8765

ROOT = Path(__file__).resolve().parent
INVEST = ROOT.parent
WATCHLIST = INVEST / "watchlist"
ANALYSIS = INVEST / "analysis"
LOGS = INVEST / "logs"
ENTRIES_JSONL = LOGS / "entries.jsonl"
ENTRIES_DIR = LOGS / "entries"
DAILY = INVEST / "daily"
MARKET = INVEST / "market"
FUNDAMENTALS_DIR = MARKET / "fundamentals"
FUNDAMENTALS_SCRIPT = INVEST / "scripts" / "fetch_fundamentals.py"
FUNDAMENTALS_VENV_PY = INVEST / ".venv" / "bin" / "python"
CRYPTO_METRICS_DIR = MARKET / "crypto_metrics"
CRYPTO_METRICS_SCRIPTS = {"HYPE": INVEST / "scripts" / "fetch_hype_metrics.py"}
STATIC = ROOT / "static"
PC_STATUS = MARKET / "private_credit_status.json"
BUBBLE_STATUS = MARKET / "ai_bubble_status.json"
KIM_STATUS = MARKET / "kimpremium_status.json"
MSTR_SHORT_METRICS = MARKET / "mstr_short_metrics.json"   # scripts/mstr_short_metrics.py (display-only)
MSTR_MNAV_HISTORY = MARKET / "mstr_mnav_history.json"     # scripts/mstr_mnav_history.py (detail-page mNAV chart)
XAU_HISTORY = MARKET / "xau_anchor_history.json"               # scripts/xau_anchor_history.py
XAU_METRICS = MARKET / "xau_metrics.json"                 # scripts/xau_metrics.py
PBOC_GOLD = MARKET / "pboc_gold.json"                     # scripts/pboc_gold.py --if-due
LOGO_DIR = STATIC / "logos"
LOGO_MANIFEST = LOGO_DIR / "manifest.json"

STATUS_LABELS = {
    "watch": "观察中",
    "buy": "可买入",
    "hold": "持有",
    "sell": "考虑卖出",
    "avoid": "回避",
}

PLACEHOLDER_VERDICT = "暂无最新结论"

# Fallback only if ui_order.json is missing; keep in sync with ui_order.json.
DEFAULT_CARD_ORDER = [
    "BTC", "MSTR", "XAU", "NVDA", "INTC", "TSLA", "GOOG", "000660.KS",
    "MSFT", "SNPS", "HOOD", "ASML", "AVGO", "PLTR", "APP", "AMZN", "NBIS",
    "SPCX", "HYPE", "CRCL", "BRK.B", "META", "NFLX", "PDD",
    "0700.HK", "0883.HK", "9992.HK", "300750.SZ", "600519.SS",
]
ORDER_FILE = INVEST / "ui_order.json"


def _load_card_order() -> list[str]:
    """User drag-order if saved; else DEFAULT_CARD_ORDER."""
    data = _read_json(ORDER_FILE)
    if isinstance(data, dict) and isinstance(data.get("tickers"), list) and data["tickers"]:
        return [str(t) for t in data["tickers"]]
    if isinstance(data, list) and data:
        return [str(t) for t in data]
    return list(DEFAULT_CARD_ORDER)


def _sort_by_card_order(items: list[dict]) -> list[dict]:
    order = _load_card_order()
    rank = {t.upper(): i for i, t in enumerate(order)}
    return sorted(
        items,
        key=lambda x: (rank.get(str(x.get("ticker") or "").upper(), 10_000), str(x.get("ticker") or "")),
    )


def _read_json(path: Path) -> dict | None:
    try:
        with path.open(encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def _gap(price, target) -> float | None:
    if price is None or target is None:
        return None
    try:
        return round(float(price) - float(target), 4)
    except (TypeError, ValueError):
        return None


def _gap_pct(price, target) -> float | None:
    g = _gap(price, target)
    if g is None or not target:
        return None
    try:
        return round((g / float(target)) * 100.0, 2)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def _num(x):
    if x is None or x == "":
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def resolve_targets(data: dict | None) -> dict:
    """A = value floor, B = cycle/street entry. Dual when both set and differ.
    target_buy for alerts = B when dual else the single track.
    """
    data = data or {}
    if data.get("watch_mode") == "short_monitor":
        # short-watch card (MSTR): no buy lines, never alerts
        return {"target_a": None, "target_b": None, "target_buy": None, "dual_target": False}
    a = _num(data.get("target_a"))
    b = _num(data.get("target_b"))
    single = _num(data.get("target_buy"))
    if data.get("no_value_line"):
        # e.g. XAU: no value line A (no cash flows); B = drawdown operating line only
        bb = b if b is not None else single
        return {"target_a": None, "target_b": bb, "target_buy": bb, "dual_target": False}
    if a is None and b is None:
        t = single
        return {
            "target_a": t,
            "target_b": t,
            "target_buy": t,
            "dual_target": False,
        }
    if a is None:
        a = b if b is not None else single
    if b is None:
        b = a if a is not None else single
    if a is not None and b is not None and a > b:
        a, b = b, a
    dual = (
        a is not None
        and b is not None
        and abs(a - b) > max(1e-6, 0.0001 * max(abs(a), abs(b), 1.0))
    )
    if not dual:
        t = a if a is not None else b
        return {
            "target_a": t,
            "target_b": t,
            "target_buy": t if t is not None else single,
            "dual_target": False,
        }
    return {
        "target_a": a,
        "target_b": b,
        "target_buy": b,  # first alert level = cycle/street B
        "dual_target": True,
    }



def _load_logo_manifest() -> dict[str, str]:
    data = _read_json(LOGO_MANIFEST)
    if not isinstance(data, dict):
        return {}
    out: dict[str, str] = {}
    for k, v in data.items():
        if isinstance(k, str) and isinstance(v, str) and v:
            out[k.upper()] = v
    return out


def logo_url_for(ticker: str) -> str | None:
    """Local /static/logos/... path from manifest; None if missing."""
    if not ticker:
        return None
    return _load_logo_manifest().get(str(ticker).upper())

def day_change(data: dict) -> dict:
    """Source-reported day change % (scripts/fetch_quotes.py). Shown only while it
    belongs to the current last_price, so a stale % never sits next to a new price."""
    data = data or {}
    pct = _num(data.get("day_change_pct"))
    px = _num(data.get("last_price"))
    anchor = _num(data.get("day_change_price"))
    if pct is None or px is None or anchor is None or abs(anchor - px) > max(1e-9, abs(px) * 1e-4):
        return {"day_change_pct": None, "day_change_basis": None}
    return {"day_change_pct": round(pct, 2), "day_change_basis": data.get("day_change_basis") or "day"}


def load_short_metrics(sym: str, data: dict | None) -> dict | None:
    """MSTR short-monitor metrics (mNAV strategy.com def, STRC price/rate, IBKR borrow fee)."""
    if (data or {}).get("watch_mode") != "short_monitor":
        return None
    m = _read_json(MSTR_SHORT_METRICS) if sym.upper() == "MSTR" else None
    return m if isinstance(m, dict) else None


def load_mnav_history(sym: str, data: dict | None) -> dict | None:
    """MSTR detail page: official strategy.com daily mNAV series (chart)."""
    if sym.upper() != "MSTR":
        return None
    h = _read_json(MSTR_MNAV_HISTORY)
    if not isinstance(h, dict) or not h.get("series"):
        return None
    return {k: h.get(k) for k in ("series", "stats", "definition", "source", "coverage_note", "updated_at")}


def short_summary(m: dict | None) -> dict | None:
    if not m:
        return None
    return {
        "mnav": (m.get("mnav") or {}).get("strategy_def"),
        "strc_price": (m.get("strc") or {}).get("price"),
        "strc_rate_pct": (m.get("strc") or {}).get("rate_pct"),
        "borrow_fee_pct": (((m.get("short") or {}).get("borrow")) or {}).get("fee_pct"),
        "generated_at": m.get("generated_at"),
    }


def load_gold_metrics(sym: str) -> dict | None:
    """XAU panels: price drivers + valuation anchors (xau_metrics.json) + PBoC monthly series."""
    if sym.upper() != "XAU":
        return None
    g = _read_json(XAU_METRICS)
    if not isinstance(g, dict):
        return None
    g = dict(g)
    ps = _read_json(PBOC_GOLD)
    if isinstance(ps, dict):
        g["pboc_series"] = ps
    return g


def load_anchor_history(sym: str) -> dict | None:
    """XAU valuation panel: history series of the 7 anchors (market/xau_anchor_history.json)."""
    if sym.upper() != "XAU":
        return None
    h = _read_json(XAU_HISTORY)
    return h if isinstance(h, dict) else None


def load_watchlist() -> list[dict]:
    items = []
    if not WATCHLIST.is_dir():
        return items
    for path in sorted(WATCHLIST.glob("*.json")):
        if path.name.upper() == "README.JSON" or path.stem.upper() == "README":
            continue
        data = _read_json(path)
        if not data or not isinstance(data, dict):
            continue
        ticker = data.get("ticker") or path.stem
        price = data.get("last_price")
        tg = resolve_targets(data)
        target = tg["target_buy"]
        target_a = tg["target_a"]
        target_b = tg["target_b"]
        gap = _gap(price, target)
        gap_a = _gap(price, target_a)
        gap_b = _gap(price, target_b)
        below_a = gap_a is not None and gap_a <= 0
        below_b = gap_b is not None and gap_b <= 0
        verdict = (data.get("latest_verdict") or "").strip()
        items.append(
            {
                "ticker": ticker,
                "name": data.get("name") or ticker,
                "logo_url": logo_url_for(str(ticker)),
                "markets": data.get("markets") or [],
                "asset_class": data.get("asset_class"),
                "status": data.get("status") or "watch",
                "status_label": STATUS_LABELS.get(
                    str(data.get("status") or "watch").lower(),
                    str(data.get("status") or "watch"),
                ),
                "target_buy": target,
                "target_a": target_a,
                "target_b": target_b,
                "dual_target": tg["dual_target"],
                "no_value_line": bool(data.get("no_value_line")),
                "valuation_label": (data.get("valuation_read") or {}).get("label") if data.get("no_value_line") else None,
                "watch_mode": data.get("watch_mode"),
                "short_summary": short_summary(load_short_metrics(str(ticker), data)),
                "fair_value_band": data.get("fair_value_band"),
                "last_price": price,
                "last_price_at": data.get("last_price_at"),
                **day_change(data),
                "last_analysis_at": data.get("last_analysis_at"),
                "analysis_summary": data.get("analysis_summary") or "",
                "latest_verdict": verdict or PLACEHOLDER_VERDICT,
                "thesis": data.get("thesis") or "",
                "gap": gap,
                "gap_pct": _gap_pct(price, target),
                "below_a": below_a,
                "below_b": below_b,
                "below_target": below_b,  # badge: first touch = B / single
            }
        )
    return _sort_by_card_order(items)


def extract_market_attribution(md: str) -> str | None:
    if not md:
        return None
    m = re.search(
        r"^##\s*[^\n]*大盘归因[^\n]*\n(.*?)(?=^##\s|\Z)",
        md,
        re.MULTILINE | re.DOTALL,
    )
    if m:
        return m.group(0).strip()
    for line in md.splitlines():
        if "大盘归因" in line or "今日大盘" in line:
            return line.strip()
    return None


def load_daily_summary(day: str | None = None) -> dict:
    """Prefer daily/YYYY-MM-DD.md; else newest daily md; else log attribution."""
    day = day or date.today().isoformat()
    path = DAILY / f"{day}.md"
    md = _read_text(path) if path.is_file() else None
    if md:
        return {
            "date": day,
            "present": True,
            "markdown": md.strip(),
            "source": "daily",
        }
    # Midnight / early-session gap: show most recent daily/*.md so homepage
    # does not blank the 今日总结 strip when today's file is not written yet.
    try:
        candidates = sorted(
            (p for p in DAILY.glob("????-??-??.md") if p.is_file()),
            key=lambda p: p.stem,
            reverse=True,
        )
    except OSError:
        candidates = []
    for prev in candidates:
        prev_md = _read_text(prev)
        if prev_md and prev_md.strip():
            return {
                "date": prev.stem,
                "present": True,
                "markdown": prev_md.strip(),
                "source": "daily_fallback",
            }
    # Fallback: today's quiet log attribution
    log_path = LOGS / f"{day}.md"
    log_md = _read_text(log_path) if log_path.is_file() else None
    attr = extract_market_attribution(log_md) if log_md else None
    if attr:
        wrapped = f"# 今日总结 — {day}\n\n{attr}"
        return {
            "date": day,
            "present": True,
            "markdown": wrapped,
            "source": "log_attribution",
        }
    return {
        "date": day,
        "present": False,
        "markdown": None,
        "source": None,
    }


def _parse_updates_from_analysis_md(md: str) -> list[dict]:
    """Parse ## 更新日志 markdown table into {ts, text_zh} when JSON updates missing."""
    if not md:
        return []
    m = re.search(
        r"^##\s*更新日志\s*\n(.*?)(?=^##\s|\Z)",
        md,
        re.MULTILINE | re.DOTALL,
    )
    if not m:
        return []
    rows = []
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        if cells[0] in ("日期", "日期时间", "------", "----------") or set(cells[0]) <= {"-", " "}:
            continue
        if re.fullmatch(r"[-: ]+", cells[0]):
            continue
        date_cell, text = cells[0], cells[1]
        ts = _normalize_changelog_ts(date_cell)
        rows.append({"ts": ts, "text_zh": text})
    return rows


def _normalize_changelog_ts(cell: str) -> str:
    """Turn '2026-09-10 16:05 PT' or '2026-09-09' into ISO-ish ts."""
    cell = cell.strip()
    m = re.match(
        r"(\d{4}-\d{2}-\d{2})(?:\s+(\d{1,2}:\d{2})(?:\s*PT)?)?",
        cell,
    )
    if not m:
        return cell
    d, t = m.group(1), m.group(2)
    if t:
        h, mi = t.split(":")
        return f"{d}T{int(h):02d}:{int(mi):02d}:00-07:00"
    return f"{d}T00:00:00-07:00"


def load_log_entries() -> list[dict]:
    """Load per-poll entries from JSONL (preferred) or entries/*.md."""
    entries: list[dict] = []
    if ENTRIES_JSONL.is_file():
        try:
            for line in ENTRIES_JSONL.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(obj, dict) and obj.get("ts"):
                    entries.append(obj)
        except OSError:
            pass
    if not entries and ENTRIES_DIR.is_dir():
        for path in sorted(ENTRIES_DIR.glob("*.md")):
            md = _read_text(path) or ""
            # id from filename
            eid = path.stem
            title = eid
            for line in md.splitlines():
                if line.startswith("# "):
                    title = line[2:].split("—")[0].strip()
                    break
            # reconstruct ts from id YYYY-MM-DDTHH-MM-SS
            tm = re.fullmatch(r"(\d{4}-\d{2}-\d{2})T(\d{2})-(\d{2})-(\d{2})", eid)
            ts = (
                f"{tm.group(1)}T{tm.group(2)}:{tm.group(3)}:{tm.group(4)}-07:00"
                if tm
                else eid
            )
            entries.append(
                {
                    "id": eid,
                    "ts": ts,
                    "title": title,
                    "body_zh": md,
                    "market_summary_zh": None,
                    "tickers_touched": [],
                }
            )
    # Fallback: parse legacy day logs into synthetic entries
    if not entries and LOGS.is_dir():
        for path in sorted(LOGS.glob("*.md")):
            if path.name.startswith(".") or path.parent.name == "entries":
                continue
            date_str = path.stem
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
                continue
            md = _read_text(path) or ""
            for m in re.finditer(
                r"^- (\d{1,2}:\d{2})\s*PT\s*[—\-–]\s*(.+)$",
                md,
                re.MULTILINE,
            ):
                hhmm, text = m.group(1), m.group(2).strip()
                h, mi = map(int, hhmm.split(":"))
                eid = f"{date_str}T{h:02d}-{mi:02d}-00"
                ts = f"{date_str}T{h:02d}:{mi:02d}:00-07:00"
                entries.append(
                    {
                        "id": eid,
                        "ts": ts,
                        "title": "盯盘轮询",
                        "body_zh": text,
                        "market_summary_zh": None,
                        "tickers_touched": [],
                    }
                )
    entries.sort(key=lambda e: e.get("ts") or "", reverse=True)
    return entries


def list_logs() -> list[dict]:
    out = []
    for e in load_log_entries():
        body = e.get("body_zh") or ""
        preview = ""
        for line in body.splitlines():
            s = line.strip()
            if s:
                preview = s[:160]
                break
        out.append(
            {
                "id": e.get("id") or e.get("ts"),
                "ts": e.get("ts"),
                "title": e.get("title") or "盯盘轮询",
                "preview": preview,
                "tickers_touched": e.get("tickers_touched") or [],
                "has_market_summary": bool(e.get("market_summary_zh")),
            }
        )
    return out


def get_log_entry(entry_id: str) -> dict | None:
    # sanitize id: YYYY-MM-DDTHH-MM-SS
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}", entry_id):
        return None
    for e in load_log_entries():
        if e.get("id") == entry_id:
            body = e.get("body_zh") or ""
            ms = e.get("market_summary_zh")
            md_parts = [body]
            if ms:
                md_parts.append("\n\n## 大盘归因\n\n" + ms)
            return {
                "id": e.get("id"),
                "ts": e.get("ts"),
                "title": e.get("title"),
                "body_zh": body,
                "market_summary_zh": ms,
                "tickers_touched": e.get("tickers_touched") or [],
                "markdown": "\n".join(md_parts).strip(),
            }
    return None



def _strip_changelog_section(md: str) -> str:
    """Remove ## 更新日志 from analysis md so UI changelog is not duplicated."""
    if not md:
        return md
    return re.sub(
        r"^##\s*更新日志\s*\n.*?(?=^##\s|\Z)",
        "",
        md,
        count=1,
        flags=re.MULTILINE | re.DOTALL,
    ).strip() + ("\n" if md else "")



def _parse_iso_dt(s: str | None) -> datetime | None:
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except (TypeError, ValueError):
        return None


def _age_hours(iso: str | None) -> float | None:
    dt = _parse_iso_dt(iso)
    if not dt:
        return None
    return (datetime.now().astimezone() - dt).total_seconds() / 3600.0


def _empty_fundamentals(currency: str = "USD") -> dict:
    return {
        "as_of": None,
        "currency": currency,
        "market_cap": None,
        "forward_pe": None,
        "ps": None,
        "fcf_yield": None,
        "gross_margin": None,
        "op_margin": None,
        "net_margin": None,
        "roe": None,
        "roic": None,
        "cash": None,
        "debt": None,
        "shares_out": None,
        "forward_eps": None,
        "ttm_revenue": None,
        "ttm_fcf": None,
        "source": None,
        "fundamentals_as_of": None,
        "price_derived_as_of": None,
        "present": False,
    }


def _recompute_price_derived(base: dict, price) -> dict:
    """Recompute market_cap / forward_pe / ps / fcf_yield from sticky fields + live price."""
    out = dict(base)
    price_n = _num(price)
    shares = _num(out.get("implied_shares")) or _num(out.get("shares_out"))
    fwd_eps = _num(out.get("forward_eps"))
    ttm_rev = _num(out.get("ttm_revenue"))
    ttm_fcf = _num(out.get("ttm_fcf"))
    mismatch = bool(out.get("currency_mismatch"))
    fetch_price = _num(out.get("fetch_price"))
    cached_mcap = _num(out.get("market_cap"))

    market_cap = cached_mcap
    if price_n is not None and shares is not None and shares > 0:
        market_cap = price_n * shares
    elif (
        price_n is not None
        and fetch_price is not None
        and abs(fetch_price) > 1e-9
        and cached_mcap is not None
    ):
        market_cap = cached_mcap * (price_n / fetch_price)
    market_cap = _num(market_cap)
    out["market_cap"] = market_cap

    forward_pe = None
    if price_n is not None and fwd_eps is not None and abs(fwd_eps) > 1e-12:
        forward_pe = price_n / fwd_eps
    elif _num(out.get("forward_pe")) is not None:
        forward_pe = _num(out.get("forward_pe"))
    out["forward_pe"] = forward_pe

    ps = None
    if (not mismatch) and market_cap is not None and ttm_rev is not None and abs(ttm_rev) > 1e-9:
        ps = market_cap / ttm_rev
    elif _num(out.get("ps")) is not None:
        ps = _num(out.get("ps"))
    out["ps"] = ps

    fcf_yield = None
    if (not mismatch) and market_cap is not None and abs(market_cap) > 1e-9 and ttm_fcf is not None:
        fcf_yield = ttm_fcf / market_cap
    elif _num(out.get("fcf_yield")) is not None:
        fcf_yield = _num(out.get("fcf_yield"))
    out["fcf_yield"] = fcf_yield

    out["price_derived_as_of"] = datetime.now().astimezone().isoformat(timespec="seconds")
    out["present"] = any(
        out.get(k) is not None
        for k in (
            "market_cap",
            "forward_pe",
            "ps",
            "fcf_yield",
            "gross_margin",
            "op_margin",
            "net_margin",
            "roe",
            "roic",
            "cash",
            "debt",
        )
    )
    return out


def _load_fundamentals_cache(sym: str) -> dict | None:
    path = FUNDAMENTALS_DIR / f"{sym.upper()}.json"
    data = _read_json(path)
    return data if isinstance(data, dict) else None


def _try_refresh_fundamentals(sym: str, timeout_s: float = 5.0) -> dict | None:
    """Best-effort sticky refresh via fetch script; never raises; may return None."""
    script = FUNDAMENTALS_SCRIPT
    if not script.is_file():
        return None
    py = FUNDAMENTALS_VENV_PY if FUNDAMENTALS_VENV_PY.is_file() else Path(sys.executable)
    try:
        subprocess.run(
            [str(py), str(script), "--one", sym.upper(), "--force"],
            timeout=timeout_s,
            check=False,
            capture_output=True,
            cwd=str(INVEST),
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return _load_fundamentals_cache(sym)


def attach_fundamentals(sym: str, data: dict | None, price) -> dict:
    """Load cache, optionally refresh sticky if stale/missing, recompute price-derived."""
    currency = ((data or {}).get("currency") or "USD") if data else "USD"
    asset = str((data or {}).get("asset_class") or "equity").lower()
    if asset in ("crypto", "currency", "commodity") or sym.upper() in ("BTC", "ETH", "XAU"):
        empty = _empty_fundamentals(currency)
        empty["skipped"] = "crypto"
        return empty

    cached = _load_fundamentals_cache(sym)
    sticky_age = _age_hours((cached or {}).get("fundamentals_as_of") or (cached or {}).get("as_of"))
    needs_sticky = cached is None or sticky_age is None or sticky_age > 24.0
    # missing key sticky inputs also trigger refresh
    if cached and not any(
        cached.get(k) is not None
        for k in ("shares_out", "ttm_revenue", "gross_margin", "cash", "forward_eps")
    ):
        needs_sticky = True

    if needs_sticky:
        refreshed = _try_refresh_fundamentals(sym, timeout_s=5.0)
        if refreshed:
            cached = refreshed

    if not cached:
        return _empty_fundamentals(currency)

    base = {
        "as_of": cached.get("as_of"),
        "currency": cached.get("currency") or currency,
        "market_cap": cached.get("market_cap"),
        "forward_pe": cached.get("forward_pe"),
        "ps": cached.get("ps"),
        "fcf_yield": cached.get("fcf_yield"),
        "gross_margin": _num(cached.get("gross_margin")),
        "op_margin": _num(cached.get("op_margin")),
        "net_margin": _num(cached.get("net_margin")),
        "roe": _num(cached.get("roe")),
        "roic": _num(cached.get("roic")),
        "cash": _num(cached.get("cash")),
        "debt": _num(cached.get("debt")),
        "shares_out": _num(cached.get("shares_out")),
        "implied_shares": _num(cached.get("implied_shares")),
        "forward_eps": _num(cached.get("forward_eps")),
        "ttm_revenue": _num(cached.get("ttm_revenue")),
        "ttm_fcf": _num(cached.get("ttm_fcf")),
        "fetch_price": _num(cached.get("fetch_price")),
        "financial_currency": cached.get("financial_currency"),
        "currency_mismatch": bool(cached.get("currency_mismatch")),
        "source": cached.get("source") or "yahoo/yfinance",
        "fundamentals_as_of": cached.get("fundamentals_as_of") or cached.get("as_of"),
        "price_derived_as_of": cached.get("price_derived_as_of"),
        "yahoo_symbol": cached.get("yahoo_symbol"),
    }
    return _recompute_price_derived(base, price)


CRYPTO_METRIC_KEYS = (
    "price", "chg_24h_pct", "market_cap_circ", "fdv", "circ_supply_cg", "circ_supply_hl",
    "total_supply", "perp_vol_24h", "perp_vol_24h_hip3", "hip3_vol_share", "perp_vol_30d",
    "open_interest", "open_interest_hip3", "fees_24h", "fees_30d", "revenue_30d",
    "revenue_annualized", "revenue_1y", "af_hype", "af_value_usd", "af_buy_30d_hype",
    "af_buy_30d_usd", "af_buy_30d_method", "af_buy_daily_usd", "buyback_yield_circ",
    "buyback_yield_fdv", "next_unlock_date", "unlock_monthly_cap", "last_unlock_actual",
    "team_locked_hype", "staked_hype", "stake_ratio", "p_rev_circ", "p_rev_fdv",
    "source", "as_of", "stale_fields",
)


def _maybe_bg_refresh_crypto(sym: str, as_of: str | None) -> None:
    """Daily-cadence assets: if cache >30h old, spawn the fetch script in background (non-blocking)."""
    script = CRYPTO_METRICS_SCRIPTS.get(sym)
    if not script or not script.is_file():
        return
    age = _age_hours(as_of)
    if age is not None and age <= 30.0:
        return
    lock = CRYPTO_METRICS_DIR / f".{sym}.refresh.lock"
    try:
        if lock.exists() and (datetime.now().timestamp() - lock.stat().st_mtime) < 1800:
            return
        lock.parent.mkdir(parents=True, exist_ok=True)
        lock.write_text(datetime.now().astimezone().isoformat(), encoding="utf-8")
        subprocess.Popen(
            [sys.executable, str(script)],
            cwd=str(INVEST),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError:
        return


def attach_crypto_metrics(sym: str) -> dict | None:
    """On-chain metrics strip (「链上指标」) for crypto tickers that have a cache file."""
    sym = sym.upper()
    data = _read_json(CRYPTO_METRICS_DIR / f"{sym}.json")
    if not isinstance(data, dict):
        return None
    _maybe_bg_refresh_crypto(sym, data.get("as_of"))
    out = {k: data.get(k) for k in CRYPTO_METRIC_KEYS}
    out["ticker"] = sym
    out["present"] = True
    return out


def get_ticker(sym: str) -> dict | None:
    sym = sym.upper().strip()
    if not re.fullmatch(r"[A-Z0-9.\-]{1,16}", sym):
        return None
    wl_path = WATCHLIST / f"{sym}.json"
    data = _read_json(wl_path) if wl_path.is_file() else None
    analysis_path = ANALYSIS / f"{sym}.md"
    analysis_md = _read_text(analysis_path) if analysis_path.is_file() else None
    if not data and not analysis_md:
        return None
    price = (data or {}).get("last_price")
    tg = resolve_targets(data or {})
    target = tg["target_buy"]
    target_a = tg["target_a"]
    target_b = tg["target_b"]
    gap = _gap(price, target)
    gap_a = _gap(price, target_a)
    gap_b = _gap(price, target_b)
    below_a = gap_a is not None and gap_a <= 0
    below_b = gap_b is not None and gap_b <= 0
    verdict = ((data or {}).get("latest_verdict") or "").strip() or PLACEHOLDER_VERDICT
    updates = (data or {}).get("updates")
    if not isinstance(updates, list) or not updates:
        updates = _parse_updates_from_analysis_md(analysis_md or "")
    # normalize updates (title + summary + optional detail for expand)
    norm_updates = []
    for u in updates:
        if not isinstance(u, dict):
            continue
        ts = u.get("ts") or ""
        summary = (u.get("text_zh") or u.get("text") or u.get("summary_zh") or "").strip()
        title = (u.get("title_zh") or u.get("title") or "").strip()
        detail = (u.get("detail_md") or u.get("detail_zh") or "").strip()
        if not summary and not title:
            continue
        if not title:
            title = summary[:40] + ("…" if len(summary) > 40 else "")
        if not summary:
            summary = title
        norm_updates.append(
            {
                "ts": ts,
                "title_zh": title,
                "text_zh": summary,
                "detail_md": detail,
                "has_detail": bool(detail),
            }
        )
    norm_updates.sort(key=lambda x: x.get("ts") or "", reverse=True)
    analysis_for_ui = _strip_changelog_section(analysis_md or "") if analysis_md else None
    return {
        "ticker": (data or {}).get("ticker") or sym,
        "name": (data or {}).get("name") or sym,
        "logo_url": logo_url_for(str((data or {}).get("ticker") or sym)),
        "watchlist": data,
        "status": (data or {}).get("status") or "watch",
        "status_label": STATUS_LABELS.get(
            str((data or {}).get("status") or "watch").lower(),
            str((data or {}).get("status") or "watch"),
        ),
        "last_price": price,
        **day_change(data or {}),
        "target_buy": target,
        "target_a": target_a,
        "target_b": target_b,
        "dual_target": tg["dual_target"],
        "no_value_line": bool((data or {}).get("no_value_line")),
        "valuation_read": (data or {}).get("valuation_read") if (data or {}).get("no_value_line") else None,
        "watch_mode": (data or {}).get("watch_mode"),
        "short_metrics": load_short_metrics(sym, data),
        "mnav_history": load_mnav_history(sym, data),
        "street_pt_low": _num((data or {}).get("street_pt_low")),
        "street_pt_high": _num((data or {}).get("street_pt_high")),
        "street_pt_avg": _num((data or {}).get("street_pt_avg")),
        "street_pt_source": ((data or {}).get("street_pt_source") or "").strip() or None,
        "gap": gap,
        "gap_pct": _gap_pct(price, target),
        "below_a": below_a,
        "below_b": below_b,
        "below_target": below_b,
        "analysis_summary": (data or {}).get("analysis_summary") or "",
        "latest_verdict": verdict,
        "updates": norm_updates,
        "analysis_markdown": analysis_for_ui,
        "has_analysis": bool(analysis_for_ui),
        "fundamentals": attach_fundamentals(sym, data, price),
        "crypto_metrics": attach_crypto_metrics(sym),
        "gold_metrics": load_gold_metrics(sym),
        "anchor_history": load_anchor_history(sym),
    }



def load_private_credit_status() -> dict:
    """Dashboard strip for private-credit / refinancing monitor."""
    data = _read_json(PC_STATUS)
    if not isinstance(data, dict) or not data:
        return {"present": False}
    severity = str(data.get("severity") or "watch").lower()
    if severity not in ("ok", "watch", "warn", "alert"):
        severity = "watch"
    display = data.get("display_metrics")
    if not isinstance(display, list):
        display = []
    # Normalize display rows for the strip grid
    rows = []
    for item in display:
        if not isinstance(item, dict):
            continue
        label = str(item.get("label_zh") or item.get("label") or "").strip()
        value = item.get("value")
        if value is None:
            continue
        rows.append({
            "label_zh": label,
            "value": str(value),
            "hint_zh": str(item.get("hint_zh") or item.get("hint") or "").strip(),
        })
    return {
        "present": True,
        "as_of": data.get("as_of"),
        "phase": data.get("phase"),
        "phase_zh": data.get("phase_zh") or "",
        "severity": severity,
        "title_zh": data.get("title_zh") or "私募信贷",
        "summary_zh": data.get("summary_zh") or "",
        "bullets": data.get("bullets") if isinstance(data.get("bullets"), list) else [],
        "metrics": data.get("metrics") if isinstance(data.get("metrics"), dict) else {},
        "display_metrics": rows,
        "source_note": data.get("source_note") or "",
    }


def load_ai_bubble_status() -> dict:
    """Dashboard strip for third-party AI bubble monitor (after private credit)."""
    data = _read_json(BUBBLE_STATUS)
    if not isinstance(data, dict) or not data:
        return {"present": False}
    severity = str(data.get("severity") or "watch").lower()
    if severity not in ("ok", "watch", "warn", "alert"):
        severity = "watch"
    display = data.get("display_metrics")
    rows = []
    if isinstance(display, list):
        for item in display:
            if not isinstance(item, dict):
                continue
            label = str(item.get("label_zh") or item.get("label") or "").strip()
            value = item.get("value")
            if value is None:
                continue
            rows.append({
                "label_zh": label,
                "value": str(value),
                "hint_zh": str(item.get("hint_zh") or item.get("hint") or "").strip(),
            })
    return {
        "present": True,
        "as_of": data.get("as_of"),
        "source_as_of": data.get("source_as_of"),
        "issue_number": data.get("issue_number"),
        "source_url": data.get("source_url") or "https://crystal-xiaoxiao.github.io/ai-bubble-monitor/",
        "severity": severity,
        "title_zh": data.get("title_zh") or "AI 泡沫监测",
        "phase_zh": data.get("phase_zh") or "",
        "verdict_label": data.get("verdict_label") or "",
        "summary_zh": data.get("summary_zh") or "",
        "bullets": data.get("bullets") if isinstance(data.get("bullets"), list) else [],
        "display_metrics": rows,
        "source_note": data.get("source_note") or "",
    }



def load_kimpremium_status() -> dict:
    """Dashboard strip for third-party KR retail leverage (after AI bubble)."""
    data = _read_json(KIM_STATUS)
    if not isinstance(data, dict) or not data:
        return {"present": False}
    severity = str(data.get("severity") or "watch").lower()
    if severity not in ("ok", "watch", "warn", "alert"):
        severity = "watch"
    display = data.get("display_metrics")
    rows = []
    if isinstance(display, list):
        for item in display:
            if not isinstance(item, dict):
                continue
            label = str(item.get("label_zh") or item.get("label") or "").strip()
            value = item.get("value")
            if value is None:
                continue
            rows.append({
                "label_zh": label,
                "value": str(value),
                "hint_zh": str(item.get("hint_zh") or item.get("hint") or "").strip(),
            })
    return {
        "present": True,
        "as_of": data.get("as_of"),
        "source_as_of": data.get("source_as_of"),
        "source_generated": data.get("source_generated"),
        "source_url": data.get("source_url") or "https://kimpremium.com/",
        "severity": severity,
        "title_zh": data.get("title_zh") or "韩股杠杆监控",
        "phase_zh": data.get("phase_zh") or "",
        "verdict_label": data.get("verdict_label") or "",
        "summary_zh": data.get("summary_zh") or "",
        "bullets": data.get("bullets") if isinstance(data.get("bullets"), list) else [],
        "display_metrics": rows,
        "source_note": data.get("source_note") or "",
    }

def overview() -> dict:
    tickers = load_watchlist()
    summary = load_daily_summary()
    # Keep market_attribution for backward compat (alias of daily_summary subset)
    return {
        "generated_at": datetime.now().astimezone().isoformat(),
        "count": len(tickers),
        "tickers": tickers,
        "daily_summary": summary,
        "ai_bubble": load_ai_bubble_status(),
        "kimpremium": load_kimpremium_status(),
        "market_attribution": {
            "date": summary["date"],
            "present": summary["present"],
            "markdown": summary["markdown"],
            "log_exists": (LOGS / f"{summary['date']}.md").is_file(),
        },
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "InvestDashboard/1.1"

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _send(self, code: int, body: bytes, content_type: str, extra: dict | None = None):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra:
            for k, v in extra.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj) -> None:
        raw = json.dumps(obj, ensure_ascii=False, indent=2).encode("utf-8")
        self._send(code, raw, "application/json; charset=utf-8")

    def _not_found(self, msg: str = "not found") -> None:
        self._json(404, {"error": msg})


    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        if path != "/api/order":
            return self._not_found(f"unknown api: {path}")
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return self._json(400, {"error": "invalid json"})
        tickers = body.get("tickers") if isinstance(body, dict) else None
        if not isinstance(tickers, list) or not tickers:
            return self._json(400, {"error": "tickers must be a non-empty list"})
        clean = []
        for t in tickers:
            s = str(t).strip().upper()
            if not re.fullmatch(r"[A-Z0-9.\-]{1,16}", s):
                return self._json(400, {"error": f"bad ticker: {t}"})
            clean.append(s)
        try:
            ORDER_FILE.write_text(
                json.dumps({"tickers": clean}, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        except OSError as e:
            return self._json(500, {"error": str(e)})
        return self._json(200, {"ok": True, "tickers": clean})

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        if path.startswith("/api/"):
            return self._handle_api(path)

        if path in ("/", "/index.html"):
            return self._serve_file(STATIC / "index.html", "text/html; charset=utf-8")
        if path.startswith("/static/"):
            rel = path[len("/static/") :]
            candidate = (STATIC / rel).resolve()
            if not str(candidate).startswith(str(STATIC.resolve())):
                return self._not_found("bad path")
            return self._serve_static(candidate)

        if path.startswith("/ticker/") or path.startswith("/logs"):
            return self._serve_file(STATIC / "index.html", "text/html; charset=utf-8")

        return self._not_found(f"unknown path: {path}")

    def _handle_api(self, path: str) -> None:
        if path == "/api/overview":
            return self._json(200, overview())

        m = re.fullmatch(r"/api/ticker/([A-Za-z0-9.\-]+)", path)
        if m:
            data = get_ticker(m.group(1))
            if not data:
                return self._not_found(f"ticker {m.group(1)} not found")
            return self._json(200, data)

        if path == "/api/logs":
            return self._json(200, {"logs": list_logs()})

        # Per-poll entry: /api/logs/entry/YYYY-MM-DDTHH-MM-SS
        m = re.fullmatch(r"/api/logs/entry/(\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2})", path)
        if m:
            data = get_log_entry(m.group(1))
            if not data:
                return self._not_found(f"log entry {m.group(1)} not found")
            return self._json(200, data)

        # Legacy day log still available
        m = re.fullmatch(r"/api/logs/(\d{4}-\d{2}-\d{2})", path)
        if m:
            date_str = m.group(1)
            path_md = LOGS / f"{date_str}.md"
            if not path_md.is_file():
                return self._not_found(f"log {date_str} not found")
            md = _read_text(path_md) or ""
            return self._json(
                200,
                {
                    "date": date_str,
                    "filename": path_md.name,
                    "markdown": md,
                    "attribution": extract_market_attribution(md),
                },
            )

        return self._not_found(f"unknown api: {path}")

    def _serve_static(self, path: Path) -> None:
        if not path.is_file():
            return self._not_found()
        ctype = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".svg": "image/svg+xml",
            ".png": "image/png",
            ".ico": "image/x-icon",
            ".json": "application/json; charset=utf-8",
            ".md": "text/markdown; charset=utf-8",
        }.get(path.suffix.lower(), "application/octet-stream")
        self._serve_file(path, ctype)

    def _serve_file(self, path: Path, content_type: str) -> None:
        if not path.is_file():
            return self._not_found()
        body = path.read_bytes()
        self._send(200, body, content_type)


def main() -> None:
    if not STATIC.is_dir():
        print(f"WARN: static dir missing: {STATIC}", file=sys.stderr)
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    url = f"http://{HOST}:{PORT}/"
    print("Investment watchlist dashboard", flush=True)
    print(f"  Serving on {url}", flush=True)
    print(f"  Data root: {INVEST}", flush=True)
    print(f"  Open in browser: {url}", flush=True)
    print("  Ctrl+C to stop", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        httpd.server_close()


if __name__ == "__main__":
    main()
