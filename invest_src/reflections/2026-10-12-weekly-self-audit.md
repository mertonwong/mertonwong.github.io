# 周度自检 — 2026-10-12

窗口：约 **2026-10-05 → 2026-10-12** PT（今日周一 ~09:15）。关注 **42** 只（上周 40 + 新建 **AMZN**、**HYPE**）。上期：37 holds / 3 narrow（SNPS·MU·NBIS）；`street_band_sweep.py` 上线；对称贝叶斯节点规则。本周关键：哥伦布日债市休市、Brent 胡塞/利雅得/霍尔木兹反转、CXMT DRAM + 韩存储抛售、MRVL Investor Day（10/6）对称重估、LITE/光学波动、NFLX 10/20 将至。

## A. 覆盖评分

| 维度 | 评分 | 说明 |
|------|------|------|
| 公司/宏观漏报 | **良好** | 买区与叙事级事件基本入日志/今日总结：AVGO OpenAI 私贷与口径、APP 圣地亚哥诉讼、NFLX 裁员与时长第三方、LITE 售罄至 2029、MRVL ID、AAPL 日经砍单、0700 花旗 CapEx、韩回购托底消退、油价地缘反转、CXMT。街侧：VRT GLJ Sell $188 **同日**入街低；LITE/TSM/HOOD/MSFT/PLTR 开盘前已同步。**未发现**上周式「Sell 离群漏两周」。 |
| 噪音提醒 | **良好** | 同会话/~2h + ≥2% 加深去重正常（美股 APP/PDD/NFLX/LEGN/AVGO；港股 0700/0883 多次 DEDUPED）。周末/休市 LIVE 缺失压制。亚盘未推美股-only/BTC。HYPE 走日更、不进小时轮询。 |
| 触及纪律 | **良好** | 美股买区：AVGO≤B370、APP≤B310、LEGN≤B20、NFLX≤B72、PDD≤A82 会话内抓住并去重。港股 0700≤A460、0883≤B26 亚盘纪律。**本周无峰值 B 下修**（LITE/MU/SNDK/COHR/GLW/000660 叙事升温或回吐均未松轨）。 |
| 私募信贷 / kimpremium / AI 泡沫条 | **恰当** | HY OAS ~315bp watch，Blue Owl 赎回叙事仍在条（as_of 10/12）。kimpremium 53.8% critical、无等级跳升 → 安静（韩文日/休市 stale_days 可接受）。AI 泡沫条 as_of 10/6 周二例行，下周再更。PC `summary_zh` 无 ** 星号复发。 |
| 运维 | **可接受** | Mac 多日离线 → 同步多为 DEFERRED（bundle 常备）。`routine_debug` 本周 1 fail：10/12 亚盘 overnight auto-review 未点批准跳过（港收盘后由次轮覆盖）——软点。10/12 缺 jsonl 日文件、有 md（首小时写在 md）——可接受。 |

**覆盖总分：A- / 良好**（上周方法缺口本周基本闭环：街扫+节点对称在 MRVL/VRT 上验证；仅 NBIS 方法债未还清）。

## B. 逐标的 thesis（街观点轻刷 · 相对上周）

街带：已跑 `street_band_sweep.py` → `logs/street_sweep_latest.json`。旗标仅 **TSM HIGH_OUTLIER_MISSING 700→1000**、**VRT LOW_STALE 188→236**——均**不** `--apply`（见流程）。港/韩手查：0700 花旗目标 765→755（已入卡）；000660 本地目标约 310–400 万韩元量级、远高于我方 B135 万（峰值剃头站立）。**不编造未核报价。**

