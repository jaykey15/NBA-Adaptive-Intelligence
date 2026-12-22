# 2026-12-22 NBA 第三批早批 5 场冻结预测（北京时间 06:14 冻结，首场 08:00 开球前 106 分钟）

公式与纪律见仓库 docs/model-discipline.md：mu=0.85×(主NetRtg−客NetRtg)×avg_pace/100+主场2.2+伤病+休息(背靠背−1)+三分克制clip(±0.5)，p=0.50+0.90×(Φ(mu/13.5)−0.50)截断[0.18,0.82]，p 均为主队胜率。参数未校准，回测 n=240 命中 64.2%、Brier 0.2294，市场参照约 69.8%/0.195；70% 为目标未达到。新纪律累计样本此前 14 场 11/14（78.6%）、Brier 0.1747，样本小不能宣称达到 70%；本批为累计第 15–19 场。研究用，不下注、不给仓位建议。

赛程核对：与任务一致，无变动——北京时间 08:00 PHI@CHA、NYK@CLE、SAC@ORL；08:30 POR@BKN、CHI@MIA（仓库 schedules/2026-12-22.json，2026-12-22 03:49 CST 抓取，5 场均 Scheduled；外部赛程页一致）。

数据时效：仓库 warehouse 快照 2026-12-22 03:12 CST 生成（paired_games 424，核心统计含截至美东 12-20 的比赛），supplemental/context 同 03:12 CST（冻结时约 3.0 小时旧，含 matchup_features 与 8 家 market_compare，2 个历史快照 02:04→03:12 CST）；packet 03:13 CST repack。外部交叉核对 06:10–06:14 CST 前后（美东 12-21 下午伤病报告/赔率汇总，TalkBasket 转官方报告 09:45 ET 更新、赔率页 15:00–16:45 ET）：伤病与 packet 基本一致，更新五处——PHI Dominick Barlow 为 Probable（packet Day-To-Day）、CLE Peyton Watson 为 Questionable（packet Day-To-Day，因子同 0.5）、BKN Day'Ron Sharpe 为 Doubtful 且 Egor Demin 为 Probable（packet 均 Day-To-Day）、CHI Nic Claxton 为 Probable（packet Day-To-Day）、MIA Andrew Wiggins 为 Questionable（packet Day-To-Day，因子同 0.5）；POR Jrue Holiday Questionable 与 packet 一致。赔率外部与 packet 共识一致（PHI -1.5、CLE -1.5、ORL -11.5、POR -9.5、MIA -7.5）。首发未确认（RotoWire 预期阵容，BKN/CHI 仅列 4 人）。

伤病口径（与第二批一致）：packet expected cost 为准、按外部状态修正因子（Out 1.0/Doubtful 0.85/Questionable·Day-To-Day 0.5/Probable 0.15），只扣基线未吸收的新发/近期缺阵，单队封顶 3.0；unweighted 但基线内球员（≥10 场）按 impact/ppg≈0.18 估算；不在球队日志基线内或季初仅 1–2 场者（CHA Kon Knueppel 1 场、ORL Paolo Banchero 2 场、SAC Ben Simmons、CLE Nae'Qwan Tomlin、POR Vit Krejci/Shaedon Sharpe）不扣、记为未知；交易后仅打 4 场的 BKN Trey Murphy III 与长期缺阵的 Nolan Traore（上场 11-20）、CHI Caleb Wilson（10 场、上场 11-11）不另计——三队伤病合计本已触/近封顶，计入与否不改变主模型 mu（见各场）。每场另存影子概率（主队视角）：p_noinjury（伤病项置 0）与 p_cap5（单队封顶放宽至 5.0，其余输入不变），因子挖掘第一个验证项，攒 ≥100 场再比较。

