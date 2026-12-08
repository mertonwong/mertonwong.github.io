# 周度自检 — 2026-10-05

窗口：约 **2026-09-28 → 2026-10-05** PT。关注 **40** 只（与上周同）。上期：SNPS 多头离群街高滞后（narrow）+ 街带双边补丁。本周关键节点：**SNPS Investor Day（9/30）**、**MU FY26Q4 财报（9/30）**、APP×Unity TRO 被拒、Anthropic 招股书披露 AVGO 租芯融资、TSLA Q3 交付、港股国庆/韩开天节休市。

## A. 覆盖评分

| 维度 | 评分 | 说明 |
|------|------|------|
| 公司/宏观漏报 | **中（有漏）** | 盘中事件抓得住（SNPS ID、MU 财报、APP TRO、AVGO/Anthropic、TSLA 交付、G7 释油、软非农、ISM 服务价格 74 均入日志/卡片）。**漏在卖方侧：** NBIS 被 Rothschild & Co Redburn 首评 **Sell/$84**（约 9/21–25），两周未进 `street_pt_low`（停在 MS Hold $144）——9/21 已立「Sell 离群当日同步」规则，但非买区、无异动名称没有任何扫描机制。另有 7 只街带漂移（ASML 低 870/高 2787、MRVL 低 143→210、MSFT 低 400→440、META 均 757→794、PDD 高 172→150、LEGN 均 48→47、SNPS 均 545→584）。 |
| 噪音提醒 | **良好** | 同会话 ~2h + ≥2% 加深去重运作正常（APP 9/30–10/1 两次按恶化 ≥2% 再提醒；LEGN 10/2 −2.2% 再提醒）；新会话 REALERT 合规。港/A 休市、周末 LIVE 缺失一律压制。 |
| 触及纪律 | **良好** | 美股 APP/PDD/NFLX/AVGO/LEGN 会话内抓住；BRK.B 9/30 ≤B500 首次触及有提醒、回升后 OUT；亚盘 9/29 19:03 港/A 开盘首轮提醒 0700/0883/600519。亚盘未推美股-only/BTC。本周无任何 B 下修（峰值 B 纪律持续）。 |
| 私募信贷 / kimpremium / AI 泡沫条 | **恰当** | HY OAS 293→302→312→310bp，Blue Owl Q3 赎回申请 OCIC 16.8%/OTIC 39%（均 5% cap）已入条，severity 维持 watch。kimpremium 51.2% critical 无跳升 → 安静。AI 泡沫条 as_of 9/29（周二例行），本周不陈。**小修：** PC 条 `summary_zh` 被 10/5 09:12 轮询写入 ** 星号（首页原样显示）→ 本次已清除。 |
| 运维 | **可接受** | Mac 大半周离线，同步多为 DEFERRED（bundle 已备）。`routine_debug` 例行名不统一（asia_poll / 亚盘盯盘 / 亚盘盯盘（港股+韩股+A股）等）且散落单文件，影响事后排障——记软点。 |

**覆盖总分：B / 中上**（价格与事件纪律稳；卖方离群与「节点后重估」两处方法缺口本周暴露）。

## B. 逐标的 thesis（街观点轻刷 · 相对上周）

街带本周首次以脚本全量比对 stockanalysis（S&P Global 汇总 + TipRanks 最新动作），SNPS 均价用 MarketBeat（S&P 尚未计入 ID 后上调）。**不编造未核报价。**

