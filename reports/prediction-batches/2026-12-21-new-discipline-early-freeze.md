# 2026-12-21 NBA 早批 3 场冻结预测（北京时间 01:30 冻结，首场开球前 150 分钟）

公式与纪律见仓库 docs/model-discipline.md：mu=0.85×(主NetRtg−客NetRtg)×avg_pace/100+主场2.2+伤病+休息+三分克制clip(±0.5)，p=0.50+0.90×(Φ(mu/13.5)−0.50)截断[0.18,0.82]。参数未校准，回测 n=240 命中 64.2%、Brier 0.2294，市场参照约 69.8%/0.195；70% 为目标未达到。新纪律累计样本：12-20 首批 4/4、Brier 0.1457，本批为第 5–7 场。研究用，不下注。

数据时效：仓库 warehouse 快照 2026-12-20 23:20 CST 生成（paired_games 414，核心统计截至 12-18），supplemental/context 同 23:20 CST（冻结时约 2.2 小时旧，含 matchup_features 与 8 家 market_compare，2 个历史快照 22:43→23:20 CST）；外部交叉核对 01:35 CST 前后（美东 12-20 上午伤病报告/赔率页）：伤病与 packet 基本一致，更新三处——Dillon Brooks 为 Doubtful（packet Day-To-Day）、Cameron Boozer 为 Doubtful 且已缺席 13 场（packet Out）、Luke Kennard 为 Questionable（packet Out）；篮网 12-12 交易送走 Michael Porter Jr.、引进 Trey Murphy III（仅打 3 场）与 Jordan Poole。首发未确认（RotoWire 预期阵容，WAS/TOR/PHX 仅列 4 人）。

## WAS @ BKN（0022600400，北京时间 12-21 04:00）奇才 @ 篮网
- 模型：mu=+6.18（主队视角），**篮网胜率 65.9%**（奇才 34.1%）
- 输入：NetRtg 主 -5.54 / 客 -6.84，avg pace 98.0，基础项 +1.08，主场 +2.20，伤病 +2.87，休息 0（43.5h vs 44.0h，均非背靠背），三分克制 +0.03
- 伤病：WAS Anthony Davis Questionable/Day-To-Day（背部，上场 12-16、缺席周五对尼克斯，expected cost 2.18）+ Tre Johnson Questionable（膝，cost 0.69）= 2.87，未触封顶；Vukcevic/Champagnie/Watkins 长期缺阵基线已吸收 0。BKN Nolan Traore Out 自 11-20、unweighted，基线已吸收 0；Egor Demin 病愈回名单。
- 市场：packet 8 家去水共识主队 57.3%（区间 57.1–58.9%，让分中位主 -3.5，总分中位 223.5，最优主价 -146 actionnetwork_book_69、最优客价 +134 actionnetwork_book_30）；22:43→23:20 共识/让分不变。外部核对：篮网 -3 至 -3.5、总分 224 附近，与 packet 一致。
- 模型-市场差：+8.6pp（65.9 vs 57.3），mu 6.18 vs 市场让分 3.5 差 2.7 分 → **触发分歧复核**（≥8pp）。

## HOU @ TOR（0022600401，北京时间 12-21 04:30）火箭 @ 猛龙
- 模型：mu=-6.95（主队视角），**火箭胜率 67.7%**（猛龙 32.3%）
- 输入：NetRtg 主 +0.74 / 客 +9.37，avg pace 97.2，基础项 -7.14，主场 +2.20，伤病 -2.30，休息 0（44.5h vs 43.5h），三分克制 +0.29
- 伤病：TOR Scottie Barnes Out（膝，28.1ppg，cost 4.72，上场 12-16）+ Jakob Poeltl Questionable（1.11）+ Jamal Shead Questionable（0.85）+ Jamison Battle Questionable（0.83）= 7.51 → 单队封顶 3.00；Kawhi Leonard 本季仅 2 场（10-23 后缺阵）基线已吸收、Trayce Jackson-Davis unweighted 小权重，均 0。HOU Steven Adams Out（背，unweighted，13.3min/4.0ppg，上场 12-16）估算扣 0.70（按 packet impact/ppg 比例估，非 packet 权重）。净伤病 -3.00+0.70=-2.30。
- 市场：packet 8 家共识主队 27.8%（区间 26.4–28.6%，让分中位主 +7.5，总分 223.5，最优主价 +260 actionnetwork_book_71、最优客价 -290 actionnetwork_book_69）；共识 28.6%→27.8%（-0.87pp），让分不变。外部核对火箭 -7.5 至 -8.5，与 packet 一致。
- 模型-市场差：主队 +4.5pp（32.3 vs 27.8），mu -6.95 vs 市场 -7.5 差 0.55 分 → 未触发。

