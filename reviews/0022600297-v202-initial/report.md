# review · 0022600297-v202-initial

- **winner** (missed) ORL 116–91 WAS。冻结主胜概率 56.20%，Brier 0.3158。冻结里面的场地效率基线为主队 -2，人工净修正 +4 后主队 +2。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。
- **score** (mixed) 主WAS112→91（+21），客ORL110→116（-6），以预测减实际。
- **margin** (missed) 预测主队分差 +2，实际 -25，有符号误差 +27。
- **total** (mixed) 总分 222→207，有符号误差 +15。分开核对双方，避免抵消掩盖误差。
- **players** (mixed) Anthony Davis 缺正式出场行，未以零计分。Trae Young 分钟 31.4 (预计 29–37，内)、分 19 (预计 10–23，内)、板 3 (预计 0–5，内)、助 7 (预计 7–13，内)。AJ Dybantsa 分钟 35.75 (预计 31–40，内)、分 16 (预计 15–25，内)、板 6 (预计 5–12，内)、助 3 (预计 3–8，内)。Kyshawn George 分钟 30.017 (预计 30–40，内)、分 13 (预计 13–24，内)、板 5 (预计 3–9，内)、助 4 (预计 2–7，内)。Franz Wagner 分钟 30.267 (预计 32–40，外)、分 23 (预计 19–30，内)、板 4 (预计 4–11，内)、助 6 (预计 4–10，内)。Desmond Bane 分钟 28.767 (预计 30–39，外)、分 7 (预计 15–26，外)、板 3 (预计 2–6，内)、助 5 (预计 3–7，内)。Jalen Suggs 分钟 28.267 (预计 25–38，内)、分 11 (预计 7–17，内)、板 8 (预计 2–8，内)、助 11 (预计 2–7，外)。Anthony Black 缺正式出场行，未以零计分
- **quarters** (mixed) Q1实际ORL30–21WAS，原文 27–28: ORL early offense versus WAS initial rim cover. Monitor first eight seconds.；Q2实际ORL38–17WAS，原文 29–26: explore ORL without Wagner or Bane on ball and WAS bench length.；Q3实际ORL27–30WAS，原文 29–28: watch adjusted nail help, weak-side threes and Davis short rolls.；Q4实际ORL21–23WAS，原文 27–28: in a one-possession ending check turnovers, help calls, rebounds and late fouls.
- **tactics** (mixed) 奇才可在乔治接应和迪班萨切入之间互相创造（Q2 9:27及9:02），但缺少原模型依赖的杨—戴维斯组合。魔术在Q2开段用卡特二世给瓦格纳做内外接应，并由瓦格纳、萨格斯、贝恩连续给杰文·卡特创造远投。ORL 纵向接应和外线传导并存，半场68–38。达席尔瓦替补22分，五人配对限制和完整防守策略仍不可由文字回合确认。
- **injuries** (missed) 05:00 北京时间官方报告确认戴维斯因病缺阵、布莱克因背伤缺阵。原版预计戴维斯30–38分钟，临场任务账本标 missed，属于开球前可得但更新遗漏。杨31.4分钟19分7助攻，奇才没有实际执行预测依赖的杨—戴维斯组合。
- **pressure** (mixed) 实际缺阵不满足原正常条件，原奇才+2对实际−25。；奇才33.33%没有触及预设≤32%。；戴维斯未出场，无法检验魔术如何防其触球。；布莱克缺阵触发，但魔术第二节38分，风险未实现。；达席尔瓦22分、6三分，超过预设18分或4三分条件；不能从单场把外线手感全归因于牵制。；缺一致口径回合数。

- E02 预计分钟及轮换 · NBA 在预计开球前一小时已确认戴维斯缺阵，赛前初版使用旧报告，临场未追加。冻结的+4修正含内线压力和首侧护框假设，不能事后以固定扣分声称已预测正确。
- E15 无法可靠归因 · 局部回合能确认球与得分如何转移；完整阵容时序、首发起点和防守策略仍不足以单独判定因果。

## 证据逐项验收

NBA 在预计开球前一小时已确认戴维斯缺阵，赛前初版使用旧报告，临场未追加。冻结的+4修正含内线压力和首侧护框假设，不能事后以固定扣分声称已预测正确。

