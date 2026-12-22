# 2026-12-22 NBA 第三批晚批 5 场冻结预测（北京时间 07:25 冻结，首场 09:00 开球前 95 分钟）

公式与纪律见仓库 docs/model-discipline.md：mu=0.85×(主NetRtg−客NetRtg)×avg_pace/100+主场2.2+伤病+休息(背靠背−1)+三分克制clip(±0.5)，p=0.50+0.90×(Φ(mu/13.5)−0.50)截断[0.18,0.82]，p 均为主队胜率。参数未校准，回测 n=240 命中 64.2%、Brier 0.2294，市场参照约 69.8%/0.195；70% 为目标未达到。新纪律累计样本此前 14 场 11/14（78.6%）、Brier 0.1747，样本小不能宣称达到 70%；本批为累计第 20–24 场（早批 15–19 场已于 06:14 冻结）。研究用，不下注、不给仓位建议。

赛程核对：与任务一致，无变动——北京时间 09:00 PHX@MIN、MEM@NOP、MIL@SAS；11:00 IND@LAL；11:30 DEN@LAC（仓库 schedules/2026-12-22.json，2026-12-22 03:49 CST 抓取，10 场均 Scheduled；外部赛程页一致）。

数据时效：仓库 warehouse 快照 2026-12-22 03:12 CST 生成（paired_games 424，核心统计含截至美东 12-20 的比赛），supplemental/context 同 03:12 CST（冻结时约 4.2 小时旧，含 matchup_features 与 8 家 market_compare，2 个历史快照 02:04→03:12 CST）；packet 03:13 CST repack。外部交叉核对 07:21–07:25 CST（美东 12-21 下午官方伤病报告/赔率汇总，报告时点约 14:15–16:45 ET）：更新六处——PHX Dillon Brooks 改 Out（packet Day-To-Day）、Collin Gillespie 改 Doubtful（packet Out）、Jordan Goodwin 周日已出战且不在报告（packet Day-To-Day，按可用计）；MEM Cameron Boozer 改 Questionable（packet Out，unweighted）；MIL Tyler Herro、Caris LeVert、Kyle Kuzma 均 Out（packet Herro/LeVert Day-To-Day、Kuzma 未列伤病且在预期首发，系 14:15 ET 报告在快照后发布）；LAL Luka Doncic 已移出伤病报告（packet 已不在伤病名单、预期首发一致），Matisse Thybulle Questionable（因子同 Day-To-Day）。SAS Victor Wembanyama（轮休）/Devin Vassell Out 与 packet 一致。赔率外部：PHX@MIN MIN -8.5、MEM@NOP NOP +4.5、IND@LAL LAL -10 与 packet 共识一致；MIL@SAS 外部已由开盘 SAS -15.5 降至 -10.5/−11.5（Wembanyama 轮休消息后，packet 中位 -9.5）；DEN@LAC 外部已由 DEN -9.5 升至 -11.5（ML 约 -478/+373，去水主队约 20.7%，packet 共识 22.9%）。首发未确认（RotoWire 预期阵容，PHX/MEM/NOP/MIL/IND/LAL/LAC 仅列 3–4 人）。

伤病口径（与早批一致）：packet expected cost 为准、按外部状态修正因子（Out 1.0/Doubtful 0.85/Questionable·Day-To-Day 0.5/Probable 0.15），只扣基线未吸收的新发/近期缺阵，单队封顶 3.0；unweighted 但基线内球员（≥10 场且近期在阵）按 impact/ppg≈0.18 估算；不在日志基线内、季初仅数场、或缺阵已久基线大半无其出战者不扣、记为未知。每场另存影子概率（主队视角）：p_noinjury（伤病项置 0）与 p_cap5（单队封顶放宽至 5.0，其余输入不变），因子挖掘第一个验证项，攒 ≥100 场再比较。

