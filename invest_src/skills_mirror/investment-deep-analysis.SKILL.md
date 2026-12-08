---
name: Investment deep analysis
description: >-
  Use when writing or rewriting a ticker's value-investing analysis, homepage
  latest_verdict, or when analysis is thin/multiple-only — deep business
  scenarios, street thesis, catalysts, Bayesian updates.
---
# Investment deep analysis

## Goal
Produce (or upgrade) a ticker analysis that a long-only value investor can act on: business depth + scenarios + catalysts, not FCF×average multiple and not A/B number echo on the card.

## Forbidden
- `latest_verdict` that only restates A/B/street prices or “现价仍在操作轨之上”
- Valuation that is solely trailing/forward FCF × peer multiple (especially useless for loss-makers)
- Appending news as a diary without integrating into judgment
- Treating aspirational management narratives as base case

## Required sections in `analysis/TICKER.md`
Write in Chinese, Arabic numerals for quantities. Keep a short 估值对照 (A / B / street low–high) near the top, then:

1. **业务与护城河** — what they sell, who pays, switching costs, competitive set
2. **街观点（主流 thesis）** — consensus bull/bear in one dense paragraph; cite source class (sell-side / company / independent)
3. **形态情景（未来 2–5 年）** — 2–4 morphologies with rough probabilities that sum ~100% (e.g. Tesla: robotaxi platform vs car OEM vs hybrid). State what each implies for cash flows / multiple
   - For acquisitive companies trading at a rich multiple (stock as currency), include a capital-allocation branch in the downside morphology: a large all-stock deal at peak valuation, the dilution it would cause, and whether the target is a customer/supplier (channel conflict). (2026-11-02 MRVL/LITE)
4. **战略节点与重大事件日历** — must proactively cover without waiting for the user: dilution/secondary, CEO/governance, competitor launches/PDUFA, earnings quality, M&A accounting, customer concentration, guarantee/circular financing risks, depreciation/CapEx effects on forward PE, partner-driven growth (e.g. MSFT↔OpenAI→Azure)
5. **估值思考** — scenario-weighted or asset/option framing; for cyclicals separate peak EPS from mid-cycle; for loss-makers use path-to-FCF / dilution / runway, not “no multiple → skip”
6. **买入理由（thesis）** — active reason to buy at A (and what B is for); base vs upside labeled
7. **证伪条件** — what would break the thesis

Also sync `watchlist/TICKER.json`: `thesis`, `analysis_summary`, `target_a`/`target_b`/`street_pt_*` if changed.

## `latest_verdict` (homepage card)
**2–4 short readable Chinese sentences** = current business judgment after integrating recent evidence (summary, not a dump).
- Lead with business/catalyst/risk state (OpenAI-driven Azure, dilution, competitor PDUFA, circular guarantee risk, etc.)
- Prefer conclusion + one evidence number; do **not** stack every guidance/filing print
- **No markdown** (`**`, `*`, backticks, bullets) — UI shows them literally on the card
- May end with posture (“仍等回撤再加”) **without** repeating the three card numbers
- Never “目标不变” / 「A/B 不改」/「A/B不变」/「A280/B320 不改」 in any form (user rule 2026-10-27); mention targets only when they **changed** (e.g.「操作位从145降到115」)
- **No pure price-description sentences** (user rule 2026-10-27): no 横盘、在某区间来回、早盘一度到 X、收在 X、盘中最低/最高、现价约 X、较提醒价再低 x%、离操作位还差 x%. Exception: a rare major abnormal move (e.g. 单日 ≥15–20%、闪崩、熔断、跌破增发价) where the move itself is the news — then one short clause, tied to its cause
- If no material news since last deep write: verdict still states the standing business conclusion, not a price echo
- Aim ≤180–220 Chinese characters

## Bayesian poll update (every watch cycle)
When a new item appears for a watched name:
1. Ask: does this shift probabilities on the morphology table or break a falsifier?
2. If yes: rewrite `latest_verdict` + patch the relevant analysis section; append `updates[]` with title_zh / text_zh / detail_md that explains the **judgment change**, not just the headline
3. If no: quiet log only; do **not** spam the card with a non-updating “新闻附记”
4. Substantive thesis/target change → alert; otherwise no user ping
5. **Named catalyst landed** (one listed in section 4 calendar): within 1 trading day rerun section 3 probabilities + section 5 valuation, answer each checkpoint the calendar named, and move items between confirmed / aspirational. Promotion is symmetric with demotion — confirmed guidance or signed contracts must enter base (A/B may rise); never stop at「A/B 不改」without a reason.

## Quality bar examples (cover these classes without user prompting)
- LEGN-class: secondary dilution, CEO change, year-end competitor, strong print vs multiple compression
- SNPS-class: deal accounting vs organic, Investor Day proof points
- Hyperscaler: depreciation/CapEx → forward PE optics
- NVDA/AVGO-class: customer financing / circularity risk
- MSFT-class: OpenAI partnership as Azure growth engine (base), not generic “AI CapEx”
- TSLA-class: probability-weighted robotaxi vs auto OEM

## Output checklist
- [ ] analysis md has scenarios with probabilities
- [ ] calendar/events covered without user hint
- [ ] latest_verdict is 2–4 readable Chinese sentences, no markdown `**`, zero A/B echo, no「A/B 不改」, no price-description sentence
- [ ] Arabic numerals in user-facing text