EV_STRENGTH｜missed｜原冻结判断：Season ORL −4.17 in 17, WAS −5.63 in 19 with ORL modest raw edge.。实际主队分差 -25。冻结主胜概率 56.20%，Brier 0.3158。冻结里面的场地效率基线为主队 -2，人工净修正 +4 后主队 +2。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_RECENT_FORM｜missed｜原冻结判断：ORL last10 −2.11, WAS −9.58; last5 reverses relative direction, ORL −6.44 and WAS around −0.60.。实际主队分差 -25。冻结主胜概率 56.20%，Brier 0.3158。冻结里面的场地效率基线为主队 -2，人工净修正 +4 后主队 +2。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_VENUE_REST｜missed｜原冻结判断：ORL away 6–4, WAS home 3–6. Both latest Nov 24 independently confirmed in NBA team calendars.。实际主队分差 -25。冻结主胜概率 56.20%，Brier 0.3158。冻结里面的场地效率基线为主队 -2，人工净修正 +4 后主队 +2。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_FOUR_FACTORS｜mixed｜原冻结 Orlando estimated TOV/poss about 16.0% season; Washington at home allows roughly 31.8% ORB. Venue matchup is asymmetric.。本场主队三分 33.33%，客队 47.37%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_PLAYERS｜mixed｜逐个区间对账见 players。05:00 北京时间官方报告确认戴维斯因病缺阵、布莱克因背伤缺阵。原版预计戴维斯30–38分钟，临场任务账本标 missed，属于开球前可得但更新遗漏。杨31.4分钟19分7助攻，奇才没有实际执行预测依赖的杨—戴维斯组合。；实际字段：/final_score/home；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_LINEUPS_PAIRS｜unknown｜原冻结判断：Top WAS five +11.63 over 321 reported possessions, ORL Black starter unit +8.00 over 140. Four pair cells retained.。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_PLAYTYPES｜not_testable｜原冻结：Both teams’ team playtype tracking or comparable PPP missing; screen actions are tactical hypotheses.。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_SHOT_ZONES｜mixed｜原冻结 ORL allows 174/460 noncorner threes; WAS last meeting 22/39 all threes is a high-tail observed outcome.。本场主队三分 33.33%，客队 47.37%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_INJURY_HISTORY｜not_testable｜原冻结：Historical health trajectory has no admitted anchors; most recent published report checked separately.。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_ORL_INJ｜mixed｜05:00 北京时间官方报告确认戴维斯因病缺阵、布莱克因背伤缺阵。原版预计戴维斯30–38分钟，临场任务账本标 missed，属于开球前可得但更新遗漏。杨31.4分钟19分7助攻，奇才没有实际执行预测依赖的杨—戴维斯组合。；实际字段：；来源：FROZEN,RESULT,INJ_UPDATE；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_ORL_SWEENEY｜unknown｜原冻结判断：Sweeney identified Washington's size and prior three-point conversion as rematch problems and discussed improving how Orlando attacks its defense.。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_ORL_POST｜unknown｜原冻结判断：After Detroit, Sweeney said Orlando needed to improve how it performed at home.。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_ORL_PORTER｜unknown｜原冻结判断：Porter explained his choice to join Orlando, highlighting ties to Banchero.。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_WAS_INJ｜mixed｜05:00 北京时间官方报告确认戴维斯因病缺阵、布莱克因背伤缺阵。原版预计戴维斯30–38分钟，临场任务账本标 missed，属于开球前可得但更新遗漏。杨31.4分钟19分7助攻，奇才没有实际执行预测依赖的杨—戴维斯组合。；实际字段：；来源：FROZEN,RESULT,INJ_UPDATE；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_WAS_KEEFE｜unknown｜原冻结判断：Keefe said the staff is still working out which combinations fit and wants to use depth.。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_WAS_GEORGE｜unknown｜原冻结判断：George attributed his larger on-ball role to additional opportunity, prior reps and team trust.。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_WAS_POST｜unknown｜原冻结判断：FLM preview reproduces Keefe's post-Boston comments that the first half fell below the level his team showed later.。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_ID｜supported｜同一NBA game_id与主客队匹配，正式预测早于实际跳球。；实际字段：/game_id,/away_team,/home_team；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_KNOWLEDGE｜unknown｜原冻结回读：ORL 0022600052 Q2 turnover observation and WAS 0022600053 role intent available before cutoff.。本场可追溯反例或支持点：在戴维斯缺阵的这场，奇才原定杨—戴维斯内线组合未执行。乔治—迪班萨Q2有互相助攻突破，但实际91分，魔术用替补外线与多点接应拉开。下一场先核对戴维斯状态及备用内外组合，在实际名单齐备前不借用原先首发组合优势。。类比只在相似人员/回合条件下再检验。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_MATCHUP｜missed｜原冻结判断：Analyst scenario shifts baseline WAS 111–113 by +1 to WAS scoring and −3 to ORL scoring: Washington interior and Orlando initiation under missing Banchero and uncertain Black.。实际主队分差 -25。冻结主胜概率 56.20%，Brier 0.3158。冻结里面的场地效率基线为主队 -2，人工净修正 +4 后主队 +2。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

EV_MARKET｜not_testable｜原冻结：Public moneyline event matched for Predict and Polymarket; neither view established freshness of the displayed moneyline.。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据

## 球员战术角色验收

奇才可在乔治接应和迪班萨切入之间互相创造（Q2 9:27及9:02），但缺少原模型依赖的杨—戴维斯组合。魔术在Q2开段用卡特二世给瓦格纳做内外接应，并由瓦格纳、萨格斯、贝恩连续给杰文·卡特创造远投。ORL 纵向接应和外线传导并存，半场68–38。达席尔瓦替补22分，五人配对限制和完整防守策略仍不可由文字回合确认。

WAS_ROLE_1｜执行：unknown；影响：unknown；冻结角色 primary_initiator（Young has playmaking proxy but historical Dybantsa-first intent unconfirmed.）。Trae Young 31.4分钟、7助攻、3板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

WAS_ROLE_2｜执行：unknown；影响：unknown；冻结角色 secondary_initiator（Dybantsa wing drive and George's larger on-ball opportunities are plausible secondary routes.）。AJ Dybantsa 35.75分钟、3助攻、6板；Kyshawn George 30.017分钟、4助攻、5板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

WAS_ROLE_3｜执行：unknown；影响：unknown；冻结角色 pick_roll_handler（Young/Davis is a projected route; tracking and assignment share unavailable.）。Trae Young 31.4分钟、7助攻、3板；AJ Dybantsa 35.75分钟、3助攻、6板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

WAS_ROLE_4｜执行：unknown；影响：unknown；冻结角色 primary_finisher（Davis recent scoring, rim access and foul pressure support candidate.）。冻结候选无可配对的正式球员行。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

