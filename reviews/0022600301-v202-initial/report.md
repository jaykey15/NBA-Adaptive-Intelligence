# review · 0022600301-v202-initial

- **winner** (supported) PHI 93–131 HOU。冻结主胜概率 81.80%，Brier 0.0331。冻结里面的场地效率基线为主队 +3，人工净修正 +9 后主队 +12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。
- **score** (mixed) 主HOU117→131（-14），客PHI105→93（+12），以预测减实际。
- **margin** (mixed) 预测主队分差 +12，实际 +38，有符号误差 -26。
- **total** (supported) 总分 222→224，有符号误差 -2。分开核对双方，避免抵消掩盖误差。
- **players** (mixed) Kevin Durant 分钟 25.4 (预计 28–38，外)、分 16 (预计 19–31，外)、板 2 (预计 3–10，外)、助 4 (预计 1–7，内)。Alperen Sengun 分钟 31.433 (预计 29–39，内)、分 21 (预计 15–26，内)、板 7 (预计 7–15，内)、助 4 (预计 4–10，内)。Amen Thompson 分钟 26.25 (预计 29–39，外)、分 20 (预计 13–24，内)、板 5 (预计 4–12，内)、助 5 (预计 2–8，内)。Tyrese Maxey 分钟 25.517 (预计 32–43，外)、分 17 (预计 19–34，外)、板 2 (预计 1–6，内)、助 7 (预计 4–11，内)。VJ Edgecombe 分钟 31.15 (预计 31–41，内)、分 14 (预计 12–25，内)、板 4 (预计 3–10，内)、助 7 (预计 3–9，内)。Anfernee Simons 分钟 17.533 (预计 24–36，外)、分 9 (预计 10–23，外)、板 1 (预计 0–5，内)、助 0 (预计 1–7，外)
- **quarters** (mixed) Q1实际PHI26–36HOU，原文 29–27，费城年轻后场追快攻，休斯敦先用申京测博纳守位；Q2实际PHI24–26HOU，原文 31–24，火箭伊森冲板和第二侧组织，费城由西蒙斯减压；Q3实际PHI25–31HOU，原文 30–26，观察第三节阵容缺口、马克西换防攻击和火箭篮板；Q4实际PHI18–38HOU，原文 27–28，火箭若领先管理节奏，费城靠外线追近
- **tactics** (mixed) 火箭四节均领先，末节38–18。Q4开场斯马特接博格丹诺维奇的远投，随后汤普森跑动扣篮，并接申京传球反手上篮。费城尝试菲隆后撤和波普中距离应对，追分能力不足。火箭三分48.57%对26.47%与净胜38同时出现，全队进攻篮板与命中率贡献不能靠总板拆分。一次比赛需要区分极高命中、被迫替代轮换和垃圾时间。
- **injuries** (mixed) 波普原先出战成疑，实际25.383分钟14分4助攻。卡佩拉8.483分钟与博纳27.25分钟可检查上场时间；亚当斯缺阵后真实配对、卡位和角色分配未做完整定量。
- **pressure** (mixed) 火箭胜负命中、分差预测+12较实际+38低26分，助攻与外线贡献可见。；火箭48.57%远高于低于32%的预设条件。；正式结果缺二次得分分母，不足以确认前板被封或未封。；申京31.433分钟、杜兰特25.4分钟，比赛早早拉开；不能把短于预计的分钟当伤情。；埃奇库姆14分7助攻，西蒙斯9分无助攻，未见两者同时带动追分。；正式回合数和快攻未入库。

- E14 概率校准 · 球队方向正确，总分222对224，但火箭低估14、费城高估12，误差互相抵消。次场分别核验外线稳定性和短轮换落后时的产量，不从总分小误差推断模型准确。
- E15 无法可靠归因 · 局部回合能确认球与得分如何转移；完整阵容时序、首发起点和防守策略仍不足以单独判定因果。

## 证据逐项验收

球队方向正确，总分222对224，但火箭低估14、费城高估12，误差互相抵消。次场分别核验外线稳定性和短轮换落后时的产量，不从总分小误差推断模型准确。

