# SNDK (Sandisk Corp) — Independent VALUE-Leaning Valuation
**As of:** 2026-09-14 PT | **Spot:** ~$1,571 (intraday ~$1,567–1,573; prior close context ~$1,633 on 9/11)  
**Prior watchlist target_buy:** $1,600 (street-low style) — **superseded below by independent mid-cycle VALUE work**  
**Author stance:** VALUE / through-cycle; peak NAND EPS & 80% GM **must be haircut**. Street/company long-term model used only as **INPUT**, not as fair value.

---

## Sources (primary)
| Item | Source |
|------|--------|
| FY26 / Q4 FY26 results, BS, FCF, segments, Q1 FY27 guide | Sandisk IR PR 2026-08-05: https://investor.sandisk.com/news-releases/news-release-details/sandisk-reports-fiscal-fourth-quarter-2026-financial-results and PDF https://investor.sandisk.com/node/8136/pdf |
| Q3 FY26 segment / end-market definitions | SEC 10-Q period ended 2026-04-03: https://www.sec.gov/Archives/edgar/data/2023554/000162828026029401/sndk-20260403.htm |
| Investor Day FY28–30 model (80% nGAAP GM, ~50% adj FCF margin) | https://investor.sandisk.com/news-releases/news-release-details/sandisk-details-growth-strategy-and-long-term-financial-model (2026-08-13) |
| Enterprise SSD vendor revenue / ranking | TrendForce 2026-09-01: https://www.trendforce.com/presscenter/news/20260901-13210.html ; also 2026-06-11, 2026-03-13, 2025-09-08 TrendForce releases |
| NAND pricing / CapEx discipline | TrendForce 2026-07-03: https://www.trendforce.com/presscenter/news/20260703-13134.html ; Industry Analysis 3Q26 abstract |
| Flash Ventures / BiCS / captive supply | Sandisk 10-K summary coverage e.g. https://www.stocktitan.net/sec-filings/SNDK/10-k-sandisk-corp-files-annual-report-ee549b125118.html ; WDC spin info statement; Blocks & Files 2026-08-28 |
| NBM $93.9B floor | Company Q4 commentary / Pulse2 summary of filings: https://pulse2.com/sandisk-10-nbm-agreements-signed-with-eight-customers-represent-93-9-billion-in-minimum-expected-revenue-at-floor-pricing/ |
| 10Y yield (rf) | FRED DGS10 2026-09-10 = 4.95%: https://fred.stlouisfed.org ; CNBC 2026-09-10 |
| Spot / tape 9/14 | Exa/market tape ~$1,572.62; Yahoo intraday ~$1,567.76 |
| 9/14 AI risk-off narrative | 24/7 Wall St 2026-09-14; NBC; NYT Amodei 2026-09-12; DeepSeek API docs 2026-09-10 |
| Street EPS (INPUT only) | TwelveData / Barchart / StockAnalysis: FY27 ~$208–214, FY28 ~$252–265 |

*Local copy of Q4 PR PDF text extracted to* `/workspace/invest/analysis/sndk_q4fy26.txt`.

---

## A) Business & industry

### What Sandisk sells today
Sandisk is a **merchant NAND + flash systems** company (spun from Western Digital on **2025-02-21**). It does **not** report separate GAAP operating segments; it discloses **three end markets** (10-Q / earnings):

| End market | What it is | FY26 rev | FY26 mix | Q4 FY26 | Q4 mix |
|------------|------------|----------|----------|---------|-------|
| **Datacenter** | Primarily **enterprise SSDs** for public/private cloud & enterprise (AI inference / KV-cache / RAG narratives) | **$5,153M** | **25.4%** | **$2,977M** | **33.2%** |
| **Edge** | OEM/channel: **PC, mobile, gaming, auto, VR, industrial** flash | **$12,160M** | **60.1%** | **$5,432M** | **60.6%** |
| **Consumer** | Retail SSD/cards/branded end-user | **$2,935M** | **14.5%** | **$556M** | **6.2%** |
| **Total** | | **$20,248M** | 100% | **$8,965M** | 100% |

**Wafer layer:** 100% of flash wafers from **Flash Ventures (JV with Kioxia)** — Sandisk ~49.9% ownership; entitled to ~**50% of FV output** at cost+; Kioxia operates fabs. This is **captive JV supply**, not a pure foundry, and not a full IDM balance sheet (PPE,net only **$674M** at 2026-07-03).