| Ticker | Class | 一行（主动买因 vs 现实） | Lesson? |
|--------|-------|-------------------------|---------|
| 000660.KS | holds | 周期恐慌价买 HBM 龙头、非永续短缺；~₩184.1万 ≫B135万（韩休市至 10/6）。MU 财报/HBM 紧至 2028 属峰值证据，不改剃头。 | |
| 0700.HK | holds | 港股折价买游戏+社交广告 FCF；甲骨文东南亚约 $70 亿租赁=CapEx 路径确认。~422 ≤A460，街低~428 我们更苛刻。 | |
| 0883.HK | holds | 低成本海上油气+高分红，按中枢油价定价；~23.4 ≤B26。G7 释油/Brent ~100 含溢价。 | |
| 600519.SS | holds | 出清期买定价权白酒现金牛；~1259 >B1250（A 休市至 10/8）。国庆动销旁证不改轨。 | |
| 9992.HK | holds | IP 消化期用悲观地板买潮玩平台；~149.9 >B145。 | |
| AAPL | holds | 硬件+服务+回购质量，等成本逆风入价；~334 ≫B295；街均 ~328（高升至 405）。 | |
| ALAB | holds | 互联兑现但集中/倍数极高；~357 ≫B220。Fubon 首评 Buy/$500（9/30）在街带内。 | |
| ANET | holds | AI 以太网织物+EOS；~208 >B185。Bernstein 首评 Buy/$250；街低 185→190。 | |
| APH | holds | 分散终端互联现金流，单轨 $68；~87 ≫68。 | |
| APP | holds | AXON 手游引擎现金牛，电商=期权；~284 ≤B310。TRO 被拒只否定临时救济、仲裁续；MAX 中介数据边界在分析护城河段已覆盖。Citi $600 / Piper·Wells Hold $325=街低。 | |
| ARM | holds | 版税底座+AI 慢变量；~303 ≫B190。 | |
| ASML | holds | EUV 稀缺平台，管制折价已知；~1853 >B1500。街带补同步：低 **$870**（离群，机构未识别）/高 $2,787/均 $2,095。 | 街带（脚本已补） |
| AVGO | holds | 定制 XPU+联网，剃峰+循环融资折扣；~362 ≤B370。Anthropic 招股书把「至多 $420 亿租芯融资」从旁证变披露——**正是我们已打折的风险**，框架提前覆盖。 | |
| BRK.B | holds | 浮存+实业+Abel 部署现金；~503 贴 B500（9/30 首触）。 | |
| BTC | holds | 周期+ETF+流动性+ahr999；~$86k ≫B76k。ETF 周净流入 $2.41 亿放缓、第 3 次 87k 下受阻。 | |
| COHR | holds | 光电子吃数通、FCF 被扩产吞噬；~330 已回到 B280 上方（周 +19%）。Bernstein 首评 Buy/$350。 | |
| CRCL | holds | USDC 息差、降息敏感；~84 >B75。 | |
| ETN | holds | 电气化+AI 配电；~439 ≫B335。Schneider 收购 PTC 属同业软件化，未改 ETN 基本面。 | |
| GLW | holds | 材料平台+光纤；AT&T 逾 $30 亿协议=已兑现订单；~160 >B130。 | |
| GOOG | holds | Search+Cloud/TPU，CapEx 压近端 FCF；~341 >B320。 | |
| HOOD | holds | 交易+利息+事件合约；~114 >B92。Wells 首评 Hold/$125、DB $138→134。 | |
| INTC | holds | Foundry/回流是期权；~117 ≫B95。Musk 证实 Terafab 与 TSMC 谈判（INTC −2%）——削弱一个代工客户想象，但本来就不在 base。 | |
| LEGN | holds | CARVYKTI 残值+现金纪律；~18.2 ≤B20。UBS Hold $28→24=街低；CARTITUDE-2 五年耐久已入卡。 | |
| LITE | holds | 铜转光景气真、峰值倍数高；~1083（周 +22%）≫B820。Stifel $1,232、Bernstein $1,220；FCC 限中国 3.2T 收发器属 unverified 顺风，已记不进 base。 | |
| META | holds | 广告引擎+CapEx 吃 FCF；~746 ≫B620。街均 757→794。 | |
| MRVL | holds | 定制硅+连接；~272 ≫B195。街低 143→210（旧离群已撤）。 | |
| MSFT | holds | Azure+RPO 需求、OpenAI 分成封顶后按集中度建模；~525 >B465。9/30–10/5 街侧上调潮（Melius 升 Buy/$665、Scotia $615、Wells $725）主轴企业 AI 安全——Azure FY27Q4 >50% 标 aspirational，已入卡。 | |
| MU | **narrow** | 中周期 DRAM/HBM，拒峰值×成长倍数；~1063 ≫B775。**漏：** 9/30 财报分析里写明要验 **SCA 覆盖率**，当日卡片只写营收/指引；补录 SCA 26 份、覆盖 FY30 前 >35% 收入、约 $320 亿承诺 → 紧平衡情景 35→40%，A/B 不改（峰值纪律）。 | **是 · 节点后重估** |
| NBIS | **narrow** | Neocloud 高增+重资本稀释；~235 >B187。**漏：** Redburn **Sell/$84** 首评（信用市场为表外承诺定价）两周未入街低与卡片；空头轴从稀释扩到融资链。A 原锚定他人 PT（MS $144）也是方法弱点。 | **是 · 卖方全量扫描** |
| NFLX | holds | 定价+广告变现，不假设时长再加速；~67 ≤B72、距 A65 约 3%。Wells Sell $57 维持、DB 升 Buy/$95、TD Cowen $100；等 10/20。 | |
| NVDA | holds | CUDA 份额厚，担保/循环融资打折；~237 ≫B190。 | |
| PDD | holds | 净现金托底+现金调整 PE；~77.7 ≤A82。街高 172→150（S&P）。 | |
| PLTR | holds | 平台质量，极端倍数只等压缩；~188 >B147。Goldman Hold $204。 | |
| QCOM | holds | 手机+许可底仓，DC 硅=期权；~183 >B155。 | |
| SNDK | holds | NAND 周期；~1716 ≫B1000。MU 指出 NAND 环比涨 ~30%=峰值证据，不改轨。 | |
| SNPS | **narrow** | EDA/IP 复杂度收费站。**漏：** Investor Day 是分析里点名的贝叶斯节点，落地后卡片只写「A/B 不改」，情景/估值没重算——框架只会把未证实叙事降级，没把已证实部分升级。FY27 指引 ~+15%、NG EPS ~$19.1 与 Amazon 许可+版税合同属 confirmed。**已重估：** A 360→**400**（~21× FY27）、B 415→**450**（缺口回补区）；FY30 OM 50%/agentic 仍为期权。现价 ~494 不触发。 | **是 · 对称贝叶斯升级** |
| TSLA | holds | OEM 地板 vs FSD/Robotaxi 期权分层；~379 >B340。Q3 交付 486,532 beat 已入卡；JPM/MS/Truist Hold 区 $370–415。 | |
| TSM | holds | 先进制程收费站，单轨 ~380；~483 >买点。Terafab 谈判属潜在增量，不改。 | |
| VICR | holds | 48V/VPD 模块+许可；~297 >B250。Q3 环比指引抬至 >30%（VPD 权利金）已入卡。 | |
| VRT | holds | AI 电力/液冷周期制造；~256 >B236。Wells 首评 Buy/$340。 | |

