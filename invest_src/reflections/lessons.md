# 投资研究 lessons（可泛化）

## 2026-09-15 · 用户异见 · SNPS thesis 框架
- **触发**：用户指出解释像「已关注后的合理化」，不像主动出手 thesis；并追问 agentic 用量收费是否确认。
- **Lesson**：Thesis 必须是**主动买入理由**（接近卖方口径）。管理层探索中的商业模式（如 subscription+consumption）标成 confirmed / aspirational / unverified；aspirational 只能当 **call option**，不得当 base case。无该 upside 时，应直说是略折价的过路费寡头。
- **已补丁**：memory；SNPS analysis/watchlist；[Investment self-audit](sand-workflow:investment-self-audit)、[Investment thesis reflection](sand-workflow:investment-thesis-reflection)、[Investment lesson generalize](sand-workflow:investment-lesson-generalize)；周度自检例行；watch-cycle thesis 纪律。
- **适用范围**：全部关注标的的 thesis 文案与周检；尤其 AI 叙事股。

## 2026-09-15 PT · user pushback · card verdict + analysis depth
- **Trigger:** Homepage `latest_verdict` restated A/B (e.g. MSFT 420/465); analysis stubs ~30 lines; polls diary-appended news.
- **Lesson:** Card = Bayesian business conclusion; deep analysis needs scenarios/probabilities + proactive event coverage; valuation ≠ FCF×avg multiple; polls integrate into thesis or stay quiet.
- **Patched:** memory profile; skill Investment deep analysis; investment-watch-cycle Bayesian section; full-book deep rewrite kicked off.

## 2026-09-21 · 周度自检 · 峰值周期 B 校准滞后
- **触发**：APH（提醒@$80 → 单轨$68）、SNDK（≤~$1600 → B$1000）、GLW（≤$150 → B$130/A$85）均在首次买区提醒后数日内因独立深挖下修操作轨。
- **Lesson**：峰值 AI/光模块/存储（及 A≈B 的质量复合体）必须在**首次买区提醒前**用中周期压缩或街低剃头定 B；深挖未完成则挂保守临时 B 或不挂触发，禁止「宽松 B 提醒 → 事后砍轨」。
- **已补丁**：`investment-watch-cycle` Peak-cycle B pre-alert；本审计表标记 APH/SNDK/GLW=`narrow`；memory 待写入（若 update_state 可用）。
- **适用范围**：LITE/COHR/MU/000660/ALAB/VRT 等周期 β 与光学链；新建关注时先审 B。

## 2026-09-21 · 周度自检 · 街带离群空头同步
- **触发**：NFLX Wells UW PT$57（9/18）已进分析贝叶斯，但 watchlist `street_pt_low` 仍停在共识低~$70 至周检。
- **Lesson**：共识街低–街高之外，**Sell/Underweight 离群 PT 须同日写入 `street_pt_low`（注明来源）**，与分析情景权重更新绑定，避免看板街带滞后。
- **已补丁**：NFLX JSON + analysis 估值表；$57 入库；watch-cycle Street band maintenance 段。
- **适用范围**：全册；尤其媒体/高预期成长股单家大幅降评时。

## 2026-09-22 · 用户异见 · 9/21 上涨归因覆盖不全
- **触发**：用户列出伊朗联大会面意愿、油价跌破 100、中美关税休战延长、10Y 跌破 5%、AI 合作/刹车解除、Muse Agent 叙事、META App Store 第一与市值、INTC/CPU 涨价、Petal 海缆→光纤等，质疑为何盯盘「没查到」。
- **诊断**：静默日志早盘其实写过油价/10Y/Bessent/Muse→CPU；漏在 (1) **用户可见面**几乎只推买区四只，META/INTC/GLW 级叙事未进提醒与标的要闻；(2) 晚间亚盘重写今日总结时 **冲掉美股主因**，只剩港股类比+油价偏稳；(3) 具体机制（联大会面、关税延期、AI 合作机制、App Store #1、CPU 涨价 10%、Petal）未写成可复核句子。
- **Lesson**：大盘归因按清单扫全轴；非买区但盘面叙事级涨跌须进今日总结；亚盘改写保留美股主因块。
- **已补丁**：`market/session_attribution_checklist.md`；`investment-watch-cycle` Session tape 段；美股/开盘前例行提示；memory；回补 `daily/2026-09-21.md` 归因。
- **适用范围**：全部美股盘与开盘前轮询；用户追问「今天为何涨/跌」时先对清单自检。