**Product tech:** BiCS 3D NAND (shared with Kioxia), TLC-heavy enterprise SSD ramp in FY26, **QLC “Stargate”** enterprise SSD revenue starting Q4 FY26 per earnings call; portfolio TLC/QLC mix ~**2/3 TLC, 1/3 QLC** company-wide (call). Controller/firmware & SSD system stack sit above the wafer JV.

### NAND cycle position (Sep 2026)
- **Pricing:** Still historically elevated; TrendForce (2026-07-03) projected **NAND contract +10–15% QoQ in 3Q26**, but **moderating** vs prior quarters as consumer affordability hits a wall.
- **Demand split:** Enterprise/AI SSD strong; consumer/retail wafer demand weak — **structural divergence**.
- **Supply / CapEx:** Industry still describes **disciplined CapEx**, bit growth via layer migration & QLC rather than unlimited wafer starts; Kioxia/Sandisk discussing large Japan capacity plan (¥-scale / multi-year, output weighted to late decade) contingent on policy support — i.e. **not an immediate 2026 bit flood**.
- **Implication:** Late-/mid-upcycle optically; **peak margins (Q4 GM 84.6%) are not mid-cycle**.

### What the market is selling TODAY (2026-09-14) — relevance to SNDK
1. **Amodei / Altman “pace the frontier”** safety rhetoric → risk-off on AI capex duration (tape: memory complex sold hard; SNDK/MU ~−6% narratives).
2. **DeepSeek V4.1-Flash efficiency** claims: **1/4 HBM** and **1/8 SSD** for **KV-cache** vs prior gen (DeepSeek docs) → market extrapolates lower memory *intensity* per inference token.
3. **Relevance to SNDK:** Second-order. SNDK is **NAND/eSSD**, not HBM leader. Efficiency hits **KV-cache / inference storage content** narratives that helped eSSD ASP/bit stories; does **not** by itself invalidate NBM volume floors or Edge/PC content — but it **raises terminal growth / duration risk** on peak multiples. Theme-level de-rating, not company-specific accounting news.

---

## B) USER’S KEY QUESTION — AIDC / AI edge vs Samsung & SK hynix

> *“SNDK core is consumer; AIDC SSD is NOT its strength — SK Hynix & Samsung dominate. What IS SNDK’s core edge in the AI wave? Is the only advantage cheaper stock?”*

### Honest answer (quantified)

**1) Not primarily a consumer company (anymore).**  
FY26: **Consumer 14.5%**; **Edge 60.1%**; **Datacenter 25.4%**. Q4 Datacenter already **33%**. The old “retail card brand” mental model is **outdated** — but Edge (client OEM) is still the **largest** pool, not hyperscaler eSSD.

**2) On enterprise / AIDC SSD share: the user’s premise is largely correct.**  
TrendForce top-5 enterprise SSD revenue **2Q26** (calendar; aligns with Sandisk Datacenter ~$2.98B):

| Vendor | 2Q26 eSSD rev | ≈ share of top-5 ($37.59B) |
|--------|---------------|------------------------------|
| Samsung | ~$14.35B | **~38%** |
| SK hynix Group (incl. Solidigm) | >$8.63B | **~23%** |
| Micron | ~$6.98B | **~19%** |
| Kioxia | ~$4.64B | **~12%** |
| **SanDisk** | **~$2.98B** | **~8%** |

SanDisk ≈ **#5**, roughly **13% of Samsung+SK combined**. Historical path: ~$213M (2Q25) → $440M (4Q25) → ~$1.47B (1Q26) → ~$2.98B (2Q26) — **fast share gain from a tiny base**, not leadership.

**3) So what IS the AI-wave edge if not eSSD dominance?**

| Edge | Evidence | Moat quality |
|------|----------|--------------|
| **Diversified NAND franchise** | Edge 60% + rising DC + brand consumer | Cycle ballast; not AI exclusivity |
| **Flash Ventures / BiCS cost+ wafers** | 49.9% JV, ~50% output, shared process with Kioxia; asset-light PPE | Hard to replicate; **shared** with Kioxia (who also sells eSSD) |
| **SSD system / controller / firmware + QLC Stargate** | TLC eSSD qualifications broad; QLC ramp | Necessary to play AIDC; **not unique vs Samsung/Solidigm** |
| **NBM long-term contracts** | **10 NBMs / 8 customers; $93.9B minimum** at floor pricing; RPO ~$59.8B at FYE | Real **earnings-duration** tool; reduces (does not eliminate) cycle |
| **HBF / memory hierarchy IP** | HBF R&D alliance mentions (TrendForce/press) | Option value; not in current P&L |
| **Capital return / net cash** | Debt repaid; cash $4.76B; +$14B buyback auth (remaining auth $15.5B) | Financial, not product, edge |