| Ticker | Class | 一行（主动买因 vs 现实） | Lesson? |
|--------|-------|-------------------------|---------|
| 000660.KS | holds | 周期恐慌价买 HBM 龙头、非永续短缺；~₩160.5万 ≫B135万。韩回购托底消退+外资抛售+CXMT 常规 DRAM 竞争已在分析；峰值纪律不改轨。 | |
| 0700.HK | holds | 港股折价买游戏+社交广告 FCF；花旗上修 CapEx、目标 765→755，现价~425 ≤A460 去重；11/18 Q3 看利润率。 | |
| 0883.HK | holds | 低成本海上油气+高分红，按中枢油价；~24.1 ≤B26。Brent 回 106–107 地缘溢价不改桶成本定价。 | |
| 600519.SS | holds | 出清期买定价权白酒现金牛；~1288 >B1250（国庆后曾回操作区已记）。 | |
| 9992.HK | holds | IP 消化期悲观地板买潮玩；~149.4 >B145。 | |
| AAPL | holds | 硬件+服务+回购质量；日经 iPhone 18 Pro 组件订单砍约15%已入卡；~340 ≫B295。 | |
| ALAB | holds | 互联兑现、倍数极高；Northland 降至观望同向；~329 ≫B220。 | |
| AMZN | holds | AWS积压+自研硅 base、广告第二引擎；CapEx/Anthropic 循环折价；建档完整，~261 >B230；盯10/29。 | |
| ANET | holds | AI 以太网织物+EOS；~211 >B185。 | |
| APH | holds | 分散终端互联现金流，单轨；~86 ≫68。 | |
| APP | holds | AXON 手游引擎，电商=期权；圣地亚哥儿童数据诉讼已入卡；~276 ≤B310 去重。 | |
| ARM | holds | 版税底座+AI 慢变量；价值轨取街低/FCF 地板（显式方法）；~256 ≫B190。 | 轻扫：A=街低但 thesis 已写明 |
| ASML | holds | EUV 稀缺平台；街高同步美银；~1758 >B1500。 | |
| AVGO | holds | 定制 XPU+联网，循环融资折扣；OpenAI 私贷/口径波动已入卡；~356 ≤B370。 | |
| BRK.B | holds | 浮存+实业+Abel 部署现金；~517 >B500。 | |
| BTC | holds | 周期+ETF+流动性+ahr999；~$82.6k–84k ≫B76k；ETF 周流出已定稿不追。 | |
| COHR | holds | 光电子吃数通、FCF 被扩产吞噬；光学回吐至~290 贴 B280，不松轨。 | |
| CRCL | holds | USDC 息差；参投 OKX 属基建期权；~84.5 >B75。 | |
| ETN | holds | 电气化+AI 配电；~432 ≫B335。 | |
| GLW | holds | 材料平台+光纤；ATM/诉讼稀释担忧回台面；~147 >B130，峰值纪律。 | |
| GOOG | holds | Search+Cloud/TPU，CapEx 压 FCF；~351 >B320。 | |
| HOOD | holds | 交易+利息+事件合约；Evercore 首评 130 街带内；~109 >B92。 | |
| HYPE | holds | 回购捕获+永续份额；解锁平稳、期权=上行；分析厚实，~85 >B68。 | |
| INTC | holds | Foundry/回流期权；A=街低显式地板；~101 >B95。 | 轻扫：同 ARM |
| LEGN | holds | CARVYKTI 残值；~18.3 ≤B20；盯 anito-cel PDUFA~12/23。 | |
| LITE | holds | 铜转光景气真、峰值倍数高；售罄至2029已记、不追高；OCP 卖消息回吐~997 ≫B820。 | |
| META | holds | 广告引擎+CapEx 吃 FCF；Muse 叙事未证实；~748 ≫B620。 | |
| MRVL | holds | 连接优先平台；Investor Day 当日对称重估 FY28 进 base、A165/B210——节点纪律范本；~264 ≫B。 | 上周规则正例 |
| MSFT | holds | Azure+RPO；Phillip 降至中性 515 街带内；~542 >B465。 | |
| MU | holds | 中周期 DRAM/HBM 拒峰值倍数；SCA 上周已补；CXMT 4F² 已在分析竞争段；DA Davidson 3000 aspirational；~989 ≫B775。 | 上周 narrow 已闭环 |
| NBIS | **narrow** | Neocloud 高增+稀释/融资链；Redburn Sell$84 已入街低；**A 仍借 MS Hold$144——方法债未还**。 | **是 · 方法债** |
| NFLX | holds | 定价+广告变现，不假设时长加速；裁员=成本纪律；10/20 检查点已写入分析；~71.3 ≤B72。 | |
| NVDA | holds | CUDA 份额厚、循环融资打折；~226 ≫B190。 | |
| PDD | holds | 净现金托底+现金调整 PE；~81 ≤A82。 | |
| PLTR | holds | 平台质量、极端倍数等压缩；Barclays 高 265 aspirational；~208 ≫B147。 | |
| QCOM | holds | 手机+许可底仓，DC 硅=期权；~174 >B155。 | |
| SNDK | holds | NAND 周期；CXMT/韩股外溢回吐；~1483 ≫B1000，峰值纪律。 | |
| SNPS | holds | EDA 收费站；ID 后上修站立，街均~571 与 A400/B450 一致；~502 >B450 不追。 | 上周 narrow 已闭环 |
| TSLA | holds | OEM 地板 vs FSD/Robotaxi 分层；Q3 交付已入；~379 >B340。 | |
| TSM | holds | 先进制程收费站单轨~380；街均上修 578，S&P 高1000 拒用（疑币种）；10/15 Q3 命名节点。 | 街带币种 |
| VICR | holds | 48V/VPD+许可；贴 B250；~258。 | |
| VRT | holds | AI 电力/液冷周期制造；GLJ Sell$188 保留为街低离群（不 --apply 共识236）；~241 贴 B236。 | 街带 LOW_STALE |

