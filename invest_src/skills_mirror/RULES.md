# 投资盯盘规则镜像（on-box rules mirror）

重建于 2026-12-08（盒子 12:56 PT 被替换、/workspace/invest 回退到 11/30 快照后，按记忆与线上看板重建）。
若技能或规则丢失，先读本文件，再读同目录 `*.SKILL.md`（技能原文副本，2026-12-08 从 /home/box/agent-data/workflows 复制）。
本文件与技能冲突时，以较新的用户规则（下列日期）为准。

## 用户与偏好
- 用户在 America/Los_Angeles；中文、手机阅读。长期价值投资、只做多（MSTR 例外：做空观察）。
- 提醒必须短、可操作、去重；静默轮次不发任何消息。
- （2026-12-09 用户取消排除名单：中概 ADR、GOOG、NBIS、NFLX、AVGO、APP 与其他标的一视同仁，正常给买入判断与提醒。）
- 看板 https://mertonwong.github.io/invest/ ，`bash /workspace/invest/publish_pages.sh` 发布。站点公开：不要写入不该公开的内容。
- 绝不打印 GITHUB_PAGES_TOKEN。Mac 同步已停用（不运行 sync_to_mac.sh / CopyFromBox）；如被授权同步，只能写用户指定的 invest-watch 目录（路径见记忆），绝不碰 Desktop/Documents/Downloads，推送前先拉 Mac 的 ui_order.json。

## 卡片文案（所有标的）
- latest_verdict：2–4 句通顺中文业务/催化剂结论（结论优先+一个关键数字），≤约 200 字；禁止 markdown 星号/反引号/列表；禁止复述 A/B/现价；禁止任何形式的「A/B 不改」；禁止纯价格描写（横盘、盘中一度、收在 X、较提醒价再低 x%）。updates 的 title_zh/text_zh 同样适用。
- 首页 A、B 分两行；现价≤B 绿边框，≤A 整框绿底；详情页单轨时 B 栏写「-」；阿拉伯数字。

## 今日总结（daily/YYYY-MM-DD.md）
- 每轮成功轮询都重写；首行引用块 = 时间 + 4–7 条短句；结构只有：开头引用 → 市场情绪 → 大盘归因 → 近端日历（一行，· 分隔）。
- 无「个股重要变化」节；不列个股涨跌、不写价格路径、不写板块涨跌带；只保留约 2 天内的新事件；一个事件只讲一次；不写「仍 quiet / 不提醒」类填充。
- 私募信贷（2026-12-07 用户 t182u）：首页不再设私募信贷板块/看板条。后台照常监控（HY OAS、上市 BDC、赎回%、非应计/PIK，见 market/private_credit_checklist.md），写 market/private_credit_status.json 与 quiet log；只有实质异动才在今日总结写一句并提醒。

## 提醒纪律
- 价格≤B（双轨）/≤target_buy（单轨）提醒；新穿 A 发「价值区」提醒；同会话去重：再跌约≥2% 或有新催化剂才再提醒；每会话每标的最多 2 次加深，之后需再跌≥5%/新穿 A/公司新闻。
- 去重字段写在 watchlist JSON：last_alert_price、last_alerted_at、last_alert_kind、last_alert_session、last_alert_reason、prev_alert_price。跨 routine 去重读 last_alerted_at。
- 权威机构警告资产核心属性（如 BTC 密码学/量子）后 1 个交易日内重测 thesis；重测前价格提醒只能标「thesis 风险」，不得按买区加深发（2026-12-07 周检）。
- 节点改变 base 时卡片 thesis 字段同轮改写（NVDA 2026-12-07）；宏观/加密环境翻转当周全册扫情景假设（HOOD 复发 CRCL 教训）；定性检查点必须写具体日期（9992）。
- BTC 视为 24/7 资产，美股与亚盘轮均可提醒。
- 重写触发写成 `[重写触发: 价<X]`；method_scan 的 TRIG_HIT / A_BREACH_NO_RECHECK / STALE_ANALYSIS(>28 天) / ASIA_BAND_STALE(>14 天，记录在 market/asia_street_band_check.json) 都要当日处理。