EV_FOUR_FACTORS｜mixed｜原冻结 估算进攻篮板率HOU 33.3%比PHI 22.3%；PHI失误率优。。本场主队三分 48.57%，客队 26.47%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_INJURY_HISTORY｜not_testable｜原冻结：历史档案缺锚点，当日官方伤停独立核。。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_LINEUPS_PAIRS｜unknown｜原冻结判断：火箭首发组322回合+12.78，费城常见阵容含缺阵者。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_PLAYERS｜mixed｜逐个区间对账见 players。波普原先出战成疑，实际25.383分钟14分4助攻。卡佩拉8.483分钟与博纳27.25分钟可检查上场时间；亚当斯缺阵后真实配对、卡位和角色分配未做完整定量。；实际字段：/final_score/home；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_PLAYTYPES｜not_testable｜原冻结：无可比较的两队球队战术PPP。。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_RECENT_FORM｜mixed｜原冻结判断：双方最近10场游离于赛季水平，费城近10阵容含多位已缺。。实际主队分差 +38。冻结主胜概率 81.80%，Brier 0.0331。冻结里面的场地效率基线为主队 +3，人工净修正 +9 后主队 +12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_SHOT_ZONES｜mixed｜原冻结 HOU覆盖不足，两队区域比较隔离。。本场主队三分 48.57%，客队 26.47%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_STRENGTH｜mixed｜原冻结判断：火箭派生净+8.39；76人+2.98。。实际主队分差 +38。冻结主胜概率 81.80%，Brier 0.0331。冻结里面的场地效率基线为主队 +3，人工净修正 +9 后主队 +12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_VENUE_REST｜mixed｜原冻结判断：火箭9胜1负主场，费城8胜1负客场；今天费城背靠背。。实际主队分差 +38。冻结主胜概率 81.80%，Brier 0.0331。冻结里面的场地效率基线为主队 +3，人工净修正 +9 后主队 +12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_HOU_INJ｜mixed｜波普原先出战成疑，实际25.383分钟14分4助攻。卡佩拉8.483分钟与博纳27.25分钟可检查上场时间；亚当斯缺阵后真实配对、卡位和角色分配未做完整定量。；实际字段：；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_HOU_UDOKA｜unknown｜原冻结判断：乌度卡提及先进入油漆区，出手没进时积极回收进攻篮板。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_PHI_INJ｜mixed｜波普原先出战成疑，实际25.383分钟14分4助攻。卡佩拉8.483分钟与博纳27.25分钟可检查上场时间；亚当斯缺阵后真实配对、卡位和角色分配未做完整定量。；实际字段：；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_PHI_NURSE｜unknown｜原冻结判断：纳斯此前公开提及詹姆斯的场上组织与沟通价值。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_MATCH｜mixed｜原冻结判断：在中性场地切分预估上调火箭4分、下调费城5分。火箭三名主要创造者可用、费城护筐和多位侧翼缺失，加上客场第二晚；亚当斯缺阵使前板改投更保守。经验幅度未校准，不依赖隔离的投篮区域或公开盘价。。实际主队分差 +38。冻结主胜概率 81.80%，Brier 0.0331。冻结里面的场地效率基线为主队 +3，人工净修正 +9 后主队 +12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_CONTEXT｜unknown｜原冻结回读：双方本场知识上下文逐队核对，无可回读的正式针对性历史条目。。本场可追溯反例或支持点：汤普森末节连续跑动终结，9:10明确接申京助攻；火箭外线48.57%仍是异常高单场条件。下一场独立核对汤普森早攻与申京策应在两队轮换相近时是否仍有效。。类比只在相似人员/回合条件下再检验。；实际字段：；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

EV_SOURCE｜unknown｜原冻结判断：确认沿用真实赛程、阵容来源和公开胜负市场比赛匹配。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现

## 球员战术角色验收

火箭四节均领先，末节38–18。Q4开场斯马特接博格丹诺维奇的远投，随后汤普森跑动扣篮，并接申京传球反手上篮。费城尝试菲隆后撤和波普中距离应对，追分能力不足。火箭三分48.57%对26.47%与净胜38同时出现，全队进攻篮板与命中率贡献不能靠总板拆分。一次比赛需要区分极高命中、被迫替代轮换和垃圾时间。

HOU_ROLE_1｜执行：unknown；影响：unknown；冻结角色 primary_initiator（控卫与肘区发起可能并存。）。Fred VanVleet 23.017分钟、3助攻、3板；Alperen Sengun 31.433分钟、4助攻、7板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：标注首发起点

HOU_ROLE_2｜执行：unknown；影响：unknown；冻结角色 secondary_initiator（第一战术停滞时破局。）。Kevin Durant 25.4分钟、4助攻、2板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：看接球后单打

HOU_ROLE_3｜执行：unknown；影响：unknown；冻结角色 pick_roll_handler（宽角挡拆可能用防守中锋切换。）。Fred VanVleet 23.017分钟、3助攻、3板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：观察掩护起点

HOU_ROLE_4｜执行：unknown；影响：unknown；冻结角色 primary_finisher（中投对抗与近筐终结。）。Kevin Durant 25.4分钟、4助攻、2板；Alperen Sengun 31.433分钟、4助攻、7板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：投篮类型与犯规