## PHX @ MEM（0022600402，北京时间 12-21 05:00）太阳 @ 灰熊
- 模型：mu=+7.56（主队视角），**灰熊胜率 69.1%**（太阳 30.9%）
- 输入：NetRtg 主 +5.99 / 客 -0.76，avg pace 98.0，基础项 +5.63，主场 +2.20，伤病 0.00（两队均触封顶），休息 0（均 44.0h），三分克制 -0.27
- 伤病：PHX Collin Gillespie Out（2.18）+ Dillon Brooks Doubtful（外部更新，impact 3.16×0.85=2.69，packet Day-To-Day 口径 1.58）+ Luke Kennard Questionable（外部更新，1.17×0.5=0.59，上场 12-06 部分吸收）= 5.46 → 封顶 3.00；Koa Peat unweighted 小权重、Mark Williams 长期缺阵 0。MEM Ty Jerome Out（21.9ppg，cost 3.62，上场 12-05）+ Cameron Boozer Doubtful（16.6ppg unweighted，已缺席 13 场）→ 封顶 3.00。判断说明：Jerome/Boozer 缺席已逾两周，但灰熊季均 NetRtg +5.99 主要由两人出战期（19/29、16/29 场）构成，近 10 场平均净胜分仅 -0.2，基线未完全吸收，故仍扣封顶；若按“长期缺阵全吸收”不扣，mu=10.56、灰熊 75.5%，与市场差 +12.7pp，属输入口径错误而非模型优势，已修正后冻结。Quinten Post/Karim Lopez/GG Jackson 等 unweighted 在封顶内不另计。
- 市场：packet 8 家共识主队 62.8%（区间 60.3–63.1%，让分中位主 -4.5，总分 220.5，最优主价 -169 actionnetwork_book_30、最优客价 +160 espn_pickcenter_draft kings）；共识 62.6%→62.8%，让分不变。外部核对灰熊 -4.5、总分 220.5–222.5，一致；盘口自 -3.5/-4 升至 -4.5（Brooks/Gillespie 消息后）。
- 模型-市场差：+6.3pp（69.1 vs 62.8），mu 7.56 vs 市场 4.5 差 3.1 分 → 未触发（<8pp 且 <4 分），但为本批第二大分歧。

## 分歧复核
- 0022600400 触发（+8.6pp）：(1) Davis 状态是最大摆动项——Questionable 按 0.5 因子扣 2.18，若确认出战 WAS 扣分降至约 0.69、mu 约 +4.0、篮网约 60.4%，与市场差收窄至约 +3pp；若确认缺阵 mu 约 +8.4、篮网约 70.7%。市场 -3.5 隐含 Davis 出战概率高于 50% 或其真实影响低于 packet 权重。(2) 篮网基线含 Porter Jr.（22 场、20.3ppg）时期数据，12-12 交易后 Murphy 仅 3 场、Poole 新入，当前阵容强度与季均 NetRtg 的偏差未量化；篮网近 10 场净胜分 -0.8 优于季均 -5.54，方向对篮网有利但样本含交易前后混合。(3) SOS 未调整（已知局限）；休息均等；首发未确认；快照 2.2 小时旧且外部核对一致。保留模型，标高风险：分歧主要来自 Davis 出战概率口径，不是市场错价证据。
- 0022600401 未触发：Barnes 缺阵封顶 3 分可能低估其 28.1ppg 影响（packet cost 4.72），Poeltl/Shead/Battle 三名 Questionable 在封顶内摆动；Adams 0.70 为估算。模型比市场略看好猛龙（+4.5pp），主因封顶与火箭 NetRtg 无 SOS 调整。
- 0022600402 未触发但接近：两队均封顶，Brooks 若意外出战 PHX 扣分仍在封顶附近、mu 变化小；Boozer 若复出（Doubtful、缺席 13 场）是灰熊未计入上行。灰熊季均 NetRtg 与近 10 场表现（-0.2）差距是主要不确定性，模型 69.1% 仍高于市场 62.8%，标中高风险。

## 局限
- 参数未校准（0.85/主场2.2/σ13.5/收缩0.90/三分0.20/伤病封顶3.0）；伤病项未回测（无历史赛前记录）。
- NetRtg 无 SOS 调整；交易后阵容（BKN Murphy/Poole、PHX Dejounte Murray 仅 5 场、Jalen Green 12-01 后未出战且不在伤病名单）与季均基线的偏差未量化。
- unweighted 缺阵（Traore、Adams 已估算、Boozer、Post、Peat 等）按基线吸收/封顶内处理，不等于零影响证明。
- 核心统计截至 12-18；赔率慢速快照（小时级）抓不到分钟级移动；首发未确认，Questionable/Doubtful 球员（Davis、Tre Johnson、Poeltl、Shead、Battle、Brooks、Kennard、Boozer）为冻结后摆动项，临场变化另报不改冻结数。
- 本文件为外部执行者冻结记录，2026-12-21 经 Kato 确认提 PR 入库（合并需 Kato 确认）；不是 schema-1.1 inbox 正式预测导入。