## PHI @ CHA（0022600410，北京时间 12-22 08:00）76人 @ 黄蜂
- 模型：mu=+2.16（主队视角），**黄蜂胜率 55.7%**（76人 44.3%）；影子 p_noinjury=47.8%、p_cap5=58.1%
- 输入：NetRtg 主 -5.33 / 客 -1.24，avg pace 96.5，基础项 -3.36，主场 +2.20，伤病 +3.00，休息 0（49.0h vs 96.0h，均非背靠背），三分克制 +0.32
- 伤病：PHI Joel Embiid Out（cost 3.66，21/28 场、上场 12-17，新发缺阵）+ Dominick Barlow Probable 估 0.24（8.9ppg unweighted×0.18×0.15）= 3.90 → 封顶 3.00；Rayan Rupert 上场 12-02 基线已吸收、Ariel Hukporti 不在日志基线，均 0（未知）。CHA Kon Knueppel Out 仅 1 场（11-04）基线已吸收 0。
- 市场：packet 8 家去水共识主队 46.7%（区间 44.6–50.6%，让分中位主 +1.5，总分中位 214.5，最优主价 +114 actionnetwork_book_71、最优客价 -106 actionnetwork_book_30）；02:04→03:12 共识 -0.24pp、让分不变。外部核对 PHI -1.5，一致。
- 模型-市场差：+9.0pp（55.7 vs 46.7）且方向相反 → **触发分歧复核**。

## NYK @ CLE（0022600411，北京时间 12-22 08:00）尼克斯 @ 骑士
- 模型：mu=-0.69，**尼克斯胜率 51.8%**（骑士 48.2%）；影子 p_noinjury=43.4%（主队）、p_cap5=53.5%（主队）
- 输入：NetRtg 主 -2.03 / 客 +2.74，avg pace 97.6，基础项 -3.95，主场 +2.20，伤病 +1.80，休息 -1.00（CLE 背靠背 25.0h，昨战 UTA；NYK 72.0h），三分克制 +0.27
- 伤病：NYK Jalen Brunson Out（4.48，28/28 场、上场 12-18，本季首缺）+ Landry Shamet Out（2.53，上场 12-16）+ Miles McBride Out（1.17，上场 12-10）+ Mohamed Diawara/Jordan Clarkson unweighted 估 0.56/0.88 = 9.62 → 封顶 3.00。CLE Peyton Watson Questionable（1.20，昨战出战）；Nae'Qwan Tomlin Out 不在基线 0（未知）。
- 市场：8 家共识主队 52.5%（区间 52.4–56.4%，让分中位主 -1.5，总分 219.5，最优主价 -121 espn_pickcenter_draft kings、最优客价 +120 actionnetwork_book_30）；快照间不变。外部核对 CLE -1.5，一致。
- 模型-市场差：主队 -4.3pp（48.2 vs 52.5），差 <8pp 但方向相反 → **触发分歧复核**。

## SAC @ ORL（0022600412，北京时间 12-22 08:00）国王 @ 魔术
- 模型：mu=+12.36，**魔术胜率 78.8%**（国王 21.2%）；影子 p_noinjury=79.4%、p_cap5=75.1%
- 输入：NetRtg 主 +0.21 / 客 -10.99，avg pace 98.2，基础项 +9.35，主场 +2.20，伤病 -0.37，休息 +1.00（SAC 背靠背 25.0h，昨战 MIA；ORL 48.0h），三分克制 +0.17
- 伤病：ORL Franz Wagner Out（4.43，23/27 场、上场 12-12）+ Goga Bitadze Out（1.14，上场 12-19，新发）= 5.57 → 封顶 3.00；Paolo Banchero 仅 2 场（10-23）基线已吸收，Noah Penda/Jonathan Isaac/Izaiyah Nelson 不在基线，均 0（未知）。SAC Keegan Murray Out（2.63，上场 12-16）；Ben Simmons 不在基线 0。
- 市场：8 家共识主队 81.1%（区间 80.6–81.4%，让分中位主 -11.5，总分 216.5，最优主价 -537 espn_pickcenter_draft kings、最优客价 +410 actionnetwork_book_71）；共识不变、让分中位 -11.75→-11.5。外部核对 ORL -11.5，一致。
- 模型-市场差：-2.3pp（78.8 vs 81.1），mu 12.36 vs 市场 11.5 差 0.9 分 → 未触发。

