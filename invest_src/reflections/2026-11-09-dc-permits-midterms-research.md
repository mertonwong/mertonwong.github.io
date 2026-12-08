# 专题研究 · 民主党横扫后美国数据中心许可受阻：官方原文、All-In 核对与关注列表影响

- 撰写时间（America/Los_Angeles）：初稿 2026-11-09 16:02–16:25 PT；复核修订 16:29 起，16:45 PT 第二版；16:56 起收尾（方法降级为主观压力权重、另 12 家逐家重导），定稿 17:00 PT。
- 触发：用户 2026-11-09 16:01 PT 的要求。VRT 已于 **16:02:44 PT** 归档（文件时间戳），同批发布 commit a065ac8。初稿和卡片里写的「16:10」「18:30」不是真实时间，已更正。
- 口径标签：**【原文】**本次实际抓取的政府/监管/公司原文，附页码或定位；**【第三方】**卖方、研究机构、媒体；**【压力测试】**本方透明假设，**不是预测**。
- 访问状态：「已读」= 本次 curl/WebFetch 拿到了正文；「受限」= 403/付费墙，只看到摘要或转述，**不当全文用**。
- 排除名单（GOOG、NBIS、AVGO 等）只做风险评估，不构成买入建议。

---

## 0. 一页结论（复核后）

1. **已经生效的硬约束只有选前的得州和俄勒冈，选后还没有任何新暂停令落地。** 得州有两道：一是 ERCOT 暂停 ≥75MW 数据中心的通电审批（ERCOT 原文写明只针对尚未接入的项目），二是 TCEQ 暂停数据中心相关许可的**签发**（州长办公室称处理流程没停，只是不批）。俄勒冈 DEQ 暂停新建/扩建数据中心的空气与排水许可，到 2027-07-01。选后变的是这些暂停能持续多久、会不会扩散。新州长 Hinojosa 原话是「对所有数据中心审批实施暂停——一个禁令——直到立法」（10/22 视频，Texas Tribune 引）。
2. **「在建不受影响」在得州不成立。** ERCOT 原文：暂停对象是「尚未接入 ERCOT 系统」的大负荷数据中心，连已走完 ERCOT 全部流程、只差通电批准的 17 个大负荷（5 年峰值合计 6,608MW，含加密矿场）也被卡住。安全的只有已通电的项目。
3. **「新建一律不批」说过头了。** 宾州行政令走的是附条件路线（自付全部电力基础设施成本、取得地方批准、禁止保密协议）。高盛认为暂停会「短命」。SemiAnalysis 认为附条件只是改价格和条款，真正挡路的是暂停。
4. **量级（只用能核对的数）：** SemiAnalysis（11/1）估 2027 年前 20 州 33.8GW 约四分之三已在建；2028 年美国净增 62.2GW，大部分未开工；得州约占 2028 年增量的 30%；若暂停派全胜，约 30GW 的 2028 年容量暴露；得州暂停如果等到新法生效，比 12 月重启多停 5–9 个月。**初稿里的「美国少 8–12GW → 全球资本开支 3–6% → 各股 1–5%」没有可核对的全球基数，已撤回**，改成 §4 的压力测试。
5. **初稿最大的错误：** MRVL、TSM、COHR、海力士 11/4–11/5 设的条件 A，触发条件是「任一大州正式暂停令」。这个条件**在设立当天就已经满足**（得州 8/3、9/21），只是没被识别出来。初稿又把条件改得更远，这是错的。现已撤回改写，在旧情景和事先写好的暂停情景之间用**主观压力权重 λ=0.6** 重导（λ 不是经证据校准的系数，见 §7；λ 取 0.4–0.8 的区间也列在 §7）：
   - MRVL：A 155→135
   - TSM：A 370→350，B 390→375
   - COHR：A 185→175，B 220→210
   - 海力士：A ₩1,150,000→₩1,050,000
   - 算式见 §7。
6. **另外 12 家已逐家重导（§7.2）**：MU 中周期 EPS 50→47.5，A 600→570；LITE 独立 B 780→745，B 760→745（顺带更正 min 算术）；AVGO 情景 30/40/20/10→28/40/22/10，三法合成 281.2→279.2，A 280 维持；MSFT、AMZN、GOOG、META、NVDA、SNDK、ETN 逐项检查估值锚后 A/B 维持，情景各挪 2 个百分点；NBIS、SPCX 前一版已重算。所有价位都是模型估计，不是精确内在价值，也不是公司指引。
7. **All-In 的「利好云厂、利空新云」是相对判断。** 云厂自己在得州、佐治亚等州也有待建项目。说话人归属已逐段用文字稿上下文核对：能点名确认的标「已核」，靠内容一致性的标「推断」，其余标「无法确定」（见 §5）。

---

## 1. 官方原文证据（本次实际抓取）

### 1.1 Abbott 致 PUCT/ERCOT 信（2026-08-03，2 页 PDF，已读）
来源：https://gov.texas.gov/uploads/files/press/Thomas_Gleeson_Pablo_Vegas_Data_Centers_Directive_Letter_to_PUCT_ERCOT_August_2026_.pdf
- 第 1 页：「…must conduct a comprehensive verification and audit of all data centers advancing through ERCOT's interconnection process **before any additional data centers are approved to move forward**.」
- 第 1 页：ERCOT 正在审约 474GW 接入申请，「Approximately 90 percent of the new power requests are data centers.」
- 第 2 页：「Any data center project that fails to comply with the verification and audit process … must be denied.」
- **范围**：针对正在走接入流程的数据中心。**例外**：信中没有任何对已获许可或已开工项目的豁免文字。**期限**：到审计完成为止，没有写日期。

### 1.2 ERCOT 市场通知 M-A080326-01（8/3，网页，已读）
来源：https://www.ercot.com/services/comm/mkt_notices/M-A080326-01
- 「ERCOT will not notify each Interconnecting … Provider of how any Large Load is classified in the Batch Zero Interconnection Study by August 7, 2026.」
- 后续通知：-02（8/21，PUCT 8/20 批准延期）、-03（8/31 再延）、-04（9/3 发出临时分类）均已读。**这些通知本身没有写「暂停通电」**，通电暂停的原文见 1.3。

### 1.3 ERCOT 向 PUCT 的汇报（8/20，13 页 PDF，已读）
来源：https://www.ercot.com/files/docs/2026/08/20/Batch-Zero-Verification-and-Audit-PUCT-Presentation.pdf
- 第 2 页：「Paused approvals to energize data centers or virtual currency mining facilities (crypto facilities) that are 75 MW or greater」
- 第 7 页：「ERCOT has paused approvals to energize large load data centers and crypto facilities until the Batch Zero eligibility verification is complete」
- 第 7 页（例外）：「ERCOT may approve energization for non-data center large loads. The pause does not impact medium loads [25–75MW] …」
- 第 7 页（规模）：「17 large loads (6,608 MW total peak demand over 5 years) … have finished all ERCOT processes except have not received ERCOT's approval to energize.」
- 第 5 页：「Inclusion in the QSA also does not by itself authorize energization」