## PHX @ MIN（0022600415，北京时间 12-22 09:00）太阳 @ 森林狼
- 模型：mu=+9.49（主队视角），**森林狼胜率 73.3%**（太阳 26.7%）；影子 p_noinjury=73.3%、p_cap5=73.3%（均与主模型相同，两队伤病均触封顶且 cap5 下同为 5.0 相抵）
- 输入：NetRtg 主 +7.28 / 客 -0.41，avg pace 99.0，基础项 +6.47，主场 +2.20，伤病 0.00（两队均触封顶），休息 +1.00（PHX 背靠背 28.0h，昨战 MEM；MIN 72.0h），三分克制 -0.17
- 伤病：MIN Terrence Shannon Jr. Out（cost 2.43，22/29 场、上场 12-10；外部一源称 Questionable、ESPN 报告称 Out，按 Out 计，改 Questionable 合计仍触封顶）+ Bones Hyland Out（1.77，28/29 场、上场 12-18）+ Joan Beringer Out（0.98，25/29 场、上场 12-14）= 5.18 → 封顶 3.00；Anthony Edwards 仅 4 场（上场 10-26）基线已吸收、Donte DiVincenzo 不在日志基线，均 0（未知）。PHX Dillon Brooks Out（外部修正 3.16，27/28 场、上场 12-18）+ Collin Gillespie Doubtful（外部修正 2.18×0.85=1.85，25/28 场、上场 12-14）+ Koa Peat Out 估 0.47（14 场、2.6ppg unweighted×0.18）= 5.48 → 封顶 3.00；Jordan Goodwin 已出战不在报告计 0，Mark Williams 不在基线 0（未知）。
- 市场：packet 8 家去水共识主队 73.7%（区间 73.5–74.8%，让分中位主 -8.5，总分中位 221.5，最优主价 -326 espn_pickcenter_draft kings、最优客价 +275 actionnetwork_book_71）；02:04→03:12 共识 74.0%→73.7%、让分不变。外部核对 MIN -8.5，一致。
- 模型-市场差：-0.4pp（73.3 vs 73.7），mu 9.49 vs 市场 8.5 差 1.0 分 → 未触发。

## MEM @ NOP（0022600416，北京时间 12-22 09:00）灰熊 @ 鹈鹕
- 模型：mu=-5.68，**灰熊胜率 64.7%**（鹈鹕 35.3%）；影子 p_noinjury=31.5%（主队）、p_cap5=40.3%（主队）
- 输入：NetRtg 主 -5.81 / 客 +5.50，avg pace 99.2，基础项 -9.54，主场 +2.20，伤病 +1.61，休息 0（两队均背靠背，MEM 28.0h、NOP 25.0h），三分克制 +0.04
- 伤病：MEM Ty Jerome Out（3.62，19/30 场、上场 12-05，基线六成含其出战期，按第二批 Cade 口径扣）+ Isaiah Stewart Questionable（0.82，24/30 场、昨战出战）+ Quinten Post Out 估 0.63（17 场、3.5ppg unweighted×0.18，上场 12-12）= 5.07 → 封顶 3.00；Cameron Boozer Questionable（16 场、16.6ppg、上场 11-19，缺阵一月基线大半无其出战，复出为未量化上行项，不扣）；GG Jackson（12 场、上场 11-14）/Karim Lopez（7 场）/Lawson Lovering（5 场）/Richie Saunders（不在基线）均 0（未知）。NOP Karlo Matkovic Out（0.89，20/30 场、上场 11-30）+ Trendon Watford Questionable 估 0.50（16 场、5.5ppg unweighted×0.18×0.5，上场 12-18）= 1.39，未触封顶；Michael Porter Jr. Questionable（1.90）仅打 5 场、基线大半无其出战，按早批 Murphy 口径不另计（计入则 NOP 触封顶 3.00、mu 降至约 -7.29、鹈鹕胜率约 31.5%）；Bennedict Mathurin Out（13 场、上场 11-30，基线大半无其出战）不另计，AJ Johnson Day-To-Day 不在 packet，均记未知。
- 市场：8 家共识主队 37.0%（区间 36.6–39.8%，让分中位主 +4.5，总分 225.5，最优主价 +160 espn_pickcenter_draft kings、最优客价 -175 actionnetwork_book_30）。外部核对 NOP +4.5，一致。
- 模型-市场差：主队 -1.7pp（35.3 vs 37.0），mu -5.68 vs 市场 -4.5 差 1.2 分 → 未触发。