## POR @ BKN（0022600413，北京时间 12-22 08:30）开拓者 @ 篮网
- 模型：mu=-5.90，**开拓者胜率 65.2%**（篮网 34.8%）；影子 p_noinjury=34.8%（主队，与主模型相同）、p_cap5=35.3%（主队）
- 输入：NetRtg 主 -5.27 / 客 +3.44，avg pace 98.6，基础项 -7.30，主场 +2.20，伤病 0.00（两队均触封顶），休息 -1.00（BKN 背靠背 28.5h，昨胜 WAS；POR 49.5h），三分克制 +0.20
- 伤病：BKN Mikel Brown Jr. Out（2.70，24/28 场、昨战出战，背部/轮休）+ Day'Ron Sharpe Doubtful（外部修正 2.06×0.85=1.75）+ Egor Demin Probable（外部修正 1.98×0.15=0.30）= 4.75 → 封顶 3.00；Trey Murphy III Out（3.47，交易后仅 4 场、昨战出战，基线主要为 Porter Jr. 时期，不另计，计入仍封顶）、Nolan Traore 长期缺阵不另计。POR Damian Lillard Out（3.58，18/28 场、上场 11-25，基线六成含其出战期，按第二批 Cade 口径扣）+ Jrue Holiday Questionable（1.36，上场 12-19）= 4.94 → 封顶 3.00；Vit Krejci/Shaedon Sharpe 不在基线 0（未知）。
- 市场：8 家共识主队 25.5%（区间 25.0–31.8%，让分中位主 +9.5，总分 218.5，最优主价 +285 actionnetwork_book_69、最优客价 -245 actionnetwork_book_30）；02:04→03:12 共识 30.7%→25.5%（-5.2pp）、让分 +7.5→+9.5，向客队大幅移动。外部核对 POR -9.5（自 -6.5 升至 -9.5，BKN 轮休消息后），一致。
- 模型-市场差：主队 +9.3pp（34.8 vs 25.5）→ **触发分歧复核**。

## CHI @ MIA（0022600414，北京时间 12-22 08:30）公牛 @ 热火
- 模型：mu=+9.35，**热火胜率 73.0%**（公牛 27.0%）；影子 p_noinjury=68.5%、p_cap5=73.0%（与主模型相同）
- 输入：NetRtg 主 +2.58 / 客 -4.31，avg pace 101.0，基础项 +5.92，主场 +2.20，伤病 +2.06，休息 -1.00（MIA 背靠背 25.5h，昨胜 SAC；CHI 47.5h），三分克制 +0.17
- 伤病：CHI Jalen Smith Out（2.41，24/28 场、上场 12-18）+ Nic Claxton Probable（外部修正 1.54×0.15=0.23）+ Noa Essengue Questionable（0.35）= 2.99，未触封顶；Caleb Wilson Out（10 场、上场 11-11，基线大半无其出战，不另计，计入则触封顶 3.00、mu 变化 <0.02）。MIA Andrew Wiggins Questionable（0.93，上场 12-16）。
- 市场：8 家共识主队 70.7%（区间 70.0–74.9%，让分中位主 -7.5，总分 235.5，最优主价 -270 actionnetwork_book_69、最优客价 +281 actionnetwork_book_30）；快照间共识/让分不变。外部核对 MIA -7.5（自 -9.5 回落），一致。
- 模型-市场差：+2.3pp（73.0 vs 70.7），mu 9.35 vs 市场 7.5 差 1.9 分 → 未触发。