### 1.4 ERCOT 董事会材料（9/11，8 页 PDF，已读）
来源：https://www.ercot.com/files/docs/2026/09/11/14-Batch-Zero-Update.pdf
- 第 3 页：重复「Paused approvals to energize … 75 MW or greater」。
- 第 4 页：「ERCOT has paused the energization of new Large Load data centers and crypto mining facilities until the completion of the verification and audit and community impact review.」
- 第 4 页：「Energization pause impacts Large Load data centers and crypto facilities **not yet connected** to the ERCOT system.」
- 第 4 页：资格核查报告和社区影响报告「by December 10, 2026」提交 PUCT。

### 1.5 PUCT 59142 号案卷第 78 项（ERCOT 11/4 提交，17 页 PDF，已读）
来源：https://interchange.puc.texas.gov/Documents/59142_78_1699635.PDF
- 第 5 页：「Although ERCOT has not completed its review, common issues are emerging」（关联关系文件不全、无法证明场地控制、长交期设备、财务担保）；「ERCOT must complete its review this month to file a report with the PUCT on December 10, 2026.」
- 第 7 页（标「PRELIMINARY AS OF 11/5」）：社区影响 RFI 发给 465 个负荷，433 个回复，约 177GW；「All 245 Large Loads (75 MW or greater) responded」；西得州约占申请容量 41%（73GW）。
- **截至 11 月是否仍有效**：这份文件没有重述「暂停」二字，但 9/11 原文写明暂停持续到核查完成，而 11/4 原文写明核查尚未完成。由此**推断**截至 11/4 通电暂停仍在。没有找到任何解除通知。

### 1.6 Abbott 9/21 新闻稿（网页，已读；初稿说抓取 504，今天已能打开）
来源：https://gov.texas.gov/news/post/governor-abbott-directs-tceq-to-halt-data-center-permits
- 「…directed the Texas Commission on Environmental Quality (TCEQ) to halt all permits sought by data centers until the Electric Reliability Council of Texas (ERCOT) completes its audit.」
- 「no state agency shall move forward with regulatory approvals related to data center development until it is acquired.」
- 引语：「Until they do, TCEQ will issue no permits sought by data center projects.」
- 「Next session, Governor Abbott will work with the Legislature to eliminate any financial incentives for data centers.」

### 1.7 TCEQ 回复函（10/19，1 页 PDF，已读）
来源：https://www.tceq.texas.gov/downloads/response/tceq-response-gov-abbott-dc-directive.pdf
- 「TCEQ has paused the issuance of all permits related to the construction or development of infrastructure directly supporting data centers.」
- 「TCEQ staff are screening pending permit applications to determine if they are subject to the directive.」
- 「TCEQ is screening claimed authorizations … and, where possible, is suspending such authorizations for data center activities.」
- **范围**：「直接支撑数据中心的基础设施」的建设/开发许可，含自建电厂的空气许可。**例外**：没有对在建项目的豁免文字。
- **执行细节**（第三方）：FracTracker/Public Citizen 统计 9/21 后 TCEQ 仍有 35 项数据中心相关处理动作；州长新闻秘书称暂停针对「批准而非处理」，且没有批准任何许可。来源：https://www.datacenterdigest.net/fractracker-finds-texas-regulators-kept-processing-data-center-permits-after-abbott-pause/ （已读，二手摘要）。

### 1.8 俄勒冈州长 Kotek 致 DEQ 信（10/9，1 页 PDF，已读）
来源：https://www.opb.org/pdf/100926_GovernorLettertoDEQDataCenterPermitting_1791931532928.pdf
- 「…pause processing and issuance of air or water discharge permit applications until July 1, 2027 that involve new or expanded data center facilities within Oregon.」
- 范围列举：NPDES、WPCF、ACDP、Title V；「This pause should also include processing applications from municipalities seeking to renew or modify wastewater treatment plant facility permits…」
- 性质：「exercise your existing administrative authority and discretion」——是州长的**请求**，不是行政令或法律。
- **执行状态**（第三方）：
  - DEQ 对 DCD 说已暂停签发「new or renewed」数据中心空气与水许可，「applies to both new and pending applications」，但仍在评估怎么执行（https://www.datacenterdynamics.com/en/news/oregon-govenor-tina-kotek-asks-state-environmental-regulator-to-pause-permits-introducing-de-facto-data-center-moratorium/ ，已读）。
  - Calyx 称截至 11/8 DEQ 没有发布执行公告，11/4 版 NPDES 计划里 AWS PDX-80 仍排在 10–12 月（已读，第三方）。
  - 律所 Ballard Spahr 认为：许可齐全的项目不直接受影响，但待批许可、分期园区、许可修改、市政污水许可会被卡（已读）。

### 1.9 宾州 Shapiro 行政令（8/18，新闻稿，已读）
来源：https://www.pa.gov/governor/newsroom/2026-press-releases/governor-shapiro-signs-executive-order-on-data-center-developmen
- GRID 要求开发商「Pay the full cost of new electricity generation, transmission, distribution, and other infrastructure…」；只有作出有约束力承诺**并且**取得地方批准，才审许可；把数据中心移出快审；禁止保密协议。性质是附条件，不是暂停。

### 1.10 Hinojosa 原话
- 「When I am governor I will issue a moratorium — a ban — on all data center approvals until laws can be passed by the Legislature to protect Texans」——10/22 X 视频，Texas Tribune 引（https://www.texastribune.org/2026/11/04/data-center-texas-pause-gina-hinojosa-governor-policies/ ，已读）。
- 「we will have laws to protect Texans, and we need to stop what we are doing with data centers until we have those protections」——Dispute Index 摘自 CNN 访谈（已读，二手）。
- **「已获许可项目可以完成」不是她的原话。** CoreWeave CEO 11/6 致信写的是「the responsible completion of permitted projects」，这是**请求**（Dispute Index 已读）。休斯顿大学讲师 Nancy Sims 对 ABC13 说「You can't really freeze mid-construction」，这是**学者观点**，不是州长表态（已读）。