WAS_ROLE_5｜执行：unknown；影响：unknown；冻结角色 off_ball（George can space or handle while Sarr rolls; no direct role split.）。Kyshawn George 30.017分钟、4助攻、5板；Alex Sarr 29.067分钟、1助攻、4板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

WAS_ROLE_6｜执行：unknown；影响：unknown；冻结角色 defensive_assignment（Davis and Sarr provide help and size; no exact opponent matchup verified.）。Alex Sarr 29.067分钟、1助攻、4板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

WAS_ROLE_7｜执行：unknown；影响：unknown；冻结角色 development_priority（George and Dybantsa minutes support a question about developmental reps; no new coach assignment.）。AJ Dybantsa 35.75分钟、3助攻、6板；Kyshawn George 30.017分钟、4助攻、5板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

ORL_ROLE_1｜执行：unknown；影响：unknown；冻结角色 primary_initiator（Wagner is a plausible first creator given Banchero out and latest assists, not tracked.）。Franz Wagner 30.267分钟、6助攻、4板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

ORL_ROLE_2｜执行：unknown；影响：unknown；冻结角色 secondary_initiator（Bane and conditional Black provide second-side handling; relief shifts if Black sits.）。Desmond Bane 28.767分钟、5助攻、3板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

ORL_ROLE_3｜执行：unknown；影响：unknown；冻结角色 pick_roll_handler（Suggs or Wagner could initiate screens; no direct PnR share.）。Jalen Suggs 28.267分钟、11助攻、8板；Franz Wagner 30.267分钟、6助攻、4板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

ORL_ROLE_4｜执行：unknown；影响：unknown；冻结角色 primary_finisher（Wagner volume and Carter roll candidate; paint length may shift finishing to kickouts.）。Franz Wagner 30.267分钟、6助攻、4板；Wendell Carter Jr. 27.267分钟、4助攻、7板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

ORL_ROLE_5｜执行：unknown；影响：unknown；冻结角色 off_ball（Bane and da Silva likely stretch help; one shooting result does not define usage.）。Desmond Bane 28.767分钟、5助攻、3板；Tristan da Silva 26.967分钟、2助攻、4板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

ORL_ROLE_6｜执行：unknown；影响：unknown；冻结角色 defensive_assignment（Suggs pressure and Carter rim candidate; precise primary matchups need actual recording.）。Jalen Suggs 28.267分钟、11助攻、8板；Wendell Carter Jr. 27.267分钟、4助攻、7板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

ORL_ROLE_7｜执行：unknown；影响：unknown；冻结角色 development_priority（Richardson and da Silva potential minutes beneficiaries; no development directive verified.）。Jase Richardson 3.533分钟、0助攻、0板；Tristan da Silva 26.967分钟、2助攻、4板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.

## 结构化明细