## 分歧复核
- 0022600410 触发（+9.0pp、方向相反）：分歧几乎全部来自 Embiid 伤病项——无伤病影子黄蜂仅 47.8%（与市场 46.7% 接近），封顶扣 3 分后翻为 55.7%，cap5 更至 58.1%。市场 PHI -1.5 隐含无 Embiid 的 76 人（Maxey/Brown/LeBron 在阵）仍强于黄蜂，即市场对 Embiid 缺阵的定价远低于 packet cost 3.66，或认为季均 NetRtg 低估当前 PHI/高估 CHA（SOS 未调整为已知局限）。反向证据：PHI 近 5 场平均净胜分 -14.6（1 胜 4 负）、CHA 近 5 场 +8.2（4 胜 1 负），但近况不进 mu。休息 PHI 更充足（96h vs 49h，均非背靠背不调分）；首发未确认；快照 3 小时旧且外部伤病/赔率一致。保留模型，标高风险：这是伤病封顶口径与市场定价之争，不是市场错价证据；影子概率已存供因子验证。
- 0022600411 触发（方向相反，-4.3pp）：主因伤病封顶——NYK 伤病未封顶合计 9.62（Brunson 本季首缺+Shamet+McBride），封顶 3 分后模型仍微看好尼克斯；cap5 影子骑士 53.5%，与市场 52.5% 基本一致，说明市场定价接近 cap5 口径。CLE 背靠背 -1 与 Watson Questionable 为次要项；NYK NetRtg +2.74 为 Brunson 全勤基线。SOS 未调整、首发未确认、快照时效无异常。保留模型，标高风险。
- 0022600413 触发（+9.3pp）：两队伤病均封顶相抵（伤病项 0，p_noinjury 与主模型相同），但缺阵性质不对称——BKN 是昨战主力今日轮休（Brown/Murphy）+Sharpe Doubtful 的新发缺阵，市场让分已由 POR -6.5 升至 -9.5；POR 的 Lillard 已缺阵近四周（上场 11-25），基线部分吸收，若按已吸收不扣 Lillard、仅扣 Holiday 1.36，则 mu=-7.54、开拓者 69.1%，与市场差收窄至约 +5.4pp。另 BKN 季均 NetRtg 含 Porter Jr. 22 场、Murphy 仅 4 场，今日两人皆缺，当前阵容弱于基线未量化。BKN 背靠背已扣 1 分；首发未确认（BKN 预期阵容仅 4 人）。保留模型，标高风险：分歧主要来自封顶对称相抵掩盖新发/长期缺阵差异，正是伤病因子验证要攒的样本。
- 0022600412、0022600414 未触发（-2.3pp、+2.3pp）；ORL 场 cap5 影子 75.1% 与主模型 78.8% 差 3.7pp（Franz+Bitadze 未封顶 5.57），是影子样本中封顶影响第二大场。

## 局限
- 参数未校准（0.85/主场2.2/σ13.5/收缩0.90/三分0.20/伤病封顶3.0/背靠背1.0）；伤病项未回测（无历史赛前记录），影子概率攒满 ≥100 场前不改口径。
- NetRtg 无 SOS 调整；交易后阵容（BKN Porter/Murphy、PHI Brown/LeBron 场次不满）与季均基线的偏差未量化。
- unweighted 估算（Barlow、Diawara、Clarkson 按 0.18×ppg）非 packet 权重；不在基线者（Knueppel、Paolo、Simmons、Tomlin、Krejci、Shaedon Sharpe、Hukporti 等）记 0 不等于零影响。
- 核心统计含截至美东 12-20 的比赛；context/赔率 03:12 CST 快照（冻结时约 3.0 小时旧），外部核对至美东 12-21 下午；赔率慢速快照抓不到分钟级移动；首发未确认，Questionable/Doubtful/Probable 球员（Watson、Holiday、Sharpe、Demin、Claxton、Essengue、Wiggins、Barlow）为冻结后摆动项，临场变化另报不改冻结数。
- 本文件为外部执行者冻结记录，未提 PR 入库（合并需 Kato 确认）；不是 schema-1.1 inbox 正式预测导入。
