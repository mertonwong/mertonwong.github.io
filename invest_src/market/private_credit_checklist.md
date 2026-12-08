# 私募信贷 / refinancing 宏观 checklist

用户要求（2026-09-15）：纳入宏观盯盘；**有实质恶化才提醒**，无变化静默写入 quiet log。

## 两层框架
1. **流动性/结构**：赎回申请 vs 5% 上限、是否被迫卖贷、募资枯竭
2. **信用/偿付**：非应计%、PIK%、违约/amendment、上市 BDC 折价、HY OAS

## 每轮美股盯盘（轻扫）
- HY OAS（ICE BofA / FRED `BAMLH0A0HYM2`）相对近况：急扩才算恶化
- 上市 BDC 代表（ARCC / OBDC / FSK 等）是否异常大跌或折价明显扩大
- 新闻关键词：BDC gate / redemption / private credit forced sale / non-accrual spike

## 每周或季报窗（深扫）
- Blue Owl OCIC / OTIC（及 Blackstone / Ares 等同业）季度赎回申请% vs 5% cap
- BDC 10-Q/8-K：non-accrual%、PIK 占比、NAV 变动
- 是否出现「为兑付赎回而卖私贷」类表述

## 提醒阈值（满足任一即主动告知）
- 头部非交易 BDC 赎回申请% **再明显抬升**（或从降温重回 ≫5% 且同业共振）
- 管理人承认/报道 **被迫处置私贷** 兑付流动性
- HY OAS **单周急扩**或进入历史压力区（约 500–600bp+）且金融股异动
- 非应计/违约/软件贷减值 **跨管理人同步跳升**
- 银行对 BDC/私募贷融资条款收紧、CLO 发行骤停等 refinancing 墙信号

## 当前基线（2026-09 附近）
- Blue Owl：Q1–Q2’26 连续 gate；Q2 OCIC ~18.8%、OTIC ~38.1%（略低于 Q1）；Q3 回购窗至 9/30，结果待出
- 阶段判断：流动性尴尬 + 早期信用恶化；**非**系统性崩盘定价（HY 仍偏紧）

## Dashboard / 状态文件
**2026-12-07 起（用户 t182u）看板首页不再设私募信贷板块/看板条**；后台照常维护 `market/private_credit_status.json`（机器可读状态，非首页面板），有实质异动才在「今日总结」写一句并提醒，无变化只写 quiet log 并刷 `as_of`。美股盯盘/开盘前若有实质变化须改写该 JSON（`severity`: ok|watch|warn|alert；`summary_zh`/`bullets`/`as_of`），无变化可只刷新 `as_of`。

**数字条（必填，轮询同步）：** 维护 `display_metrics[]`（看板格子）+ `metrics{}`（机器可读）。至少包含：
- **公开 HY OAS**（bp，FRED `BAMLH0A0HYM2`；轻扫每轮尽量刷新）
- **OCIC / OTIC 赎回申请%** vs 5% cap（季报窗更新）
- **OCIC 非应计%**（cost / FV）与 **OCIC PIK%**
- **OBDC（或代表上市 BDC）非应计%** 与 **PIK%**
每项带 `hint_zh`（口径/季度）。数字变了就改格子；叙事未变可保持 severity。

## 信用指标红绿灯（看板自用，非监管阈值）

**非应计%（成本口径优先盯；公允价值通常更低）**
- 约略可当「已停计息、账面认定的问题贷」占组合比重；不等于全部问题资产（观察名单、amendment、弱契约但未停息的不算进来）
- **watch**：成本 ≥约 2%，或单季明显抬升
- **warn**：成本 ≥约 4%，或同业多管理人同步抬升
- **alert**：成本 ≥约 6%，或非应计与被迫卖贷/赎回闸门同时恶化

**PIK%（分母是投资收益 / TII，不是贷款本金）**
- 含义：本季投资收益里有多少是「滚进本金、没收到现金」的利息（含股息 PIK 时用更宽口径）
- **不是**「有 PIK 条款的债务占组合 10%」
- **watch**：占 TII ≥约 8–10%（OBDC 现 ~10.7% 落在这条，故维持 watch，不单靠这一项亮红）
- **warn**：占 TII ≥约 15%，或两季连续跳升且非应计同步升
- **alert**：占 TII ≥约 20%，或 PIK 飙升同时出现现金收息崩、分红/NAV 急跌

展示文案统一写：**占投资收益（TII）**，禁止单独写「占TII」以免歧义。

**展示顺序（display_metrics）：** HY OAS → OCIC/OTIC 赎回 → OCIC 非应计 → OBDC 非应计 → OCIC PIK → OBDC PIK（同类指标并排对比）。