**4) Is the only advantage “cheaper stock”?**  
**No — but also: it is not the AI eSSD share leader.**  
Core differentiated stack = **(i) JV wafer economics + BiCS roadmap with Kioxia, (ii) broad Edge franchise & brand, (iii) NBM contract architecture, (iv) catching-up eSSD/QLC portfolio**.  
Versus Hynix/Samsung on **AIDC SSD specifically**, Sandisk is a **fast follower / #5**, not the structural winner. Any “AI pure-play” premium that prices SNDK like a top-2 eSSD vendor is **not supported by share data**.

---

## C) Latest fundamentals (FY ended 2026-07-03)

### Reported
| Metric | Q4 FY26 | FY26 | Source |
|--------|---------|------|--------|
| Revenue | **$8,965M** (+51% QoQ) | **$20,248M** (+175% YoY) | IR 8/5/26 |
| Gross margin (GAAP ≈ nGAAP) | **84.6%** | **71.5% / 71.6%** | IR |
| GAAP EPS | **$43.97** | **$73.76** | IR |
| Non-GAAP EPS | **$39.25** | **$70.88** | IR |
| Diluted shares | **157M** (Q4) | **155M** (FY) | IR |
| CFO | **$7,126M** | **$11,671M** | IR |
| FCF (CFO − net PPE) | **$7,083M** | **$11,494M** | IR |
| **Adjusted FCF** (FCF + FV activity − NBM prepay/deposit) | **$5,035M** | **$8,743M** | IR |
| Cash & equiv. | | **$4,762M** | BS 7/3/26 |
| Marketable equity securities | | **$1,777M** | BS |
| Long-term debt | | **$0** (was $1,829M YoY) | BS |
| Shares outstanding | | **149M** | BS |
| Shareholders’ equity | | **$15,736M** → BVPS ≈ **$105.6** | BS |

**Net cash (conservative):** cash − debt = **$4.76B** (~$31/sh on 155M). Incl. marketable equity → ~$6.54B (MTM; not treated as operating FCF).

### Company guide (INPUT, not FV)
- **Q1 FY27:** Rev **$10.3–10.8B**; nGAAP GM **83–85%**; nGAAP EPS **$44–46**; diluted shares **~155M**.  
  https://investor.sandisk.com/news-releases/news-release-details/sandisk-reports-fiscal-fourth-quarter-2026-financial-results

### Street (INPUT only — label clearly)
- FY27 EPS consensus roughly **$208–214**; FY28 **~$252–265** (TwelveData / Barchart / StockAnalysis aggregators).  
- Investor Day: FY28–30 **~80% nGAAP GM**, **~75% nGAAP OM**, **~50% adj FCF margin**, mid/high-teens rev growth (company PR 8/13/26).  
→ These imply **supercycle permanence**. VALUE work below **does not adopt them as fair value**.

---

## D) Independent valuation (arithmetic shown)

### Setup
| Parameter | Value | Notes |
|-----------|-------|-------|
| Spot | **$1,571** | 9/14 PT tape |
| Diluted shares | **155M** | Q1 FY27 guide |
| Net cash | **$4.76B** | cash − debt |
| Mkt cap / EV | **~$243.5B / ~$238.7B** | 1571 × 155M |
| rf | **4.9%** | 10Y ~4.95% on 2026-09-10 (FRED) |
| ERP | **5.0%** | assumption |
| β | **1.35** | **assumption** (cyclical memory; no stable 5Y β post-spin) |
| Ke | 4.9% + 1.35×5.0% = **11.65%** → use **12.0%** base/bear; **11.5%** bull |
| g terminal | **2.0–3.0%** | |
| FCF definition | **Adj FCF path** (ex-NBM timing), $B | Peak FY26 Adj FCF = **$8.74B**; Q4 alone $5.04B = **not mid-cycle** |

