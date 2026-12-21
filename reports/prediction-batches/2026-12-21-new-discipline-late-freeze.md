# 2026-12-21 NBA 晚批 7 场冻结预测（北京时间 04:40–05:00 计算冻结，首场 07:00 开球前）

公式与纪律见仓库 docs/model-discipline.md：mu=0.85×(主NetRtg−客NetRtg)×avg_pace/100+主场2.2+伤病+休息(背靠背−1)+三分克制clip(±0.5)，p=0.50+0.90×(Φ(mu/13.5)−0.50)截断[0.18,0.82]。参数未校准，回测 n=240 命中 64.2%、Brier 0.2294，市场参照约 69.8%/0.195；70% 为目标未达到。新纪律累计样本：12-20 首批 4/4、Brier 0.1457，早批为第 5–7 场，本批为第 8–14 场（早批结果未出，不算累计命中）。研究用，不下注。

数据时效：仓库 warehouse 快照 2026-12-20 23:20 CST 生成（paired_games 414，核心统计截至 12-18，packet 23:21 CST repack），supplemental/context 同 23:20 CST（含 matchup_features 与 8 家 market_compare，2 个历史快照 22:43→23:20 CST）；仓库最新提交 12-21 04:01 CST。外部交叉核对 04:44 CST 前后（TalkBasket 转官方伤病报告，更新至美东 12-20 13:15/18:29 UTC，及赔率汇总）：更新四处——MIA Davion Mitchell/Andrew Wiggins 升级 Available（packet Day-To-Day）、MIL Caris LeVert/Nate Ament 降级 Out（packet Day-To-Day）、DET Paul Reed/Javonte Green 为 Questionable（packet Out）、NOP Bryce McGowens Probable（packet Day-To-Day）；其余与 packet 一致，赔率与 packet 共识一致（CLE -7.5、MIA -13.5、OKC -1.5、SAS -10.5、BOS -7.5~-8、GSW -4.5~-5.5、IND -3.5~-5.5）。首发未确认（RotoWire 预期阵容，MIA/DET/BOS/GSW/IND/LAC 仅列 2–4 人）。

伤病口径（与早批一致）：packet expected cost 为准、按外部状态修正因子（Out 1.0/Doubtful 0.85/Questionable·Day-To-Day 0.5/Probable 0.15），单队封顶 3.0；unweighted 但基线内球员（≥10 场）按 impact/ppg≈0.18 估算（如 Curry、Haliburton、Cade、Ingram）；不在球队日志基线内（交易新援/长期未出战，如 LAC Aaron Gordon、GSW Butler/Moody/Porzingis、SAC Simmons）不扣、记为未知；季初仅 3 场者（OKC Jalen Williams/Chet Holmgren/Cason Wallace）基线已吸收不扣。

## UTA @ CLE（0022600403，北京时间 12-21 07:00）爵士 @ 骑士
- 模型：mu=+9.09（主队视角），**骑士胜率 72.5%**（爵士 27.5%）
- 输入：NetRtg 主 -2.33 / 客 -6.71，avg pace 100.1，基础项 +3.72，主场 +2.20，伤病 +3.00，休息 0（均 46.5h），三分克制 +0.17
- 伤病：UTA Darryn Peterson Out（cost 3.11，上场 12-14）+ Josh Green Out（1.10）→ 封顶 3.00；CLE Nae'Qwan Tomlin Out unweighted、不在日志基线，0（未知）。
- 市场：packet 8 家去水共识主队 71.4%（让分中位主 -7.5，总分 237.5）；22:43→23:20 共识 +0.31pp、让分不变。模型-市场差 +1.1pp，未触发。

## SAC @ MIA（0022600404，北京时间 12-21 07:00）国王 @ 热火
- 模型：mu=+16.19，**热火胜率 82.0%（截断上限）**（国王 18.0%）
- 输入：NetRtg 主 +2.19 / 客 -10.91，avg pace 100.6，基础项 +11.20，主场 +2.20，伤病 +2.63，休息 0（均 46.0h），三分克制 +0.16
- 伤病：SAC Keegan Murray Out（2.63，上场 12-16）；Ben Simmons Out unweighted 不在基线 0。MIA Mitchell/Wiggins 外部升级 Available，扣 0（packet Day-To-Day 口径本为 2.69，若按 packet 冻结 mu 约 +13.5、热火约 78%——外部更新是本场最大输入变化）。
- 市场：共识主队 83.4%（主 -13.5，总分 232.5），快照间不变。模型-市场差 -1.4pp（mu 比市场让分多 2.7 分，截断压低概率），未触发。

