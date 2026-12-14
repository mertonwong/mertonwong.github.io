---
name: Investment watch cycle
description: >-
  Use this when running investment watch polls: broader news+social/analyst web
  sources; Fear&Greed/VIX/indices on US runs; private-credit macro checklist;
  wide 今日总结 from logs even without thesis changes; dense Chinese verdicts; publish
  to GitHub Pages; alert only for actionable updates or price-below-target.
---
# Investment watch cycle

## Goal
Long-only watchlist monitor. Chinese-first dashboard. Alert only on actionable changes or price ≤ target.

## Paths
- Archived tickers live in `watchlist/_archive/` + `analysis/_archive/` (GLW, ALAB, ARM, ANET, APH removed by user 2026-10-27): never poll, alert on, or re-create them unless the user asks again.
- Watchlist `/workspace/invest/watchlist/*.json` — `latest_verdict` = homepage card summary (see Card copy below). See skill Investment deep analysis for deep-write template.

### Card copy · ALL tickers (homepage `latest_verdict` + card-facing updates)
Hard rule for every ticker (not only BTC):
- `latest_verdict` = **2–4 short readable Chinese sentences** of Bayesian business judgment (catalysts/risks/morphology) — a **summary**, never a raw news/guidance dump.
- **No markdown on card fields:** never `**`, `*italic*`, `#`, backticks, or bullet lists in `latest_verdict` or in `updates[]` `title_zh`/`text_zh` shown on cards — the UI prints asterisks literally (SNPS/VICR-style dumps banned).
- Prefer **conclusion first**, then one key evidence number; ban stacking every Investor Day / filing print.
- Cap roughly ≤180–220 Chinese characters when possible.
- Arabic numerals only. **Never** restate A/B/spot as the main sentence; mention targets only if they **changed**. **Never write「A/B 不改」/「A/B不变」/「目标不变」/「A280/B320 不改」 in any form** (user rule 2026-10-27).
- **No pure price-description sentences on cards (user rule 2026-10-27):** no 横盘、在某区间来回、早盘一度到 X、收在 X、盘中最高/最低、现价约 X、较提醒价再低 x%、离价值位约 x%. The card already shows price and targets. Only exception: a rare major abnormal move (单日 ≥15–20%、闪崩、熔断、跌破增发价) where the move itself is the news — one short clause tied to its cause. Price action goes to the poll log / 今日总结, not the card. Put raw tables / multi-print dumps only in `detail_md` or the poll log.

### Card copy · BTC/crypto (and similar data feeds)
- Same readable-summary rules as above.
- Cite only **settled** prints (e.g. latest full ETF flow day). If today’s Farside/ahr999 row is blank/dashes/Total 0.0, **omit it** — never write「占位」「全-」「尚未出齐约 X 小时」into the card.
- Summarize the judgment (流入/放缓/转出；贪婪/恐惧；定投区/Caution；结算后有无级联), not per-fund IBIT/FBTC tables or every source reprint.

- Daily `/workspace/invest/daily/YYYY-MM-DD.md`
- Sentiment `/workspace/invest/market/sentiment.json`
- Private-credit checklist `/workspace/invest/market/private_credit_checklist.md`
- Logs `/workspace/invest/logs/entries.jsonl` (one Chinese entry per poll with ts)
- Public dashboard (GitHub Pages): https://mertonwong.github.io/invest/ — built by `bash /workspace/invest/publish_pages.sh`. Mac sync is no longer done (retired 2026-10-27).

## 今日总结 (sparse · 便于阅读)
Rebuild from ~24h polls into a **summary**, not a poll transcript. **One merged 24h narrative (hard · user rule 2026-10-23):** never write per-poll or per-session time-slice blocks (尾盘/午后/开盘/盘中/亚盘开盘… in reverse order). Each rewrite re-synthesizes everything from the past ~24h (all markets, all polls) into one 大盘归因 told once, organized by theme/driver (e.g. AI 投入回报与融资、油价与中东、利率与 Fed、亚洲市场、加密、私募信贷), not by clock. A later poll folds its new facts into the relevant theme and drops what is superseded; it does not stack a new block on top. **Every successful poll must rewrite** `daily/YYYY-MM-DD.md` (including the lead blockquote) so the homepage highlight is the **latest poll clock**, not a stale earlier run.
1. **Lead blockquote** (phone layout · user rule 2026-10-27) = **time only, then short separate lines**. Format:
   ```
   > **10/27 18:50 PT**
   > 美股连涨两天，芯片领涨、纳指涨逾 1%
   > 海力士三季度利润大超预期，韩股周三大涨近 6%
   ```
   One fact/theme per `>` line (~1 short sentence, roughly ≤40 字), 4–7 lines. **No session-label prefix** (never「港股 A 股开盘 · HK/A OPEN、KR 盘中」or similar) and no「过去 24 小时：」prefix — the time is enough. Never pack the lead into one long「；」-joined paragraph. No “距上次 xx min / 同会话去重” ops chatter.
   - **Bullets on their own lines (hard · user rule 2026-10-27):** everywhere in `daily/`, every bullet starts its own line with `- `. **One bullet level only (user rule 2026-10-27, phone width):** never write nested / indented sub-bullets (`  - `) anywhere in `daily/`; what used to be a child bullet becomes its own top-level `- ` line. Never run several「- …」items together inside one paragraph or one line.