### 1.11 SEC 原文（用 SEC 要求的 UA 抓取，已读）
- Anthropic S-1/A（11/2）：「Following initial non-cancelable periods ending in January 2027 and March 2027 under the respective agreements, each agreement may be cancelled by either party upon 90 days' advance written notice.」 https://www.sec.gov/Archives/edgar/data/2130357/000162828026068676/anthropicpbc-sx1ax1.htm
- SpaceX 致 SEC 回函（6/1，CORRESP，不是 S-1 正文）：「…a termination provision that allows either party to terminate the agreements with 90 days' notice.」 https://www.sec.gov/Archives/edgar/data/1181412/000162828026039278/filename1.htm
- 含义：Chamath 说的「90 天可退」要在 **2027 年 1 月/3 月的不可取消期结束后**才生效。

## 2. 法律状态与权力结构

| 层级 | 已生效（原文） | 提出未生效 | 竞选承诺/表态 |
|---|---|---|---|
| 联邦 | — | 全国数据中心暂停法案（Sanders/AOC，提案，编号本次未在 congress.gov 核对）；BAAJA 许可改革 11/9 参院以 73–25 通过开始辩论，要求数据中心开发商为电力和电网升级「pay their own way」，特朗普支持（CNBC，已读；初稿写的「≥20MW」在原文里找不到，已删） | Sanders「全国暂停」 |
| 得州 | ERCOT 通电暂停（§1.3–1.5）；TCEQ 许可签发暂停（§1.6–1.7） | ERCOT 12/10 提交报告；**提交报告本身不等于恢复**（SemiAnalysis） | Hinojosa：暂停一切审批直到立法（§1.10）；1/19 就任；州议会常会 1/12–5/31 |
| 俄勒冈 | DEQ 按州长请求暂停（§1.8），执行细节未公告 | — | — |
| 宾州 | GRID 附条件（§1.9） | — | — |
| 佐治亚 | — | — | Bottoms 竞选承诺暂停（Reuters 经 StreetInsider，已读） |
| 俄亥俄 | 年内已暂停受理新的数据中心税收减免申请（Reuters 转述，已读） | — | Acton 当选；大摩称延误风险显著，含一个涉及英伟达的 10GW 项目（Reuters，已读） |
| 密歇根/新墨西哥 | — | — | Frontier Signal 把它们列为新州长支持暂停的五州之一（已读，第三方） |

初稿里有几条本次没有重新打开原文核对，已从正文删除：联邦 EO 14318、SB6/16 TAC 25.194 保证金、Ballotpedia 地方投票统计、得州州众院控制权。

## 3. 项目阶段：哪些「在建」会被卡

| 阶段 | 得州（原文依据） | 俄勒冈 | 风险 |
|---|---|---|---|
| 已通电 | 不在 ERCOT 暂停范围（「not yet connected」才受影响，§1.4） | 许可齐全者不直接受影响（律所解读） | 扩建、加装发电机仍要审批 |
| 已走完 ERCOT 流程、未通电 | **被卡**：17 个、6,608MW（§1.3） | — | 最直接 |
| 在建、自建电厂首期已获批、扩建待批 | TCEQ 暂停覆盖（§1.7）；SemiAnalysis 统计 6 个园区 8.7GW 需要在暂停期内拿空气许可，其中 3 个首期已获批（LinkedIn 帖，已读） | 视为「扩建」 | 分期交付后移 |
| 已开工但许可未齐 | 冻结 | 待批申请冻结 | 新泽西 Vineland（Nebius 为微软供货的项目）开发商 DataOne 因 62 台燃气发电机无空气许可运行，9 月被罚 107 万美元；Aterio 估约 140MW 可能滑到 2027 年（AIStockWire 引 Business Insider，已读） |
| 规划中 | 冻结到立法 | 冻结到 2027-07-01 | 2028 年管线的主要风险 |

## 4. 规模：可核对的数和压力测试

| 来源 | 日期 | 结论 | 访问 | 偏向 |
|---|---|---|---|---|
| SemiAnalysis | 11/1 | 2027 年前 20 州 33.8GW 约四分之三已在建；2028 年美国净增 62.2GW，大部分未开工；**得州约占 2028 年增量 30%**；暂停派全胜则约 30GW 暴露，附条件派约 5.7GW；暂停等到新法生效会多停 5–9 个月 | 付费文，公开部分已读 | 卖数据产品 |
| 高盛 Grimberg | 11/5 | 「any moratoria on data center development to be short-lived」 | Investing.com 已读 | 卖方 |
| 高盛（行业） | 11/7 | 上调美国数据中心建设支出预测：2026/2027/2028 年 800/1000/1250 亿美元；在建 86GW | **只有 KuCoin 转述 CoinDesk**，二手 | 卖方 |
| 高盛（经 Reuters） | 11/4 | 约 45% 规划扩张容量可能受短暂暂停影响；Reuters 已更正，删去对具体州结果的引用 | StreetInsider 已读 | — |
| BMI | 11/5 | 云厂管线增长约 53% 位于新翻蓝州 | DCD 已读 | 宏观研究 |
| Cleanview | 11/4 | 约 41% 规划容量位于新州长可能暂停的州 | DCD 已读 | 「规划」口径水分大 |
| Frontier Signal | 11/5 | 五个暂停州 2027–30 年约 12GW 推迟（6–19GW），自称「a scenario, not a forecast」；作者持有 GOOGL/MSFT/META/NVDA | 已读 | 有持仓 |
| BMO | 11/6 | 空置率 <1%，存量运营商有定价权；DLR 土地储备约 25% 在得州+佐治亚 | Investing.com 已读 | 卖方 |

**撤回说明**：初稿的「美国 2028 年少 8–12GW、约三分之一转移、全球 AI 资本开支推迟 3–6%、尾部 15%」，以及各股「EPS −1%~−5%」，都没有可核对的全球基数和逐家收入拆分。这些数字**全部撤回**。

**【压力测试，不是预测】**
- 基数：得州约占美国 2028 年净增 30% × 62.2GW ≈ 18.7GW（SemiAnalysis）。
- 推迟的折现成本：一份现金流晚一年，按 r=10% 折现损失 r/(1+r) ≈ 9.1%。所以如果一家公司价值里有 x 是「美国新建、会被推迟一年」的部分，价值约减少 0.091·x。
  - x = 5% → −0.5%
  - x = 10% → −0.9%
  - x = 20% → −1.8%
- 如果不是推迟而是永久丢失（项目取消，且需求没有转到别处），损失就是 x 本身。
- 因此结论取决于两个没人能精确回答的问题：每家公司的 x 有多大、推迟和永久丢失各占多少。本文不再给各股精确百分比。

## 5. All-In 原文核对与说话人归属