## OKC @ ATL（0022600405，北京时间 12-21 08:00）雷霆 @ 老鹰
- 模型：mu=+0.97，**老鹰胜率 52.6%**（雷霆 47.4%）
- 输入：NetRtg 主 +2.25 / 客 +2.30，avg pace 99.7，基础项 -0.04，主场 +2.20，伤病 0.00（两队均封顶），休息 -1.00（ATL 背靠背 24.0h，昨胜魔术；OKC 48.0h），三分克制 -0.19
- 伤病：OKC Ajay Mitchell Out（3.13，上场 12-18，ACL/MCL）+ Alex Caruso Out（1.68）+ Jaylin Williams Questionable 估 0.25 → 封顶 3.00；Jalen Williams/Holmgren/Wallace 季初 3 场基线已吸收。ATL Jalen Johnson Out（3.72）+ Aaron Wiggins Out（2.51）+ CJ McCollum Out 估 2.61 → 封顶 3.00。
- 市场：共识主队 49.3%（主 +1.5，总分 224.5），不变。模型-市场差 +3.2pp 但**方向相反**（模型看好老鹰、市场微看好雷霆）→ 触发分歧复核（见下）。

## SAS @ NOP（0022600406，北京时间 12-21 08:00）马刺 @ 鹈鹕
- 模型：mu=-10.49，**马刺胜率 75.3%**（鹈鹕 24.7%）
- 输入：NetRtg 主 -5.52 / 客 +10.00，avg pace 99.6，基础项 -13.14，主场 +2.20，伤病 +0.53，休息 0（均 47.0h），三分克制 -0.08
- 伤病：SAS De'Aaron Fox Out（2.74，上场 12-08）+ Keldon Johnson Out（1.77）+ Tobias Harris Out 估 1.62（仅 3 场、部分基线，封顶内）→ 封顶 3.00。NOP Karlo Matkovic Out（0.89）+ Bennedict Mathurin Out 估 0.91 + Trendon Watford Questionable 估 0.50 + Bryce McGowens Probable 估 0.17 = 2.47。
- 市场：共识主队 22.2%（主 +10.5，总分 226.5），不变。模型-市场差主队 +2.4pp，未触发。

## DET @ BOS（0022600407，北京时间 12-21 09:00）活塞 @ 凯尔特人
- 模型：mu=+9.20，**凯尔特人胜率 72.7%**（活塞 27.3%）
- 输入：NetRtg 主 +9.86 / 客 +3.79，avg pace 97.1，基础项 +5.01，主场 +2.20，伤病 +1.99，休息 0（均 48.5h），三分克制 -0.00
- 伤病：DET Cade Cunningham Out 估 4.36（24.2ppg、15/27 场基线内，上场 11-22）+ Paul Reed Questionable（外部修正，1.12）+ Javonte Green Questionable（0.62）+ Jalen Duren Questionable 估 1.11（仅 3 场）→ 封顶 3.00（Cade 一人即触封顶，Q 三人出战与否在封顶内不改变 mu，是封顶口径的已知迟钝）。BOS Neemias Queta Questionable（1.01）。
- 市场：共识主队 71.8%（主 -8.0，总分 213.5；外部 -7.5），共识 +0.02pp、让分 -0.5。模型-市场差 +0.9pp，未触发。

