#!/usr/bin/env python3
"""Daily on-chain / market metrics for HYPE (Hyperliquid) → market/crypto_metrics/HYPE.json.

Stdlib only (urllib). Sources:
  - Hyperliquid public API  https://api.hyperliquid.xyz/info
      perpDexs + metaAndAssetCtxs (24h perp volume / OI incl. HIP-3 builder dexes),
      candleSnapshot 1d (30d volume estimate, top markets scaled by 24h coverage),
      spotClearinghouseState + userFillsByTime for the Assistance Fund (0xfefe…fe),
      tokenDetails (HL-native circulating / non-circulating balances), validatorSummaries (staking)
  - DefiLlama  https://api.llama.fi/summary/fees/hyperliquid (fees / revenue 24h, 30d, 1y)
  - CoinGecko  https://api.coingecko.com/api/v3/coins/hyperliquid (price, mcap, FDV, supply)

Every field is best-effort: a failed source leaves fields null and appends to `errors`.
Usage: python3 scripts/fetch_hype_metrics.py [--quick]   (--quick skips the 30d candle sweep)
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

INVEST = Path(__file__).resolve().parent.parent
OUT = INVEST / "market" / "crypto_metrics" / "HYPE.json"
HL = "https://api.hyperliquid.xyz/info"
AF_ADDR = "0xfefefefefefefefefefefefefefefefefefefefe"
TEAM_ADDR = "0x43e9abea1910387c4292bca4b94de81462f8a251"  # non-circulating core-contributor balance
HYPE_TOKEN_ID = "0x0d01dc56dcaaca66ad901c959b4011ec"
HYPE_SPOT = "@107"
UA = {"User-Agent": "invest-watch/1.0", "Content-Type": "application/json"}

# Core contributors: 238M, 12-month cliff from 2025-11-29, team announces discretionary claims on the 6th.
UNLOCK_MONTHLY_CAP = 238_000_000 / 24  # ~9.92M theoretical ceiling per calendar
LAST_UNLOCK_ACTUAL = {
    "date": "2026-11-06",
    "amount": 180_000,
    "note": "11/6 团队分配约 18 万枚（链上质押转出 179,706）；远低于日历上限 ~992 万",
}

errors: list[str] = []


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _get(url: str, timeout: float = 25):
    req = urllib.request.Request(url, headers={"User-Agent": UA["User-Agent"], "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def _post(body: dict, timeout: float = 25, retries: int = 3):
    for attempt in range(retries + 1):
        req = urllib.request.Request(HL, data=json.dumps(body).encode(), headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries:
                time.sleep(5 * (attempt + 1))
                continue
            raise


def _f(x):
    try:
        if x is None or x == "":
            return None
        return float(x)
    except (TypeError, ValueError):
        return None


def _safe(name, fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except Exception as e:  # noqa: BLE001
        errors.append(f"{name}: {type(e).__name__}: {e}"[:200])
        return None


def coingecko() -> dict:
    url = (
        "https://api.coingecko.com/api/v3/coins/hyperliquid?localization=false&tickers=false"
        "&community_data=false&developer_data=false&market_data=true"
    )
    d = None
    for attempt in range(3):
        try:
            d = _get(url)
            if "market_data" in d:
                break
        except Exception:  # noqa: BLE001
            d = None
        time.sleep(6 * (attempt + 1))
    if not d or "market_data" not in d:
        # lighter fallback endpoint
        s = _get(
            "https://api.coingecko.com/api/v3/simple/price?ids=hyperliquid&vs_currencies=usd"
            "&include_market_cap=true&include_24hr_vol=true&include_24hr_change=true"
        )["hyperliquid"]
        return {
            "price": _f(s.get("usd")),
            "market_cap_circ": _f(s.get("usd_market_cap")),
            "chg_24h_pct": _f(s.get("usd_24h_change")),
            "spot_vol_24h_all_venues": _f(s.get("usd_24h_vol")),
        }
    m = d["market_data"]
    return {
        "price": _f(m["current_price"].get("usd")),
        "market_cap_circ": _f(m["market_cap"].get("usd")),
        "fdv": _f((m.get("fully_diluted_valuation") or {}).get("usd")),
        "circ_supply_cg": _f(m.get("circulating_supply")),
        "total_supply": _f(m.get("total_supply")),
        "max_supply": _f(m.get("max_supply")),
        "chg_24h_pct": _f(m.get("price_change_percentage_24h")),
        "chg_30d_pct": _f(m.get("price_change_percentage_30d")),
        "ath": _f(m["ath"].get("usd")),
        "ath_date": (m.get("ath_date") or {}).get("usd"),
        "spot_vol_24h_all_venues": _f(m["total_volume"].get("usd")),
    }


def hl_perps() -> dict:
    dexes = [""]
    pd = _safe("perpDexs", _post, {"type": "perpDexs"}) or []
    for x in pd:
        if isinstance(x, dict) and x.get("name"):
            dexes.append(x["name"])
    vol = oi = vol_hip3 = oi_hip3 = 0.0
    markets: list[tuple[str, float]] = []
    hype_ctx = None
    for dex in dexes:
        body = {"type": "metaAndAssetCtxs"}
        if dex:
            body["dex"] = dex
        res = _safe(f"metaAndAssetCtxs[{dex or 'main'}]", _post, body)
        if not res:
            continue
        meta, ctx = res
        for a, c in zip(meta["universe"], ctx):
            v = _f(c.get("dayNtlVlm")) or 0.0
            o = (_f(c.get("openInterest")) or 0.0) * (_f(c.get("markPx")) or 0.0)
            vol += v
            oi += o
            if dex:
                vol_hip3 += v
                oi_hip3 += o
            markets.append((a["name"], v))
            if not dex and a["name"] == "HYPE":
                hype_ctx = c
        time.sleep(0.2)
    out = {
        "perp_vol_24h": vol or None,
        "perp_vol_24h_hip3": vol_hip3 or None,
        "hip3_vol_share": (vol_hip3 / vol) if vol else None,
        "open_interest": oi or None,
        "open_interest_hip3": oi_hip3 or None,
        "perp_dexes": len(dexes),
        "_markets": markets,
    }
    if hype_ctx:
        out["hype_perp_mark"] = _f(hype_ctx.get("markPx"))
        out["hype_funding_8h"] = (_f(hype_ctx.get("funding")) or 0) * 8
        out["hype_perp_oi"] = (_f(hype_ctx.get("openInterest")) or 0) * (_f(hype_ctx.get("markPx")) or 0)
    sp = _safe("spotMetaAndAssetCtxs", _post, {"type": "spotMetaAndAssetCtxs"})
    if sp:
        out["spot_vol_24h_hl"] = sum(_f(c.get("dayNtlVlm")) or 0 for c in sp[1])
    return out


def hl_vol_30d(markets: list[tuple[str, float]], coverage_target: float = 0.95, max_n: int = 70) -> dict:
    """Sum 30 complete daily candles for top markets; scale by their 24h-volume coverage."""
    tot24 = sum(v for _, v in markets)
    if tot24 <= 0:
        return {}
    ms = sorted(markets, key=lambda x: -x[1])
    picked, cum = [], 0.0
    for n, v in ms:
        picked.append(n)
        cum += v
        if cum / tot24 >= coverage_target or len(picked) >= max_n:
            break
    cover = cum / tot24
    now = int(time.time() * 1000)
    day0 = (now // 86_400_000) * 86_400_000  # start of current UTC day
    start = day0 - 30 * 86_400_000
    total = 0.0
    ok = 0
    for n in picked:
        c = _safe(f"candle[{n}]", _post, {"type": "candleSnapshot", "req": {"coin": n, "interval": "1d", "startTime": start, "endTime": day0 - 1}})
        time.sleep(0.6)
        if not c:
            continue
        ok += 1
        for k in c:
            if int(k["t"]) < day0:
                px = ((_f(k["h"]) or 0) + (_f(k["l"]) or 0) + (_f(k["c"]) or 0)) / 3
                total += (_f(k["v"]) or 0) * px
    if ok == 0:
        return {}
    return {
        "perp_vol_30d": total / cover if cover else total,
        "perp_vol_30d_method": f"top {ok} markets 30 complete UTC days via candleSnapshot, scaled by 24h coverage {cover:.1%}",
    }


def defillama() -> dict:
    fees = _get("https://api.llama.fi/summary/fees/hyperliquid?dataType=dailyFees")
    rev = _get("https://api.llama.fi/summary/fees/hyperliquid?dataType=dailyRevenue")
    r30 = _f(rev.get("total30d"))
    return {
        "fees_24h": _f(fees.get("total24h")),
        "fees_30d": _f(fees.get("total30d")),
        "fees_1y": _f(fees.get("total1y")),
        "revenue_24h": _f(rev.get("total24h")),
        "revenue_30d": r30,
        "revenue_1y": _f(rev.get("total1y")),
        "revenue_annualized": (r30 * 365 / 30) if r30 else None,
    }


def hl_token() -> dict:
    t = _post({"type": "tokenDetails", "tokenId": HYPE_TOKEN_ID})
    nc = {a.lower(): _f(b) for a, b in (t.get("nonCirculatingUserBalances") or [])}
    return {
        "circ_supply_hl": _f(t.get("circulatingSupply")),
        "total_supply_hl": _f(t.get("totalSupply")),
        "future_emissions": _f(t.get("futureEmissions")),
        "team_locked_hype": nc.get(TEAM_ADDR),
        "af_hype_nc": nc.get(AF_ADDR),
    }


def hl_staking() -> dict:
    v = _post({"type": "validatorSummaries"})
    staked = sum(_f(x.get("stake")) or 0 for x in v) / 1e8
    return {"staked_hype": staked, "validators_active": sum(1 for x in v if x.get("isActive")), "validators_total": len(v)}


def hl_af() -> dict:
    s = _post({"type": "spotClearinghouseState", "user": AF_ADDR})
    bal = None
    for b in s.get("balances", []):
        if b.get("coin") == "HYPE":
            bal = _f(b.get("total"))
    out = {"af_hype": bal}
    # Fills API only keeps the latest ~10k fills (≈ 10–12 days for the AF) → measure rate, extrapolate to 30d.
    now = int(time.time() * 1000)
    st = now - 31 * 86_400_000
    fills = []
    for _ in range(8):
        f = _post({"type": "userFillsByTime", "user": AF_ADDR, "startTime": st, "aggregateByTime": True})
        if not f:
            break
        fills += f
        if len(f) < 2000:
            break
        st = int(f[-1]["time"]) + 1
        time.sleep(0.4)
    buys = [x for x in fills if x.get("coin") == HYPE_SPOT and x.get("side") == "B"]
    if buys:
        t0, t1 = int(buys[0]["time"]), now
        days = max((t1 - t0) / 86_400_000, 0.5)
        sz = sum(_f(x["sz"]) or 0 for x in buys)
        usd = sum((_f(x["sz"]) or 0) * (_f(x["px"]) or 0) for x in buys)
        out.update(
            {
                "af_buy_window_days": round(days, 2),
                "af_buy_window_hype": sz,
                "af_buy_window_usd": usd,
                "af_buy_daily_usd": usd / days,
                "af_buy_vwap": usd / sz if sz else None,
            }
        )
    return out


def main() -> int:
    quick = "--quick" in sys.argv
    prev = {}
    try:
        prev = json.loads(OUT.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        prev = {}
    out: dict = {"ticker": "HYPE", "as_of": _now_iso(), "currency": "USD"}
    for name, fn in (("coingecko", coingecko), ("defillama", defillama), ("hl_token", hl_token), ("hl_staking", hl_staking), ("hl_af", hl_af)):
        r = _safe(name, fn)
        if r:
            out.update(r)
    perps = _safe("hl_perps", hl_perps) or {}
    markets = perps.pop("_markets", [])
    out.update(perps)
    if not quick and markets:
        out.update(_safe("hl_vol_30d", hl_vol_30d, markets) or {})
    elif prev.get("perp_vol_30d"):
        out["perp_vol_30d"] = prev.get("perp_vol_30d")
        out["perp_vol_30d_method"] = (prev.get("perp_vol_30d_method") or "") + " (carried)"

    price = out.get("price") or out.get("hype_perp_mark")
    out["price"] = price
    if out.get("fdv") is None and price and out.get("total_supply"):
        out["fdv"] = price * out["total_supply"]

    # History snapshots (one per local date) for exact 30d AF / team deltas once enough history exists.
    hist = [h for h in (prev.get("history") or []) if isinstance(h, dict)]
    today = date.today().isoformat()
    snap = {k: out.get(k) for k in ("af_hype", "team_locked_hype", "staked_hype", "circ_supply_hl", "price")}
    snap["date"] = today
    hist = [h for h in hist if h.get("date") != today] + [snap]
    hist = sorted(hist, key=lambda h: h["date"])[-120:]
    out["history"] = hist
    cutoff = (date.today() - timedelta(days=30)).isoformat()
    old = [h for h in hist if h["date"] <= cutoff and h.get("af_hype")]
    if old and out.get("af_hype"):
        base = old[-1]
        out["af_buy_30d_hype"] = out["af_hype"] - base["af_hype"]
        out["af_buy_30d_method"] = f"AF 余额差 {base['date']}→{today}"
        out["af_buy_30d_usd"] = out["af_buy_30d_hype"] * (out.get("af_buy_vwap") or price or 0)
    elif out.get("af_buy_window_hype"):
        k = 30 / out["af_buy_window_days"]
        out["af_buy_30d_hype"] = out["af_buy_window_hype"] * k
        out["af_buy_30d_usd"] = out["af_buy_window_usd"] * k
        out["af_buy_30d_method"] = f"近 {out['af_buy_window_days']:.1f} 天成交外推（成交接口仅保留约 1 万笔）"
    if out.get("af_buy_30d_usd") and out.get("market_cap_circ"):
        ann = out["af_buy_30d_usd"] * 365 / 30
        out["buyback_annualized_usd"] = ann
        out["buyback_yield_circ"] = ann / out["market_cap_circ"]
        if out.get("fdv"):
            out["buyback_yield_fdv"] = ann / out["fdv"]
    if price and out.get("af_hype"):
        out["af_value_usd"] = price * out["af_hype"]
    if out.get("staked_hype"):
        denom = (out.get("total_supply_hl") or 0) - (out.get("af_hype") or 0)
        out["stake_ratio"] = out["staked_hype"] / denom if denom > 0 else None
    if out.get("market_cap_circ") and out.get("revenue_annualized"):
        out["p_rev_circ"] = out["market_cap_circ"] / out["revenue_annualized"]
    if out.get("fdv") and out.get("revenue_annualized"):
        out["p_rev_fdv"] = out["fdv"] / out["revenue_annualized"]

    # Unlocks: next = the 6th of next month (or this month if before the 6th)
    d = date.today()
    nxt = date(d.year, d.month, 6)
    if d >= nxt:
        nxt = date(d.year + (d.month == 12), 1 if d.month == 12 else d.month + 1, 6)
    out["next_unlock_date"] = nxt.isoformat()
    out["unlock_monthly_cap"] = UNLOCK_MONTHLY_CAP
    out["last_unlock_actual"] = LAST_UNLOCK_ACTUAL
    prev_team = [h for h in hist[:-1] if h.get("team_locked_hype")]
    if prev_team and out.get("team_locked_hype"):
        out["team_locked_delta_since_prev"] = out["team_locked_hype"] - prev_team[-1]["team_locked_hype"]

    out["source"] = "Hyperliquid API · DefiLlama · CoinGecko"
    out["errors"] = errors
    # keep previous values for fields that failed this run (mark stale)
    stale = []
    for k in ("price", "market_cap_circ", "fdv", "fees_30d", "revenue_annualized", "perp_vol_24h", "open_interest", "af_hype", "staked_hype"):
        if out.get(k) is None and prev.get(k) is not None:
            out[k] = prev[k]
            stale.append(k)
    out["stale_fields"] = stale
    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(OUT)
    print(json.dumps({k: v for k, v in out.items() if k != "history"}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
