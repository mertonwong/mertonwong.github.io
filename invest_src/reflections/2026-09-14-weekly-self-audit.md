# 周度自检 — 2026-09-14

窗口：约 2026-09-09（系统上线）至 2026-09-14。关注列表由 BTC/INTC/GOOG 扩至 ~27 只。

## 覆盖评分
- **漏报：** SNPS 于 9/10 建档现价已 ≤ 目标 $415，日志多日写「建档时已在买区 / 不重复提醒」，直至 9/14 07:19 才随 SNDK/APH 一并提醒 — **入场提醒遗漏（轻）**。
- **误报 / 噪音：** 本周仅 2 次用户提醒（9/14 07:19、08:31），内容为价 ≤ 目标 + 宏观缓行/油价；08:31 因 GLW 新入买区合理。无系统性误报。
- **触及纪律：** SNDK 周五近失（~$1633 vs $1600）未误触；BTC 周末探 ~$76.35k 仍高于 $76k 正确静默。新触发（SNDK/APH/GLW）在周一现金时段及时提醒。

## Thesis
无标的 status=invalidated。AI 缓行/DeepSeek 情绪冲击落在既有峰值周期与估值折价框架内，不触发反省文件。

## 流程改动（≤3）
1. 新建关注且已 ≤ 目标 → 立刻一次入场提醒。
2. 同美股现金时段 ~2h 内，「仍 ≤ 目标」不重复提醒（跌深 ≥~2% 或新催化剂除外）。
3. 可选：watchlist 记 `last_alerted_at` / `last_alert_price`。

已写入 agent memory 与 [Investment watch cycle](sand-workflow:investment-watch-cycle) Alert discipline。
