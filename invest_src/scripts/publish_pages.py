#!/usr/bin/env python3
"""Build a static export of the investment dashboard for GitHub Pages.

Output: a self-contained directory (default /workspace/pages-build/invest) that
works under any sub-path with relative URLs and no server:
  index.html, .nojekyll
  static/{app.css,app.js,markdown.js,static-shim.js,logos/*}
  api/overview.json
  api/ticker/<SYM>.json
  api/logs.json
  api/logs/entry/<YYYY-MM-DDTHH-MM-SS>.json

The shim (static-shim.js) maps the frontend's fetch('/api/...') calls to the
pre-rendered JSON files and turns POST /api/order into a no-op (card order then
only persists in the browser's localStorage).

Live-only server behaviours are frozen at publish time:
  * fundamentals market cap / PE / PS / FCF yield are recomputed from the
    last_price at publish time (no on-open refresh; no yfinance refresh here)
  * HYPE on-chain metrics: last cached values (no background refresh)
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

INVEST = Path("/workspace/invest")
DASH = INVEST / "dashboard"
STATIC = DASH / "static"
PT = ZoneInfo("America/Los_Angeles")

SHIM_JS = r"""/* Static-site shim: serve /api/* from pre-rendered JSON (GitHub Pages). */
(function () {
  var origFetch = window.fetch.bind(window);
  window.__STATIC_SNAPSHOT__ = true;
  window.fetch = function (input, init) {
    var url = typeof input === "string" ? input : (input && input.url) || "";
    var method = ((init && init.method) || "GET").toUpperCase();
    if (url.indexOf("/api/") === 0) {
      if (method !== "GET") {
        return Promise.resolve(new Response(JSON.stringify({ ok: true, static: true }), {
          status: 200, headers: { "Content-Type": "application/json" }
        }));
      }
      var rest = url.slice(5).split("?")[0].split("#")[0];
      return origFetch("api/" + rest + ".json", init);
    }
    return origFetch(input, init);
  };
})();
"""


def load_server():
    spec = importlib.util.spec_from_file_location("dash_server", DASH / "server.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # No network / subprocess side effects during export.
    mod._try_refresh_fundamentals = lambda sym, timeout_s=5.0: None
    mod._maybe_bg_refresh_crypto = lambda sym, as_of: None
    cache = {}
    orig_load = mod.load_log_entries

    def norm(e: dict) -> dict:
        # Older entries store body_zh as a list of bullet strings and have no id.
        e = dict(e)
        for k in ("body_zh", "market_summary_zh"):
            v = e.get(k)
            if isinstance(v, list):
                e[k] = "\n".join("- " + str(x) for x in v)
            elif v is not None and not isinstance(v, str):
                e[k] = str(v)
        eid = str(e.get("id") or "")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}", eid):
            m = re.match(r"(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})(?::(\d{2}))?", str(e.get("ts") or ""))
            if m:
                e["id"] = f"{m.group(1)}T{m.group(2)}-{m.group(3)}-{m.group(4) or '00'}"
        return e

    def cached_entries():
        if "e" not in cache:
            seen, out = set(), []
            for e in orig_load():
                e = norm(e)
                if e.get("id") in seen:  # keep first (newest) on id collision
                    continue
                seen.add(e.get("id"))
                out.append(e)
            cache["e"] = out
        return cache["e"]

    mod.load_log_entries = cached_entries
    return mod


def fix_static_urls(obj):
    """'/static/...' -> 'static/...' so the site works under a sub-path."""
    if isinstance(obj, dict):
        return {k: fix_static_urls(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [fix_static_urls(v) for v in obj]
    if isinstance(obj, str) and obj.startswith("/static/"):
        return obj[1:]
    return obj


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(fix_static_urls(obj), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def _freeze(d: dict) -> None:
    """Price-derived fundamentals are as of the snapshot price, not 'now'."""
    f = d.get("fundamentals")
    if isinstance(f, dict) and f.get("price_derived_as_of"):
        wl = d.get("watchlist") or {}
        f["price_derived_as_of"] = wl.get("last_price_at") or f.get("fundamentals_as_of") or f.get("as_of")


def build(out: Path) -> dict:
    srv = load_server()
    # Deterministic stamp = newest input-data mtime, so an unchanged dataset
    # produces a byte-identical build (lets publish_pages.sh no-op).
    newest = 0.0
    for d in ("watchlist", "analysis", "daily", "market", "reflections"):
        for f in (INVEST / d).rglob("*"):
            if f.is_file() and not f.name.startswith("."):
                newest = max(newest, f.stat().st_mtime)
    for f in (INVEST / "ui_order.json", INVEST / "logs" / "entries.jsonl"):
        if f.is_file():
            newest = max(newest, f.stat().st_mtime)
    now_pt = datetime.fromtimestamp(newest or datetime.now().timestamp(), PT)
    data_iso = now_pt.isoformat(timespec="seconds")
    if out.exists():
        shutil.rmtree(out)
    (out / "static").mkdir(parents=True)

    # --- static assets (only what the UI uses)
    for name in ("app.css", "app.js", "markdown.js"):
        shutil.copy2(STATIC / name, out / "static" / name)
    logos = STATIC / "logos"
    if logos.is_dir():
        shutil.copytree(logos, out / "static" / "logos",
                        ignore=shutil.ignore_patterns("*.py", "__pycache__", ".*"))
    (out / "static" / "static-shim.js").write_text(SHIM_JS, encoding="utf-8")

    html = (STATIC / "index.html").read_text(encoding="utf-8")
    html = html.replace('href="/static/', 'href="static/').replace('src="/static/', 'src="static/')
    html = html.replace('<script src="static/markdown.js"></script>',
                        '<script src="static/static-shim.js"></script>\n  <script src="static/markdown.js"></script>', 1)
    stamp = now_pt.strftime("%Y-%m-%d %H:%M PT")
    html = html.replace("<span>数据实时读取 · 本地 127.0.0.1:8765</span>",
                        f"<span>静态快照 · 数据截至 {stamp}</span>")
    (out / "index.html").write_text(html, encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")

    # --- API snapshots
    ov = srv.overview()
    ov["generated_at"] = data_iso
    write_json(out / "api" / "overview.json", ov)

    tickers = []
    for p in sorted(srv.WATCHLIST.glob("*.json")):
        if p.stem.upper() == "README":
            continue
        sym = p.stem.upper()
        if not re.fullmatch(r"[A-Z0-9.\-]{1,16}", sym):
            continue
        d = srv.get_ticker(sym)
        if not d:
            continue
        _freeze(d)
        d.pop("watchlist", None)  # raw file not rendered by the UI; keep public payload minimal
        write_json(out / "api" / "ticker" / f"{sym}.json", d)
        tickers.append(sym)
    # also cover tickers referenced by the overview under a different id
    for t in ov.get("tickers", []):
        sym = str(t.get("ticker") or "").upper()
        if sym and sym not in tickers and re.fullmatch(r"[A-Z0-9.\-]{1,16}", sym):
            d = srv.get_ticker(sym)
            if d:
                _freeze(d)
                d.pop("watchlist", None)
                write_json(out / "api" / "ticker" / f"{sym}.json", d)
                tickers.append(sym)

    logs = srv.list_logs()
    write_json(out / "api" / "logs.json", {"logs": logs})
    n_entries = 0
    for row in logs:
        eid = str(row.get("id") or "")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}", eid):
            continue
        e = srv.get_log_entry(eid)
        if e:
            write_json(out / "api" / "logs" / "entry" / f"{eid}.json", e)
            n_entries += 1

    return {"out": str(out), "tickers": len(tickers), "log_entries": n_entries,
            "daily_date": (ov.get("daily_summary") or {}).get("date"), "built_at": stamp}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/workspace/pages-build/invest")
    a = ap.parse_args()
    info = build(Path(a.out))
    print(json.dumps(info, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