## MIL @ SAS（0022600417，北京时间 12-22 09:00）雄鹿 @ 马刺
- 模型：mu=+19.83，**马刺胜率 82.0%**（截断上限，雄鹿 18.0%）；影子 p_noinjury=82.0%、p_cap5=82.0%（均与主模型相同，两队伤病均远超封顶、cap5 下同为 5.0 相抵）
- 输入：NetRtg 主 +10.15 / 客 -10.75，avg pace 99.5，基础项 +17.68，主场 +2.20，伤病 0.00（两队均触封顶），休息 0（两队均背靠背，MIL 24.0h、SAS 25.0h），三分克制 -0.05
- 伤病：SAS Victor Wembanyama Out 轮休（4.83，28/30 场、昨战出战）+ Devin Vassell Out（2.84，28/30 场、昨战出战）+ De'Aaron Fox Out（2.74，22/30 场、上场 12-08）+ Keldon Johnson Out（1.77，25/30 场、上场 12-08）= 12.18 → 封顶 3.00；Jayden Quaintance 不在基线、Maliq Brown 不在 packet，均 0（未知）。MIL Tyler Herro Out（外部修正 3.72，26/30 场、上场 12-16）+ Jaime Jaquez Jr. Out（2.78，24/30 场、上场 12-12）+ Kyle Kuzma Out 估 2.29（25 场、12.7ppg unweighted×0.18，昨战出战，packet 未列）+ Myles Turner Out（1.97，19/30 场、上场 11-28）+ Nate Ament Out（1.29，25/30 场、上场 12-14；外部名单未见 Ament，计入与否不影响封顶）+ Caris LeVert Out 估 0.47（11 场、2.6ppg unweighted×0.18）= 12.52 → 封顶 3.00。
- 市场：packet 8 家共识主队 75.9%（区间 75.1–85.3%，让分中位主 -9.5，总分 224.5，最优主价 -360 actionnetwork_book_49、最优客价 +551 actionnetwork_book_30）；02:04→03:12 共识 75.1%→75.9%、让分 -8.5→-9.5。外部核对：开盘 SAS -15.5，Wembanyama 轮休消息后降至 -10.5/−11.5（ML 约 -467/+360，去水主队约 79.5%）。
- 模型-市场差：主队 +6.1pp（82.0 vs packet 75.9；vs 外部当前约 +2.5pp），但 mu 19.83 vs 市场让分 9.5–11.5 差 8.3–10.3 分（≥4 分）→ **触发分歧复核**。

## IND @ LAL（0022600418，北京时间 12-22 11:00）步行者 @ 湖人
- 模型：mu=+8.90，**湖人胜率 72.1%**（步行者 27.9%）；影子 p_noinjury=70.1%、p_cap5=72.1%（与主模型相同）
- 输入：NetRtg 主 +6.05 / 客 +0.30，avg pace 99.8，基础项 +4.87，主场 +2.20，伤病 +0.90，休息 +1.00（IND 背靠背 24.0h，昨胜 LAC；LAL 49.0h），三分克制 -0.08
- 伤病：IND Quenton Jackson Out（1.66，21/28 场、上场 12-02）+ Braden Smith Day-To-Day（0.29，17/28 场、上场 12-17）= 1.95，未触封顶；Tyrese Haliburton Out 仅 8 场（19.9ppg、上场 12-16，基线大半无其出战）与 Ben Sheppard 仅 1 场均不另计（未知，Haliburton 若按 unweighted 估算计入 IND 将触封顶、湖人胜率升至约 74.5%）。LAL Matisse Thybulle Questionable（0.82，27/28 场、上场 12-18）+ Adou Thiero Day-To-Day 估 0.23（12 场、2.5ppg unweighted×0.18×0.5）= 1.05；Luka Doncic 已移出伤病报告、预期首发，不扣。
- 市场：8 家共识主队 77.1%（区间 76.4–79.2%，让分中位主 -9.75，总分 229.5，最优主价 -400 actionnetwork_book_49、最优客价 +360 actionnetwork_book_71）；快照间共识不变、让分 -9.5→-9.75。外部核对 LAL -10（ML 约 -407/+323），一致。
- 模型-市场差：-5.0pp（72.1 vs 77.1），mu 8.90 vs 市场 9.75 差 0.9 分 → 未触发（差 <8pp、同方向）。

## DEN @ LAC（0022600419，北京时间 12-22 11:30）掘金 @ 快船
- 模型：mu=-5.49，**掘金胜率 64.2%**（快船 35.8%）；影子 p_noinjury=40.2%（主队）、p_cap5=35.8%（主队，与主模型相同）
- 输入：NetRtg 主 -7.04 / 客 -1.14，avg pace 99.1，基础项 -4.98，主场 +2.20，伤病 -1.77，休息 -1.00（LAC 背靠背 24.5h，昨战 IND；DEN 49.5h），三分克制 +0.06
- 伤病：DEN Trevon Brazile Out（1.11，25/26 场、上场 12-17），未触封顶。LAC Aaron Gordon Out（2.35，23/27 场、上场 12-15）+ Isaiah Jackson Day-To-Day（0.53，26/27 场、昨战出战）= 2.88，未触封顶；Yanic Konan Niederhauser 仅 6 场、Bradley Beal/Jordan Miller 不在日志基线，均 0（未知）。
- 市场：packet 8 家共识主队 22.9%（区间 21.6–25.2%，让分中位主 +9.5，总分 234.5，最优主价 +340 actionnetwork_book_71、最优客价 -353 actionnetwork_book_30）；02:04→03:12 共识/让分不变、总分 231.5→234.5。外部核对：让分已升至 DEN -11.5（ML 约 -478/+373，去水主队约 20.7%），较 packet 再向客队移动 2 分。
- 模型-市场差：主队 +12.9pp（35.8 vs packet 22.9；vs 外部当前约 +15.1pp），mu -5.49 vs 市场 -9.5/−11.5 差 4.0–6.0 分 → **触发分歧复核**。