## 2026-09-23 · 伊朗「未获授权」漏进今日总结
- **漏什么：** 用户指出今日总结未提伊朗侧称外长–Witkoff 接触「未获授权」；当时归因只写霍尔木兹先决条件，未写硬派/国安会对联大旁侧接触的证伪。
- **为何漏：** 扫到「间接会谈 + 否认放弃条件」就停笔，未单列「授权/否决」轴；硬派打脸缓和叙事未升格进大盘归因。
- **改法：** checklist 地缘轴加「证伪/硬派卡位必写」；有「未获授权 / 不会晤元首 / 仅限斡旋转达」须进今日总结人物+机制一句。

## 2026-09-28 · 周度自检 · 多头 aspirational 离群街高同步
- **触发**：SNPS 在 9/25 获 HSBC Hold→Buy、PT **$700**（IP royalty/agentic 商业模式重估），卡片至 9/28 周检才写入 `street_pt_high`；thesis 正确地把用量收费留在期权，但街带/updates 滞后。
- **Lesson**：街带维护必须**双边** — Sell/UW 离群进 `street_pt_low`（既有）；大额 Buy/重估若建立在**未确认** AI/用量变现上，须**同日**进 `street_pt_high` + updates，并显式标 aspirational，**不得**因「我们不把这当 base」就省略街侧记录。
- **已补丁**：SNPS JSON/analysis；`investment-watch-cycle` Street band maintenance；本审计表 SNPS=`narrow`。
- **适用范围**：全册；尤其 EDA/软件/平台股在 Investor Day/分析师重估窗口。

## 2026-10-05 · 周度自检 · 节点后不重估（不对称贝叶斯）
- **触发**：SNPS Investor Day（9/30）落地 FY27 ~+15% 指引与 Amazon 许可+版税合同，卡片只写「A/B 不改」，情景与估值没重算；MU 9/30 财报的分析检查点「SCA 覆盖率」当日未作答（26 份 SCA、>35% 收入至 FY30、约 $320 亿承诺）。
- **Lesson**：分析里点名的贝叶斯节点落地后 1 个交易日内必须重跑情景+估值并逐条回答节点检查清单。框架要对称：未证实叙事降级为期权，**已证实（指引/合同）必须升级进 base**，必要时上调 A/B；峰值周期股可以只调情景权重不松 B，但要写明理由。
- **已补丁**：SNPS 重估（A400/B450）；MU 补录+情景 35→40%；skills `investment-watch-cycle`（Bayesian card updates）、`investment-self-audit`、`investment-deep-analysis`；memory。
- **适用范围**：全册；尤其财报、Investor Day、PDUFA、交付/产品发布等已写进日历的节点。

## 2026-10-05 · 周度自检 · 卖方离群无扫描机制
- **触发**：NBIS 被 Rothschild & Co Redburn 首评 Sell/$84（约 9/21–25），两周未进 `street_pt_low`；9/21 已有同步规则但只靠轮询偶遇。另有 7 只街带漂移。
- **Lesson**：街带同步要有**主动全量扫描**，不能依赖盘中新闻偶遇：开盘前与周检跑 `scripts/street_band_sweep.py`，有 LOW/HIGH_OUTLIER 或近 10 日 Sell/首评即当日写入卡片与 updates。价值轨 A 不得借用他人 PT 当锚（NBIS A=MS $144 是反例）。
- **已补丁**：新脚本；skills `investment-watch-cycle`（Street band maintenance）、`investment-self-audit`；本次 10 只街带补齐；memory。
- **适用范围**：全部美股标的；港/韩/A 暂无脚本源，周检手查。

## 2026-10-12 · 周度自检 · 方法债须一周内还清
- **触发**：上周 NBIS 已标「A 借用 MS Hold $144」待深挖修正，本周仍未重导 → 再标 narrow。
- **Lesson**：周检点名的方法债（尤其价值轨借用他人 PT）必须在**下一周周期内**完成重写，或再次标 `narrow`；不得默认为 holds。轻扫同模式：ARM/INTC 的 A=街低若属显式「地板方法」可保留，但须在 thesis 写明；负 FCF/重资本名不得借 Hold PT。
- **已补丁**：`investment-watch-cycle` Street band；`investment-self-audit`；NBIS 卡/分析续记；本审计表 NBIS=`narrow`。
- **适用范围**：全册价值轨设定；尤其 neocloud/半导体制造期权/无 DCF 锚的名字。