### Philosophy (VALUE)
- Capitalizing **peak** GM/EPS (Q4 84.6% GM; Street FY27 EPS ~$214) at mid-cycle multiples **overstates** IV.  
- Historical NAND mid-cycle FCF was far below today’s run-rate; AI + NBM argue for an **elevated** mid-cycle — we use **~$10.5B** mid Adj FCF (haircut vs Street/ID $25–40B-type outcomes), **not** 2019 trough ~$2–3B and **not** peak annualized ~$20B+.

### 1) FCFE-style DCF (explicit Adj FCF path → terminal)

**Bear** (Ke 13%, g 2%): FCF = **10 → 7 → 5 → 5.5 → 6**  
- TV = 6×1.02/(0.13−0.02) = **$55.6B**  
- PV expl. = Σ CFₜ/(1.13)^t = **~$22.0B**; PV TV = 55.6/1.13⁵ = **~$30.2B**  
- Equity = 22.0+30.2+4.76 = **$57.0B** → **IV ≈ $383 /sh** *(table below uses full NPV; $383)*

**Base** (Ke 12%, g 2.5%): FCF = **16 → 13 → 11 → 10.5 → 10.5**  
- TV = 10.5×1.025/(0.12−0.025) = **$113.3B**  
- PV expl. ≈ **$46.1B**; PV TV ≈ **$64.3B**  
- Equity ≈ **$114.2B** → **IV ≈ $736 /sh**

**Bull** (Ke 11.5%, g 3%): FCF = **22 → 24 → 22 → 20 → 18** (still below ID $30–40B prints)  
- TV = 18×1.03/(0.115−0.03) = **$218.1B**  
- Equity ≈ **$209.6B** → **IV ≈ $1,352 /sh**

| Case | Explicit Adj FCF ($B) | Ke | g | IV / sh |
|------|----------------------|----|---|---------|
| Bear | 10 / 7 / 5 / 5.5 / 6 | 13% | 2.0% | **~$383** |
| Base | 16 / 13 / 11 / 10.5 / 10.5 | 12% | 2.5% | **~$736** |
| Bull | 22 / 24 / 22 / 20 / 18 | 11.5% | 3.0% | **~$1,352** |
| Prob-wt 25/50/25 | | | | **~$802** |

### Exit-multiple cross-check (mid-cycle FCF × P/FCF + net cash)
| | Mid FCF | Multiple | IV / sh |
|--|---------|----------|---------|
| Bear exit | $6.0B | 9× | **~$379** |
| Base exit | $10.5B | 11× | **~$776** |
| Bull exit | $16.0B | 13× | **~$1,373** |

### 2) Normalized mid-cycle earnings
Illustrative elevated mid-cycle P&L (**assumption bridge**, not company guide):  
Rev **$28B** × GM **50%** − OpEx **$2.2B** → EBIT **$11.8B** → after 15% tax NI **~$10.0B** → EPS **~$65** (155M).  
- Mid EPS × **8 / 10 / 12** = **~$518 / $647 / $777**.  
Aligns with base DCF / exit band.

Peak haircut: FY26 Adj FCF $8.74B is **already below** Q4 run-rate; Street/ID FCF $28–30B haircut **55–60%** → mid **~$12B** @ 11× → IV **~$880–925** (sensitivity, still ≪ spot).

### 3) Multiples at spot (for context)
| Multiple | Level | Comment |
|----------|-------|---------|
| P / FY26 Adj FCF | **27.9×** ($243.5B / $8.74B) | Peak-year FCF still rich |
| P / elevated mid FCF $10.5B | **~23×** | Not cheap on through-cycle |
| P / FY26 nGAAP EPS $70.88 | **~22×** | |
| Spot / Street FY27 EPS ~$214 (**INPUT**) | **~7.3×** | Looks “cheap” **only if** peak EPS durable — **VALUE rejects that as FV** |
| EV / FY26 nGAAP op. income ~$12.7B | **~19×** | No clean public EBITDA bridge without inventing D&A — not forced |

### 4) Book / replacement (optional)
- BVPS ≈ **$105.6** (equity $15.7B / 149M) — largely goodwill/JV economics; **not** binding for IV.  
- Replacement: industry NAND fabs cost tens of $B; Sandisk’s claim is **~½ of FV output** via JV, not owned cleanrooms — book PPE understates strategic capacity claim but **does not** justify $240B equity on replacement-cost alone.