### 分类计数
- **holds:** 37
- **narrow:** 3（SNPS、MU、NBIS）
- **weaken:** 0
- **break:** 0

### 专项核对
| 检查项 | 结果 |
|--------|------|
| thesis 是否仍是主动买因？ | 是；SNPS thesis 已改写为指引落地后的主动买因（复利收费站，缺口回补分批）。 |
| 相对主流卖方漏角度？ | **有 3 处**：SNPS 指引升级未入估值；MU SCA 覆盖率未入分析；NBIS 信用/表外承诺空头论未入。 |
| 可选 upside 误作 base？ | 未发现新污染。MSFT Azure >50%、LITE FCC、SNPS FY30 目标、MU「2028 更紧」均标 aspirational/unverified。 |
| 反向错误：已证实被压在期权里？ | **SNPS 是（已修）**；MU 部分（已补录，峰值纪律下不改轨）。 |
| 峰值周期「宽松 B→砍轨」复发？ | 否。本周无下修；SNPS 是上调且离现价 ~9%，不制造提醒。 |
| 街带双边同步？ | NBIS 低侧漏两周；其余 7 只漂移本次脚本一次补齐。 |

## C. 流程改动（本周实际落地 ≤5）

1. **街带全量扫描脚本**：新增 `scripts/street_band_sweep.py`（stockanalysis S&P 汇总 + 近 10 日 Sell/首评/升降评），报告写 `logs/street_sweep_latest.json`，`--apply` 写回卡片。本次已补 ASML/LEGN/META/MRVL/MSFT/NBIS/PDD（+SNPS/MU/LITE 手工）。周检与开盘前情报改为必跑（skill 已改）。
2. **节点后重估（对称贝叶斯）**：分析里点名的贝叶斯节点（财报、Investor Day、PDUFA、交付）落地后 **1 个交易日内**必须重跑情景+估值并回答节点检查清单；已证实部分要升级进 base（可上调 A/B），未证实部分继续当期权。禁止只写「A/B 不改」了事。写入 watch-cycle / self-audit / deep-analysis skill 与 memory。
3. **SNPS 重估落地**：A 400 / B 450、公允带 400–585、情景 50/30/10/10、thesis 与证伪条件重写，卡片 verdict 与 updates 同步。
4. **MU / NBIS 补录**：MU SCA 检查点答案 + 情景 35→40%；NBIS Redburn Sell $84 入街低、空头融资链论入分析，并标记「A 借用他人 PT」待下次深挖修正。
5. **看板卫生**：清除 PC 条 `summary_zh` 中的 ** 星号。

## Notify 建议
3 只 narrow（同一类方法缺口：节点后不重估 + 卖方离群无扫描）+ SNPS 改轨（上调）+ 街带脚本上线；无 weaken/break。建议短讯告知。