## 2026-10-12 · 周度自检 · 街带 HIGH 币种混入与 LOW_STALE
- **触发**：TSM S&P 高 $1000 无具名美元券商、疑台币目标混入 → 拒用；VRT `LOW_STALE 188→236` 因 GLJ Sell $188 刻意保留 → 不 `--apply`。
- **Lesson**：`--apply` 前区分「漂移应同步」与「离群应保留 / 数据污染应拒绝」。双上市标的 HIGH 远超具名美元高点时先核币种；Sell 离群低于共识低时保留 Sell，勿被共识低抹掉。
- **已补丁**：`investment-watch-cycle` Street band maintenance；本周街扫未 `--apply`（正确）。
- **适用范围**：全部美股街带脚本；ADR/本地股双报价名（TSM 等）。


## 2026-10-18 · 今日总结公司部分太长（用户反馈 + 当日更正）
- **问题：** 今日总结底部「标的要闻」列了大量公司收盘价和一句话点评，和卡片重复，重点被淹没。
- **首轮改错：** 一度把宏观也砍成 3–5 条，用户更正：顶部宏观部分他很喜欢，要保持原样完整。
- **改法：** 宏观（市场情绪、大盘归因、亚盘增量、私募信贷有实质变化时）照旧完整；公司部分改为「重要变化」，只列新进≤B/≤A、涨出买区、A/B/thesis 改动、重大公司事件；区内去重标的、单纯价格刷新、逐家点评不写。非买区的叙事级涨跌写进大盘归因的板块句。
- **已补丁：** investment-watch-cycle SKILL.md 第 4 条；session_attribution_checklist.md 改写纪律；各写 daily 的例行提示词（父代理更新）。

## 2026-10-19 · 周度自检 · 方法债拖三周后在下跌中失效（NBIS）
- **触发**：NBIS 价值轨 A=144 借用大摩 Hold，10/5、10/12 两次周检点名未还；10/14–10/16 因 neocloud 信用冲击连续进区提醒 4 次，提醒建立在借来的 A 和未复核的临时 B 上。
- **Lesson**：方法债不还的代价在压力周兑现——恰好是本方点名的主风险（融资链）落地时，锚还是别人的。周检点名的方法债下一周不还，就由下一次周检**当场重导**；标「临时」的 B 不得单独触发买区提醒（与峰值 B 规则一致）。
- **已补丁**：NBIS 自导 A 100 / B 120 临时（`analysis/NBIS.md`）；今日总结记 A/B 改动；本审计 NBIS=`weaken`。
- **适用范围**：全部负 FCF / 重资本 / 无 DCF 锚的名字；9992（A 锚卖方地板）同类，挂 Q3 业务更新。

## 2026-10-19 · 周度自检 · 命名节点只改卡片不重估（TSM）
- **触发**：TSMC 10/15 Q3 与全年指引上修在亚盘时段落地；亚盘轮询把它当海力士背景，美股卡片只重写 latest_verdict，`analysis/TSM.md` 情景与估值未动，单轨 380 无理由「不改」。
- **Lesson**：节点要有台账和负责人：开盘前核对过去约 24 小时落地的命名节点（含亚盘时段发财报的美股 ADR），写进分析文件才算重估；卡片结论改写不算。
- **已补丁**：`investment-watch-cycle` 第 5 条 Node ledger；self-audit 检查项；TSM 补做（满载 45→52%，单轨 380→390）。
- **适用范围**：TSM/ASML 等跨时区财报；所有 Investor Day / PDUFA / 交付节点。