- （2026-12-14 周检）标的恢复可提醒（取消排除名单/新建关注）时写 `alert_eligible_since`，此前的 last_alert_price 不得作去重基准（PDD 12/10 漏发）；非财报命名节点（指数调整、听证、监管表决、上游财报）写进卡片 `named_nodes`，由 earnings_calendar.py 机械核对（MSTR 纳指 12/11 漏记）；追加带日期小节时同轮改表头与 last_analysis_at，A/B 改动同轮改卡片 thesis 与 analysis_summary；method_scan 新增 SECTION_LAG / IN_A_ZONE_STALE / STALE_DEDUPE_BASELINE / CARD_AB_STALE。
- MSTR 街低钉住 Monness $59（street_pt_low_pinned，12/14）。

## 特殊标的
- MSTR（2026-12-06 t183u/t184u）：`watch_mode=short_monitor`，做空观察；不设 A/B，永不提醒。卡片只显示 mNAV（strategy.com 口径：股价÷每股净 BTC 价值）、STRC 价格、STRC 股息率、IBKR 借券年费。随美股与开盘前盯盘运行 `python3 /workspace/invest/scripts/mstr_short_metrics.py` 刷新（不实时）。脚本输出 NEW_8K_PENDING 时手动读 8-K 更新 holdings/STRC 利率。
- XAU 黄金（2026-12-08 t186u/t187u）：现货美元/盎司，排在 MSTR 后；`no_value_line=true`，不设价值线 A，只设回撤操作位 B 3500；估值用多把尺子（实际利率残差、金/M2、金/油、金/银、金/标普、AISC 成本带、官方储备占比、官方黄金/美债、仓位与资金流）读出「偏贵/合理偏贵/合理/偏便宜」，写在 watchlist XAU.json `valuation_read`。只在美股开盘前/盘中/收盘轮刷新与提醒（fetch_quotes 把 XAU 归入 us 会话，并在其后自动跑 xau_metrics.py）；亚盘不查；不要把 XAU 传给 Yahoo（那是金银矿股指数）。人民银行购金：美股轮运行 `python3 scripts/pboc_gold.py --if-due`（每月 8 日后、上月数据缺失才抓 SAFE xlsx），PBOC_NEW 时在卡片 updates 与今日总结写多买还是少买（对比前月、近 6 月均、2025 月均、2022-11–2024-04 那轮）。
- BTC（2026-12-06 用户观点）：量子风险虽远，但 BTC 不再是可安心大额持有的价值储存；中本聪币冻结之争可能导致有争议的硬分叉；MSTR 为偿还可转债本金卖币（真正缺口在 2028）为利空。A 40000 / B 46000，公允带 40–56k，仓位上限 5%（当前最多 3%）。跟踪 BIP-360、冻结/分叉辩论、量子里程碑、MSTR 卖币。
- HYPE：`update_cadence=daily`，只有 HYPE 日更 routine 刷新与提醒。
- TSLA：`street_pt_low_pinned=true`（GLJ $25），street_band_sweep --apply 不得覆盖。
- NVDA：NT 10-Q 已触发 A 150→115、B 190→170；若 12/9 仍未交 10-Q 或出现重述/审计师异动/SEC Wells，A 再降到约 100。

## 看板顺序（ui_order.json，2026-12-09）
BTC, MSTR, XAU, NVDA, INTC, TSLA, GOOG, 000660.KS, HOOD, SNPS, AVGO, PLTR, AMZN, NBIS, SPCX, HYPE, CRCL, BRK.B, META, NFLX, PDD, 0700.HK, 0883.HK, 9992.HK, 300750.SZ, 600519.SS（2026-12-09 移出 ASML、MSFT、APP；12/14 周检同步）

## 盒子重置防护（2026-12-08）
- publish_pages.sh 会在线上有而本地缺的标的、或本地 daily 日期早于线上时打印 BLOCKED 并拒绝发布；存在 /workspace/invest/.RESTORE_LOCK 时也不发布。
- 每次发布同时把权威源（watchlist、analysis、scripts、dashboard、market、daily、logs/entries.jsonl、ui_order、skills_mirror、reflections）推到同仓库 `invest-src-backup` 分支的 invest_src/（不被 Pages 服务）。盒子重置后从该分支恢复：见该分支 RESTORE.md。