## GSW @ MIL（0022600408，北京时间 12-21 09:00）勇士 @ 雄鹿
- 模型：mu=-6.14，**勇士胜率 65.8%**（雄鹿 34.2%）
- 输入：NetRtg 主 -10.60 / 客 -0.56，avg pace 99.7，基础项 -8.51，主场 +2.20，伤病 0.00（两队均封顶），休息 0（48.0h vs 49.0h），三分克制 +0.16
- 伤病：GSW Stephen Curry Questionable 估 2.59（28.7ppg unweighted×0.5）+ De'Anthony Melton Q（0.97）+ Draymond Green Q（0.79）+ Gui Santos Q（0.77）→ 封顶 3.00；Butler/Moody/Porzingis Out 不在日志基线 0（未知）。MIL Jaime Jaquez Jr. Out（2.78）+ Myles Turner Out（1.97）+ Nate Ament Out（外部降级，1.30）+ Caris LeVert Out（外部降级，估 0.48）→ 封顶 3.00。
- 市场：共识主队 37.4%（主 +4.5，总分 232.5；外部 GSW -3.5~-5.5），共识向主队 +1.79pp、让分 -1.0（Curry 不确定性）。模型-市场差主队 -3.1pp，未触发。Curry 若确认出战，GSW 扣分降至 2.53、勇士约 64.6%（封顶使摆动被压缩，真实摆动大于此）；若确认缺阵 mu 不变（仍封顶）。

## IND @ LAC（0022600409，北京时间 12-21 11:00）步行者 @ 快船
- 模型：mu=-3.14，**步行者胜率 58.3%**（快船 41.7%）
- 输入：NetRtg 主 -7.00 / 客 +0.02，avg pace 99.7，基础项 -5.95，主场 +2.20，伤病 +0.57，休息 0（LAC 50.0h、IND 75.0h，均非背靠背），三分克制 +0.04
- 伤病：IND Tyrese Haliburton Out 估 3.58（19.9ppg unweighted，上场 12-16）+ Quenton Jackson Out（1.66）→ 封顶 3.00；Johnny Furphy/Braden Smith Questionable 在封顶内。LAC Brandon Ingram Questionable 估 1.50（16.7ppg unweighted×0.5）+ Isaiah Jackson Q（0.55）+ Yanic Konan Niederhauser Q 估 0.38 = 2.43；Aaron Gordon Out（交易新援、未在 LAC 基线）不扣，其复出为未量化上行；Beal/Miller Out 不在基线 0。
- 市场：共识主队 35.9%（主 +5.5，总分 224.5；外部 IND -3.5），不变。模型-市场差主队 +5.8pp、mu 差 2.4 分，未触发（<8pp 且 <4 分），为本批最大分歧：Ingram 若出战 LAC 扣分降至约 0.93、步行者约 62.0%，与市场差收窄；模型更看好快船主因 Haliburton 封顶低估 + IND NetRtg 无 SOS 调整，标中高风险。

## 分歧复核
- 0022600405 触发（方向相反，+3.2pp）：两队 NetRtg 几乎相同、伤病均封顶相抵，模型靠主场 +2.2 减背靠背 1.0 微看好老鹰；市场 OKC -1.5 隐含雷霆当前阵容（SGA 在阵、Ajay/Caruso 缺阵）强于季均基线，或老鹰无 Jalen Johnson/McCollum 的真实扣分超过封顶 3 分。SOS 未调整、首发未确认、快照 5.4 小时旧但外部伤病一致。保留模型，标高风险：这是五五开场次的方向分歧，不是市场错价证据。
- 其余 6 场未触发（差 -3.1~+5.8pp、mu 差均 <4 分）；IND@LAC +5.8pp 与 GSW@MIL Curry 摆动为主要风险项，见各场说明。

## 局限
- 参数未校准（0.85/主场2.2/σ13.5/收缩0.90/三分0.20/伤病封顶3.0/背靠背1.0）；伤病项未回测。封顶使多场对 Q 球员出战与否迟钝（DET/GSW/IND），真实摆动大于模型所示。
- NetRtg 无 SOS 调整；unweighted 估算（Curry/Haliburton/Cade/Ingram 等按 0.18×ppg）非 packet 权重；不在基线者（Gordon、Butler 等）记 0 不等于零影响。
- 核心统计截至 12-18；context/赔率 23:20 CST 快照（冻结时约 5.4 小时旧），外部核对至美东 12-20 下午；赔率慢速快照抓不到分钟级移动；首发未确认，Questionable 球员（Curry、Duren/Reed/Green、Ingram、Queta、Watford 等）为冻结后摆动项，临场变化另报不改冻结数。
- 本文件为外部执行者冻结记录，2026-12-21 经 Kato 确认提 PR 入库（合并需 Kato 确认）；不是 schema-1.1 inbox 正式预测导入。