## 2026-10-19 · 周度自检 · 低质量街源进街带（JLPascual）
- **触发**：开盘前把 JLPascual（个人独立研究、未受监管、报告由大模型起草、公布当日公允值而非 12 个月目标）的 Sell 写入 TSM 街低 262、ASML 街低 749，是把 10/12「保留具名 Sell 离群」规则机械套用。
- **Lesson**：街带离群要过来源质量门槛：受监管券商或成熟独立研究的 12 个月目标价才动带；其余只记 updates/来源注。
- **已补丁**：TSM/ASML 回滚共识低；`street_band_sweep.py` `[LOWQ]` 标签；watch-cycle Source-quality gate。
- **适用范围**：全部美股街带；TipRanks/stockanalysis 新出现的小机构。

## 2026-10-19 · 周度自检 · 因子冲击周的提醒与框架
- **触发**：AI 融资/信用冲击周，10/16 单个美股常规盘 5 次提醒唤醒；电力/光学卡片反复「非公司利空、A/B 不改」，未写二阶需求通道；COHR/LITE/VRT 的 B 是未剃头共识街低。
- **Lesson**：同因子多名进区时，提醒按会话限次、写一条因子说明并逐只标出客户融资这一二阶通道；峰值周期名 B=原始街低不算剃头，下一个财报节点重导（不在下跌中砍）。
- **已补丁**：watch-cycle Factor-day re-alert cap、Factor-shock framing、Raw street-low B；COHR/LITE/VRT notes。
- **适用范围**：AI 硬件/电力/光学/存储全链；利率或信用驱动的板块杀估值周。

## 2026-10-26 周检
- **以节点为期限的方法债不能无限等节点**：节点到期未落地，周检当场用卖方预览与第三方数据重导（9992：官方 Q3 未出，自导 A 120→100）。
- **方法类回溯扫描要机械化**：发现一个「B=街低原值」后靠记忆点名会漏（10/19 漏了 ANET/SNDK/GLW），每周跑 `scripts/method_scan.py`。
- **深穿价值位本身就是节点**：比 A 低 >10% 或在 A 下方且低于整条街带时，市场通常在定价一个我们没写进估值的角度（腾讯：AI 折旧压平两年利润；拼多多：监管与 Temu 收费），1 个交易日内重写 §5 并给条件式 A。
- **跨例行去重**：两个例行覆盖同一窗口时，同一因子只提醒一次（10/22 开盘前情报与美股轮重复）。
- **卖方新主线要对照我们的框架**：New Street 的服务器 CPU 紧缺论直接挑战我们「CPU 只是资金桥」的口径（INTC），因此列 narrow 并在财报节点决定是否写进 base。

## 2026-11-02 周检
- **对称更新要双向**：节点当天好消息升 base，同一份材料证实的坏消息也必须当天动价值位 A；有条件 A 只留给仍未知的事（INTC：毛利率指引 38%、2027 FCF 不转正、摊薄只挂条件，随后单日 −31%）。
- **电话会前的重估是半成品**：写了「尚待补检查点」就必须在下一轮补完，否则卡片结论会错（AMZN 把会员日时点误读为广告失速）。
- **并购传闻是双边节点**：高估值公司拿股票买资产，收购方要算稀释和客户冲突，被收购方改成换股挂钩；两只算一个提醒单位（MRVL/LITE）。
- **台账字段也要机械核对**：卡片 last_analysis_at 和分析表头不同步会让「节点有没有做」的判断失真（ASML 等 6 只），已进 method_scan。

## 2026-11-09 周检
- **没有日期的节点等于没有节点**：分析 §4 写「约 2026-11」，盯盘不会把它当到期事项；CRCL Q3（11/4）整只漏掉、QCOM 只改了卡片。改为每天用 `scripts/earnings_calendar.py` 机械核对，`NODE_MISS` 当天重估分析文件。
- **先剔除一次性再判断超预期**：CRCL 调整后 EBITDA +85% 主要来自 1.82 亿 ARC 代币预售，剔除后同比约 −21%；分析里早就写了「需剔除预售」，但没人执行。
- **价格在 A 下方且低于整条街带，宏观补记不算重写**：海力士 11/5 的补记写在破位前，破位后必须单独写市场在定价什么和有条件 A。
- **适用范围**：所有美股关注名的财报、代币/资产出售类一次性收入；港韩 A 股和加密节点仍需人工写具体日期。