2. **市场情绪**
   - First `- ` line = one-sentence risk-appetite conclusion (no source jargon)
   - Following `- ` lines (same level, **not** nested) = plain-language reads of what the numbers mean (e.g.「恐惧情绪到了今年少见的程度」「芯片股反弹但油价把道指拖下来」)；crypto FG / ahr999 **only when the print moved or BTC/ETH entered a buy zone** — never a standing「仍 ≫B / 不提醒」status line
   - **Readable prose, not a data dump (hard · user rule 2026-10-23):** read the index levels and % moves yourself, then write sentences that let the user grasp the market picture at a glance — direction, magnitude in words (小跌/大跌/近月最差/创新低), what led and what lagged, and why. **Never** write strings of「指数 点位（±x.x%）」; no index point levels at all in 今日总结, and at most one or two key numbers per bullet when the number itself is the news (e.g. Brent 突破 115、恐惧贪婪 18 极度恐惧). Raw levels and % stay in sentiment.json, cards and the poll log. Applies to every block (US, Asia, crypto, private credit) and to every rewrite.
3. **大盘归因** specific event/actor bullets only (no per-ticker price spam)
4. **No 「个股重要变化」 section (hard · user rule 2026-11-23).** 今日总结 section order is only: lead → 市场情绪 → 大盘归因 → 近端日历. Never add `## 个股重要变化` or any renamed company section. Zone entries/exits, A/B or thesis/scenario-weight changes, and company events belong on that ticker's dashboard card (`latest_verdict` / `updates[]` / detail page) — the user reads those below 今日总结. If a company fact is also a market-level event not already stated in 大盘归因, keep at most one line in the single most relevant theme section (e.g. an NVDA story → the AI section); otherwise drop it. Never put company bullets inside `### 私募信贷` (that theme holds only private-credit/credit-spread/BDC-level items). This replaces the 2026-10-18 / 2026-10-28 company-section rules, including the old 「宏观部分写满写丰富」 wording (later slim format rules in this section govern length).
5. **近端日历** ≤5 days; **merge into one line** with `·` separators to save space (e.g. `9/18 日银 · 9/21 ANET… · 9/30 SNPS…`).
6. **强调纪律：** 适量加粗（每节约 2–5 处关键数字/事件）。买区须写原因，禁止只写「价格≤B」。
- **Sweep before saving (2026-10-28):** every rewrite re-reads the whole file and strips per-name price recaps that earlier polls left in (e.g.「闪迪涨约 6%、美光涨约 5%」「午盘涨约 14% 到 237」「盘中最低 76.69」) — the rule applies to old bullets too, not only the new ones.
- **No per-name price recaps in 今日总结 (hard · user rule 2026-10-28):** do not list individual stocks/assets with their moves (「闪迪 +6%、美光 +5%」「Meta 跌到 611」「BTC 回吐至 8.04 万」「茅台跌 1.8%」). Summarize the market tone in one sentence (e.g. 存储芯片领涨、中概走弱) and give the reason. A specific price/move is allowed only for a rare abnormal extreme (单日 ≥15–20%、闪崩、熔断、历史级别新高/新低、跌破增发价) or a price that is itself the news (Brent 突破 110). Small moves never get their own line.
- **No price-path narration anywhere (hard · user rule 2026-11-10):** assume the user has already looked at the K-line chart in another app before reading. In 今日总结 (every section incl. 市场情绪/大盘归因), cards and card-facing updates, do not narrate price paths or magnitudes: no 先跌后收复/盘中一度/收复大部分跌幅/尾盘回落, no index or stock % moves, no volume or 放量倍数/RVOL, no「自 X 以来最大/最差/最低收盘」. Market direction gets at most one short clause; spend the words on causes, events, data and valuation consequences. Exception only for a rare major anomaly (熔断、闪崩、单日 ≥15–20%) — one short clause tied to its cause. Volume/% stay in logs and sentiment.json for our own use. Supersedes the softer magnitude wording elsewhere in this skill (e.g.「近月最差」, writing 放量 in attribution, ≥5–8% movers as tape bullets: name the narrative, not the move).
- **No sector up/down tape (hard · user rule 2026-11-11):** the user has already read the market before opening 今日总结. Do not describe which sectors/styles/groups rose or fell (e.g. 芯片/存储/光模块领涨、非AI横盘、防御股跑赢、七巨头分化). Only a genuinely critical market judgement (e.g. "this is stock-picking rotation, not a broad bear turn") may appear — once, in one place (lead or 大盘归因), one clause, never repeated in other sections. Sector moves matter only via their cause (event/data) written in its theme section.
- **Freshness window (hard · user rule 2026-11-13):** every 今日总结 section (lead, 大盘归因, AI, rates, etc.) covers only the latest day's news; a little slack is OK, but anything older than ~2 days is dropped entirely (e.g. a past earnings print, an IPO price range announced days ago, a CEO resignation already reported). When rewriting the daily, re-check every bullet's event date and delete stale ones rather than carrying them forward. An old story returns only if there is a genuinely new development today, and then only the new development is written.
- **Crypto ETF flows + calendar placement (hard · user rule 2026-11-10):** crypto ETF flows get at most one short line on the latest settled BTC day (direction + why it matters); no weekly/YTD recaps, no ETH ETF flows. All forward-looking dates (incl. "本周其余数据" in the rates section) live only in the final 近端日历 line, never as a separate list inside a theme section.
- **One event, one telling (hard · user rule 2026-11-10, NVDA China-chips/board-probe story appeared in many sections of 11/10's 今日总结):** each distinct event or story is written in full **once**, in the single most relevant theme section (e.g. an NVDA company story → the AI section). Do **not** split one story into several overlapping bullets in that same section either — merge into one complete telling; a second bullet is only for a truly distinct event. The lead blockquote may name it in a few words only if it is a top driver of the day; every other section (利率/Fed、亚洲、加密、私募信贷、市场情绪) must not retell it — at most a short back-reference without repeating the facts, preferably nothing. A later poll that adds facts to the story edits that one place instead of adding a new mention elsewhere. Sweep for cross-section and within-section duplicates before saving (same check as the price-recap sweep).
7. **Omit quiet / no-alert filler (hard):** Do **not** write 今日总结 lines whose only content is “no change / still quiet / not alerting”. Examples to **skip entirely** (quiet log / status JSON only): 「韩杠杆仍 critical、无等级跳升」「ahr999 仍 UTC…；加密 FG…；BTC/ETH ≫B — 不提醒」「私募信贷 quiet 无变化」「出轨不提醒」「同会话去重仍≤B」。Put those in quiet poll logs or homepage status strips; 今日总结 stays action-and-change only. Empty section → omit the whole section heading.

## Session tape · 大盘归因（required）
Follow `/workspace/invest/market/session_attribution_checklist.md` on **every US cash / pre-open** poll (Asia polls: fold Asia facts into the merged 24h narrative; keep the US drivers from the last session in it, don't drop them).

Checklist axes (one line each when material): 地缘外交 · 油价/通胀路径 · 中美贸易/财金对话 · 美债与流动性 · AI 监管或产品叙事 · 产业链二阶（光缆/CPU 涨价等） · 仓位/事件前降风险（财报季 capex 周、FOMC/CPI、季末、OPEX、11/3 中期选举；配 prime book/FMS/CTA/量能证据）.

**Volume (RVOL)**: each US cash poll run `/workspace/invest/.venv/bin/python scripts/fetch_volume.py --session us`; Asia polls `--session asia` (if the .venv is missing, recreate it: `python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements-fundamentals.txt`). Output is `market/volume/latest.json` (rvol = today/20d avg, pace_rvol = time-adjusted for US intraday, flags = rvol≥2). In attribution: a flagged book name, or SPY/QQQ/SMH ≥1.5, means a high-volume move, so look for the catalyst and write 「放量」. A buy-zone alert on a flagged name should mention the volume. Never alert on volume alone.

**Coverage rules**
- Name **actor + mechanism + number** (e.g. 「特朗普愿在联大见伊朗总统」「Brent 盘中跌破 100」「10Y 收 4.95%」「关税休战拟延长」). Vague 「风险偏好回暖」 alone = miss.
- Book names moving ~**≥5–8%** on a tape narrative (META Muse、INTC、GLW/Petal 等) → write them into a **大盘归因** bullet (板块/叙事 line, e.g. 「芯片与光模块领跌」「叙事级波动（非买区）」) even if **not** in buy zone and A/B unchanged; label 情绪/产品叙事 vs 已证实货币化. A confirmed company-level event goes on that ticker's card, not into 今日总结, unless it is itself a market-level driver — then write it once in the most relevant theme section.
- Rewriting `daily/` later the same day **must keep** the US-session drivers inside the merged 24h narrative (never wiped by an Asia rewrite), but not as a separate time-sliced block (user rule 2026-10-23).
- Quiet-log 「大盘/归因」 bullets are the source of truth for the next 今日总结 rewrite — write them dense enough to promote.

## News breadth (every poll)
Cast a wider net than before. Prefer Google/WebFetch (and box browser if needed):
- Macro/politics + company + competitors
- **Analyst / sell-side chatter**: Seeking Alpha, TipRanks, Benzinga, MarketWatch, Yahoo Finance news tabs
- **Social / KOL without Twitter API**: Google News/`site:x.com` or `twitter` queries for named accounts; Nitter/xcancel mirrors when up; StockTwits symbol streams; Reddit (r/stocks, r/investing, coin subs) via web — quote only high-signal items, label as社交/分析师非证实
- Crypto: Coindesk/The Block/ETF flow dashboards + notable KOL quotes reprinted by mainstream sites

Write concrete bullets into the poll log body_zh so 今日总结 can mine them later.

## US session extras
Every US cash poll (3 per session: open+5, mid, close — user rule 2026-10-23): refresh Fear&Greed (web), VIX, SPX, NDX into sentiment.json + 今日总结情绪行.

## Macro · private credit / refinancing (required)
Follow `/workspace/invest/market/private_credit_checklist.md`.
- **每轮美股盯盘（轻扫）**：HY OAS 急扩？上市 BDC（ARCC/OBDC/FSK 等）异常大跌或折价扩大？新闻里 BDC gate / forced sale / non-accrual spike？
- **每周自检或季报窗（深扫）**：Blue Owl OCIC/OTIC 及同业季度赎回申请% vs 5% cap；BDC 非应计%/PIK%/NAV；是否被迫卖私贷兑付。
- **有实质恶化才主动提醒用户**；无变化只写 quiet log「大盘/归因」或 checklist 状态一句。
- 看板条：维护 `/workspace/invest/market/private_credit_status.json`（首页今日总结下方）；实质变化改 `severity`/`summary_zh`/`bullets`，无变化可只刷 `as_of`。
- **看板数字条**：每次美股轻扫至少刷新 `metrics.hy_oas_bp` + `display_metrics` 里的 HY OAS；深扫/季报窗同步赎回%、非应计%、PIK%（OCIC/OTIC/OBDC）。格子要让用户一眼看到 PIK / 非应计 / 公开 HY，不要只埋在 summary 里。
- 提醒阈值见 checklist 文件（赎回再抬升、被迫卖贷、HY 急扩、跨管理人信用指标跳升、银行融资/CLO 骤停等）。

## Valuation rails (required on every ticker page)
- Always maintain in parallel: **A** (value), **B** (momentum/cycle), **Street low–high** (`street_pt_low` / `street_pt_high`, optional `street_pt_avg` + `street_pt_source`).
- Detail UI shows a 估值对照 table; also keep a matching section near the top of `analysis/TICKER.md`.
- Street band is consensus sell-side 12m targets (cite source/date), not our buy points.

## Dual-track targets (A / B)
- `target_a` = 价值投资耐心买点（中周期/DCF 地板）
- `target_b` = 周期回撤 / 动量超卖 / 街共识操作买点（通常 ≥ A）
- 若无需双轨：只写 `target_buy`（或 A=B），首页显示单一目标价
- 有分歧：首页显示 `A~B`；现价≤B 目标框**描绿边**；现价≤A **整框绿底**
- `target_buy` 保持与 API 兼容：双轨时 = B（先触发的操作轨）；单轨时 = 唯一目标
- Dashboard `resolve_targets()` 负责归一化

## Session scope (hard)
- **Asia poll:** alert buy-zone **only** for HK / KR / A-share names in the book. Never user-ping US-only tickers (PDD, US ADRs without HK line, etc.) or BTC on Asia runs — those belong to US cash / pre-open / crypto routines. US flat closes may appear in quiet log or one 今日总结 line, not as an Asia buy alert.
- **US poll:** US + dual-listed as needed; may mention Asia only if material overnight catalyst.
- **Crypto (user rule 2026-10-23):** no standalone crypto routine; BTC/ETH checks piggyback on every US and Asia stock poll (weekdays only). BTC/ETH alerts are allowed on Asia runs as this exception.
- **Card quotes + 今日涨跌 % (user rule 2026-10-28):** refresh prices with `python3 /workspace/invest/scripts/fetch_quotes.py --session us|asia|crypto` (US polls `--session us`, Asia polls `--session asia`, crypto piggyback `--session crypto`; HYPE routine `--tickers HYPE`). It writes `last_price`, `last_price_at`, `price_source` and the source-reported `day_change_pct` / `day_change_basis` (`day` = vs prior close; `24h` for crypto) / `day_change_price` / `previous_close`. Sources: US = Yahoo chart meta `range=1d&interval=5m` price vs `meta.previousClose`; HK/A = gtimg change-% field; KR = Yahoo `meta.previousClose`; BTC = CoinGecko 24h; HYPE = Hyperliquid prevDayPx (24h). Never compute the % from our own stored closes or `chartPreviousClose` with `range=2d`. If you hand-edit `last_price` from another print, also set `day_change_pct` + `day_change_price` to that same print (with the source's own %), otherwise the card hides the % (it only shows while `day_change_price == last_price`).
- **Daily-cadence tickers** (`update_cadence: "daily"` in watchlist JSON, currently HYPE): skipped by US / Asia / crypto polls — no price refresh, no alerts, no card edits. Only the dedicated daily HYPE routine updates them (price + `scripts/fetch_hype_metrics.py` → `market/crypto_metrics/HYPE.json`, news, buy-zone alert).

## Alert discipline
- Alert on actionable thesis/target changes, or price ≤ **B**（双轨）/ ≤ `target_buy`（单轨）.
- If price newly crosses **A** (value floor) while already ≤ B, send a distinct「价值区」alert (still respect de-dupe).
- **Onboard exception:** if newly added already ≤ B (or single target), send **one** immediate price alert.
- **Low-frequency cadence (user rule 2026-10-23):** US polls run 3×/session (09:35 / 12:45 / 16:05 ET); Asia polls 2×/day per user rule 2026-10-28 (09:35 HK/A open incl. KR intraday, 16:15 close, Asia/Shanghai). Each run covers the whole window since the previous run (several hours of prices, intraday high/low, news) — never assume “last hour”. Close runs write the full close attribution.
- **Same-session de-dupe:** within the same trading session (whole day, any market), do not re-alert the same ticker only for “still ≤ B/A” unless price worsened by about ≥2% from the last alerted print, or there is a new substantive catalyst/thesis change.
- Optionally persist `last_alerted_at` and `last_alert_price` on the watchlist JSON.
- **Factor-day re-alert cap (2026-10-19 audit; 10/16 had 5 alert wakes in one US session on the same AI-funding sell-off):** per ticker, at most **2** “deepen ≥2%” re-alerts per session. After that, only re-alert if price is ≥5% below the last alerted print, newly crosses **A**, or there is company-specific news; otherwise fold the deepening into the 今日总结 factor line.
- **Factor-shock framing:** when ≥5 book names enter or deepen in buy zones in the same week on one common driver (rates, AI-funding/credit, sector de-rating), write one factor note in 今日总结 instead of repeating「非公司利空，A/B 不改」per card, and for each exposed name state the **second-order demand channel** (e.g. share of orders from credit-funded neoclouds / AI labs) and which checkpoint would change B. 「非公司利空」 is not a reason by itself when the shock hits the customers who fund the demand.
- **Cross-routine de-dupe:** if the pre-open brief and a US/Asia poll (or any two routines) cover the same window, only one alert per factor/ticker; the later routine reads `last_alerted_at` and folds the rest into 今日总结 (10/22: pre-open and US poll both alerted the same 8-name factor at 08:05 PT).
- **Deep value-floor breach = node:** when price first sits >10% below **A**, treat it like a named node — within 1 trading day rewrite `analysis/TICKER.md` §5 with the angle the market/sell side is pricing (e.g. depreciation flattening EPS) and a conditional A, and move `last_analysis_at`; a card line「A/B 不改」alone does not count.
- Macro private-credit deterioration: alert per checklist thresholds (not every poll).

## AI bubble monitor (weekly)
Third-party board https://crystal-xiaoxiao.github.io/ai-bubble-monitor/ (`data/latest.json`).
- Status JSON: `/workspace/invest/market/ai_bubble_status.json` — rendered on homepage **below** private-credit strip.
- Weekly routine pulls after global Monday ends (Tue ~5:03 PT). Cross-validate before surfacing; only alert on material new signals.
- Cache raw pull under `/workspace/invest/market/ai_bubble/source_latest.json`.


## KR retail leverage (daily)
Third-party https://kimpremium.com/ (`GET /api/v1/summary`; docs `/api/agent.md`).
- Beijing updates ~09:40 / **14:16 (fullest, T+2 credit)** / ~21:30. Poll after 14:20 BJ preferred.
- Our routine: weekdays **08:03 PT** (after BJ evening refresh). Checklist: `market/kimpremium_checklist.md`.
- Status JSON: `market/kimpremium_status.json` — homepage **below** AI bubble strip; title links to kimpremium.com.
- Thresholds (theirs): thermo >40 warn, >45 critical. Cross-check vs KOSPI/Hynix; alert only on level jump / forced-liq percentile spike / material combo with KR book; else quiet + refresh timestamps — **do not** paste「仍 critical / 无跳升」into 今日总结.
- Cache raw under `market/kimpremium/summary.json`. Label third-party; do not treat as our measurement.


## Peak-cycle B pre-alert (method)
For AI/optical/memory **peak-cycle** names (and quality compounders where A≈B):
- Set operational **B** from mid-cycle EPS/FCF compression and/or haircut street-low **before** the first buy-zone alert fires.
- Do **not** alert on a generous near-peak provisional B, then cut B days later in a deep-dive (APH $80→$68, SNDK ~$1600→$1000, GLW $150→$130 pattern).
- If an independent deep-dive is still pending, either (a) hold the ticker as watch-only without a trigger, or (b) set a deliberately conservative provisional B and label it provisional in notes.

## Street band maintenance
- `street_pt_low`–`high` = consensus 12m band **plus** notable **outlier** PTs when they print (cite firm/date) — **both sides**:
  - **Bearish:** Sell/Underweight → sync `street_pt_low` same day (e.g. NFLX Wells UW PT$57).
  - **Bullish aspirational re-rate:** Large Buy upgrades that capitalize unconfirmed AI/usage monetization → sync `street_pt_high` same day **and** log on the card, while keeping that narrative **aspirational / call option** until guidance/contracts (e.g. SNPS HSBC Buy PT$700 on agentic/IP royalty before Investor Day). Rejecting it as base case is not a reason to leave the street band stale.
- Do not leave the card showing only the soft consensus band when a named-firm outlier has printed.
- **Active detection (2026-10-05, NBIS Redburn Sell $84 sat unsynced 2 weeks):** do not rely on stumbling onto rating news in a poll. **Pre-open brief (daily) and weekly self-audit** run `python3 /workspace/invest/scripts/street_band_sweep.py` (stockanalysis S&P consensus + TipRanks latest actions for every US ticker; ~5s). Any `LOW_OUTLIER_MISSING` / `HIGH_OUTLIER_MISSING` / recent Sell·initiation → same-day `street_pt_*` + `street_pt_source` + card `updates[]` (label the thesis confirmed/aspirational/unverified). Drift-only flags may use `--apply`. HK/KR/A names: manual check in weekly audit.
- Value track A must come from our own work (mid-cycle earnings, runway, dilution), never by borrowing another firm's PT as the anchor.
- **LOW_STALE vs Sell outlier:** if our `street_pt_low` is a named Sell/UW below S&P consensus low, do **not** `--apply` the consensus low (that would erase the outlier). Keep the Sell PT and note it in `street_pt_source` (VRT GLJ Sell $188 vs consensus low $236, 2026-10-12).
- **HIGH currency/ADR false positives:** when `HIGH_OUTLIER_MISSING` jumps far above named USD broker highs on dual-listed names (TSM ADR vs TW local), verify the S&P high is not a local-currency target mixed into USD before adopting; if unverified, keep prior high and log (TSM S&P $1000 rejected 2026-10-12).
- **Source-quality gate (2026-10-19, JLPascual):** only regulated brokers or established independent research with a 12-month PT may move `street_pt_low`/`high`. Unregulated sole-trader / LLM-drafted shops, or ratings that publish a “fair value today” rather than a 12m target, are logged in `updates[]`/`street_pt_source` as unverified but do **not** move the band (JLPascual TSM $262 / ASML $749 reverted to consensus low 440 / 868.56). `street_band_sweep.py` tags these `[LOWQ: …]`.
- **Method debt from weekly audit:** if a prior audit flagged 「A 借用他人 PT」or similar method gap, close it within **one weekly cycle** (re-derive A from own work) or re-flag `narrow` — do not leave the debt silent as holds.

- **Raw street-low B on peak-cycle names is not a haircut:** B equal to the consensus street low (COHR 280, LITE 820, VRT 236 found 2026-10-19) breaks the peak-cycle rule. Do not cut B mid-selloff; re-derive B with mid-cycle compression / haircut street low at the next earnings node and record why.

## Sync
After any file write: run `bash /workspace/invest/publish_pages.sh` (builds the static dashboard and pushes it to https://mertonwong.github.io/invest/; prints `no changes` and exits 0 when nothing changed; nonzero exit = publish failed, mention it in the result). Mac sync is no longer done — do not run sync_to_mac.sh or CopyFromBox. No notify for publish alone. The site is public: never put anything in watchlist/analysis/daily/market files that the dashboard should not show.

## Thesis discipline (always)
- `thesis` / analysis Thesis = **active reason to buy** (street-style), never post-hoc “why it’s OK we already watch this.”
- Separate **base case** vs **optional upside**. Management teasers (e.g. agentic usage pricing) stay aspirational until in guidance/contracts; mark confirmed / aspirational / unverified.
- Analysis depth: not FCF × average multiple alone; include 2–5y morphology probabilities and proactive coverage of dilution/CEO/competitors/deal accounting/circular financing/depreciation optics/partner-driven growth. Thin stubs → run Investment deep analysis.
- On user pushback that is valid: fix the ticker **and** run Investment lesson generalize (memory + skills + poll/routine prompts).


## Bayesian card updates (every poll)
Do **not** diary-append headlines onto the card.
1. Material item → update morphology/falsifier odds in `analysis/TICKER.md`, rewrite `latest_verdict` as the new integrated conclusion, `updates[]` explains the **judgment shift**.
2. Immaterial → quiet log only; leave standing business verdict (still must not be an A/B echo).
3. Deep analysis template: skill **Investment deep analysis** (scenarios, street thesis, proactive event coverage, non-multiple-only valuation).
4. **Named-node re-underwrite (symmetric Bayes, 2026-10-05 SNPS/MU):** when a catalyst already named in `analysis/TICKER.md` lands (earnings, Investor Day, PDUFA, deliveries, contract award), within **1 trading day** rerun scenario probabilities + valuation and **answer each checkpoint the analysis listed** (e.g. MU「SCA 覆盖率」). What moved to **confirmed** (guidance, signed contracts) gets promoted into base — A/B may go **up**, not only down; what stays aspirational remains a call option. 「A/B 不改」 is allowed only with a stated reason (e.g. peak-cycle B discipline), and only in the analysis / poll log — never on the card. Raising A/B to just below spot is not a buy signal by itself; keep new B ≥ ~5–10% below spot unless the deep work says otherwise.

5. **Node ledger (2026-10-19, TSM Q3 10/15 only got a card-verdict rewrite):** the pre-open brief checks every catalyst named in `analysis/*.md` that landed in the last ~24h — including US-listed ADRs that report during Asia hours (TSM, ASML) — and either re-underwrites it (scenario weights + valuation + checkpoint answers written into `analysis/TICKER.md`, `last_analysis_at` bumped) or confirms it was already done. A rewritten `latest_verdict` alone does not count as re-underwriting.
6. **Negative confirmed data moves A the same day (2026-11-02 audit, INTC):** symmetric Bayes cuts both ways. When a node confirms negative fundamentals (gross-margin guide cut, FCF-negative guidance for the next year, completed dilution, demand pushout), re-derive **A** in that same re-underwrite. Parking it as「有条件 A 待触发」 while promoting the good news into base is asymmetric and is not allowed; a conditional A is only for things that are still unknown.
7. **Call checkpoints must be closed (2026-11-02 audit, AMZN):** if a re-underwrite is written before the call ("电话会尚待补检查点"), the next poll after the call must fill each checkpoint in `analysis/TICKER.md` and fix the header; `scripts/method_scan.py` flags headers still saying 尚待/待补.
8. **M&A pairs (2026-11-02 audit, MRVL/LITE):** a credible report that a watched name is in talks to buy or be bought is itself a named node for **both** sides the same day (scenario for dilution / channel conflict on the acquirer, deal-break value on the target). Once a definitive stock deal is signed, express the target's B as min(standalone B, exchange ratio × acquirer B) and treat acquirer + target as **one alert unit per session** (one deepen re-alert covers both).

9. **Mechanical earnings calendar (2026-11-09 audit, CRCL/QCOM):** a node written as「约 2026-11」 has no date, so no poll treats it as due — CRCL Q3 (11/4) was never re-underwritten and QCOM FY Q4 (11/4) only got card lines. Every pre-open brief and every US close run must run `python3 /workspace/invest/scripts/earnings_calendar.py` (Nasdaq calendar for US watchlist names; writes `market/earnings_calendar.json`). Each `NODE_MISS` line is a same-day re-underwrite of `analysis/TICKER.md` (symmetric Bayes per rules 4–6, header + `last_analysis_at` bumped), not a card edit; `UPCOMING` names go into the 近端日历 with the exact date. When writing §4 of an analysis, put the exact report date once announced. HK/KR/A-share/crypto nodes stay manual. Also strip one-off items (token presales, asset sales, litigation gains) before judging a beat — CRCL's adj. EBITDA +85% was mostly a $182M ARC presale.

10. **Rewrite-trigger tags (2026-11-16 audit):** when an analysis states a price-based rewrite condition, tag it `[重写触发: 价<X]` at file end; run `python3 /workspace/invest/scripts/method_scan.py` in the pre-open brief and each Asia/US close run — a `TRIG_HIT` means rewrite `analysis/TICKER.md` that trading day (weekend crypto hits roll to the Asia open run), not just alert. Also: `street_band_sweep.py --apply` overwrites named outliers (GLJ on TSLA) — re-set them, then `sync_street_row.py --apply` to refresh analysis tables.
11. **A-breach re-check (2026-11-23 audit):** after every alert below A, run `method_scan.py`; an `A_BREACH_NO_RECHECK` hit means write a dated A re-check in `analysis/TICKER.md` (rewrite or "A holds because X" + symmetric check + `[重写触发: 价<A×0.9]` tag) within 1 trading day. Card-only verdict edits do not count. Cross-ticker: when a card verdict cites an upstream US node (NVDA/BIS), update the dependent name's md too. `street_pt_low_pinned: true` on a card protects a named outlier low from `street_band_sweep --apply`.
12. **Routine prompt change needed (not applied — no routine-edit permission in the audit run):** add items 10–11 (TRIG_HIT and A_BREACH_NO_RECHECK scan + same-day md re-check) to the 美股时段盯盘 / 开盘前情报扫一遍 / 亚盘盯盘 routine prompts; until then this skill is the carrier.
13. **Ledger + eligibility hygiene (2026-12-14 audit):**
   - **Dedupe baseline reset:** when a name becomes alert-eligible (exclusion list lifted, new watch, short→long), set `alert_eligible_since` on the card; any `last_alert_price` older than that is NOT a dedupe baseline — the first poll with price ≤B sends an entry alert (PDD 12/10 87.46 ≤B88 was suppressed by a 10/28 pre-exclusion alert price, caught only 12/14). `method_scan.py` flags `STALE_DEDUPE_BASELINE`.
   - **Named non-earnings nodes are machine-read:** index reconstitutions, hearings, regulatory votes, upstream earnings go into the card as `named_nodes: [{"date","label"}]`; `earnings_calendar.py` prints them as UPCOMING / NODE_MISS (MSTR Nasdaq-100 12/11 was in §10 but nobody wrote it up). US names also fall back to `next_earnings_date` when the Nasdaq API misses a report.
   - **Every appended dated section moves the header + `last_analysis_at` in the same edit** (NVDA/NBIS/SPCX 12/14 pre-open, TSLA 12/8 left the header behind); `method_scan.py` flags `SECTION_LAG`. When A/B change, also rewrite card `thesis` and `analysis_summary` (PDD still said A82/B92 a month after 79/88; AVGO summary stuck at 11/9) — `CARD_AB_STALE`.
   - **Re-breach without alert:** if price sits ≤A for >7 days with no dated section (dedupe suppressed the alert, so A_BREACH never fired — CRCL 12/11), write "A holds because X" with the latest non-price anchor; `method_scan.py` flags `IN_A_ZONE_STALE`.

## Deep-dive notes (user discussions)
When the user deep-dives a ticker (valuation, moat, thesis debate) and asks to save:
1. Rewrite/append **reference-tone** sections into `/workspace/invest/analysis/TICKER.md` (not chat voice).
2. Append a watchlist `updates[]` entry with:
   - `ts` (PT ISO)
   - `title_zh` short title
   - `text_zh` one-line summary for the list
   - `detail_md` full markdown shown when the log row is expanded on the ticker page
3. Do **not** also maintain a duplicate `## 更新日志` table in the analysis md (UI reads JSON updates only; server strips that section if present).
4. Publish after write: `bash /workspace/invest/publish_pages.sh`.