### 分类计数
- **holds:** 41
- **narrow:** 1（NBIS）
- **weaken:** 0
- **break:** 0

### 专项核对
| 检查项 | 结果 |
|--------|------|
| 上周 SNPS（A400/B450） | **holds**。ID 后上修站立；街均 ~$571，现价 ~502 >B450 不追。 |
| 上周 MU（SCA） | **holds**。SCA 已补；CXMT 竞争段分析已有；峰值不松 B。 |
| 上周 NBIS（Redburn） | **街低已同步**；融资链论已入。**仍 narrow**：A 借用 Hold PT 未重导。 |
| thesis 是否仍是主动买因？ | 是；AMZN/HYPE 新建档完整（非薄壳）。 |
| 可选 upside 误作 base？ | 未发现新污染。LITE FCC、MU 街高 3000、PLTR Barclays 265、HYPE 期权/Payward、META Muse、MSFT Azure>50% 路径均标 aspirational/unverified。 |
| 反向：已证实压在期权？ | **MRVL 正面范例**（FY28 指引进 base 并上调 A/B）。无新 SNPS 式漏升。 |
| 峰值「宽松 B→砍轨」？ | 否。本周无下修；光学/存储回吐贴近轨也不松。 |
| NFLX 10/20 预备？ | 分析有证伪轴+情景；本周补 **§8 检查清单**；街侧 Wells/DB/GS/Barclays/Yorkville 已入源注。 |
| 街带双边？ | VRT Sell 同日；TSM 伪高拒绝；无新漏扫。 |

## C. 流程改动（本周实际落地 ≤5）

1. **街扫执行且正确拒 `--apply`**：TSM 高 1000（疑币种）不采用；VRT LOW_STALE 保留 GLJ Sell $188。skill 写入「LOW_STALE vs Sell」「HIGH 币种/ADR」规则。
2. **方法债纪律**：周检点名的「A 借用他人 PT」须一周内还清或再标 narrow；写入 watch-cycle / self-audit；NBIS 卡+分析续记。
3. **NFLX 10/20 检查清单**：`analysis/NFLX.md` 增 §8，落地后按清单对称重估。
4. **上周规则正例留档**：MRVL ID 当日重估（confirmed↑ / aspirational 仍期权）写入本审计，作节点纪律样板。
5. **lessons.md** 追加两条（方法债；街带 HIGH/LOW_STALE）。

## Notify 建议
无 weaken/break；框架补丁偏运维；唯一 narrow 是上周未还清的方法债。**建议本周不主动短讯**（安静默认）。若用户问起周检，可一句：NBIS 价值轨仍欠自导、其余闭环。