HOU_ROLE_5｜执行：unknown；影响：unknown；冻结角色 off_ball（弱侧切入与弧顶空间。）。Amen Thompson 26.25分钟、5助攻、5板；Jabari Smith Jr. 27.45分钟、0助攻、6板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：空切、接应和错位

HOU_ROLE_6｜执行：unknown；影响：unknown；冻结角色 defensive_assignment（控球压迫与篮下卡位。）。Amen Thompson 26.25分钟、5助攻、5板；Alperen Sengun 31.433分钟、4助攻、7板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：核对实际主防

HOU_ROLE_7｜执行：unknown；影响：unknown；冻结角色 development_priority（替补轮换有射手机会，未确认培养指令。）。Reed Sheppard 18.967分钟、6助攻、3板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：实际分钟与持球

PHI_ROLE_1｜执行：unknown；影响：unknown；冻结角色 primary_initiator（核心同场缺阵后的带球组织。）。Tyrese Maxey 25.517分钟、7助攻、2板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：标注触球和第一挡拆

PHI_ROLE_2｜执行：unknown；影响：unknown；冻结角色 secondary_initiator（第二侧持球和突破。）。VJ Edgecombe 31.15分钟、7助攻、4板；Anfernee Simons 17.533分钟、0助攻、1板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：实核第二阵容发起

PHI_ROLE_3｜执行：unknown；影响：unknown；冻结角色 pick_roll_handler（可能用高挡拆拉出申京。）。Tyrese Maxey 25.517分钟、7助攻、2板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：看掩护时钟和防守覆盖

PHI_ROLE_4｜执行：unknown；影响：unknown；冻结角色 primary_finisher（三分或急停处理压力。）。Tyrese Maxey 25.517分钟、7助攻、2板；Anfernee Simons 17.533分钟、0助攻、1板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：估算出手和罚球

PHI_ROLE_5｜执行：unknown；影响：unknown；冻结角色 off_ball（存疑状况影响弱侧接应。）。Kentavious Caldwell-Pope 25.383分钟、4助攻、2板；Justin Edwards 12.133分钟、0助攻、2板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：核对活跃名单和接球投

PHI_ROLE_6｜执行：unknown；影响：unknown；冻结角色 defensive_assignment（博纳护筐、埃奇库姆外围。）。Adem Bona 27.25分钟、2助攻、7板；VJ Edgecombe 31.15分钟、7助攻、4板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：篮板和主防实际

PHI_ROLE_7｜执行：unknown；影响：unknown；冻结角色 development_priority（深度减少让年轻后卫承担更多。）。VJ Edgecombe 31.15分钟、7助攻、4板；Labaron Philon Jr. 21.033分钟、2助攻、2板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：守关键回合真实份额

## 结构化明细