```json
{
  "assessment": {
    "injuries": {
      "finding": "05:00 北京时间官方报告确认戴维斯因病缺阵、布莱克因背伤缺阵。原版预计戴维斯30–38分钟，临场任务账本标 missed，属于开球前可得但更新遗漏。杨31.4分钟19分7助攻，奇才没有实际执行预测依赖的杨—戴维斯组合。",
      "verdict": "missed"
    },
    "margin": {
      "finding": "预测主队分差 +2，实际 -25，有符号误差 +27。",
      "verdict": "missed"
    },
    "players": {
      "finding": "Anthony Davis 缺正式出场行，未以零计分。Trae Young 分钟 31.4 (预计 29–37，内)、分 19 (预计 10–23，内)、板 3 (预计 0–5，内)、助 7 (预计 7–13，内)。AJ Dybantsa 分钟 35.75 (预计 31–40，内)、分 16 (预计 15–25，内)、板 6 (预计 5–12，内)、助 3 (预计 3–8，内)。Kyshawn George 分钟 30.017 (预计 30–40，内)、分 13 (预计 13–24，内)、板 5 (预计 3–9，内)、助 4 (预计 2–7，内)。Franz Wagner 分钟 30.267 (预计 32–40，外)、分 23 (预计 19–30，内)、板 4 (预计 4–11，内)、助 6 (预计 4–10，内)。Desmond Bane 分钟 28.767 (预计 30–39，外)、分 7 (预计 15–26，外)、板 3 (预计 2–6，内)、助 5 (预计 3–7，内)。Jalen Suggs 分钟 28.267 (预计 25–38，内)、分 11 (预计 7–17，内)、板 8 (预计 2–8，内)、助 11 (预计 2–7，外)。Anthony Black 缺正式出场行，未以零计分",
      "verdict": "mixed"
    },
    "pressure": {
      "finding": "实际缺阵不满足原正常条件，原奇才+2对实际−25。；奇才33.33%没有触及预设≤32%。；戴维斯未出场，无法检验魔术如何防其触球。；布莱克缺阵触发，但魔术第二节38分，风险未实现。；达席尔瓦22分、6三分，超过预设18分或4三分条件；不能从单场把外线手感全归因于牵制。；缺一致口径回合数。",
      "verdict": "mixed"
    },
    "quarters": {
      "finding": "Q1实际ORL30–21WAS，原文 27–28: ORL early offense versus WAS initial rim cover. Monitor first eight seconds.；Q2实际ORL38–17WAS，原文 29–26: explore ORL without Wagner or Bane on ball and WAS bench length.；Q3实际ORL27–30WAS，原文 29–28: watch adjusted nail help, weak-side threes and Davis short rolls.；Q4实际ORL21–23WAS，原文 27–28: in a one-possession ending check turnovers, help calls, rebounds and late fouls.",
      "verdict": "mixed"
    },
    "score": {
      "finding": "主WAS112→91（+21），客ORL110→116（-6），以预测减实际。",
      "verdict": "mixed"
    },
    "tactics": {
      "finding": "奇才可在乔治接应和迪班萨切入之间互相创造（Q2 9:27及9:02），但缺少原模型依赖的杨—戴维斯组合。魔术在Q2开段用卡特二世给瓦格纳做内外接应，并由瓦格纳、萨格斯、贝恩连续给杰文·卡特创造远投。ORL 纵向接应和外线传导并存，半场68–38。达席尔瓦替补22分，五人配对限制和完整防守策略仍不可由文字回合确认。",
      "verdict": "mixed"
    },
    "total": {
      "finding": "总分 222→207，有符号误差 +15。分开核对双方，避免抵消掩盖误差。",
      "verdict": "mixed"
    },
    "winner": {
      "finding": "ORL 116–91 WAS。冻结主胜概率 56.20%，Brier 0.3158。冻结里面的场地效率基线为主队 -2，人工净修正 +4 后主队 +2。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。",
      "verdict": "missed"
    }
  },
  "errors": [
    {
      "code": "E02",
      "finding": "NBA 在预计开球前一小时已确认戴维斯缺阵，赛前初版使用旧报告，临场未追加。冻结的+4修正含内线压力和首侧护框假设，不能事后以固定扣分声称已预测正确。",
      "kind": "available_but_missed",
      "source_ids": [
        "FROZEN",
        "RESULT",
        "PBP",
        "INJ_UPDATE"
      ]
    },
    {
      "code": "E15",
      "finding": "局部回合能确认球与得分如何转移；完整阵容时序、首发起点和防守策略仍不足以单独判定因果。",
      "kind": "uncertain",
      "source_ids": [
        "PBP",
        "RESULT"
      ]
    }
  ],
  "evidence_review": {
    "checks": [
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "原冻结判断：Season ORL −4.17 in 17, WAS −5.63 in 19 with ORL modest raw edge.。实际主队分差 -25。冻结主胜概率 56.20%，Brier 0.3158。冻结里面的场地效率基线为主队 -2，人工净修正 +4 后主队 +2。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_STRENGTH",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "missed"
      },
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "原冻结判断：ORL last10 −2.11, WAS −9.58; last5 reverses relative direction, ORL −6.44 and WAS around −0.60.。实际主队分差 -25。冻结主胜概率 56.20%，Brier 0.3158。冻结里面的场地效率基线为主队 -2，人工净修正 +4 后主队 +2。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_RECENT_FORM",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "missed"
      },
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "原冻结判断：ORL away 6–4, WAS home 3–6. Both latest Nov 24 independently confirmed in NBA team calendars.。实际主队分差 -25。冻结主胜概率 56.20%，Brier 0.3158。冻结里面的场地效率基线为主队 -2，人工净修正 +4 后主队 +2。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_VENUE_REST",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "missed"
      },
      {
        "actual_result_paths": [
          "/team_stats/home/three_pct",
          "/team_stats/away/three_pct"
        ],
        "finding": "原冻结 Orlando estimated TOV/poss about 16.0% season; Washington at home allows roughly 31.8% ORB. Venue matchup is asymmetric.。本场主队三分 33.33%，客队 47.37%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。",
        "item_id": "EV_FOUR_FACTORS",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/final_score/home"
        ],
        "finding": "逐个区间对账见 players。05:00 北京时间官方报告确认戴维斯因病缺阵、布莱克因背伤缺阵。原版预计戴维斯30–38分钟，临场任务账本标 missed，属于开球前可得但更新遗漏。杨31.4分钟19分7助攻，奇才没有实际执行预测依赖的杨—戴维斯组合。",
        "item_id": "EV_PLAYERS",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：Top WAS five +11.63 over 321 reported possessions, ORL Black starter unit +8.00 over 140. Four pair cells retained.。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_LINEUPS_PAIRS",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：Both teams’ team playtype tracking or comparable PPP missing; screen actions are tactical hypotheses.。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_PLAYTYPES",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "not_testable"
      },
      {
        "actual_result_paths": [
          "/team_stats/home/three_pct",
          "/team_stats/away/three_pct"
        ],
        "finding": "原冻结 ORL allows 174/460 noncorner threes; WAS last meeting 22/39 all threes is a high-tail observed outcome.。本场主队三分 33.33%，客队 47.37%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。",
        "item_id": "EV_SHOT_ZONES",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：Historical health trajectory has no admitted anchors; most recent published report checked separately.。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_INJURY_HISTORY",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "not_testable"
      },
      {
        "actual_result_paths": [],
        "finding": "05:00 北京时间官方报告确认戴维斯因病缺阵、布莱克因背伤缺阵。原版预计戴维斯30–38分钟，临场任务账本标 missed，属于开球前可得但更新遗漏。杨31.4分钟19分7助攻，奇才没有实际执行预测依赖的杨—戴维斯组合。",
        "item_id": "EV_ORL_INJ",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "INJ_UPDATE"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：Sweeney identified Washington's size and prior three-point conversion as rematch problems and discussed improving how Orlando attacks its defense.。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_ORL_SWEENEY",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：After Detroit, Sweeney said Orlando needed to improve how it performed at home.。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_ORL_POST",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：Porter explained his choice to join Orlando, highlighting ties to Banchero.。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_ORL_PORTER",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "05:00 北京时间官方报告确认戴维斯因病缺阵、布莱克因背伤缺阵。原版预计戴维斯30–38分钟，临场任务账本标 missed，属于开球前可得但更新遗漏。杨31.4分钟19分7助攻，奇才没有实际执行预测依赖的杨—戴维斯组合。",
        "item_id": "EV_WAS_INJ",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "INJ_UPDATE"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：Keefe said the staff is still working out which combinations fit and wants to use depth.。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_WAS_KEEFE",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：George attributed his larger on-ball role to additional opportunity, prior reps and team trust.。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_WAS_GEORGE",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：FLM preview reproduces Keefe's post-Boston comments that the first half fell below the level his team showed later.。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_WAS_POST",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [
          "/game_id",
          "/away_team",
          "/home_team"
        ],
        "finding": "同一NBA game_id与主客队匹配，正式预测早于实际跳球。",
        "item_id": "EV_ID",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "supported"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结回读：ORL 0022600052 Q2 turnover observation and WAS 0022600053 role intent available before cutoff.。本场可追溯反例或支持点：在戴维斯缺阵的这场，奇才原定杨—戴维斯内线组合未执行。乔治—迪班萨Q2有互相助攻突破，但实际91分，魔术用替补外线与多点接应拉开。下一场先核对戴维斯状态及备用内外组合，在实际名单齐备前不借用原先首发组合优势。。类比只在相似人员/回合条件下再检验。",
        "item_id": "EV_KNOWLEDGE",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "原冻结判断：Analyst scenario shifts baseline WAS 111–113 by +1 to WAS scoring and −3 to ORL scoring: Washington interior and Orlando initiation under missing Banchero and uncertain Black.。实际主队分差 -25。冻结主胜概率 56.20%，Brier 0.3158。冻结里面的场地效率基线为主队 -2，人工净修正 +4 后主队 +2。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_MATCHUP",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "missed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：Public moneyline event matched for Predict and Polymarket; neither view established freshness of the displayed moneyline.。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_MARKET",
        "lesson": "当戴维斯缺阵或分钟受限，且杨、乔治和迪班萨仍属实际轮换时；失效条件：戴维斯恢复、首发或持球结构改变，或两个可比场次出现相反进攻证据",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "not_testable"
      }
    ],
    "summary": "NBA 在预计开球前一小时已确认戴维斯缺阵，赛前初版使用旧报告，临场未追加。冻结的+4修正含内线压力和首侧护框假设，不能事后以固定扣分声称已预测正确。"
  },
  "game_id": "0022600297",
  "hypothesis_checks": {
    "H1": {
      "finding": "戴维斯未出场，组合未执行。奇才仍有35.44%罚球出手率，乔治—迪班萨有可见突破接应，但没有形成预测的得分下限。",
      "verdict": "missed"
    },
    "H2": {
      "finding": "魔术52–37领先总篮板，Q2 Bitadze篮下终结和多点接应可见。总篮板不能验证29%进攻篮板阈值，前8秒和二次得分机制仍须单独标记。",
      "verdict": "mixed"
    },
    "H3": {
      "finding": "布莱克缺阵而魔术Q2得到38分，瓦格纳和贝恩均给杰文·卡特送出助攻。分段效率与相同阵容的失误样本未经独立核实。",
      "verdict": "missed"
    }
  },
  "media_intelligence": {
    "impact_summary": "官方结果和实有赛后报道补充事实。未读取可确认发言原文处按实际缺口记录，不从赛后媒体倒推赛前可知性。",
    "pregame_checks": [
      {
        "finding": "05:00 北京时间官方报告确认戴维斯因病缺阵、布莱克因背伤缺阵。原版预计戴维斯30–38分钟，临场任务账本标 missed，属于开球前可得但更新遗漏。杨31.4分钟19分7助攻，奇才没有实际执行预测依赖的杨—戴维斯组合。",
        "item_id": "ORL_INJ",
        "source_ids": [
          "RESULT",
          "INJ_UPDATE"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "Sean Sweeney的赛前材料保留原意；本场回合不足以证实所述机制。",
        "item_id": "ORL_SWEENEY",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "finding": "Sean Sweeney的赛前材料保留原意；本场回合不足以证实所述机制。",
        "item_id": "ORL_POST",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "finding": "Kevin Porter Jr.的赛前材料保留原意；本场回合不足以证实所述机制。",
        "item_id": "ORL_PORTER",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "finding": "05:00 北京时间官方报告确认戴维斯因病缺阵、布莱克因背伤缺阵。原版预计戴维斯30–38分钟，临场任务账本标 missed，属于开球前可得但更新遗漏。杨31.4分钟19分7助攻，奇才没有实际执行预测依赖的杨—戴维斯组合。",
        "item_id": "WAS_INJ",
        "source_ids": [
          "RESULT",
          "INJ_UPDATE"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "Brian Keefe的赛前材料保留原意；本场回合不足以证实所述机制。实际出场见正式球员行。",
        "item_id": "WAS_KEEFE",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "finding": "Kyshawn George的赛前材料保留原意；本场回合不足以证实所述机制。实际出场见正式球员行。",
        "item_id": "WAS_GEORGE",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "finding": "Brian Keefe的赛前材料保留原意；本场回合不足以证实所述机制。",
        "item_id": "WAS_POST",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      }
    ],
    "teams": [
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Sean Sweeney video page located; statement text unavailable",
            "query_or_page": "site:nba.com/magic \"Orlando Magic\" Orlando Magic vs Washington Wizards November 28 2026 postgame coach or team recap",
            "status": "unavailable"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "核对 NBA 终场来源。比赛报道、计分簿或标题不算原始访谈。",
            "query_or_page": "https://statsdmz.nba.com/pdfs/20261128/20261128_ORLWAS_book.pdf",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "报道确认戴维斯因病缺阵、达席尔瓦6记三分、杰文·卡特半场17分，并报道奇才赛后宣布换帅。换帅时点不用于解释场内因果。",
            "query_or_page": "https://www.reuters.com/sports/basketball/magic-roll-over-wizards-after-losing-previous-two-meetings--flm-2026-11-29/",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Jevon Carter / Jalen Suggs video pages found without readable transcript",
            "query_or_page": "\"Orlando Magic\" Orlando Magic vs Washington Wizards November 28 2026 postgame player interview locker room player media November 28 2026",
            "status": "unavailable"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "official_action",
            "id": "ORL_FINAL",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "team",
            "source_ids": [
              "LEAGUE"
            ],
            "speaker": "NBA",
            "statement_summary": "正式终场 ORL 116–91 WAS。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          },
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "ORL_REPORT",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "reporter",
            "source_ids": [
              "REPORT"
            ],
            "speaker": "Reuters / Field Level Media",
            "statement_summary": "报道确认戴维斯因病缺阵、达席尔瓦6记三分、杰文·卡特半场17分，并报道奇才赛后宣布换帅。换帅时点不用于解释场内因果。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Sean Sweeney video page located; statement text unavailable",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com \"Orlando Magic\" Orlando Magic vs Washington Wizards November 28 2026 postgame media availability coach video",
            "source_ids": [],
            "status": "unavailable"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Jevon Carter / Jalen Suggs video pages found without readable transcript",
            "phase": "postgame_player",
            "query_or_page": "\"Orlando Magic\" Orlando Magic vs Washington Wizards November 28 2026 postgame player interview locker room player media November 28 2026",
            "source_ids": [],
            "status": "unavailable"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "未使用可作为球队独立赛后声明的正文；官方联盟赛果另列。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/magic \"Orlando Magic\" Orlando Magic vs Washington Wizards November 28 2026 postgame coach or team recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "报道确认戴维斯因病缺阵、达席尔瓦6记三分、杰文·卡特半场17分，并报道奇才赛后宣布换帅。换帅时点不用于解释场内因果。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.reuters.com/sports/basketball/magic-roll-over-wizards-after-losing-previous-two-meetings--flm-2026-11-29/",
            "source_ids": [
              "REPORT"
            ],
            "status": "found"
          }
        ],
        "summary": "赛后四类渠道已定向检索；采访文本不足。比分和回合解释以官方档案为基础。",
        "team": "ORL"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "已定向搜索球队赛后页面；没有可逐段核验的本场采访正文进入研究。",
            "query_or_page": "site:nba.com/wizards \"Washington Wizards\" Orlando Magic vs Washington Wizards November 28 2026 postgame coach or team recap",
            "status": "searched_no_relevant"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "核对 NBA 终场来源。比赛报道、计分簿或标题不算原始访谈。",
            "query_or_page": "https://statsdmz.nba.com/pdfs/20261128/20261128_ORLWAS_book.pdf",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "报道确认戴维斯因病缺阵、达席尔瓦6记三分、杰文·卡特半场17分，并报道奇才赛后宣布换帅。换帅时点不用于解释场内因果。",
            "query_or_page": "https://www.reuters.com/sports/basketball/magic-roll-over-wizards-after-losing-previous-two-meetings--flm-2026-11-29/",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "query_or_page": "\"Washington Wizards\" Orlando Magic vs Washington Wizards November 28 2026 postgame player interview locker room player media November 28 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "official_action",
            "id": "WAS_FINAL",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "team",
            "source_ids": [
              "LEAGUE"
            ],
            "speaker": "NBA",
            "statement_summary": "正式终场 ORL 116–91 WAS。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          },
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "WAS_REPORT",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "reporter",
            "source_ids": [
              "REPORT"
            ],
            "speaker": "Reuters / Field Level Media",
            "statement_summary": "报道确认戴维斯因病缺阵、达席尔瓦6记三分、杰文·卡特半场17分，并报道奇才赛后宣布换帅。换帅时点不用于解释场内因果。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "没有可核验的本场教练发言原文。",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com \"Washington Wizards\" Orlando Magic vs Washington Wizards November 28 2026 postgame media availability coach video",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "phase": "postgame_player",
            "query_or_page": "\"Washington Wizards\" Orlando Magic vs Washington Wizards November 28 2026 postgame player interview locker room player media November 28 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "未使用可作为球队独立赛后声明的正文；官方联盟赛果另列。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/wizards \"Washington Wizards\" Orlando Magic vs Washington Wizards November 28 2026 postgame coach or team recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "报道确认戴维斯因病缺阵、达席尔瓦6记三分、杰文·卡特半场17分，并报道奇才赛后宣布换帅。换帅时点不用于解释场内因果。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.reuters.com/sports/basketball/magic-roll-over-wizards-after-losing-previous-two-meetings--flm-2026-11-29/",
            "source_ids": [
              "REPORT"
            ],
            "status": "found"
          }
        ],
        "summary": "赛后四类渠道已定向检索；采访文本不足。比分和回合解释以官方档案为基础。",
        "team": "WAS"
      }
    ]
  },
  "missing_data": {
    "/source_references/0/published_at_utc": "来源未核实独立发布时间，记录真实检索时点。",
    "/source_references/1/published_at_utc": "来源未核实独立发布时间，记录真实检索时点。",
    "/source_references/2/published_at_utc": "来源未核实独立发布时间，记录真实检索时点。",
    "/source_references/3/published_at_utc": "来源未核实独立发布时间，记录真实检索时点。",
    "/source_references/4/published_at_utc": "来源未核实独立发布时间，记录真实检索时点。"
  },
  "original_scenario_checks": {
    "A_normal": {
      "finding": "实际缺阵不满足原正常条件，原奇才+2对实际−25。",
      "verdict": "missed"
    },
    "B_favorite_cold": {
      "finding": "奇才33.33%没有触及预设≤32%。",
      "verdict": "unknown"
    },
    "C_favorite_paint": {
      "finding": "戴维斯未出场，无法检验魔术如何防其触球。",
      "verdict": "unknown"
    },
    "D_star_limited": {
      "finding": "布莱克缺阵触发，但魔术第二节38分，风险未实现。",
      "verdict": "mixed"
    },
    "E_role_breakout": {
      "finding": "达席尔瓦22分、6三分，超过预设18分或4三分条件；不能从单场把外线手感全归因于牵制。",
      "verdict": "supported"
    },
    "F_pace": {
      "finding": "缺一致口径回合数。",
      "verdict": "unknown"
    }
  },
  "prediction_id": "0022600297-v202-initial",
  "reviewed_at_utc": "2026-11-29T09:03:10.894Z",
  "role_transition_review": {
    "checks": [
      {
        "actual_players": [
          "Trae Young"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_WAS_GEORGE"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_initiator（Young has playmaking proxy but historical Dybantsa-first intent unconfirmed.）。Trae Young 31.4分钟、7助攻、3板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Trae Young assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 7,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "WAS_ROLE_1",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "AJ Dybantsa",
          "Kyshawn George"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_WAS_GEORGE"
        ],
        "execution": "unknown",
        "finding": "冻结角色 secondary_initiator（Dybantsa wing drive and George's larger on-ball opportunities are plausible secondary routes.）。AJ Dybantsa 35.75分钟、3助攻、6板；Kyshawn George 30.017分钟、4助攻、5板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "AJ Dybantsa assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 3,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "Kyshawn George assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 4,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "WAS_ROLE_2",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Trae Young",
          "AJ Dybantsa"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_WAS_GEORGE"
        ],
        "execution": "unknown",
        "finding": "冻结角色 pick_roll_handler（Young/Davis is a projected route; tracking and assignment share unavailable.）。Trae Young 31.4分钟、7助攻、3板；AJ Dybantsa 35.75分钟、3助攻、6板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Trae Young assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 7,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "AJ Dybantsa assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 3,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "WAS_ROLE_3",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "insufficient",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_WAS_GEORGE"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_finisher（Davis recent scoring, rim access and foul pressure support candidate.）。冻结候选无可配对的正式球员行。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "WAS_ROLE_4",
        "source_ids": [
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Kyshawn George",
          "Alex Sarr"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_WAS_GEORGE"
        ],
        "execution": "unknown",
        "finding": "冻结角色 off_ball（George can space or handle while Sarr rolls; no direct role split.）。Kyshawn George 30.017分钟、4助攻、5板；Alex Sarr 29.067分钟、1助攻、4板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Kyshawn George assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 4,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "Alex Sarr assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 1,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "WAS_ROLE_5",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Alex Sarr"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_WAS_GEORGE"
        ],
        "execution": "unknown",
        "finding": "冻结角色 defensive_assignment（Davis and Sarr provide help and size; no exact opponent matchup verified.）。Alex Sarr 29.067分钟、1助攻、4板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Alex Sarr assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 1,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "WAS_ROLE_6",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "AJ Dybantsa",
          "Kyshawn George"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_WAS_GEORGE"
        ],
        "execution": "unknown",
        "finding": "冻结角色 development_priority（George and Dybantsa minutes support a question about developmental reps; no new coach assignment.）。AJ Dybantsa 35.75分钟、3助攻、6板；Kyshawn George 30.017分钟、4助攻、5板。定位对照本队回合 0022600297:193、0022600297:197，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "AJ Dybantsa assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 3,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "Kyshawn George assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 4,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "WAS_ROLE_7",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Franz Wagner"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_ORL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_initiator（Wagner is a plausible first creator given Banchero out and latest assists, not tracked.）。Franz Wagner 30.267分钟、6助攻、4板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Franz Wagner assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 6,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "ORL_ROLE_1",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Desmond Bane"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_ORL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 secondary_initiator（Bane and conditional Black provide second-side handling; relief shifts if Black sits.）。Desmond Bane 28.767分钟、5助攻、3板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Desmond Bane assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 5,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "ORL_ROLE_2",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Jalen Suggs",
          "Franz Wagner"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_ORL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 pick_roll_handler（Suggs or Wagner could initiate screens; no direct PnR share.）。Jalen Suggs 28.267分钟、11助攻、8板；Franz Wagner 30.267分钟、6助攻、4板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Jalen Suggs assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 11,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "Franz Wagner assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 6,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "ORL_ROLE_3",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Franz Wagner",
          "Wendell Carter Jr."
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_ORL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_finisher（Wagner volume and Carter roll candidate; paint length may shift finishing to kickouts.）。Franz Wagner 30.267分钟、6助攻、4板；Wendell Carter Jr. 27.267分钟、4助攻、7板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Franz Wagner assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 6,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "Wendell Carter Jr. assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 4,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "ORL_ROLE_4",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Desmond Bane",
          "Tristan da Silva"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_ORL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 off_ball（Bane and da Silva likely stretch help; one shooting result does not define usage.）。Desmond Bane 28.767分钟、5助攻、3板；Tristan da Silva 26.967分钟、2助攻、4板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Desmond Bane assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 5,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "Tristan da Silva assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 2,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "ORL_ROLE_5",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Jalen Suggs",
          "Wendell Carter Jr."
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_ORL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 defensive_assignment（Suggs pressure and Carter rim candidate; precise primary matchups need actual recording.）。Jalen Suggs 28.267分钟、11助攻、8板；Wendell Carter Jr. 27.267分钟、4助攻、7板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Jalen Suggs assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 11,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "Wendell Carter Jr. assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 4,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "ORL_ROLE_6",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Jase Richardson",
          "Tristan da Silva"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_ORL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 development_priority（Richardson and da Silva potential minutes beneficiaries; no development directive verified.）。Jase Richardson 3.533分钟、0助攻、0板；Tristan da Silva 26.967分钟、2助攻、4板。定位对照本队回合 0022600297:166、0022600297:170，该次动作与全场角色需分别判断。",
        "lesson": "Use actual minutes and first or second screen/drive/shot creation and defensive assignments from tagged possessions.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Jase Richardson assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 0,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "Tristan da Silva assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 2,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "ORL_ROLE_7",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      }
    ],
    "summary": "奇才可在乔治接应和迪班萨切入之间互相创造（Q2 9:27及9:02），但缺少原模型依赖的杨—戴维斯组合。魔术在Q2开段用卡特二世给瓦格纳做内外接应，并由瓦格纳、萨格斯、贝恩连续给杰文·卡特创造远投。ORL 纵向接应和外线传导并存，半场68–38。达席尔瓦替补22分，五人配对限制和完整防守策略仍不可由文字回合确认。"
  },
  "scenario_checks": {
    "availability": {
      "finding": "布莱克和戴维斯均确认缺阵，魔术用杰文·卡特、达席尔瓦和多持球点补位。",
      "verdict": "supported"
    },
    "fatigue_rotation": {
      "finding": "第三四节奇才分别赢3分和2分，半场落后30后，比赛状态和轮换混杂。",
      "verdict": "mixed"
    },
    "late_game": {
      "finding": "比赛末段并未进入预测的五分内胶着条件。",
      "verdict": "unknown"
    },
    "pace_turnovers": {
      "finding": "正式赛果未给统一节奏或活球失误强度。",
      "verdict": "unknown"
    },
    "perimeter": {
      "finding": "奇才三分33.33%触及34%外线压力，但篮下只能用局部回合检验。",
      "verdict": "supported"
    },
    "rebounding": {
      "finding": "魔术52–37领先总篮板，前板率及转换代价缺独立分母。",
      "verdict": "mixed"
    }
  },
  "source_references": [
    {
      "applies_to": "0022600297",
      "covers": [
        "evidence_review",
        "role_transition_review"
      ],
      "grade": "corroborated",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.894Z",
      "source_id": "FROZEN",
      "title": "正式冻结数据及原始 Markdown：2026-11-28T20:15:58.429218Z",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/predictions/0022600297-v202-initial/data.json"
    },
    {
      "applies_to": "0022600297",
      "covers": [
        "evidence_review",
        "role_transition_review",
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.894Z",
      "source_id": "RESULT",
      "title": "入库官方赛果：2026-11-29T02:59:29.451654Z",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/results/0022600297/data.json"
    },
    {
      "applies_to": "0022600297",
      "covers": [
        "evidence_review",
        "role_transition_review",
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.894Z",
      "source_id": "PBP",
      "title": "NBA 官方文字逐回合归档",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/live/events/2026-11-29T02-59-23.213387Z-7fea19312a1d76cd6c634fe3.jsonl"
    },
    {
      "applies_to": "0022600297",
      "covers": [
        "media_intelligence",
        "evidence_review"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T08:59:09.561Z",
      "source_id": "LEAGUE",
      "title": "NBA 官方本场完赛报道或计分簿",
      "url": "https://statsdmz.nba.com/pdfs/20261128/20261128_ORLWAS_book.pdf"
    },
    {
      "applies_to": "0022600297",
      "covers": [
        "media_intelligence",
        "evidence_review"
      ],
      "grade": "corroborated",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T08:59:09.561Z",
      "source_id": "REPORT",
      "title": "Reuters / Field Level Media 本场赛后报道",
      "url": "https://www.reuters.com/sports/basketball/magic-roll-over-wizards-after-losing-previous-two-meetings--flm-2026-11-29/"
    },
    {
      "applies_to": "0022600297",
      "covers": [
        "evidence_review",
        "role_transition_review"
      ],
      "grade": "official",
      "published_at_utc": "2026-11-28T21:00:00Z",
      "retrieved_at_utc": "2026-11-29T08:59:09.561Z",
      "source_id": "INJ_UPDATE",
      "title": "NBA 官方赛前伤病报告 2026-11-28 16:00 ET",
      "url": "https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-11-28_04_00PM.pdf"
    }
  ],
  "synthetic": false
}
```
