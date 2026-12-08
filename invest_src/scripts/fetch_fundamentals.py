#!/usr/bin/env python3
"""Fetch sticky fundamentals for equity watchlist tickers into market/fundamentals/{SYM}.json.

Uses yfinance (prefer /workspace/invest/.venv). Skip crypto. Stdlib + yfinance only.

Usage:
  /workspace/invest/.venv/bin/python scripts/fetch_fundamentals.py
  /workspace/invest/.venv/bin/python scripts/fetch_fundamentals.py --one APP
  /workspace/invest/.venv/bin/python scripts/fetch_fundamentals.py --force
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

INVEST = Path(__file__).resolve().parent.parent
WATCHLIST = INVEST / "watchlist"
OUT_DIR = INVEST / "market" / "fundamentals"

# Yahoo uses hyphen for share class
YAHOO_SYMBOL = {
    "BRK.B": "BRK-B",
    "BF.B": "BF-B",
}


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _num(x):
    if x is None or x == "":
        return None
    try:
        v = float(x)
        if math.isnan(v) or math.isinf(v):
            return None
        return v
    except (TypeError, ValueError):
        return None


def _yahoo_sym(sym: str) -> str:
    return YAHOO_SYMBOL.get(sym.upper(), sym)


def _compute_roic(ticker) -> float | None:
    """ROIC ≈ EBIT * (1 - tax_rate) / Invested Capital (latest annual)."""
    try:
        bs = ticker.balance_sheet
        inc = ticker.financials
        if bs is None or bs.empty or inc is None or inc.empty:
            return None
        col = bs.columns[0]

        def g(df, names):
            for n in names:
                if n in df.index:
                    return _num(df.loc[n, col])
            return None

        invested = g(bs, ["Invested Capital"])
        if invested is None:
            equity = g(bs, ["Common Stock Equity", "Stockholders Equity"])
            debt = g(bs, ["Total Debt"])
            cash = g(
                bs,
                [
                    "Cash Cash Equivalents And Short Term Investments",
                    "Cash And Cash Equivalents",
                ],
            )
            if equity is None:
                return None
            invested = equity + (debt or 0.0) - (cash or 0.0)
        ebit = g(inc, ["EBIT", "Operating Income", "Total Operating Income As Reported"])
        if ebit is None or not invested or invested <= 0:
            return None
        pretax = g(inc, ["Pretax Income"])
        tax = g(inc, ["Tax Provision"])
        tax_rate = 0.21
        if pretax and tax is not None and abs(pretax) > 1:
            tax_rate = max(0.0, min(0.40, abs(tax) / abs(pretax)))
        return ebit * (1.0 - tax_rate) / invested
    except Exception:
        return None


def fetch_one(sym: str) -> dict | None:
    import yfinance as yf

    ysym = _yahoo_sym(sym)
    t = yf.Ticker(ysym)
    info = t.info or {}
    if not info or (info.get("quoteType") in ("CRYPTOCURRENCY", "CURRENCY")):
        # empty / bad symbol
        if not info.get("sharesOutstanding") and not info.get("totalRevenue"):
            return None

    shares = _num(info.get("sharesOutstanding"))
    forward_eps = _num(info.get("forwardEps"))
    ttm_rev = _num(info.get("totalRevenue"))
    ttm_fcf = _num(info.get("freeCashflow"))
    price = _num(info.get("currentPrice") or info.get("regularMarketPrice"))
    currency = (info.get("currency") or info.get("financialCurrency") or "USD") or "USD"
    financial_currency = (info.get("financialCurrency") or currency) or currency

    # Prefer fast_info shares/mcap when quoteSummary omits them (e.g. some A-shares)
    try:
        fi = t.fast_info
        if shares is None:
            shares = _num(getattr(fi, "shares", None) or getattr(fi, "shares_outstanding", None))
        if price is None:
            price = _num(getattr(fi, "last_price", None))
    except Exception:
        pass

    market_cap = _num(info.get("marketCap"))
    if market_cap is None:
        try:
            market_cap = _num(getattr(t.fast_info, "market_cap", None))
        except Exception:
            pass
    if market_cap is None and price is not None and shares is not None:
        market_cap = price * shares

    # Implied shares from Yahoo marketCap (handles multi-class / ADR quirks)
    implied_shares = None
    if market_cap is not None and price is not None and abs(price) > 1e-9:
        implied_shares = market_cap / price

    forward_pe = _num(info.get("forwardPE"))
    if forward_pe is None and price is not None and forward_eps and forward_eps != 0:
        forward_pe = price / forward_eps

    currency_mismatch = bool(
        financial_currency
        and currency
        and str(financial_currency).upper() != str(currency).upper()
    )

    ps = _num(info.get("priceToSalesTrailing12Months"))
    if ps is None and (not currency_mismatch) and market_cap is not None and ttm_rev and ttm_rev != 0:
        ps = market_cap / ttm_rev

    fcf_yield = None
    if (not currency_mismatch) and market_cap and ttm_fcf is not None and market_cap != 0:
        fcf_yield = ttm_fcf / market_cap

    roic = _compute_roic(t)

    now = _now_iso()
    # Mixed quote vs statement currency → Yahoo PS/FCF often wrong; leave null
    if currency_mismatch:
        ps = None
        fcf_yield = None
        # keep ttm_revenue/ttm_fcf for reference but mark unusable for ratios
        pass

    return {
        "ticker": sym.upper(),
        "yahoo_symbol": ysym,
        "as_of": now,
        "currency": currency,
        "market_cap": market_cap,
        "forward_pe": forward_pe,
        "ps": ps,
        "fcf_yield": fcf_yield,
        "gross_margin": _num(info.get("grossMargins")),
        "op_margin": _num(info.get("operatingMargins")),
        "net_margin": _num(info.get("profitMargins")),
        "roe": _num(info.get("returnOnEquity")),
        "roic": roic,
        "cash": _num(info.get("totalCash")),
        "debt": _num(info.get("totalDebt")),
        "shares_out": shares,
        "implied_shares": implied_shares,
        "forward_eps": forward_eps,
        "ttm_revenue": ttm_rev,
        "ttm_fcf": ttm_fcf,
        "financial_currency": financial_currency,
        "currency_mismatch": bool(
            financial_currency
            and currency
            and str(financial_currency).upper() != str(currency).upper()
        ),
        "source": "yahoo/yfinance",
        "fundamentals_as_of": now,
        "price_derived_as_of": now,
        "fetch_price": price,
    }


def list_equity_tickers() -> list[str]:
    out = []
    for p in sorted(WATCHLIST.glob("*.json")):
        if p.name.upper() == "TEMPLATE.JSON":
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        ac = str(data.get("asset_class") or "equity").lower()
        sym = str(data.get("ticker") or p.stem).upper()
        if ac in ("crypto", "currency", "commodity"):
            continue
        if sym in ("BTC", "ETH"):
            continue
        out.append(sym)
    return out


def write_cache(sym: str, payload: dict) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{sym.upper()}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def main() -> int:
    ap = argparse.ArgumentParser(description="Fetch equity fundamentals cache")
    ap.add_argument("--one", help="Single ticker only")
    ap.add_argument("--force", action="store_true", help="Overwrite even if fresh")
    ap.add_argument(
        "--max-age-hours",
        type=float,
        default=20.0,
        help="Skip write if cache younger than this (unless --force)",
    )
    args = ap.parse_args()

    try:
        import yfinance  # noqa: F401
    except ImportError:
        print(
            "yfinance not installed. Use: /workspace/invest/.venv/bin/python "
            "scripts/fetch_fundamentals.py",
            file=sys.stderr,
        )
        return 2

    tickers = [args.one.upper()] if args.one else list_equity_tickers()
    ok, fail = [], []
    for sym in tickers:
        cache = OUT_DIR / f"{sym}.json"
        if cache.is_file() and not args.force and not args.one:
            try:
                prev = json.loads(cache.read_text(encoding="utf-8"))
                as_of = prev.get("fundamentals_as_of") or prev.get("as_of")
                if as_of:
                    dt = datetime.fromisoformat(as_of)
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    age_h = (datetime.now().astimezone() - dt).total_seconds() / 3600.0
                    if age_h < args.max_age_hours:
                        print(f"SKIP {sym} age={age_h:.1f}h")
                        ok.append(sym)
                        continue
            except Exception:
                pass
        try:
            payload = fetch_one(sym)
            if not payload:
                print(f"FAIL {sym}: empty")
                fail.append(sym)
                continue
            write_cache(sym, payload)
            mc = payload.get("market_cap")
            print(
                f"OK {sym} mcap={mc} fpe={payload.get('forward_pe')} "
                f"ps={payload.get('ps')} fcfy={payload.get('fcf_yield')}"
            )
            ok.append(sym)
        except Exception as e:
            print(f"FAIL {sym}: {e}")
            fail.append(sym)
    print(f"done ok={len(ok)} fail={len(fail)} {fail}")
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main())