```json
{
  "assessment": {
    "injuries": {
      "finding": "波普原先出战成疑，实际25.383分钟14分4助攻。卡佩拉8.483分钟与博纳27.25分钟可检查上场时间；亚当斯缺阵后真实配对、卡位和角色分配未做完整定量。",
      "verdict": "mixed"
    },
    "margin": {
      "finding": "预测主队分差 +12，实际 +38，有符号误差 -26。",
      "verdict": "mixed"
    },
    "players": {
      "finding": "Kevin Durant 分钟 25.4 (预计 28–38，外)、分 16 (预计 19–31，外)、板 2 (预计 3–10，外)、助 4 (预计 1–7，内)。Alperen Sengun 分钟 31.433 (预计 29–39，内)、分 21 (预计 15–26，内)、板 7 (预计 7–15，内)、助 4 (预计 4–10，内)。Amen Thompson 分钟 26.25 (预计 29–39，外)、分 20 (预计 13–24，内)、板 5 (预计 4–12，内)、助 5 (预计 2–8，内)。Tyrese Maxey 分钟 25.517 (预计 32–43，外)、分 17 (预计 19–34，外)、板 2 (预计 1–6，内)、助 7 (预计 4–11，内)。VJ Edgecombe 分钟 31.15 (预计 31–41，内)、分 14 (预计 12–25，内)、板 4 (预计 3–10，内)、助 7 (预计 3–9，内)。Anfernee Simons 分钟 17.533 (预计 24–36，外)、分 9 (预计 10–23，外)、板 1 (预计 0–5，内)、助 0 (预计 1–7，外)",
      "verdict": "mixed"
    },
    "pressure": {
      "finding": "火箭胜负命中、分差预测+12较实际+38低26分，助攻与外线贡献可见。；火箭48.57%远高于低于32%的预设条件。；正式结果缺二次得分分母，不足以确认前板被封或未封。；申京31.433分钟、杜兰特25.4分钟，比赛早早拉开；不能把短于预计的分钟当伤情。；埃奇库姆14分7助攻，西蒙斯9分无助攻，未见两者同时带动追分。；正式回合数和快攻未入库。",
      "verdict": "mixed"
    },
    "quarters": {
      "finding": "Q1实际PHI26–36HOU，原文 29–27，费城年轻后场追快攻，休斯敦先用申京测博纳守位；Q2实际PHI24–26HOU，原文 31–24，火箭伊森冲板和第二侧组织，费城由西蒙斯减压；Q3实际PHI25–31HOU，原文 30–26，观察第三节阵容缺口、马克西换防攻击和火箭篮板；Q4实际PHI18–38HOU，原文 27–28，火箭若领先管理节奏，费城靠外线追近",
      "verdict": "mixed"
    },
    "score": {
      "finding": "主HOU117→131（-14），客PHI105→93（+12），以预测减实际。",
      "verdict": "mixed"
    },
    "tactics": {
      "finding": "火箭四节均领先，末节38–18。Q4开场斯马特接博格丹诺维奇的远投，随后汤普森跑动扣篮，并接申京传球反手上篮。费城尝试菲隆后撤和波普中距离应对，追分能力不足。火箭三分48.57%对26.47%与净胜38同时出现，全队进攻篮板与命中率贡献不能靠总板拆分。一次比赛需要区分极高命中、被迫替代轮换和垃圾时间。",
      "verdict": "mixed"
    },
    "total": {
      "finding": "总分 222→224，有符号误差 -2。分开核对双方，避免抵消掩盖误差。",
      "verdict": "supported"
    },
    "winner": {
      "finding": "PHI 93–131 HOU。冻结主胜概率 81.80%，Brier 0.0331。冻结里面的场地效率基线为主队 +3，人工净修正 +9 后主队 +12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。",
      "verdict": "supported"
    }
  },
  "errors": [
    {
      "code": "E14",
      "finding": "球队方向正确，总分222对224，但火箭低估14、费城高估12，误差互相抵消。次场分别核验外线稳定性和短轮换落后时的产量，不从总分小误差推断模型准确。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "RESULT",
        "PBP"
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
          "/team_stats/home/three_pct",
          "/team_stats/away/three_pct"
        ],
        "finding": "原冻结 估算进攻篮板率HOU 33.3%比PHI 22.3%；PHI失误率优。。本场主队三分 48.57%，客队 26.47%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。",
        "item_id": "EV_FOUR_FACTORS",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：历史档案缺锚点，当日官方伤停独立核。。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_INJURY_HISTORY",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "not_testable"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：火箭首发组322回合+12.78，费城常见阵容含缺阵者。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_LINEUPS_PAIRS",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [
          "/final_score/home"
        ],
        "finding": "逐个区间对账见 players。波普原先出战成疑，实际25.383分钟14分4助攻。卡佩拉8.483分钟与博纳27.25分钟可检查上场时间；亚当斯缺阵后真实配对、卡位和角色分配未做完整定量。",
        "item_id": "EV_PLAYERS",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：无可比较的两队球队战术PPP。。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_PLAYTYPES",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "not_testable"
      },
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "原冻结判断：双方最近10场游离于赛季水平，费城近10阵容含多位已缺。。实际主队分差 +38。冻结主胜概率 81.80%，Brier 0.0331。冻结里面的场地效率基线为主队 +3，人工净修正 +9 后主队 +12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_RECENT_FORM",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/team_stats/home/three_pct",
          "/team_stats/away/three_pct"
        ],
        "finding": "原冻结 HOU覆盖不足，两队区域比较隔离。。本场主队三分 48.57%，客队 26.47%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。",
        "item_id": "EV_SHOT_ZONES",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "原冻结判断：火箭派生净+8.39；76人+2.98。。实际主队分差 +38。冻结主胜概率 81.80%，Brier 0.0331。冻结里面的场地效率基线为主队 +3，人工净修正 +9 后主队 +12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_STRENGTH",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "原冻结判断：火箭9胜1负主场，费城8胜1负客场；今天费城背靠背。。实际主队分差 +38。冻结主胜概率 81.80%，Brier 0.0331。冻结里面的场地效率基线为主队 +3，人工净修正 +9 后主队 +12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_VENUE_REST",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "波普原先出战成疑，实际25.383分钟14分4助攻。卡佩拉8.483分钟与博纳27.25分钟可检查上场时间；亚当斯缺阵后真实配对、卡位和角色分配未做完整定量。",
        "item_id": "EV_HOU_INJ",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：乌度卡提及先进入油漆区，出手没进时积极回收进攻篮板。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_HOU_UDOKA",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "波普原先出战成疑，实际25.383分钟14分4助攻。卡佩拉8.483分钟与博纳27.25分钟可检查上场时间；亚当斯缺阵后真实配对、卡位和角色分配未做完整定量。",
        "item_id": "EV_PHI_INJ",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：纳斯此前公开提及詹姆斯的场上组织与沟通价值。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_PHI_NURSE",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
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
        "finding": "原冻结判断：在中性场地切分预估上调火箭4分、下调费城5分。火箭三名主要创造者可用、费城护筐和多位侧翼缺失，加上客场第二晚；亚当斯缺阵使前板改投更保守。经验幅度未校准，不依赖隔离的投篮区域或公开盘价。。实际主队分差 +38。冻结主胜概率 81.80%，Brier 0.0331。冻结里面的场地效率基线为主队 +3，人工净修正 +9 后主队 +12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_MATCH",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结回读：双方本场知识上下文逐队核对，无可回读的正式针对性历史条目。。本场可追溯反例或支持点：汤普森末节连续跑动终结，9:10明确接申京助攻；火箭外线48.57%仍是异常高单场条件。下一场独立核对汤普森早攻与申京策应在两队轮换相近时是否仍有效。。类比只在相似人员/回合条件下再检验。",
        "item_id": "EV_CONTEXT",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：确认沿用真实赛程、阵容来源和公开胜负市场比赛匹配。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_SOURCE",
        "lesson": "申京和汤普森共同出场且对手轮换允许二次跑动；失效条件：阵容改变或相近对位下跑动终结不再复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      }
    ],
    "summary": "球队方向正确，总分222对224，但火箭低估14、费城高估12，误差互相抵消。次场分别核验外线稳定性和短轮换落后时的产量，不从总分小误差推断模型准确。"
  },
  "game_id": "0022600301",
  "hypothesis_checks": {
    "H1": {
      "finding": "申京21分4助攻，Q4 9:10给汤普森反手，伊森15分4板4助攻。球队二次得分及前板率缺正式分母，不能用总分证明靠前板压制。",
      "verdict": "mixed"
    },
    "H2": {
      "finding": "费城仅93分，第四节18分；马克西、埃奇库姆各7助攻，但费城三分26.47%，低失误和外线不能维持竞争性。",
      "verdict": "missed"
    },
    "H3": {
      "finding": "休斯敦总篮板率53.95%，卡佩拉8.483分钟，博纳27.25分钟；对亚当斯缺席如何改变前板边界仍需五人同场核验。",
      "verdict": "mixed"
    }
  },
  "media_intelligence": {
    "impact_summary": "官方结果和实有赛后报道补充事实。未读取可确认发言原文处按实际缺口记录，不从赛后媒体倒推赛前可知性。",
    "pregame_checks": [
      {
        "finding": "波普原先出战成疑，实际25.383分钟14分4助攻。卡佩拉8.483分钟与博纳27.25分钟可检查上场时间；亚当斯缺阵后真实配对、卡位和角色分配未做完整定量。",
        "item_id": "HOU_INJ",
        "source_ids": [
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "Ime Udoka的赛前材料保留原意；本场回合不足以证实所述机制。",
        "item_id": "HOU_UDOKA",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "finding": "波普原先出战成疑，实际25.383分钟14分4助攻。卡佩拉8.483分钟与博纳27.25分钟可检查上场时间；亚当斯缺阵后真实配对、卡位和角色分配未做完整定量。",
        "item_id": "PHI_INJ",
        "source_ids": [
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "Nick Nurse的赛前材料保留原意；本场回合不足以证实所述机制。实际出场见正式球员行。",
        "item_id": "PHI_NURSE",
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
            "detail": "已定向搜索球队赛后页面；没有可逐段核验的本场采访正文进入研究。",
            "query_or_page": "site:nba.com/sixers \"Philadelphia 76ers\" Philadelphia 76ers vs Houston Rockets November 28 2026 postgame coach or team recap",
            "status": "searched_no_relevant"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "核对 NBA 终场来源。比赛报道、计分簿或标题不算原始访谈。",
            "query_or_page": "https://statsdmz.nba.com/pdfs/20261128/20261128_PHIHOU_book.pdf",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "同一赛果汇编中火箭段核对申京与汤普森合计41分12篮板9助攻，与正式球员行一致。",
            "query_or_page": "https://www.reuters.com/sports/basketball/magic-roll-over-wizards-after-losing-previous-two-meetings--flm-2026-11-29/",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "query_or_page": "\"Philadelphia 76ers\" Philadelphia 76ers vs Houston Rockets November 28 2026 postgame player interview locker room player media November 28 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "official_action",
            "id": "PHI_FINAL",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "team",
            "source_ids": [
              "LEAGUE"
            ],
            "speaker": "NBA",
            "statement_summary": "正式终场 PHI 93–131 HOU。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          },
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "PHI_REPORT",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "reporter",
            "source_ids": [
              "REPORT"
            ],
            "speaker": "Reuters / Field Level Media",
            "statement_summary": "同一赛果汇编中火箭段核对申京与汤普森合计41分12篮板9助攻，与正式球员行一致。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "没有可核验的本场教练发言原文。",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com \"Philadelphia 76ers\" Philadelphia 76ers vs Houston Rockets November 28 2026 postgame media availability coach video",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "phase": "postgame_player",
            "query_or_page": "\"Philadelphia 76ers\" Philadelphia 76ers vs Houston Rockets November 28 2026 postgame player interview locker room player media November 28 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "未使用可作为球队独立赛后声明的正文；官方联盟赛果另列。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/sixers \"Philadelphia 76ers\" Philadelphia 76ers vs Houston Rockets November 28 2026 postgame coach or team recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "同一赛果汇编中火箭段核对申京与汤普森合计41分12篮板9助攻，与正式球员行一致。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.reuters.com/sports/basketball/magic-roll-over-wizards-after-losing-previous-two-meetings--flm-2026-11-29/",
            "source_ids": [
              "REPORT"
            ],
            "status": "found"
          }
        ],
        "summary": "赛后四类渠道已定向检索；采访文本不足。比分和回合解释以官方档案为基础。",
        "team": "PHI"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Ime Udoka NBA media-availability video found, no verified transcript",
            "query_or_page": "site:nba.com/rockets \"Houston Rockets\" Philadelphia 76ers vs Houston Rockets November 28 2026 postgame coach or team recap",
            "status": "unavailable"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "核对 NBA 终场来源。比赛报道、计分簿或标题不算原始访谈。",
            "query_or_page": "https://statsdmz.nba.com/pdfs/20261128/20261128_PHIHOU_book.pdf",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "同一赛果汇编中火箭段核对申京与汤普森合计41分12篮板9助攻，与正式球员行一致。",
            "query_or_page": "https://www.reuters.com/sports/basketball/magic-roll-over-wizards-after-losing-previous-two-meetings--flm-2026-11-29/",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "query_or_page": "\"Houston Rockets\" Philadelphia 76ers vs Houston Rockets November 28 2026 postgame player interview locker room player media November 28 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "official_action",
            "id": "HOU_FINAL",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "team",
            "source_ids": [
              "LEAGUE"
            ],
            "speaker": "NBA",
            "statement_summary": "正式终场 PHI 93–131 HOU。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          },
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "HOU_REPORT",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "reporter",
            "source_ids": [
              "REPORT"
            ],
            "speaker": "Reuters / Field Level Media",
            "statement_summary": "同一赛果汇编中火箭段核对申京与汤普森合计41分12篮板9助攻，与正式球员行一致。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Ime Udoka NBA media-availability video found, no verified transcript",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com \"Houston Rockets\" Philadelphia 76ers vs Houston Rockets November 28 2026 postgame media availability coach video",
            "source_ids": [],
            "status": "unavailable"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "phase": "postgame_player",
            "query_or_page": "\"Houston Rockets\" Philadelphia 76ers vs Houston Rockets November 28 2026 postgame player interview locker room player media November 28 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "未使用可作为球队独立赛后声明的正文；官方联盟赛果另列。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/rockets \"Houston Rockets\" Philadelphia 76ers vs Houston Rockets November 28 2026 postgame coach or team recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "同一赛果汇编中火箭段核对申京与汤普森合计41分12篮板9助攻，与正式球员行一致。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.reuters.com/sports/basketball/magic-roll-over-wizards-after-losing-previous-two-meetings--flm-2026-11-29/",
            "source_ids": [
              "REPORT"
            ],
            "status": "found"
          }
        ],
        "summary": "赛后四类渠道已定向检索；采访文本不足。比分和回合解释以官方档案为基础。",
        "team": "HOU"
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
      "finding": "火箭胜负命中、分差预测+12较实际+38低26分，助攻与外线贡献可见。",
      "verdict": "mixed"
    },
    "B_favorite_cold": {
      "finding": "火箭48.57%远高于低于32%的预设条件。",
      "verdict": "unknown"
    },
    "C_favorite_paint": {
      "finding": "正式结果缺二次得分分母，不足以确认前板被封或未封。",
      "verdict": "unknown"
    },
    "D_star_limited": {
      "finding": "申京31.433分钟、杜兰特25.4分钟，比赛早早拉开；不能把短于预计的分钟当伤情。",
      "verdict": "mixed"
    },
    "E_role_breakout": {
      "finding": "埃奇库姆14分7助攻，西蒙斯9分无助攻，未见两者同时带动追分。",
      "verdict": "mixed"
    },
    "F_pace": {
      "finding": "正式回合数和快攻未入库。",
      "verdict": "unknown"
    }
  },
  "prediction_id": "0022600301-v202-initial",
  "reviewed_at_utc": "2026-11-29T09:03:10.896Z",
  "role_transition_review": {
    "checks": [
      {
        "actual_players": [
          "Fred VanVleet",
          "Alperen Sengun"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_HOU_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_initiator（控卫与肘区发起可能并存。）。Fred VanVleet 23.017分钟、3助攻、3板；Alperen Sengun 31.433分钟、4助攻、7板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。",
        "lesson": "标注首发起点",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Fred VanVleet assists",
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
            "metric": "Alperen Sengun assists",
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
        "role_id": "HOU_ROLE_1",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Kevin Durant"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_HOU_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 secondary_initiator（第一战术停滞时破局。）。Kevin Durant 25.4分钟、4助攻、2板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。",
        "lesson": "看接球后单打",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Kevin Durant assists",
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
        "role_id": "HOU_ROLE_2",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Fred VanVleet"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_HOU_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 pick_roll_handler（宽角挡拆可能用防守中锋切换。）。Fred VanVleet 23.017分钟、3助攻、3板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。",
        "lesson": "观察掩护起点",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Fred VanVleet assists",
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
        "role_id": "HOU_ROLE_3",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Kevin Durant",
          "Alperen Sengun"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_HOU_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_finisher（中投对抗与近筐终结。）。Kevin Durant 25.4分钟、4助攻、2板；Alperen Sengun 31.433分钟、4助攻、7板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。",
        "lesson": "投篮类型与犯规",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Kevin Durant assists",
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
            "metric": "Alperen Sengun assists",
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
        "role_id": "HOU_ROLE_4",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Amen Thompson",
          "Jabari Smith Jr."
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_HOU_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 off_ball（弱侧切入与弧顶空间。）。Amen Thompson 26.25分钟、5助攻、5板；Jabari Smith Jr. 27.45分钟、0助攻、6板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。",
        "lesson": "空切、接应和错位",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Amen Thompson assists",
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
            "metric": "Jabari Smith Jr. assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 0,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "HOU_ROLE_5",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Amen Thompson",
          "Alperen Sengun"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_HOU_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 defensive_assignment（控球压迫与篮下卡位。）。Amen Thompson 26.25分钟、5助攻、5板；Alperen Sengun 31.433分钟、4助攻、7板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。",
        "lesson": "核对实际主防",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Amen Thompson assists",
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
            "metric": "Alperen Sengun assists",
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
        "role_id": "HOU_ROLE_6",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Reed Sheppard"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_HOU_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 development_priority（替补轮换有射手机会，未确认培养指令。）。Reed Sheppard 18.967分钟、6助攻、3板。定位对照本队回合 0022600301:471、0022600301:496，该次动作与全场角色需分别判断。",
        "lesson": "实际分钟与持球",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Reed Sheppard assists",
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
        "role_id": "HOU_ROLE_7",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Tyrese Maxey"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_PHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_initiator（核心同场缺阵后的带球组织。）。Tyrese Maxey 25.517分钟、7助攻、2板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。",
        "lesson": "标注触球和第一挡拆",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Tyrese Maxey assists",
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
        "role_id": "PHI_ROLE_1",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "VJ Edgecombe",
          "Anfernee Simons"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_PHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 secondary_initiator（第二侧持球和突破。）。VJ Edgecombe 31.15分钟、7助攻、4板；Anfernee Simons 17.533分钟、0助攻、1板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。",
        "lesson": "实核第二阵容发起",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "VJ Edgecombe assists",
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
            "metric": "Anfernee Simons assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 0,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "PHI_ROLE_2",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Tyrese Maxey"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_PHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 pick_roll_handler（可能用高挡拆拉出申京。）。Tyrese Maxey 25.517分钟、7助攻、2板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。",
        "lesson": "看掩护时钟和防守覆盖",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Tyrese Maxey assists",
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
        "role_id": "PHI_ROLE_3",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Tyrese Maxey",
          "Anfernee Simons"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_PHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_finisher（三分或急停处理压力。）。Tyrese Maxey 25.517分钟、7助攻、2板；Anfernee Simons 17.533分钟、0助攻、1板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。",
        "lesson": "估算出手和罚球",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Tyrese Maxey assists",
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
            "metric": "Anfernee Simons assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 0,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "PHI_ROLE_4",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Kentavious Caldwell-Pope",
          "Justin Edwards"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_PHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 off_ball（存疑状况影响弱侧接应。）。Kentavious Caldwell-Pope 25.383分钟、4助攻、2板；Justin Edwards 12.133分钟、0助攻、2板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。",
        "lesson": "核对活跃名单和接球投",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Kentavious Caldwell-Pope assists",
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
            "metric": "Justin Edwards assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 0,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "PHI_ROLE_5",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Adem Bona",
          "VJ Edgecombe"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_PHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 defensive_assignment（博纳护筐、埃奇库姆外围。）。Adem Bona 27.25分钟、2助攻、7板；VJ Edgecombe 31.15分钟、7助攻、4板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。",
        "lesson": "篮板和主防实际",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Adem Bona assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 2,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "VJ Edgecombe assists",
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
        "role_id": "PHI_ROLE_6",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "VJ Edgecombe",
          "Labaron Philon Jr."
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_PHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 development_priority（深度减少让年轻后卫承担更多。）。VJ Edgecombe 31.15分钟、7助攻、4板；Labaron Philon Jr. 21.033分钟、2助攻、2板。定位对照本队回合 0022600301:483、0022600301:498，该次动作与全场角色需分别判断。",
        "lesson": "守关键回合真实份额",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "VJ Edgecombe assists",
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
            "metric": "Labaron Philon Jr. assists",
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
        "role_id": "PHI_ROLE_7",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      }
    ],
    "summary": "火箭四节均领先，末节38–18。Q4开场斯马特接博格丹诺维奇的远投，随后汤普森跑动扣篮，并接申京传球反手上篮。费城尝试菲隆后撤和波普中距离应对，追分能力不足。火箭三分48.57%对26.47%与净胜38同时出现，全队进攻篮板与命中率贡献不能靠总板拆分。一次比赛需要区分极高命中、被迫替代轮换和垃圾时间。"
  },
  "scenario_checks": {
    "availability": {
      "finding": "波普实际25.383分钟14分4助攻。",
      "verdict": "supported"
    },
    "fatigue_rotation": {
      "finding": "费城末节18–38但分差早已扩大，轮换使用与体能混杂。",
      "verdict": "mixed"
    },
    "late_game": {
      "finding": "末段非胶着，不检验核心半场终结。",
      "verdict": "unknown"
    },
    "pace_turnovers": {
      "finding": "缺同口径回合及失误到快攻归因。",
      "verdict": "unknown"
    },
    "perimeter": {
      "finding": "火箭48.57%、费城26.47%的三分差与费城追分乏力方向相符。",
      "verdict": "supported"
    },
    "rebounding": {
      "finding": "火箭总篮板率53.95%，不提供双方稳定前板率。",
      "verdict": "mixed"
    }
  },
  "source_references": [
    {
      "applies_to": "0022600301",
      "covers": [
        "evidence_review",
        "role_transition_review"
      ],
      "grade": "corroborated",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.896Z",
      "source_id": "FROZEN",
      "title": "正式冻结数据及原始 Markdown：2026-11-29T00:22:16.026121Z",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/predictions/0022600301-v202-initial/data.json"
    },
    {
      "applies_to": "0022600301",
      "covers": [
        "evidence_review",
        "role_transition_review",
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.896Z",
      "source_id": "RESULT",
      "title": "入库官方赛果：2026-11-29T04:19:56.271533Z",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/results/0022600301/data.json"
    },
    {
      "applies_to": "0022600301",
      "covers": [
        "evidence_review",
        "role_transition_review",
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.896Z",
      "source_id": "PBP",
      "title": "NBA 官方文字逐回合归档",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/live/events/2026-11-29T04-19-48.049757Z-c4e0c10e65de9693a168f537.jsonl"
    },
    {
      "applies_to": "0022600301",
      "covers": [
        "media_intelligence",
        "evidence_review"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T08:59:09.561Z",
      "source_id": "LEAGUE",
      "title": "NBA 官方本场完赛报道或计分簿",
      "url": "https://statsdmz.nba.com/pdfs/20261128/20261128_PHIHOU_book.pdf"
    },
    {
      "applies_to": "0022600301",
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
    }
  ],
  "synthetic": false
}
```