## 分歧复核
- 0022600417 触发（让分差 ≥4 分，概率差 +6.1pp）：分歧来自季均 NetRtg 差 20.9（SAS 24-6、MIL 5-25）与伤病封顶对称相抵——两队未封顶伤病合计均超 12 分，封顶后伤病项为 0、p_noinjury 与主模型相同，但缺阵性质不对称：SAS 是 Wembanyama（28/30 场基线核心）+Vassell 昨战主力今日轮休/新发缺阵，市场让分已由 -15.5 降至 -10.5/−11.5 定价此事；MIL 的 Herro/Jaquez 已缺阵数场、Kuzma 新发缺阵。模型 mu 19.83 远超市场，概率被截断在 82.0% 掩盖了 mu 层面的大分歧。SOS 未调整、首发未确认、快照后伤病更新已修正（Kuzma）。保留模型，标高风险：这是封顶口径与市场定价之争，不是市场错价证据；影子概率已存供因子验证。
- 0022600419 触发（+12.9pp、让分差 4.0–6.0 分）：主因季均 NetRtg 只差 5.9（DEN -1.14、LAC -7.04），模型基础项仅 -4.98，伤病+休息合计再扣主队 2.77 后 mu -5.49；市场定价 DEN 强得多且盘口继续向客队移动（-9.5→-11.5）。反向证据：LAC 近 5 场净评级估 -11.85（0 胜 5 负）、近 10 场 1 胜 9 负，当前状态远弱于季均基线，近况不进 mu；DEN 近 5/10 场净评级估亦为负（-3.25/-3.23），季均 NetRtg 可能低估其阵容完整度（Jokic/Murray 均在阵、伤病仅 Brazile 1.11）。SOS 未调整、首发未确认（LAC 预期阵容仅 4 人）、快照 4.2 小时旧且外部盘口已移动。保留模型，标高风险。
- 0022600415、0022600416、0022600418 未触发（-0.4pp、-1.7pp、-5.0pp）；其中 0416 的 cap5 影子 40.3% 与主模型 35.3% 差 5.0pp（MEM 未封顶 5.07），是本批影子样本中封顶影响最大场；0418 模型低于市场主因季均 NetRtg 差仅 5.7 且 Haliburton 未计入。

## 局限
- 参数未校准（0.85/主场2.2/σ13.5/收缩0.90/三分0.20/伤病封顶3.0/背靠背1.0）；伤病项未回测（无历史赛前记录），影子概率攒满 ≥100 场前不改口径。
- NetRtg 无 SOS 调整；交易后阵容（NOP Porter/Green 场次不满、PHX Murray 仅 6 场、LAC Ingram 11 场）与季均基线的偏差未量化；近况（LAC 连败、MIL 近 5 场 -15.7）不进 mu。
- unweighted 估算（Peat、Post、Watford、Kuzma、LeVert、Thiero 按 0.18×ppg）非 packet 权重；不在基线/基线大半无其出战者（Edwards、DiVincenzo、Mark Williams、Boozer 复出、Porter、Mathurin、Haliburton、Beal 等）记 0 不等于零影响。
- 核心统计含截至美东 12-20 的比赛；context/赔率 03:12 CST 快照（冻结时约 4.2 小时旧），外部核对至美东 12-21 下午；赔率慢速快照抓不到分钟级移动（DEN@LAC、MIL@SAS 盘口已较 packet 移动，见各场）；首发未确认，Questionable/Doubtful 球员（Gillespie、Boozer、Stewart、Porter、Watford、Thybulle、Jackson）为冻结后摆动项，临场变化另报不改冻结数。
- 本文件为外部执行者冻结记录，未提 PR 入库（合并需 Kato 确认）；不是 schema-1.1 inbox 正式预测导入。赛后完整复盘已排 2026-12-22 14:51（nba-20261222-recap，覆盖全天十场）。
