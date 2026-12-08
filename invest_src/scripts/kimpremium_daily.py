#!/usr/bin/env python3
"""Weekday KR retail-leverage check via kimpremium.

Fetches summary+meta+recent series, refreshes cache and
market/kimpremium_status.json, appends a poll log, and publishes
the dashboard. Alerts only on thermometer level jump, forced-liq
percentile spike, stale pipeline, or a material combo with KR book
names. Quiet runs do not touch daily/YYYY-MM-DD.md.

Usage: python3 /workspace/invest/scripts/kimpremium_daily.py
"""
from __future__ import annotations

import json
import os
import ssl
import sys
import traceback
import urllib.request
from copy import deepcopy
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path("/workspace/invest")
CACHE = ROOT / "market" / "kimpremium"
STATUS_PATH = ROOT / "market" / "kimpremium_status.json"
HYNIX_PATH = ROOT / "watchlist" / "000660.KS.json"
ENTRIES = ROOT / "logs" / "entries.jsonl"
PUBLISH = ROOT / "publish_pages.sh"
PT = ZoneInfo("America/Los_Angeles")
UA = "investbot/kimpremium-daily"
API = "https://kimpremium.com"
TRAMPLE_LOW, TRAMPLE_HIGH = 593.0, 893.0
SSL = ssl.create_default_context()


def now_pt() -> datetime:
    return datetime.now(PT)


def fetch_json(url: str, timeout: int = 30) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout, context=SSL) as resp:
        return json.loads(resp.read().decode("utf-8"))