- 期次：《Midterm Blood Bath, $4T AI Sell Off, Data Center Freeze, What's Next for Trump》，2026-11-07 发布。
- 视频：https://www.youtube.com/watch?v=2v8b062QzTI （已读，含时间戳链接）
- 文字稿：WhipScribe https://podcasts.whipscribe.com/all-in-with-chamath-jason-sacks-friedberg/midterm-blood-bath-4t-ai-sell-off-data-center-freeze-whats-next-for-trump （已读，**无说话人标签**）；HappyScribe 同样无标签。
- 归属方法：
  - **已核**：文字稿里有人点名提问、或回答者被对方直呼其名，能确定是谁。
  - **推断**：没有点名，但和此人前后论点一致。
  - **无法确定**：两者都没有。
  - 时间戳是 WhipScribe 段落起点，和视频可能差几秒；引文是文字稿原句（转写可能有误）。

| 时间 | 说话人 · 归属 | 文字稿原句（节选） | 依据 |
|---|---|---|---|
| [54:32](https://www.youtube.com/watch?v=2v8b062QzTI&t=3272s) | Jason · **已核** | 「She's going to let people build them out until 2028.」「You're obviously connected, I think, Chamath…」 | 向 Chamath 提问；回答者在 [56:10](https://www.youtube.com/watch?v=2v8b062QzTI&t=3370s) 说「my takeaway is, Jason」 |
| [56:10](https://www.youtube.com/watch?v=2v8b062QzTI&t=3370s)–[57:40](https://www.youtube.com/watch?v=2v8b062QzTI&t=3460s) | Chamath · **已核** | 「it benefits the hyperscalers because they have existing capacity. I think it's very bad for the neoclouds because they're renters.」 | 这是对点名 Chamath 的回答，回答中称对方 Jason、称 Friedberg 为第三人；[1:01:06](https://www.youtube.com/watch?v=2v8b062QzTI&t=3666s) 同一段以「all the game theory, Jason」收尾 |
| [57:40](https://www.youtube.com/watch?v=2v8b062QzTI&t=3460s) | 提问者 · **无法确定**；回答属 Chamath | 「Amazon, Meta, Microsoft, Google, SpaceX.」 | 插话者没有点名 |
| [59:14](https://www.youtube.com/watch?v=2v8b062QzTI&t=3554s) | Chamath · **已核**（同一段） | 「SpaceX and Ampropix compute deal has a mutual 90-day out… reprice that compute at the spot rate」 | 不可取消期到 2027 年 1 月/3 月（§1.11），他没提 |
| [1:01:06](https://www.youtube.com/watch?v=2v8b062QzTI&t=3666s)–[1:02:37](https://www.youtube.com/watch?v=2v8b062QzTI&t=3757s) | Jason · **已核** | 「these data centers could be put in Canada, in Mexico… we're going to be a net importer of tokens.」 | 同一段转向点名 Freeberg 提问，主持人角色 |
| [1:02:37](https://www.youtube.com/watch?v=2v8b062QzTI&t=3757s)–[1:06:47](https://www.youtube.com/watch?v=2v8b062QzTI&t=4007s) | Friedberg · **已核** | 「they might ban the use of AI, too」「I think it's much higher than 10%.」 | 被点名提问；[1:06:08](https://www.youtube.com/watch?v=2v8b062QzTI&t=3968s) 回「J. Cal, call me Dr. Doom all you want」 |
| [1:06:08](https://www.youtube.com/watch?v=2v8b062QzTI&t=3968s) | Jason · **已核** | 「I think there's like a 1% chance something crazy like this happens.」 | Friedberg 直接回应「J. Cal」 |
| [1:07:22](https://www.youtube.com/watch?v=2v8b062QzTI&t=4042s)–[1:08:49](https://www.youtube.com/watch?v=2v8b062QzTI&t=4129s) | Sacks · **已核** | 「it's 100% that Democrats are going to make a major push for AI legislation」 | 被问「having been the czar」；Friedberg 回应「Not that binary sack」 |
| [1:09:27](https://www.youtube.com/watch?v=2v8b062QzTI&t=4167s) | Chamath · **已核** | 「No, I don't think this is the priority.」 | 被点名「Chamath. So what's your take」 |
| [1:09:57](https://www.youtube.com/watch?v=2v8b062QzTI&t=4197s) | 插话者 · **无法确定**（内容像 Sacks） | 「What's going to get legislated is a quid pro quo.」 | 没有点名 |
| [1:10:33](https://www.youtube.com/watch?v=2v8b062QzTI&t=4233s)–[1:11:18](https://www.youtube.com/watch?v=2v8b062QzTI&t=4278s) | **推断** Chamath | 「constrain the supply so severely… Meta, Amazon, Google, Microsoft, and SpaceX… the renter class in data centers, as of Tuesday, is very much at risk… Google just took over a Crusoe data center」 | 没有点名；云厂名单（含 SpaceX）与 57:40 一致 |
| [1:12:05](https://www.youtube.com/watch?v=2v8b062QzTI&t=4325s)–[1:14:08](https://www.youtube.com/watch?v=2v8b062QzTI&t=4448s) | Jason · **已核** | 「offshore data centers will be the trend of the next two years」 | 自报风投公司「Launch」 |
| [1:14:08](https://www.youtube.com/watch?v=2v8b062QzTI&t=4448s)–[1:17:37](https://www.youtube.com/watch?v=2v8b062QzTI&t=4657s)（延续到 1:17:37 段前半「I get really worried about 2028」） | **推断（强）** Sacks | 「She does not say that existing projects are protected… projects that are under construction right now don't necessarily have every single permit…」「My base case is that the projects that are fully permitted will get done in 2027」 | 开头称对方「J. Cal」；先讲联邦与州分工；1:22:26 主持人说「Over to you, Sax. Final word」后，被点名者重复同一基准 |
| [1:15:34](https://www.youtube.com/watch?v=2v8b062QzTI&t=4534s) 附和 | **无法确定** | 「I agree with you. She does not say that existing projects are protected.」 | 有一个附和声，没有点名 |
| [1:17:37](https://www.youtube.com/watch?v=2v8b062QzTI&t=4657s)–[1:19:07](https://www.youtube.com/watch?v=2v8b062QzTI&t=4747s) | **推断** Jason | 「I think they're much better off to saying, here's what we want, and extract value from them… Now seems like a pretty brilliant idea, doesn't it, Jamal?」 | 称 Chamath 为「Jamal」（转写误差）；加拿大/墨西哥论点与 1:01:06 一致 |
| [1:19:07](https://www.youtube.com/watch?v=2v8b062QzTI&t=4747s)–[1:21:52](https://www.youtube.com/watch?v=2v8b062QzTI&t=4912s) | Chamath · **推断（强）**，对手方 **推断** Jason | 「This is a spreadsheet… the dollar cost of a GPU hour is going to go through the roof」 vs 「Elon has aligned himself very deeply with the anthropic team」 | 回应「Jamal」的提问 |
| [1:22:26](https://www.youtube.com/watch?v=2v8b062QzTI&t=4946s)–[1:24:02](https://www.youtube.com/watch?v=2v8b062QzTI&t=5042s) | Sacks · **已核** | 「these gigawatt-powered data centers, they cost around $50 billion… by 2028, I would expect that the pipeline will either be closed or significantly reduced」 | 主持人「Over to you, Sax. Final word.」 |

**四人观点差异（可直接转发）**

已核（文字稿里有点名或直呼其名，能确定是谁说的）：
- **Chamath**（[56:56](https://www.youtube.com/watch?v=2v8b062QzTI&t=3416s)、[59:14](https://www.youtube.com/watch?v=2v8b062QzTI&t=3554s)）：限建利好有现成产能的云厂，利空租算力的新云和模型公司；把 SpaceX 也算进云厂，认为它能借 90 天退出条款把给 Anthropic 的算力按现货重新定价。按 Anthropic S-1/A，这个条款要到 2027 年 1 月/3 月不可取消期结束后才生效。
- **Sacks**（[1:07:22](https://www.youtube.com/watch?v=2v8b062QzTI&t=4042s)、[1:22:26](https://www.youtube.com/watch?v=2v8b062QzTI&t=4946s)）：民主党「100%」会大力推 AI 立法；1GW 级数据中心每座约 500 亿美元，到 2028 年管线会关闭或大幅缩小。
- **Jason**（[54:32](https://www.youtube.com/watch?v=2v8b062QzTI&t=3272s)、[1:01:06](https://www.youtube.com/watch?v=2v8b062QzTI&t=3666s)、[1:06:08](https://www.youtube.com/watch?v=2v8b062QzTI&t=3968s)、[1:12:05](https://www.youtube.com/watch?v=2v8b062QzTI&t=4325s)）：以为 Hinojosa 会让项目建到 2028 年（她原话不支持）；数据中心可能搬到加拿大、墨西哥，美国会变成 token 净进口国；离岸数据中心会是未来两年的趋势；Friedberg 担心的极端情形只有约 1% 概率。
- **Friedberg**（[1:02:37](https://www.youtube.com/watch?v=2v8b062QzTI&t=3757s)）：几乎不谈数据中心，担心的是立法限制 AI 本身的开发和使用，概率「远高于 10%」。

推断（没有点名，只按前后论点一致性归属，不能当作确定）：
- 最可能是 Sacks（[1:14:08](https://www.youtube.com/watch?v=2v8b062QzTI&t=4448s)–[1:17:37](https://www.youtube.com/watch?v=2v8b062QzTI&t=4657s)）：她没说在建项目受保护，在建项目未必拿齐每一张许可；许可齐全的项目 2027 年能完成。ERCOT 原文支持「在建也会被卡」。
- 可能是 Jason（[1:17:37](https://www.youtube.com/watch?v=2v8b062QzTI&t=4657s)）：州政府更可能谈条件、榨取价值，而不是一刀切。
- 可能是 Chamath（[1:10:33](https://www.youtube.com/watch?v=2v8b062QzTI&t=4233s)、[1:19:07](https://www.youtube.com/watch?v=2v8b062QzTI&t=4747s)）：供给会被卡得很紧，云厂受益、「租户」风险大；GPU 小时价格会大涨。

无法确定：[57:40](https://www.youtube.com/watch?v=2v8b062QzTI&t=3460s) 的插话、[1:09:57](https://www.youtube.com/watch?v=2v8b062QzTI&t=4197s)「quid pro quo」、[1:15:34](https://www.youtube.com/watch?v=2v8b062QzTI&t=4534s) 的附和声。

文字稿：https://podcasts.whipscribe.com/all-in-with-chamath-jason-sacks-friedberg/midterm-blood-bath-4t-ai-sell-off-data-center-freeze-whats-next-for-trump （无说话人标签）

**节目没讲到的**：ERCOT 通电暂停的原文范围（这才是在建项目最直接的风险）、TCEQ 停的是「批准」而不是「处理」、俄勒冈、宾州的附条件路线、联邦 BAAJA 反向提速。

## 6. 机制（定性）

1. **相对与绝对**：云厂资金成本低、能自带电源、能接手新云的项目（Google 接手 Crusoe 怀俄明园区，这笔交易 6 月就已见报，TechCrunch 已读）。但它们自己在得州也有大量待建项目：微软 Pecos 2GW 自供气园区的州环境许可被暂停，佐治亚 Fairwater 约 636MW 在运行；Google 在得州有到 2027 年的 400 亿美元计划，含 Armstrong、Haskell 两县新园区；Meta El Paso 1GW 需要批 366MW 燃气电厂，且不在 ERCOT 范围（以上均为 Frontier Signal，已读）。
2. **新云**：
   - 微软收紧对 Nebius、IREN、Nscale 项目的监督，内部在讨论还要不要签新的新云合同（Bloomberg 经 Reuters/Investing.com，已读）；不行使在 Nscale 得州园区扩容一倍以上的选择权（同上）。
   - 微软 10/28 把 2026 日历年资本开支从约 1750 亿下调到约 1700 亿，原因是第三方产能延误（CFO 表述，CNBC 计算前值，AIStockWire 已读）。
   - 两份合同都含交付违约终止权，没有使用记录（AIStockWire 引申报文件）。
   - Nebius 没有披露得州站点，站点在新泽西、密苏里、宾州（TIKR，已读）。
3. **稀缺定价**：BMO 称空置率 <1%，25–100MW 交易价格 2022–2026 年复合年增约 15%（已读）。初稿引用的「H100 租金 +26%」没有可打开的原文，已删。
4. **电力与电气设备**：Constellation 上调指引；GE Vernova Q3 订单有机增长 96%，数据中心约占合同燃气吉瓦的 20%（TIKR，已读）。BAAJA 要求数据中心为电网升级付费（CNBC，已读）。
5. **供应链**：受影响的是美国新建的节奏，不是全球需求本身。哪部分是推迟、哪部分是永久丢失，没有可靠数据，所以只做 §4 的压力测试。

## 7. 条件 A 重算（MRVL / TSM / COHR / 海力士）

**时间线**
- 得州暂停是 8/3、9/21 发出的公开文件；俄勒冈是 10/9。
- 这四家的条件 A 是 11/4–11/5 设的，触发条件是「任一大州正式发布暂停令」，当时正文写的是「暂无任何大州正式暂停令」。本系统第一次记录得州暂停是 11/9（grep daily/analysis 可证）。
- 所以**触发条件在设立当天就已满足**，那时算出的 A 是在「没有暂停」这个错误前提下得出的，**作废**。

**重导方法（主观压力权重，不是校准系数）**：旧情景描述的是「没有暂停」的世界，原条件情景是本文件事先写好的「主要州暂停」世界。现在只部分成真：得州、俄勒冈已暂停，弗吉尼亚等其他大州没有。所以把情景概率和估值输入放在两者之间：新 = 旧 + λ ×（条件 − 旧），λ = 0.6。λ 是主观判断，作用是给出偏谨慎的价值位和仓位参考，不是由证据推出的价值损失比例。偏向条件一侧的理由：得州暂停仍在，候任州长承诺全面暂停批准，俄勒冈暂停到 2027-07。不取 1 的理由：其他大州没有暂停，暂停之后发布的公司指引没有下修，2027 年产能约四分之三已在建（SemiAnalysis）。SemiAnalysis 口径下得州约占暂停派暴露容量的 0.62，只作量级参照；两者接近不构成因果推导。以下数值都是模型估计，不是精确内在价值，也不是公司指引。

**λ 敏感度（同一套情景值，只改 λ）**

| 标的 | λ=0.4 | λ=0.6（采用） | λ=0.8 | 旧值 |
|---|---:|---:|---:|---:|
| MRVL 综合 | 144.3 | 138.0 → A 135 | 131.5 | 157.1 → A 155 |
| TSM 合成 | 358.5 | 350.8 → A 350 | 342.7 | 374.2 → A 370 |
| COHR 合成 | 180.4 | 176.3 → A 175 | 172.1 | 188.5 → A 185 |
| 海力士 | ₩1,106,000 | ₩1,071,000 → A ₩1,050,000 | ₩1,035,000 | ₩1,178,571 → A ₩1,150,000 |

### MRVL（§5 三情景：熊/基/牛 = 独立 104/163/222，并购后 96/152/206；综合 = 0.75 × 并购后 + 0.25 × 独立）
- 旧（25/45/30）：并购后 0.25×96 + 0.45×152 + 0.30×206 = 154.2；独立 0.25×104 + 0.45×163 + 0.30×222 = 165.95；综合 0.75×154.2 + 0.25×165.95 = **157.1 → A 155**。
- 原条件 A $125 是按熊市 EPS 单点推的。换成同口径权重约 60/32/8：并购后 122.7、独立 132.3、综合 **125.1**（这组权重是本次反推的，不是原文）。
- 新（λ=0.6：46/37/17 = 25+0.6×35、45−0.6×13、30−0.6×22）：并购后 0.46×96 + 0.37×152 + 0.17×206 = 135.4；独立 0.46×104 + 0.37×163 + 0.17×222 = 145.9；综合 0.75×135.4 + 0.25×145.9 = **138.0 → A 135**（向下取整，和旧口径一致）。
- B 180 不变：B 来自基线 FY28 EPS 6.9 × 28 倍再扣交割摊薄，基线输入（约 195 亿收入）是暂停之后定的，没有下修。
- 剩余条件 A：限建全面兑现回到 **125**；FY28 指引低于 190 亿或稀释 ≥10%，原 140 是比旧 A 低约 10%，按同比例对应约 **120**。

### TSM（EPS 法 490/366/270/221；FCF 法；合成 = 0.6 × EPS 法 + 0.4 × FCF 法）
- 旧（48/24/18/10）：EPS 法 393.7；FCF 法 345；合成 0.6×393.7 + 0.4×345 = **374.2 → A 370**；B = EPS 法 394 → 390。
- 原条件（36/24/30/10，FCF 法收入 −8% → 286）：EPS 法 367.3；合成 **334.8 → 335**。
- 新（41/24/25/10）：EPS 法 0.41×490 + 0.24×366 + 0.25×270 + 0.10×221 = 378.3；FCF 法 345 + 0.6×(286 − 345) = 309.6；合成 0.6×378.3 + 0.4×309.6 = **350.8 → A 350**；**B = 378 → 375**。
- 剩余条件 A 335。

### COHR（EPS 法情景 291/189/115/386；合成 = 0.5 × EPS 法 + 0.25 × 中周期 + 0.25 × FCF 法）
- 旧（20/40/25/15）：EPS 法 220.45；中周期 184；FCF 法 129；合成 110.2 + 46 + 32.25 = **188.5 → A 185**；B = 220。
- 原条件：原文写了「周期下行 25→40、base 40→30」，按它给出的 EPS 法 $200 反推第一项 20→15，下行情景值 115→105。EPS 法 200.25；中周期 154；FCF 法 117；合成 **167.9 → 165**。
- 新（17/34/34/15，下行情景值 109）：EPS 法 0.17×291 + 0.34×189 + 0.34×109 + 0.15×386 = 208.7；中周期 184 + 0.6×(154 − 184) = 166；FCF 法 129 + 0.6×(117 − 129) = 121.8；下行情景值 109 = 115 + 0.6×(105 − 115)；合成 104.35 + 41.5 + 30.45 = **176.3 → A 175**；**B = 208.7 → 210**。
- 剩余条件 A 165（FQ2 经营现金流为负且没有预付抵消，也触发）。

### 海力士（A = 中周期净利 × 10 倍 + 净现金 65 万亿韩元，÷ 约 7 亿股）
- 旧：中周期净利 = 常态化 253 万亿 × 30% ≈ 76 万亿 → 760 + 65 = 825 万亿 → **₩1,178,571 → A ₩1,150,000**。
- 原条件 ₩1,000,000：反推为中周期比例约 25.1%（(700 − 65) ÷ 10 = 63.5 万亿）。
- 新：比例 30% + 0.6 ×（25.1% − 30%）≈ 27.1% → 中周期净利 68.5 万亿 → 685 + 65 = 750 万亿 → **₩1,071,000 → A ₩1,050,000**。
- 情景权重同步：AI 资本开支放缓 15→21、龙头巩固 45→39，即 39/30/21/10。
- B ₩1,350,000 不变（峰值周期纪律线，不由情景加权得出）。剩余条件 A ₩1,000,000。

**剩余条件 A 的触发条件**（任一发生即降到原条件 A；比初稿更近，而不是更远）：
1. 得州暂停延续到 2027-09-30 之后，或扩大到已通电项目的扩建/续期；
2. 佐治亚、俄亥俄、密歇根中**至少一州**在新州长就任后发布正式暂停令；
3. 两家以上大型云厂下调 2027 年资本开支，或把美国许可列为产能下修原因；
4. 联邦暂停法案成法。

### 7.2 另外 12 家逐家重导（11/9 收尾）

方法：先写清每家 A/B 的估值锚，检查政策风险此前是否计入，再判断暂停打到的是哪一格（锚定年份的盈利、倍数，还是情景概率），最后重算或给出维持的依据。不要求机械降价。

| 标的 | 估值锚 | 此前是否计入 | 本次判断 | A/B 前 → 后 | 受益/受损 |
|---|---|---|---|---|---|
| MSFT | A = 21 × FY27E EPS 19.75；B = 离峰约 16% | 否 | FY27 盈利来自现有/在建产能，Pecos 2GW 属更晚增量；推迟资本开支同步推后折旧 | 420/465 → **420/465**；情景 50/27/13/10 → 48/29/13/10 | 相对受益、绝对受损 |
| AMZN | A = 19.5 × FY27E 10.5；B = 22 × 10.5 | 否 | 俄勒冈园区扩建（公开信息，许可状态未核实）、宾州附条件；限建压低资本开支，条件 A 190 不会因此触发 | 205/230 → **205/230**；情景 38/34/16/12 → 36/36/16/12 | 混合 |
| GOOG | A = 约 $16 × 17–18（已对街 FY27 打约 10% 折扣） | 否 | 得州未通电新园区在暂停范围；Cloud 确认推后，资本开支和折旧也推后；10% 折扣覆盖节奏风险 | 280/320 → **280/320**；条件 A 250 保留；情景 33/39/18/10 → 31/41/18/10 | 中性偏负 |
| META | A = 16 × FY27E 34；B = 离峰约 22% | 否 | El Paso 2028 年投产，不进 FY27；Meta 不出租算力，没有稀缺溢价 | 545/620 → **545/620**；情景 35/46/12/7 → 33/48/12/7 | 中性偏负 |
| NVDA | A = 中周期 EPS 7.0–7.5 × 20–22 | 否 | GPU 供给受 CoWoS 约束，推迟表现为订单后移而不是价格崩塌；中周期 EPS 已比 FY27E 低 20–25%；新云渠道风险上升 | 155/190 → **155/190**；情景 33/35/18/8/6 → 31/35/20/8/6 | 受损（新云渠道） |
| AVGO | 三法合成（EPS 法 50% / 分部 25% / 所有者收益 25%） | 部分（11/5 已写「限建推迟」，以为尚未落地） | 再挪 2 点到担保/限建情景：EPS 法 287.4 → 283.4；合成 281.2 → 279.2 | 280/300 → **280/300**；条件 A 245 未触发 | 受损（部署节奏） |
| MU | A = 中周期 EPS 中点 50 × 12 | 否 | 内存是价格接受者，美国需求后移撞上 2028 年新增供给；中周期 EPS 45–55 → 43–52（主观假设，约 −5%，小于海力士，因为 HBM 份额约 18% 对 50%，且 SCA 覆盖更高） | **600 → 570** / 775 → 775；情景 40/27/23/10 → 37/27/26/10 | 受损 |
| SNDK | A = 中周期 EPS × 9；B = 71 × 13.5 | 否 | A 隐含 EPS 66.7，已低于区间下沿 68–71，留有约 2–6% 折扣；企业 SSD 不是主要收入 | 600/960 → **600/960**；情景 40/35/15/10 → 38/37/15/10 | 轻度受损 |
| ETN | A = 中周期 EPS 11.0 × 24（对指引中枢剃 20%） | 剃头本来就覆盖资本开支放缓 | 数据中心订单斜率下降与电网输配电投资上升对冲 | 265/335 → **265/335**；情景 30/40/15/15 → 28/42/15/15 | 混合 |
| LITE | A = 独立价值；B = min(独立 B, 4.5 × MRVL B) | 独立情景已含资本开支放缓 | A：min(320, 4.5 × 135 ≈ 608) = 320。B：MRVL B 没变，换股上限 810；独立 B 按与 COHR 相同比例 780 → 745（主观同业一致性假设）；更正 11/5 的 min 算术（应为 780，不是 760） | 320/760 → **320/745** | 受损（跟随光模块） |
| NBIS | 情景加权 | 前一版已重算 | 主因是微软收紧和 Vineland | 100 → **95** / 120 | 受损 |
| SPCX | 情景加权 | 前一版已重算 | 稀缺定价和许可、政治风险相抵 | 85/110 → **85/110** | 混合 |

所有情景权重合计 100%；权重变动是主观判断，价位是模型估计，不是精确内在价值，也不是公司指引。

## 8. 关注列表结论（摘要）

| 标的 | 结论 | 数字变化 |
|---|---|---|
| MRVL | 旧条件已触发，重导 | A 155→135；B 180；条件 A 125 / 120 |
| TSM | 同上 | A 370→350；B 390→375；条件 A 335 |
| COHR | 同上 | A 185→175；B 220→210；条件 A 165 |
| 海力士 | 同上 | A ₩1,150,000→₩1,050,000；B 不变；条件 A ₩1,000,000 |
| NBIS（排除名单） | 主因是微软收紧和 Vineland，不是选举 | A 100→95（情景 21/32/35/12，加权 ≈ 96.2）|
| SPCX | 稀缺定价和亚利桑那许可、政治风险相抵 | A/B 不变；情景 25/41/22/12，加权约 112 |
| LITE | 独立 B 有限建暴露，B 重导 | A 320；B 760→745（独立 B 780→745；更正 min 算术）|
| META | 中性偏负 | 采用 A 545（10/26 增发后按 16 × 34 推出），表头 560 已对齐 |
| MU | 内存价格接受者，中周期 EPS 下调 | A 600→570；B 775 |
| AVGO（排除名单） | 情景再挪 2 点，合成 281.2→279.2 | A 280 / B 300 维持 |
| MSFT、AMZN、GOOG、META、NVDA、SNDK、ETN | 逐项检查估值锚后维持 | A/B 维持，情景各挪 2 个百分点（见 §7.2） |

## 9. 检验节点
- 11/12 Nebius Q3（Vineland 许可、微软已交付容量、融资）
- BAAJA 参院终表决
- 11/17 英伟达财报
- **12/10 ERCOT 两份报告**；12/17 PUCT 例会
- Abbott 卸任前（1/19 前）是否恢复审批
- 1/12 得州议会开会；**1/19 Hinojosa 就任当天的行政令文本**（是否覆盖已获许可、是否覆盖通电）
- 1 月佐治亚、俄亥俄新州长的行政令
- 1–2 月云厂 2027 年资本开支指引
- 2027 年 1 月/3 月 Anthropic 与 SpaceX 合同不可取消期结束
- 2027-07-01 俄勒冈暂停到期

## 10. 来源与访问状态（11/9 16:30–16:45 PT 检查）

**原文，已读**：§1 列出的 Abbott 8/3 信、9/21 新闻稿、ERCOT 通知 -01/-02/-03/-04、ERCOT 8/20 与 9/11 PDF、PUCT 59142 号第 78 项、TCEQ 10/19 函、俄勒冈 10/9 信、宾州新闻稿、Anthropic S-1/A、SpaceX 回函。

**第三方，已读**：
- SemiAnalysis 公开部分：https://newsletter.semianalysis.com/p/the-datacenter-backlash-goes-bipartisan
- SemiAnalysis LinkedIn：https://www.linkedin.com/posts/semianalysis_we-looked-at-each-texas-site-planning-on-site-activity-7519895839171842048-10aX
- Texas Tribune：https://www.texastribune.org/2026/11/04/data-center-texas-pause-gina-hinojosa-governor-policies/
- ABC13：https://abc13.com/post/governor-elect-gina-hinojosa-vows-ban-future-data-centers-texas/20021143/
- Dispute Index：https://disputeindex.com/cases/hinojosa-texas-data-center-approval-pause
- Reuters（经 StreetInsider）：https://www.streetinsider.com/Reuters/Trumps+midterm+drubbing+demonstrates+the+power+of+data+center+opponents/27284610.html
- 高盛：https://www.investing.com/news/stock-market-news/goldman-sees-major-ai-and-data-center-policy-implications-from-blue-tsunami-5003721
- 微软收紧新云：https://www.investing.com/news/stock-market-news/microsoft-tightens-oversight-of-neocloud-data-center-projects-bloomberg-news-reports-5005281
- BMO：https://www.investing.com/news/stock-market-news/bmo-highlights-data-center-stocks-as-development-risks-rise-5008961
- CNBC：https://www.cnbc.com/2026/11/06/microsoft-moves-to-consolidate-its-relationships-with-neoclouds-in-ai.html ；https://www.cnbc.com/2026/11/09/senate-infrastructure-bill-data-centers.html ；https://www.cnbc.com/2026/11/05/ai-data-centers-midterms-capacity.html ；https://www.cnbc.com/2026/11/05/democrats-data-center-restrictions-midterms.html
- AIStockWire：https://aistockwire.com/blog/microsoft-msft-5-billion-capex-iren-nebius-nbis-satellite-delays-november-2026
- DCD（BMI/Cleanview）：https://www.datacenterdynamics.com/en/news/more-than-half-of-us-hyperscale-data-center-projects-face-regulatory-friction-after-2026-midterm-elections-report/
- DCD（俄勒冈）：https://www.datacenterdynamics.com/en/news/oregon-govenor-tina-kotek-asks-state-environmental-regulator-to-pause-permits-introducing-de-facto-data-center-moratorium/
- Ballard Spahr：https://www.ballardspahr.com/insights/alerts-and-articles/2026/10/oregon-governor-pauses-deq-permits-for-new-and-expanded-data-centers
- Calyx：https://register.calyxos.ai/e/or-kotek-deq-data-center-permit-pause/
- FracTracker 摘要：https://www.datacenterdigest.net/fractracker-finds-texas-regulators-kept-processing-data-center-permits-after-abbott-pause/
- Frontier Signal：https://frontiersignal.ai/p/us-plus-one-hyperscalers-data-centre-pause
- TechCrunch：https://techcrunch.com/2026/11/06/crusoe-sells-troubled-wyoming-data-center-project-to-google/
- TIKR：https://www.tikr.com/blog/ge-vernova-soars-7-as-constellation-raises-guidance-easing-data-center-moratorium-fears ；https://www.tikr.com/blog/nebius-sinks-another-19-as-texas-vote-hits-data-centers-the-hurdle-is-going-to-get-higher
- Fortune：https://fortune.com/2026/11/05/midterm-elections-data-center-construction-big-tech-hinojosa-acton-lance-bottoms/
- NBC：https://www.nbcnews.com/politics/2026-election/democrats-gain-full-control-five-state-governments-expand-power-rcna607433
- TechTarget：https://www.techtarget.com/news/data-center-boom-could-hit-a-political-wall-after-midterms/874019/
- All-In 视频与 WhipScribe/HappyScribe 文字稿（见 §5）

**只有二手转述**：
- 高盛 11/7 行业预测：https://www.kucoin.com/news/flash/goldman-sachs-raises-us-data-center-construction-forecast-despite-texas-moratorium-concerns （CoinDesk 转述）
- Gavin Baker 帖子：https://www.advanceintelligence.ai/story/2026-11-05-05
- 德银 SpaceX：https://www.tokenpost.com/news/investing/51575
- 华尔街见闻转述 SemiAnalysis：https://news.platform.elebank.com/en/post/1003497267/semianalysis-on-the-impact-of-the-us-midterm-elections-on

**受限或已剔除**：
- USA Today（402 付费墙，已从依据中剔除，Hinojosa 原话改用 Texas Tribune）
- GridTilt（页面是 JS 渲染，正文没拿到，改用 ERCOT 原 PDF）
- Utility Dive（403，未作依据）
- Business Insider、Bloomberg 原文（未直接打开，只经 AIStockWire、Reuters 转述）

## 11. 主要不确定性
1. Hinojosa 1/19 行政令的文本：是否豁免已获许可项目、是否覆盖通电审批。
2. 12/10 报告之后，Abbott 卸任前会不会恢复审批。
3. λ = 0.6 是主观压力权重，没有证据能把它校准成价值损失比例；推迟和永久丢失各占多少，没有数据。λ 取 0.4–0.8 时四家的区间见 §7。MU 的 −5%、LITE 的 −4.5% 同样是主观假设。
4. All-In 有 5 段归属是推断或无法确定（见 §5）。
5. 股价表现混有多个因素，无法单独归因于许可风险。

## 12. 修订记录
- 16:02–16:25 PT 初稿。
- 16:29 起复核：
  - 补 §1 官方原文逐条摘录；
  - 撤回无依据的模型数字；
  - 判定旧条件 A 已触发，重导四家 A；
  - All-In 改为分级归属；
  - META 统一为 545；
  - 来源逐个检查访问状态；
  - 修正时间戳。
- 16:56 起收尾：
  - f=0.6 降级为主观压力权重 λ，补 λ 敏感度，FCF/中周期分项改写成显式插值；
  - 另外 12 家逐家重导（§7.2）：MU A 600→570，LITE B 760→745，其余维持并写明依据；
  - COHR 表头公允带对齐为 165–210；
  - All-In 摘要把已核和推断分开。