## 2026-11-16 周检
- **自己写的重写条件要机器可读**：BTC「低于 A 10% 须重写」写在散文里，周末触发后只发提醒；价格型条件在分析末尾打 `[重写触发: 价<X]`，`method_scan.py` 扫 `TRIG_HIT`，当天重写。
- **节点前预览已共识的负面变量不再算「待证」**：腾讯 Q3 前四家卖方一致预期经调整经营利润 −1%~−5%、下调 FY27–28 净利，条件 A 留到财报才动是不对称更新；周检把条件 A 升为基准，节点只留检查点。
- **同步要同步到分析表**：`street_band_sweep --apply` 只改卡片，19 张分析表的街带行过期（NVDA 低端 180 vs 130）；用 `sync_street_row.py`，具名离群（TSLA GLJ $25）要手工恢复。
- **适用范围**：加密/港股/无 DCF 的名字的价格型条件；所有「节点日前」周检；任何脚本 `--apply` 前先核具名离群。

## 2026-11-23 周检
- **破 A 不等于「深穿 10%」**：因子冲击周 9 只名字的提醒价低于 A、分析却早于提醒（HOOD 停 10/27、NFLX 10/20）；`method_scan.py` 新增 `A_BREACH_NO_RECHECK`，1 个交易日内写重写或「A 为何不变」（点名新事实落在哪个情景、对称检查、10% 重写线标签）。
- **跨标的节点只改卡片是同一个坑再犯**（TSM 10/19 → 000660 11/17）：卡片结论引用的上游节点（NVDA 财报、BIS 规则）必须同日写入依赖标的 md；重写上游节点时列出依赖标的。
- **脚本会重复踩同一个坑就要改脚本，不是靠记忆**：`--apply` 连续两周覆盖 TSLA GLJ $25，现用 `street_pt_low_pinned` 保护。
- **价格触发的重写不能让 A 追价**：BTC A 71→66→60k 三天内两次，每次都是「加权后挪到现价下方」；价格触发重写必须带非价格锚（ETF 成本带/已实现价格/挖矿成本）并写 A 与锚的距离。
- **情景名里藏着宏观假设时，regime 翻转要重命名**：CRCL 情景 A「利率下行」而市场定价加息；加息对储备收入是正面，下一条宏观新闻会被误读。
- **方向性教训**：NBIS 11/12 在 Q3 后把 A 95→100，11/23 又回 95（过早上调）；好消息节点升 A 前要问「是否还有一个未验证的融资/信用前提」。
- **适用范围**：所有跌破 A 的因子周；有上游 US 节点的亚洲/内存/光学名字；所有会被脚本批量 `--apply` 的字段。

## 2026-12-07 周检（12/8 盒子替换后补记）
- 权威机构警告资产核心属性 → 1 个交易日内重测 thesis，重测前价格提醒只标「thesis 风险」（BTC）；节点改变 base 时卡片 thesis 当轮改写（NVDA）；宏观环境翻转当周全册扫情景（HOOD 复发 CRCL）；定性检查点必须写日期（9992）。

## 2026-12-14 周检
- **恢复可提醒等于新建关注**：取消排除名单后，PDD 用排除前的 10/28 提醒价去重，12/10 跌进 B 区没有提醒，晚了 4 天。可提醒状态变化时写 alert_eligible_since，旧提醒价作废；method_scan 标 STALE_DEDUPE_BASELINE。
- **非财报节点也要机读**：MSTR 的纳斯达克 100 调整写在 §10，但只有财报进了机械日历，节点落地后 3 轮没人回写。指数调整、听证、监管表决、上游财报一律写进卡片 named_nodes，由 earnings_calendar.py 输出 NODE_MISS。
- **台账要随小节一起动**：4 只标的（NVDA、NBIS、SPCX、TSLA）追加了带日期小节但表头没动，PDD、AVGO 的卡片 thesis/摘要在 A/B 改动后停在旧数字（NVDA 12/7 教训的变体）。改为脚本查（SECTION_LAG、CARD_AB_STALE），不靠记忆。
- **去重压住的再破位也要复核**：CRCL 12/11 再次跌破 A，比上次提醒价只低 1.9%，没有提醒，A_BREACH 也就没触发。在 A 下方停留超过 7 天，必须有一段带非价格锚的「A 为何不变」（IN_A_ZONE_STALE）。
- **适用范围**：所有排除名单或观察模式切换的标的；所有带非财报节点的标的（指数、监管、听证、上游）；所有会被追加小节的分析文件。