### Blend & recommendation
- Blend: **50% base DCF + 30% base exit + 20% bear DCF** ≈ **$677 /sh**.  
- Spot **$1,571** ≈ **~2.3×** blend → **large negative MoS** on VALUE basis.  
- Bull DCF **$1,352** still **below** spot — market prices **something richer than our bull** (near full ID / Street EPS durability).

**VALUE-lean patient target_buy: `$600`**  
(≈ **~20–25% MoS** to base DCF ~$736 / blend ~$677; entry band **$500–$700**).  

| | Prior watchlist | This independent VALUE |
|--|-----------------|------------------------|
| target_buy | $1,600 | **`$600`** |
| MoS vs spot $1,571 | ~0% | **target implies wait for ~−62% from spot** |
| Stance | Street-low / tape | Through-cycle; peak haircut |

**Sensitivity (not VALUE base case):** If one *adopts* Street FY27 EPS ~$214 as “normalized” and applies a cycle-discount **6–8×**, illustrative **$1,284–$1,712** — that is **momentum/Street capitalization**, disclosed for contrast, **not** our FV.

---

## E) Risks & catalysts

### Risks
- **Margin mean-reversion:** 80–85% GM unsustainable if NAND supply responds or AI storage intensity falls (DeepSeek-type efficiency).  
- **Share / competitive:** Samsung + SK/Solidigm still dominate eSSD; Micron/Kioxia also scaling — SNDK remains #5.  
- **Kioxia / Flash Ventures dependence:** fixed-cost obligations, manufacturing-service payments, Japan policy-contingent CapEx.  
- **NBM concentration / legal:** floors help but renegotiation, take-or-pay disputes, or customer consolidation possible.  
- **Cycle + rates:** rf ~5% raises Ke; risk-off compresses duration stocks first.  
- **Buyback at peak prices:** returning cash above mid-cycle IV destroys VALUE.

### Catalysts
- Next earnings (~early Nov 2026 per Yahoo) — test whether Q1 guide/margins hold.  
- NBM additions / bit mix to Datacenter; QLC Stargate qualifications.  
- NAND contract price prints (TrendForce monthly) — first **down** print would re-rate multiples.  
- Clarity on Japan capacity timeline (bits not until late decade per some commentary).  
- HBF / inference memory hierarchy design-wins (option).

---

## Chinese summary block（建档用）

### 业务与 AIDC 结论
- **不是消费为主**：FY26 收入结构 Datacenter **25%** / Edge（PC/手机等 OEM）**60%** / Consumer **15%**；Q4 Datacenter 已升至 **33%**（公司 IR 2026-08-05）。  
- **企业级/AIDC SSD 确实不是龙头**：TrendForce 2Q26 企业 SSD 收入 SanDisk ≈ **$29.8 亿、约第 5**（约 top5 的 **8%**），远低于三星（~$143.5 亿）与 SK 集团（>$86.3 亿）。  
- **AI 浪潮中的真实优势**：与 Kioxia 的 **Flash Ventures / BiCS** 成本加成晶圆 + 产品/控制器栈；**NBM 长约**（最低约 **$939 亿** 地板价）；Edge 基本盘；正在追赶的 TLC/QLC 企业盘 —— **不是“只因为股价便宜”**，但也 **不是** 对标海力士/三星的 AIDC SSD 份额赢家。

### 估值表（独立 VALUE）
| 方法 | 内在价值/股 |
|------|-------------|
| DCF Bear | ~$383 |
| DCF Base | ~$736 |
| DCF Bull | ~$1,352 |
| 退出倍数 Base（$10.5B FCF × 11×） | ~$776 |
| 概率加权 25/50/25 | ~$802 |
| 综合（50% Base DCF + 30% Exit + 20% Bear） | **~$677** |
| 现价 ~$1,571 | 较综合价溢价约 **1.3×**（安全边际为负） |

**建议 target_buy（耐心、价值）：`$600`**（原 $1600 街侧低估锚作废）  
**latest_verdict：** 现价透支峰值利润与街侧 FY27 EPS；独立价值中枢约 **$650–800**，耐心买点 **~$600**，AIDC 叙事需用份额数据打折。

---

*End of memo. All company financial figures tied to Sandisk IR/SEC links above; eSSD shares to TrendForce; rf to FRED/CNBC. β and mid-cycle bridges labeled as assumptions.*
