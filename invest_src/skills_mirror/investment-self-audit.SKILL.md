---
name: investment-self-audit
description: >-
  Use for weekly or on-demand investment research quality audits: coverage ops
  plus per-ticker thesis vs street review, with lessons generalized into
  skills/routines.
---
# Investment self-audit

## When to use
Weekly Monday routine, or when the investor asks how research quality is doing.

## Two tracks (both required)
### A. Coverage ops
1. Review past week quiet logs + alerts under `/workspace/invest/logs/` (routine_debug, events.jsonl, per-routine jsonl, entries). Count expected vs actual runs per routine; a missed session day (e.g. box rebuild 11/30) must be named and re-checked for missed price crossings.
2. Score: missed company/macro events on watched names? Noise alerts?
3. Price-hit discipline: below-target caught in session? De-dupe sane? Repeated "deepening" alerts while the thesis itself is under challenge count as noise (BTC 12/2–12/6: 5 alerts in 4 days).

### B. Per-ticker thesis learning (core)
For **every** watchlist ticker under `/workspace/invest/watchlist/`:
1. Restate current thesis in one active-buy sentence (must be a reason to act, not post-hoc justification of an existing watch). Short-watch names (MSTR since 2026-12-06) are audited on the short-thesis frame.
2. Pull a street refresh: **first run `python3 /workspace/invest/scripts/street_band_sweep.py`** (all US tickers); sync every outlier flag same day, `--apply` for drift. Then 1–3 recent analyst/news themes per notable name via web aggregators (no invented quotes). HK/KR/A names: manual check, recorded in `/workspace/invest/market/asia_street_band_check.json` (method_scan flags ASIA_BAND_STALE after 14 days).
3. Compare to reality since last review: price path, fundamentals/news, whether **base case** still holds.
   - **Named-node check:** for every catalyst that landed this week and was named in the analysis, confirm re-underwrite within 1 trading day and each checkpoint answered. Check both directions: aspirational sold as base (demote) and confirmed guidance still parked as option (promote).
   - Qualitative checkpoints ("双 11", "new IP") must carry a concrete date or they escape the node calendar (9992 2026-12-07).
4. Classify each name: `holds` | `narrow` (missed angle, name it) | `weaken` (revise thesis/targets) | `break` (run Investment thesis reflection).
5. For narrow/weaken/break: diagnose data gap, method gap, judgment bias, or framing error.
   - Node ledger check: analysis/TICKER.md (not just card) updated and `last_analysis_at` moved; when a node changes base, the card `thesis` field is rewritten the same round (NVDA 2026-12-07).
   - Band source quality: unregulated / LLM-drafted sources → revert to consensus, tag [LOWQ].
   - Factor week: alert count per session cap, second-order demand channel named, no peak-cycle B equal to raw street low.
   - **Authoritative core-property warning (2026-12-07, BTC):** when an official/authoritative body warns about an asset's core property (e.g. cryptography/quantum for BTC), re-test the thesis premise within 1 trading day; until re-tested, price alerts may only be framed as "thesis risk", not buy-zone deepening.
   - **Regime flip sweep:** when the macro regime flips (rates, crypto winter), sweep every name's scenario assumptions that week (HOOD 2026-12-07 repeat of the CRCL lesson).
6. Prior-week method debt must be closed this cycle or re-flagged `narrow`.
   - Node-deadlined debt: re-derive at the audit with available data instead of rolling.
   - **Earnings-node scan:** `python3 /workspace/invest/scripts/earnings_calendar.py --lookback 7 --days 14` (the script does not accept --back/--fwd); every NODE_MISS is at least narrow.
   - **Mechanical retro scans:** `python3 /workspace/invest/scripts/method_scan.py` — B near street low, borrowed A, >10% below A, ledger drift >1 day, 尚待/待补 headers, TRIG_HIT, A_BREACH_NO_RECHECK, STALE_ANALYSIS (>28 days), ASIA_BAND_STALE. Classify each hit. Check asymmetric updates (good news promoted, bad news only conditional) and re-derive A if found.
   - Deep value-floor breach (>10% below A or below whole street band while ≤A) without rewrite → at least narrow, write conditional A.
   - Named rewrite triggers must carry `[重写触发: 价<X]`; every TRIG_HIT is at least narrow.
   - Preview-consensus promotion: negative variable agreed in sell-side previews → promote conditional A to base at the audit.
   - After `street_band_sweep.py --apply` run `python3 /workspace/invest/scripts/sync_street_row.py --apply`; pinned lows (`street_pt_low_pinned`, TSLA GLJ $25) are preserved.
   - A-breach re-check: each A_BREACH_NO_RECHECK needs a dated analysis section within 1 trading day (rewrite or "A holds because X" + symmetric check + `[重写触发: 价<A×0.9]`).
   - Cross-ticker node ledger: upstream US nodes cited by dependent names' cards must be written into those names' analysis md within 1 trading day.
   - Price-triggered rewrites need a non-price anchor (ETF cost band, realized price, production cost).
   - **2026-12-14 additions:** `method_scan.py` now also flags SECTION_LAG (dated section newer than header), IN_A_ZONE_STALE (≤A >7 days, no dated section), STALE_DEDUPE_BASELINE (alert baseline predates `alert_eligible_since`), CARD_AB_STALE (card thesis/summary/verdict quotes old A/B). `earnings_calendar.py` reads card `named_nodes` (index changes, hearings, votes, upstream earnings) — every named node in an analysis §节点 must be mirrored there. When an exclusion list is lifted, re-check every un-excluded name for ≤B entries that were never alerted.
7. Convert each diagnosis into a generalizable lesson (Investment lesson generalize): memory, skills, poll/routine prompts. If the box lost files, `/workspace/invest/skills_mirror/RULES.md` is the on-box rules mirror; keep it in sync.

## Outputs
- `/workspace/invest/reflections/YYYY-MM-DD-weekly-self-audit.md`: coverage score, per-ticker table (ticker | class | one-line | lesson?), ≤5 process upgrades actually applied.
- Append durable lessons to `/workspace/invest/reflections/lessons.md`.
- If files changed: `bash /workspace/invest/publish_pages.sh` (no Mac sync).

## Notify
Alert the investor when there is a miss pattern, a break/weaken on a watched name, or a framework change worth knowing. If the week is clean, stay quiet unless they asked for the audit.