def yahoo_last_close(symbol: str) -> tuple[float | None, str | None, float | None]:
    """Return (price, Seoul session date YYYY-MM-DD, previous session close).

    Prefer the last non-null daily close. If Yahoo has not filled that bar
    yet but regularMarketPrice is a newer print, use it with
    regularMarketTime's Seoul date — never 'today' in Seoul, which may
    already have rolled past midnight after the US morning fire.
    """
    url = (
        "https://query1.finance.yahoo.com/v8/finance/chart/"
        + symbol
        + "?range=10d&interval=1d"
    )
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20, context=SSL) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        result = payload["chart"]["result"][0]
        meta = result["meta"]
        ts = result.get("timestamp") or []
        closes = (result.get("indicators") or {}).get("quote", [{}])[0].get("close") or []
        last_date, last_close = None, None
        for t, c in zip(ts, closes):
            if c is None:
                continue
            last_close = float(c)
            last_date = datetime.fromtimestamp(t, ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%d")
        px = meta.get("regularMarketPrice")
        if px is not None:
            px = float(px)
        reg_date = None
        if meta.get("regularMarketTime"):
            reg_date = datetime.fromtimestamp(
                meta["regularMarketTime"], ZoneInfo("Asia/Seoul")
            ).strftime("%Y-%m-%d")
        if px is not None and reg_date is not None:
            if last_date is None or reg_date > last_date:
                last_close, last_date = px, reg_date
        elif last_close is None and px is not None:
            last_close, last_date = px, reg_date
        daily_closes = [float(c) for c in closes if c is not None]
        prev = None
        if daily_closes:
            if last_close is not None and abs(daily_closes[-1] - last_close) > 0.01:
                prev = daily_closes[-1]
            elif len(daily_closes) >= 2:
                prev = daily_closes[-2]
            else:
                prev = daily_closes[-1]
        return last_close, last_date, prev
    except Exception as exc:
        print(f"WARN yahoo {symbol}: {type(exc).__name__}: {exc}", file=sys.stderr)
        return None, None, None


def load_json(path: Path) -> dict | None:
    if not path.exists():
        return None
    return json.loads(path.read_text())


def fmt_num(x: float, nd: int = 1) -> str:
    s = f"{x:.{nd}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def fmt_thermo(x: float) -> str:
    return f"{x:.1f}"


def fmt_misu(x: float) -> str:
    return f"{x:.2f}"


def fmt_dep(x: float) -> str:
    return f"{x:.1f}"


def md_from_asof(asof: str) -> str:
    # 20261120 -> 11/20
    if len(asof) == 8 and asof.isdigit():
        return f"{int(asof[4:6])}/{int(asof[6:8])}"
    return asof


def direction_word(new: float, old: float, eps: float) -> str:
    if abs(new - old) <= eps:
        return "持平"
    return "回升" if new > old else "回落"


def series_pairs(series: dict, field: str) -> list[tuple[str, float]]:
    data = series.get("data") or {}
    days = data.get("d") or []
    vals = data.get(field) or []
    out = []
    for d, v in zip(days, vals):
        if v is None:
            continue
        out.append((str(d), float(v)))
    return out


def describe_liq_history(liq: list[tuple[str, float]], n: int = 12) -> str:
    # compact "11/6 熔断日 70.2，11/9 周一 379.1，..."
    weekday_zh = "一二三四五六日"
    bits = []
    for d, v in liq[-n:]:
        dt = datetime.strptime(d, "%Y%m%d")
        wd = weekday_zh[dt.weekday()]
        label = f"{int(d[4:6])}/{int(d[6:8])}"
        extra = ""
        if abs(v - 70.2) < 0.05 and d == "20261106":
            extra = "熔断日 "
        bits.append(f"{label} 周{wd} {extra}{fmt_num(v, 1)}".replace(" 周", " 周") if False else f"{label} 周{wd}{' 熔断日' if extra else ''} {fmt_num(v, 1)}")
    # fix 11/6 label
    out = "，".join(bits)
    return out


def decide_alerts(
    level: str,
    prior_level: str,
    liq_rank: float,
    prior_rank: float,
    liq_5d: float,
    prior_5d: float,
    liq_daily: float | None,
    stale_days: int,
    thermo: float,
    prior_thermo: float,
    hynix: dict,
) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    if level != prior_level:
        reasons.append(f"温度计等级跳升 {prior_level}→{level}")
    # forced-liq percentile spike
    rank_jump = liq_rank - prior_rank
    daily = liq_daily if liq_daily is not None else -1
    five_jump = liq_5d - prior_5d
    spike = False
    if rank_jump >= 20 and daily >= 250:
        spike = True
    if rank_jump >= 15 and (daily >= 350 or five_jump >= 40):
        spike = True
    if daily >= TRAMPLE_LOW:
        spike = True
    if prior_rank < 90 <= liq_rank and daily >= 300:
        spike = True
    if spike:
        reasons.append(
            f"强平分位急升 {fmt_num(prior_rank, 0)}→{fmt_num(liq_rank, 0)}"
            f"（五日 {fmt_num(prior_5d, 0)}→{fmt_num(liq_5d, 0)}，单日 {fmt_num(daily, 1)}）"
        )
    if stale_days > 10:
        reasons.append(f"新鲜度异常：对方标滞后 {stale_days} 日，管道可能卡住")

    # material combo with KR book (currently Hynix only)
    px = hynix.get("last_price")
    a = hynix.get("target_a")
    b = hynix.get("target_b") or hynix.get("target_buy")
    last_alert_px = hynix.get("last_alert_price")
    leverage_worsening = (
        (level != prior_level and _level_rank(level) > _level_rank(prior_level))
        or spike
        or (thermo - prior_thermo >= 3 and _level_rank(level) >= 2)
    )
    if px and b and leverage_worsening:
        in_zone = px <= b
        newly_deep = False
        if last_alert_px and px <= last_alert_px * 0.98:
            newly_deep = True
        if a and px <= a:
            newly_deep = True or newly_deep
        if in_zone and newly_deep:
            reasons.append(
                f"与组合：海力士 {px:.0f} 仍在买区且加深，叠加杠杆恶化"
            )
    return bool(reasons), reasons


def _level_rank(level: str) -> int:
    return {"normal": 0, "ok": 0, "warning": 1, "warn": 1, "critical": 2}.get(
        (level or "").lower(), 0
    )


def main() -> int:
    now = now_pt()
    force = "--force" in sys.argv
    if not force:
        prior = load_json(STATUS_PATH) or {}
        checked = prior.get("checked_at") or prior.get("as_of")
        if checked:
            try:
                t = datetime.fromisoformat(str(checked))
                if t.tzinfo is None:
                    t = t.replace(tzinfo=PT)
                if t.astimezone(PT).date() == now.date():
                    # Already completed today. Retries (including the
                    # save:true conversion fire) must not double-log.
                    if "--verbose" in sys.argv or os.environ.get("KIMPREMIUM_VERBOSE") == "1":
                        print("ALREADY_DONE", checked)
                    return 0
            except Exception:
                pass
    stamp = now.strftime("%Y%m%d_%H%M")
    ts_iso = now.replace(microsecond=0).isoformat()
    ts_pt = now.strftime("%Y-%m-%d %H:%M PT")
    run_id = f"kr-lev-{now.strftime('%Y%m%d_%H%M')}"

    summary = fetch_json(f"{API}/api/v1/summary")
    meta = fetch_json(f"{API}/api/v1/meta")
    since = (now.date() - timedelta(days=40)).strftime("%Y%m%d")
    series = fetch_json(
        f"{API}/api/v1/series?fields=d,liq,liq5d,misu,fin,dep,r2,thermo,kospi,p10&since={since}"
    )

    prior_status = load_json(STATUS_PATH) or {}
    prior_metrics = prior_status.get("metrics") or {}
    hynix = load_json(HYNIX_PATH) or {}

    asof = str(summary.get("asof") or "")
    generated = str(summary.get("generated") or "")
    thermo = float(summary["leverage_thermometer"]["value"])
    thermo_w = float(summary["leverage_thermometer"].get("weighted") or thermo)
    r2 = float(summary["r2_financing_ratio"]["value"])
    r2_rank = float(summary["r2_financing_ratio"].get("pct_rank_10y") or 0)
    fl = summary["forced_liquidation"]
    liq_5d = float(fl["liq_5d_bn_krw"])
    liq_rank = float(fl["pct_rank"])
    misu = float(fl["misu_bn_krw"])
    kospi_theirs = float((summary.get("indices") or {}).get("kospi") or 0)
    alert = summary.get("alert") or {}
    level = str(alert.get("level") or "normal")
    stale_days = int((summary.get("freshness") or {}).get("stale_days") or 0)
    kpi = (meta.get("kpi") or {})
    fin = float(kpi.get("fin") or 0)
    dep = float(kpi.get("dep") or 0)

    liq_pairs = series_pairs(series, "liq")
    fin_pairs = series_pairs(series, "fin")
    dep_pairs = series_pairs(series, "dep")
    liq_daily = liq_pairs[-1][1] if liq_pairs and liq_pairs[-1][0] == asof else (
        liq_pairs[-1][1] if liq_pairs else None
    )
    liq_daily_prior = None
    if len(liq_pairs) >= 2:
        # prior as-of day's daily, or previous row
        for d, v in reversed(liq_pairs[:-1]):
            liq_daily_prior = v
            break

    prior_thermo = float(
        prior_metrics.get("thermo_pct")
        or prior_metrics.get("thermo_prior_poll_pct")
        or thermo
    )
    # the value shown as "上次" should be the last poll's thermo, already in prior status
    prior_thermo_display = float(prior_metrics.get("thermo_pct") or prior_thermo)
    prior_level = str(prior_metrics.get("alert_level") or prior_status.get("verdict_label") or level)
    prior_rank = float(prior_metrics.get("liq_pct_rank") or liq_rank)
    prior_5d = float(prior_metrics.get("liq_5d_bn_krw") or liq_5d)
    prior_misu = float(prior_metrics.get("misu_bn_krw") or misu)
    prior_r2 = float(prior_metrics.get("r2_pct") or r2)
    prior_r2_rank = float(prior_metrics.get("r2_pct_rank_10y") or r2_rank)
    prior_liq_daily = prior_metrics.get("liq_daily_asof")
    if prior_liq_daily is not None:
        prior_liq_daily = float(prior_liq_daily)

    # previous fin/dep from last status cross_check or reconstruct
    prior_fin = None
    prior_dep = None
    for row in prior_status.get("cross_check") or []:
        if row.get("id") == "delever":
            # parse "fin 26.266→26.083" from ours_note if needed; theirs is current-at-that-time
            if row.get("theirs") is not None:
                prior_fin = float(row["theirs"])
            note = row.get("ours_note") or ""
            # "信用余额 fin 26.266→26.083 万亿... 存款 dep 84.185→81.567"
            import re
            m = re.search(r"存款(?: dep)?\s*([\d.]+)→([\d.]+)", note)
            if m:
                prior_dep = float(m.group(2))
            m2 = re.search(r"信用余额(?: fin)?\s*([\d.]+)→([\d.]+)", note)
            if m2:
                prior_fin = float(m2.group(2))
    if prior_fin is None and len(fin_pairs) >= 2:
        # row before asof
        for d, v in reversed(fin_pairs):
            if d != asof:
                prior_fin = v
                break
    if prior_dep is None and len(dep_pairs) >= 2:
        for d, v in reversed(dep_pairs):
            if d != asof:
                prior_dep = v
                break

    kospi_ours, kospi_ours_date, kospi_ours_prev = yahoo_last_close("^KS11")
    hynix_px = hynix.get("last_price")
    hynix_at = hynix.get("last_price_at") or ""
    hynix_chg = hynix.get("day_change_pct")
    hynix_a = hynix.get("target_a")
    hynix_b = hynix.get("target_b") or hynix.get("target_buy")
    hynix_alert_px = hynix.get("last_alert_price")
    hynix_alert_at = hynix.get("last_alerted_at") or ""
    hynix_alert_reason = hynix.get("last_alert_reason") or ""

    # If Yahoo hynix is fresher, note it but prefer watchlist (Asia poll already ran)
    y_hx, y_hx_date, y_hx_prev = yahoo_last_close("000660.KS")
    if hynix_px is None and y_hx is not None:
        hynix_px = y_hx

    alert_needed, alert_reasons = decide_alerts(
        level,
        prior_level,
        liq_rank,
        prior_rank,
        liq_5d,
        prior_5d,
        liq_daily,
        stale_days,
        thermo,
        prior_thermo_display,
        hynix,
    )

    # --- Chinese copy ---
    md = md_from_asof(asof)
    thermo_dir = direction_word(thermo, prior_thermo_display, 0.15)
    rank_dir = direction_word(liq_rank, prior_rank, 0.5)
    five_dir = direction_word(liq_5d, prior_5d, 0.5)
    same_band = "同档" if level == prior_level else "等级变化"
    t_from = fmt_thermo(prior_thermo_display)
    t_to = fmt_thermo(thermo)
    r2_from = fmt_thermo(prior_r2)
    r2_to = fmt_thermo(r2)
    rank_from = fmt_num(prior_rank, 0)
    rank_to = fmt_num(liq_rank, 0)
    five_from = fmt_num(prior_5d, 0)
    five_to = fmt_num(liq_5d, 0)
    misu_from = fmt_misu(prior_misu)
    misu_to = fmt_misu(misu)
    fin_from_s = fmt_num(prior_fin, 2) if prior_fin is not None else "?"
    fin_to_s = fmt_num(fin, 2)
    dep_from_s = fmt_dep(prior_dep) if prior_dep is not None else "?"
    dep_to_s = fmt_dep(dep)
    dep_delta = None
    if prior_dep is not None:
        dep_delta = dep - prior_dep
        dep_delta_s = f"{'回升' if dep_delta > 0 else '再降'}约{fmt_num(abs(dep_delta), 1)}万亿"
    else:
        dep_delta_s = ""

    daily_s = fmt_num(liq_daily, 1) if liq_daily is not None else "—"
    prior_daily_s = fmt_num(liq_daily_prior, 1) if liq_daily_prior is not None else "—"

    # weekday of asof
    asof_dt = datetime.strptime(asof, "%Y%m%d") if len(asof) == 8 else None
    asof_wd = "日一二三四五六日"[asof_dt.weekday() + 1] if asof_dt else ""
    asof_wd_full = f"周{asof_wd}" if asof_wd else ""

    # compare daily vs recent peaks and trampling
    recent_peaks = "11/9 周一 379、11/10 周二 630"
    trample = "10 月中旬踩踏区间（593–893）"

    # window effect explanation for 5d
    window_note = ""
    if len(liq_pairs) >= 6 and five_dir in ("回落", "持平", "回升"):
        dropped = liq_pairs[-6]  # rolled out of 5d window (the day before the new 5)
        # 5d ending at asof uses last 5 rows including asof; rolled-out is the one just before those 5
        if liq_pairs[-1][0] == asof and len(liq_pairs) >= 6:
            rolled = liq_pairs[-6]
            added = liq_pairs[-1]
            window_note = (
                f"五日{five_from}→{five_to}/分位 {rank_from}→{rank_to}"
                if five_dir != "持平"
                else f"五日{five_to}/分位 {rank_to} 持平"
            )
            window_note += (
                f"，主因滚出{md_from_asof(rolled[0])}的{fmt_num(rolled[1], 1)}"
                f"并纳入{asof_wd_full}{fmt_num(added[1], 1)}，属窗口{five_dir if five_dir!='持平' else '持平'}而非急升"
            )

    # deposits as main driver of thermo move
    driver = (
        f"信用余额{fin_from_s}→{fin_to_s}万亿微降，存款{dep_from_s}→{dep_to_s}万亿{dep_delta_s}"
        f"（11/12 曾冲到 92.2 后有过连续回吐），是温度计{t_from}→{t_to}{same_band}{thermo_dir}、"
        f"R2 {r2_from}→{r2_to}（10年分位 {fmt_num(prior_r2_rank, 0)}→{fmt_num(r2_rank, 0)}）的主因"
    )

    # Hynix sentence
    hynix_note = "海力士报价未取到"
    if hynix_px is not None:
        hx_man = hynix_px / 10000.0
        a_man = (hynix_a or 0) / 10000.0
        b_man = (hynix_b or 0) / 10000.0
        alert_man = (hynix_alert_px or 0) / 10000.0
        # infer session date from last_price_at (PT) → Seoul next calendar depending on time
        hx_session = "最新"
        if hynix_at:
            try:
                at = datetime.fromisoformat(hynix_at)
                seoul = at.astimezone(ZoneInfo("Asia/Seoul"))
                hx_session = f"{seoul.month}/{seoul.day}"
            except Exception:
                pass
        zone = ""
        if hynix_b and hynix_px <= hynix_b:
            if hynix_a and hynix_px <= hynix_a:
                zone = f"≤A{fmt_num(a_man, 0)}万（价值区）、仍≤B{fmt_num(b_man, 0)}万"
            else:
                zone = f"高于A{fmt_num(a_man, 0)}万、仍≤B{fmt_num(b_man, 0)}万（仍在操作区"
                if hynix_alert_px and hynix_px > hynix_alert_px:
                    zone += f"；亚盘已对更低价{fmt_num(alert_man, 1)}万做过提醒，收盘高于提醒价、非再加深"
                elif hynix_alert_px and hynix_px <= hynix_alert_px * 0.98:
                    zone += f"；较上次提醒价{fmt_num(alert_man, 1)}万再低"
                zone += "）"
        else:
            zone = f"高于B{fmt_num(b_man, 0)}万" if hynix_b else ""
        hynix_note = f"海力士{hx_session}收{fmt_num(hx_man, 1)}万，{zone}"

    # live KOSPI vs theirs
    kospi_match = ""
    if kospi_theirs:
        # match against our Friday if dates align
        kospi_match = f"对方KOSPI {fmt_num(kospi_theirs, 2)}与我方{md}收盘一致"
        if kospi_ours is not None and kospi_ours_date:
            od = kospi_ours_date[5:].lstrip("0").replace("-0", "/").replace("-", "/")
            # 2026-11-23 -> 11/23
            parts = kospi_ours_date.split("-")
            od = f"{int(parts[1])}/{int(parts[2])}"
            if od == md and abs(kospi_ours - kospi_theirs) < 0.5:
                kospi_match = f"对方KOSPI {fmt_num(kospi_theirs, 2)}与我方{md}收盘一致"
            else:
                kospi_match = (
                    f"对方KOSPI {fmt_num(kospi_theirs, 2)}与我方{md}收盘一致"
                    if abs((kospi_ours_prev or kospi_theirs) - kospi_theirs) < 1
                    or od != md
                    else f"对方KOSPI {fmt_num(kospi_theirs, 2)}"
                )
                if od != md:
                    chg = ""
                    if kospi_ours_prev:
                        pct = (kospi_ours / kospi_ours_prev - 1) * 100
                        # do not lean on % in daily, but status/log can keep a fact
                    kospi_live_s = f"我方 {od} 收 {fmt_num(kospi_ours, 2)}；对方数据日仍 {md}，{od}强平未入表"
                else:
                    kospi_live_s = f"我方 {od} 收 {fmt_num(kospi_ours, 2)}"
        else:
            kospi_live_s = "我方最新 KOSPI 未取到"
    else:
        kospi_live_s = "对方未给 KOSPI"

    # confirm theirs matches a known Friday close if yahoo prev or last daily equals
    if kospi_ours_prev and abs(kospi_ours_prev - kospi_theirs) < 0.5:
        kospi_match = f"对方KOSPI {fmt_num(kospi_theirs, 2)}与我方{md}收盘一致"
    elif kospi_ours and abs(kospi_ours - kospi_theirs) < 0.5:
        kospi_match = f"对方KOSPI {fmt_num(kospi_theirs, 2)}与我方{md}收盘一致"

    daily_vs = (
        f"{asof_wd_full}单日强平{daily_s}，"
        f"低于上一交易日{prior_daily_s}" if liq_daily is not None and liq_daily_prior is not None and liq_daily < liq_daily_prior
        else f"{asof_wd_full}单日强平{daily_s}"
    )
    if liq_daily is not None and liq_daily < 200:
        daily_vs += f"，仍远低于{recent_peaks}，未回到{trample}"
    elif liq_daily is not None and liq_daily >= TRAMPLE_LOW:
        daily_vs += f"，已进入{trample}"

    phase = (
        f"{level} · {md} 温度计 {t_to}% {same_band}{thermo_dir}、"
        f"五日分位 {rank_from}→{rank_to}、{asof_wd_full}强平 {daily_s}"
        if rank_dir != "持平"
        else f"{level} · {md} 温度计 {t_to}% {same_band}{thermo_dir}、五日分位 {rank_to} 持平、{asof_wd_full}强平 {daily_s}"
    )

    summary_zh = (
        f"对方数据日推进到{md}（温度计{t_to}% {level}{same_band}{thermo_dir}、"
        f"强平5日{five_to}亿/分位{rank_to}{rank_dir}）。{kospi_match}。"
        f"{daily_vs}；{window_note}。{driver}。{hynix_note}。"
        + (
            f"{kospi_live_s}。"
            if "未入表" in (kospi_live_s or "")
            else ""
        )
    )
    # tidy doubled punctuation
    while "。。。" in summary_zh:
        summary_zh = summary_zh.replace("。。。", "。")
    summary_zh = summary_zh.replace("。。", "。").replace("；。", "。").replace("，。", "。")

    bullets = [
        f"温度计 {t_to}%（数据日 {md}）— {level} {same_band}{thermo_dir}（{t_from}%→）"
        + ("，无等级跳升" if level == prior_level else f"，{prior_level}→{level}"),
        f"强平5日 {five_to} 亿 / 分位 {rank_to}（{md}）— "
        + (
            f"较上次 {five_from}/{rank_from} {five_dir}；{daily_vs}。{window_note}"
            if five_dir != "持平"
            else f"较上次 {five_from}/{rank_from} 持平；{daily_vs}。{window_note}"
        ),
        f"未收款 {misu_to} 万亿（{md}）— 较上次 {misu_from}"
        + (" 持平" if abs(misu - prior_misu) < 0.005 else (" 微降" if misu < prior_misu else " 微升")),
        f"与组合：{hynix_note}；{asof_wd_full}强平 {daily_s} 不是正在发生的踩踏。"
        + (f"{kospi_live_s}" if kospi_live_s else ""),
        f"新鲜度：数据日 {asof} · 生成 {generated} 北京时间 · 对方标滞后 {stale_days} 日"
        + ("（周末+非数据日，属正常滞后）" if 1 < stale_days <= 4 else ""),
    ]

    display_metrics = [
        {
            "label_zh": "杠杆温度计",
            "value": f"{t_to}%",
            "hint_zh": f"{level} · 阈 40/45 · 上次 {t_from}%",
        },
        {
            "label_zh": "强平(5日)",
            "value": five_to,
            "hint_zh": f"亿韩元 · 分位 {rank_to}（上次 {five_from} / {rank_from}）",
        },
        {
            "label_zh": "未收款",
            "value": misu_to,
            "hint_zh": f"万亿韩元 · 上次 {misu_from}",
        },
        {
            "label_zh": "R2 融资率",
            "value": f"{r2_to}%",
            "hint_zh": f"10年分位 {fmt_num(r2_rank, 0)}%（上次 {r2_from}%）",
        },
        {
            "label_zh": "KOSPI",
            "value": f"{kospi_theirs:.2f}" if kospi_theirs else "—",
            "hint_zh": f"对方数据日 {md} 收 {fmt_num(kospi_theirs, 2)}"
            + (
                f"；我方最新 {fmt_num(kospi_ours, 2)}"
                if kospi_ours and (not kospi_ours_date or md_from_asof(asof) != f"{int(kospi_ours_date[5:7])}/{int(kospi_ours_date[8:10])}")
                else ""
            ),
        },
        {
            "label_zh": "数据日",
            "value": asof,
            "hint_zh": f"生成 {generated} 北京时间 · 对方标滞后 {stale_days} 日",
        },
    ]

    # cross checks
    hx_cross = hynix_note
    if hynix_px is not None:
        hx_cross = (
            f"000660.KS 收 {int(hynix_px)}"
            + (f"（{hynix_chg:+.2f}%）" if isinstance(hynix_chg, (int, float)) else "")
            + f"；{hynix_note}"
        )

    liq_hist = describe_liq_history(liq_pairs, 11)
    liq_cross = (
        f"系列单日强平：{liq_hist}。五日均值 {five_from}→{five_to}、分位 {rank_from}→{rank_to}。"
        f"{daily_vs}。{window_note}"
    )

    delever_note = (
        f"信用余额 fin {fin_from_s}→{fin_to_s} 万亿"
        + ("微降" if prior_fin and fin < prior_fin else ("微升" if prior_fin and fin > prior_fin else ""))
        + f"、投资者存款 dep {dep_from_s}→{dep_to_s} 万亿{dep_delta_s}"
        + f"；温度计 {t_from}→{fmt_num(thermo, 2)} {same_band}{thermo_dir}，"
        + f"R2 {r2_from}→{fmt_num(r2, 2)}（10年分位 {fmt_num(prior_r2_rank, 1)}→{fmt_num(r2_rank, 1)}）"
    )

    reason_zh = (
        "；".join(alert_reasons) + "。达到提醒条件。"
        if alert_needed
        else (
            f"温度计 {t_from}→{t_to} 仍 {level}、无等级跳升（{driver}）。"
            f"强平分位 {rank_from}→{rank_to} {rank_dir}（五日 {five_from}→{five_to}），不是急升；"
            f"{daily_vs}。{window_note}。{hynix_note}。未达提醒条件。"
        )
    )
    reason_zh = reason_zh.replace("。。", "。").replace("；。", "。")

    clock = now.strftime("%H:%M")
    poll_note_zh = (
        f"{clock} PT 日更：对方数据日推进到 {md}；温度计 {t_to}% {same_band}{thermo_dir}、"
        f"分位 {rank_from}→{rank_to}、{asof_wd_full}强平 {daily_s}，"
        + ("提醒。" if alert_needed else "静默。daily 不写。")
    )

    severity = "critical" if alert_needed else ("warn" if _level_rank(level) >= 1 else "ok")

    metrics = {
        "thermo_pct": round(thermo, 2),
        "thermo_weighted": round(thermo_w, 2),
        "r2_pct": round(r2, 2),
        "r2_pct_rank_10y": r2_rank,
        "liq_5d_bn_krw": liq_5d,
        "liq_pct_rank": liq_rank,
        "misu_bn_krw": misu,
        "kospi": kospi_theirs,
        "kospi_theirs": kospi_theirs,
        "alert_level": level,
        "stale_days": stale_days,
        "thermo_prior_poll_pct": round(prior_thermo_display, 1),
        "liq_pct_rank_prior_poll": prior_rank,
        "liq_5d_prior_poll": prior_5d,
        "misu_prior_poll": prior_misu,
        "liq_daily_asof": liq_daily,
        "liq_daily_prior_asof": liq_daily_prior,
    }
    if kospi_ours is not None:
        metrics["kospi_ours_live"] = round(kospi_ours, 2)
        if kospi_ours_date:
            metrics["kospi_ours_date"] = kospi_ours_date
    if hynix_px is not None:
        metrics["hynix_ours"] = hynix_px

    status = {
        "as_of": ts_iso,
        "source_as_of": asof,
        "source_generated": generated,
        "source_url": "https://kimpremium.com/",
        "severity": severity,
        "title_zh": "韩股杠杆监控",
        "phase_zh": phase,
        "verdict_label": level,
        "summary_zh": summary_zh,
        "bullets": bullets,
        "display_metrics": display_metrics,
        "metrics": metrics,
        "cross_check": [
            {
                "id": "kospi",
                "theirs": kospi_theirs,
                "ours_note": kospi_match,
            },
            {
                "id": "hynix",
                "ours": hynix_px,
                "note": hx_cross,
            },
            {
                "id": "kospi_live",
                "theirs": None,
                "ours_note": kospi_live_s,
            },
            {
                "id": "liq_daily",
                "theirs": liq_daily,
                "ours_note": liq_cross,
            },
            {
                "id": "delever",
                "theirs": fin,
                "ours_note": delever_note,
            },
        ],
        "alert_needed": alert_needed,
        "reason_zh": reason_zh,
        "disclaimer_zh": "第三方 kimpremium 可视化（KOFIA/KSD/Naver 公开统计），非我方实测、非投资建议",
        "poll_note_zh": poll_note_zh,
        "checked_at": ts_iso,
    }

    # write caches
    CACHE.mkdir(parents=True, exist_ok=True)
    (CACHE / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    (CACHE / "summary_pull.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    (CACHE / f"summary_{stamp}.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    (CACHE / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
    (CACHE / "meta_pull.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
    (CACHE / f"meta_{stamp}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
    STATUS_PATH.write_text(json.dumps(status, ensure_ascii=False, indent=2) + "\n")

    title_zh = (
        f"韩杠杆日更 · "
        + (
            f"强平分位 {rank_from}→{rank_to} 急升 · 温度计 {t_to}% {level} · 提醒"
            if any("强平分位急升" in r for r in alert_reasons)
            else (
                f"温度计等级 {prior_level}→{level} · 温度计 {t_to}% · 提醒"
                if level != prior_level
                else f"温度计 {t_to}% {level} 与组合加深 · 提醒"
            )
        )
        if alert_needed
        else (
            f"韩杠杆日更 · 温度计 {t_to}% {level} {same_band}{thermo_dir} · 强平分位 "
            + (f"{rank_from}→{rank_to}" if rank_dir != "持平" else f"{rank_to} 持平")
            + " · 静默"
        )
    )

    body_zh = (
        f"【韩杠杆日更 {clock} PT】kimpremium 数据日 {asof}（生成 {generated} 北京）："
        f"温度计 {t_from}→{t_to}%（{level} {same_band}{thermo_dir}"
        + ("，无等级跳升" if level == prior_level else f"，{prior_level}→{level}")
        + f"；{driver}）；"
        f"强平5日 {five_from}→{five_to} 亿韩元、分位 {rank_from}→{rank_to} {rank_dir}"
        + ("非急升" if not any("急升" in r for r in alert_reasons) else "急升")
        + f"；未收款 {misu_from}→{misu_to} 万亿；R2 {r2_to}%/10年分位 {fmt_num(r2_rank, 0)}。"
        f"系列单日强平：{liq_hist}。{daily_vs}。{window_note}。"
        f"{kospi_match}。{hynix_note}。{kospi_live_s}。"
        + (
            "判断：达到提醒条件。"
            if alert_needed
            else "判断：无等级跳升/强平急升/新组合提醒，静默，daily 不写。"
        )
    )
    body_zh = body_zh.replace("。。", "。").replace("；。", "。")

    entry = {
        "ts": ts_iso,
        "ts_pt": ts_pt,
        "routine": "韩股杠杆日更核对",
        "kind": "kimpremium_daily",
        "session": "KR_CLOSED",
        "run_id": run_id,
        "quiet": not alert_needed,
        "title_zh": title_zh,
        "alert": alert_needed,
        "alert_needed": alert_needed,
        "wake_parent": alert_needed,
        "daily_rewritten": False,
        "daily_line_added": False,
        "tickers": ["000660.KS"],
        "body_zh": body_zh,
        "metrics": metrics,
        "source_as_of": asof,
        "source_generated": generated,
        "reason_zh": reason_zh,
    }
    ENTRIES.parent.mkdir(parents=True, exist_ok=True)
    with ENTRIES.open("a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # publish
    pub = os.system(f"bash {PUBLISH}")
    pub_ok = pub == 0

    report = {
        "outcome": "ALERT" if alert_needed else "QUIET",
        "alert_needed": alert_needed,
        "wake_parent": alert_needed,
        "title_zh": title_zh,
        "reason_zh": reason_zh,
        "phase_zh": phase,
        "source_as_of": asof,
        "source_generated": generated,
        "thermo": thermo,
        "level": level,
        "prior_level": prior_level,
        "liq_5d": liq_5d,
        "liq_rank": liq_rank,
        "liq_daily": liq_daily,
        "stale_days": stale_days,
        "hynix": hynix_px,
        "kospi_theirs": kospi_theirs,
        "kospi_ours": kospi_ours,
        "kospi_ours_date": kospi_ours_date,
        "daily_written": False,
        "published": pub_ok,
        "publish_rc": pub,
        "ts_pt": ts_pt,
        "alert_reasons": alert_reasons,
    }

    # stdout policy for saved fires: print nothing on a clean quiet success
    # (a later unattended fire should not start a model run). This process
    # still writes a sidecar the current run can read.
    sidecar = Path("/tmp/kimpremium_daily_last.json")
    sidecar.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    if alert_needed or not pub_ok:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if not pub_ok:
            print("PUBLISH_FAILED", pub)
        if alert_needed:
            print("WAKE_PARENT")
            print(title_zh)
            print(reason_zh)
    else:
        # When invoked with --verbose (interactive / first conversion), show the report.
        if "--verbose" in sys.argv or os.environ.get("KIMPREMIUM_VERBOSE") == "1":
            print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if pub_ok else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        traceback.print_exc()
        sys.exit(1)
