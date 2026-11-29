# review · 0022600299-v202-initial

- **winner** (missed) IND 107–108 CHI。冻结主胜概率 40.70%，Brier 0.3516。冻结里面的同包描述性预览为主队 -1，人工净修正 -2 后主队 -3。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。
- **score** (mixed) 主CHI109→108（+1），客IND112→107（+5），以预测减实际。
- **margin** (missed) 预测主队分差 -3，实际 +1，有符号误差 -4。
- **total** (mixed) 总分 221→215，有符号误差 +6。分开核对双方，避免抵消掩盖误差。
- **players** (mixed) Matas Buzelis 分钟 35.383 (预计 30–39，内)、分 22 (预计 17–29，内)、板 7 (预计 3–9，内)、助 0 (预计 1–5，外)。Tre Jones 分钟 35.817 (预计 28–37，内)、分 19 (预计 8–18，外)、板 2 (预计 1–6，内)、助 8 (预计 4–10，内)。Jalen Smith 分钟 30.217 (预计 22–34，内)、分 9 (预计 10–21，外)、板 12 (预计 4–12，内)、助 3 (预计 0–5，内)。Pascal Siakam 分钟 29.85 (预计 29–38，内)、分 14 (预计 16–28，外)、板 5 (预计 4–11，内)、助 4 (预计 2–7，内)。Andrew Nembhard 分钟 37.567 (预计 28–38，内)、分 9 (预计 11–23，外)、板 1 (预计 1–6，内)、助 9 (预计 4–10，内)。Ivica Zubac 分钟 34.017 (预计 24–34，外)、分 14 (预计 7–17，内)、板 16 (预计 7–16，内)、助 4 (预计 0–5，内)
- **quarters** (mixed) Q1实际IND32–21CHI，原文 27–28，检验两队临时持球体系和祖巴茨的第一掩护；Q2实际IND26–29CHI，原文 26–28，观察吉迪不在时公牛板凳与步行者备控；Q3实际IND26–28CHI，原文 28–29，看西亚卡姆错位和布泽利斯反跑；Q4实际IND23–30CHI，原文 28–27，步行者防背靠背掉速，公牛追分看前板和罚球
- **tactics** (mixed) 步行者首节32–21，但第三节26–28、末节23–30。Nembhard在Q4 8:25助攻西亚卡姆三分，7:33送斯劳森反手上篮。公牛的备用得分从外线转向突破，1:31希尔德上篮反超，55.1秒布泽利斯突破上篮锁定108–107。两队总篮板率各50%，不足以归因卡位或祖巴茨顺下。
- **injuries** (mixed) 公牛吉迪赛前确认缺阵，正式球员行无出场。步行者麦康奈尔实际11.983分钟8分2助攻，二阵得到部分组织。琼斯、希尔德各8助攻表明公牛并非只剩一个发起口。
- **pressure** (mixed) 步行者预测客胜3，实际客负1，仍是单回合误差区。；步行者34.48%未触发≤30%。；无足够同场卡位/追踪判断。；布泽利斯35.383分钟22分并做出制胜动作，未见出场受限证据。；希尔德19分8助攻及关键突破，5记定量阈值未从箱分字段确认。；缺同口径回合估计。

- E14 概率校准 · 同包描述性预览主队−1，缺阵与体能修正把主队劣势加到−3。公牛实际两人各8助攻，需检验是否低估替代组织，不能从一分结局估计缺阵因果。
- E15 无法可靠归因 · 局部回合能确认球与得分如何转移；完整阵容时序、首发起点和防守策略仍不足以单独判定因果。

## 证据逐项验收

同包描述性预览主队−1，缺阵与体能修正把主队劣势加到−3。公牛实际两人各8助攻，需检验是否低估替代组织，不能从一分结局估计缺阵因果。

EV_FOUR_FACTORS｜mixed｜原冻结 CHI防守篮板率69.0%，IND需要祖巴茨把机会兑现。。本场主队三分 32.43%，客队 34.48%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_INJURY_HISTORY｜not_testable｜原冻结：历史伤停字段空；当天名单取正式PDF。。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_LINEUPS_PAIRS｜unknown｜原冻结判断：IND预计传统五人样本146回合净−12.74；CHI常用219回合组多人缺。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_PLAYERS｜mixed｜逐个区间对账见 players。公牛吉迪赛前确认缺阵，正式球员行无出场。步行者麦康奈尔实际11.983分钟8分2助攻，二阵得到部分组织。琼斯、希尔德各8助攻表明公牛并非只剩一个发起口。；实际字段：/final_score/home；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_PLAYTYPES｜not_testable｜原冻结：无全面11类球队PPP。。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_RECENT_FORM｜missed｜原冻结判断：公牛近10和近5估算净效率为正；步行者近5约−9.68。。实际主队分差 +1。冻结主胜概率 40.70%，Brier 0.3516。冻结里面的同包描述性预览为主队 -1，人工净修正 -2 后主队 -3。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_SHOT_ZONES｜mixed｜原冻结 投篮空间分箱用于观察护筐和弱侧空位，不能确认最近一次对位。。本场主队三分 32.43%，客队 34.48%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_STRENGTH｜missed｜原冻结判断：赛季步行者净效率−3.96、公牛−5.97。。实际主队分差 +1。冻结主胜概率 40.70%，Brier 0.3516。冻结里面的同包描述性预览为主队 -1，人工净修正 -2 后主队 -3。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_VENUE_REST｜missed｜原冻结判断：明确IND打第二晚，CHI休两天；CHI主场8场2胜。。实际主队分差 +1。冻结主胜概率 40.70%，Brier 0.3516。冻结里面的同包描述性预览为主队 -1，人工净修正 -2 后主队 -3。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_CHI_INJ｜mixed｜公牛吉迪赛前确认缺阵，正式球员行无出场。步行者麦康奈尔实际11.983分钟8分2助攻，二阵得到部分组织。琼斯、希尔德各8助攻表明公牛并非只剩一个发起口。；实际字段：；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_CHI_GID｜unknown｜原冻结判断：吉迪谈到与布泽利斯在上场末节重新参与，并认为团队执行改善。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_IND_INJ｜mixed｜公牛吉迪赛前确认缺阵，正式球员行无出场。步行者麦康奈尔实际11.983分钟8分2助攻，二阵得到部分组织。琼斯、希尔德各8助攻表明公牛并非只剩一个发起口。；实际字段：；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_IND_CAR｜unknown｜原冻结判断：卡莱尔表示上场有改善空间，需快速转向次日比赛。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_MATCH｜missed｜原冻结判断：主队−6、客队−4。芝加哥新确认吉迪缺阵，叠加鲍威尔与威尔逊缺阵，预期主动推进和弱侧启动减少。步行者已有哈利伯顿和后场缺口，又为客场背靠背。两项是明确的场景假设，不是拟合的球员因果系数。。实际主队分差 +1。冻结主胜概率 40.70%，Brier 0.3516。冻结里面的同包描述性预览为主队 -1，人工净修正 -2 后主队 -3。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_CONTEXT｜unknown｜原冻结回读：双方本场知识上下文逐队核对，无可回读的正式针对性历史条目。。本场可追溯反例或支持点：吉迪缺阵时琼斯和希尔德各8助攻，末节希尔德突破和布泽利斯持球两次反超。下次检查对手是否同样允许第二侧直线切入。。类比只在相似人员/回合条件下再检验。；实际字段：；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

EV_SOURCE｜unknown｜原冻结判断：确认沿用真实赛程、阵容来源和公开胜负市场比赛匹配。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现

## 球员战术角色验收

步行者首节32–21，但第三节26–28、末节23–30。Nembhard在Q4 8:25助攻西亚卡姆三分，7:33送斯劳森反手上篮。公牛的备用得分从外线转向突破，1:31希尔德上篮反超，55.1秒布泽利斯突破上篮锁定108–107。两队总篮板率各50%，不足以归因卡位或祖巴茨顺下。

CHI_ROLE_1｜执行：unknown；影响：unknown；冻结角色 primary_initiator（吉迪缺阵后最可预期的起手；待确认。）。Tre Jones 35.817分钟、8助攻、2板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：首节发起/第一过半场次数

CHI_ROLE_2｜执行：unknown；影响：unknown；冻结角色 secondary_initiator（弱侧二次出球路径。）。Matas Buzelis 35.383分钟、0助攻、7板；Jalen Smith 30.217分钟、3助攻、12板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：二次进攻及助攻路径

CHI_ROLE_3｜执行：unknown；影响：unknown；冻结角色 pick_roll_handler（可能承担首套挡拆。）。Tre Jones 35.817分钟、8助攻、2板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：挡拆持球与换防

CHI_ROLE_4｜执行：unknown；影响：unknown；冻结角色 primary_finisher（上一场24分，出手还会集中。）。Matas Buzelis 35.383分钟、0助攻、7板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：投篮触球与篮下频率

CHI_ROLE_5｜执行：unknown；影响：unknown；冻结角色 off_ball（用绕掩护为替代空间。）。Buddy Hield 31.717分钟、8助攻、6板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：接球出手和手递手

CHI_ROLE_6｜执行：unknown；影响：unknown；冻结角色 defensive_assignment（外线施压和篮下协防。）。Isaac Okoro 23.983分钟、1助攻、2板；Nic Claxton 17.783分钟、1助攻、2板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：正式对位和协防角度

CHI_ROLE_7｜执行：unknown；影响：unknown；冻结角色 development_priority（年轻人分钟机会不同，培养指令未确认。）。Matas Buzelis 35.383分钟、0助攻、7板；Noa Essengue 12.617分钟、1助攻、3板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：各节真实分钟

IND_ROLE_1｜执行：unknown；影响：unknown；冻结角色 primary_initiator（首发发起候选。）。Andrew Nembhard 37.567分钟、9助攻、1板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：首次运球与掩护

IND_ROLE_2｜执行：unknown；影响：unknown；冻结角色 secondary_initiator（错位持球主要后手。）。Pascal Siakam 29.85分钟、4助攻、5板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：侧翼单打出球

IND_ROLE_3｜执行：unknown；影响：unknown；冻结角色 pick_roll_handler（麦康奈尔状态改变替补挡拆。）。Andrew Nembhard 37.567分钟、9助攻、1板；T.J. McConnell 11.983分钟、2助攻、1板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：轮换和持球回合

IND_ROLE_4｜执行：unknown；影响：unknown；冻结角色 primary_finisher（翼侧和顺下终结。）。Pascal Siakam 29.85分钟、4助攻、5板；Ivica Zubac 34.017分钟、4助攻、16板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：罚球与篮下出手

IND_ROLE_5｜执行：unknown；影响：unknown；冻结角色 off_ball（弱侧站位和接球候选。）。Aaron Nesmith 35.233分钟、4助攻、6板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：三分来源和空切

IND_ROLE_6｜执行：unknown；影响：unknown；冻结角色 defensive_assignment（预计分守持球和篮下。）。Aaron Nesmith 35.233分钟、4助攻、6板；Ivica Zubac 34.017分钟、4助攻、16板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：直接对位复核

IND_ROLE_7｜执行：unknown；影响：unknown；冻结角色 development_priority（后卫深度下降增加观察机会。）。Jarace Walker 9.8分钟、1助攻、0板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：真实替补使用

## 结构化明细

```json
{
  "assessment": {
    "injuries": {
      "finding": "公牛吉迪赛前确认缺阵，正式球员行无出场。步行者麦康奈尔实际11.983分钟8分2助攻，二阵得到部分组织。琼斯、希尔德各8助攻表明公牛并非只剩一个发起口。",
      "verdict": "mixed"
    },
    "margin": {
      "finding": "预测主队分差 -3，实际 +1，有符号误差 -4。",
      "verdict": "missed"
    },
    "players": {
      "finding": "Matas Buzelis 分钟 35.383 (预计 30–39，内)、分 22 (预计 17–29，内)、板 7 (预计 3–9，内)、助 0 (预计 1–5，外)。Tre Jones 分钟 35.817 (预计 28–37，内)、分 19 (预计 8–18，外)、板 2 (预计 1–6，内)、助 8 (预计 4–10，内)。Jalen Smith 分钟 30.217 (预计 22–34，内)、分 9 (预计 10–21，外)、板 12 (预计 4–12，内)、助 3 (预计 0–5，内)。Pascal Siakam 分钟 29.85 (预计 29–38，内)、分 14 (预计 16–28，外)、板 5 (预计 4–11，内)、助 4 (预计 2–7，内)。Andrew Nembhard 分钟 37.567 (预计 28–38，内)、分 9 (预计 11–23，外)、板 1 (预计 1–6，内)、助 9 (预计 4–10，内)。Ivica Zubac 分钟 34.017 (预计 24–34，外)、分 14 (预计 7–17，内)、板 16 (预计 7–16，内)、助 4 (预计 0–5，内)",
      "verdict": "mixed"
    },
    "pressure": {
      "finding": "步行者预测客胜3，实际客负1，仍是单回合误差区。；步行者34.48%未触发≤30%。；无足够同场卡位/追踪判断。；布泽利斯35.383分钟22分并做出制胜动作，未见出场受限证据。；希尔德19分8助攻及关键突破，5记定量阈值未从箱分字段确认。；缺同口径回合估计。",
      "verdict": "mixed"
    },
    "quarters": {
      "finding": "Q1实际IND32–21CHI，原文 27–28，检验两队临时持球体系和祖巴茨的第一掩护；Q2实际IND26–29CHI，原文 26–28，观察吉迪不在时公牛板凳与步行者备控；Q3实际IND26–28CHI，原文 28–29，看西亚卡姆错位和布泽利斯反跑；Q4实际IND23–30CHI，原文 28–27，步行者防背靠背掉速，公牛追分看前板和罚球",
      "verdict": "mixed"
    },
    "score": {
      "finding": "主CHI109→108（+1），客IND112→107（+5），以预测减实际。",
      "verdict": "mixed"
    },
    "tactics": {
      "finding": "步行者首节32–21，但第三节26–28、末节23–30。Nembhard在Q4 8:25助攻西亚卡姆三分，7:33送斯劳森反手上篮。公牛的备用得分从外线转向突破，1:31希尔德上篮反超，55.1秒布泽利斯突破上篮锁定108–107。两队总篮板率各50%，不足以归因卡位或祖巴茨顺下。",
      "verdict": "mixed"
    },
    "total": {
      "finding": "总分 221→215，有符号误差 +6。分开核对双方，避免抵消掩盖误差。",
      "verdict": "mixed"
    },
    "winner": {
      "finding": "IND 107–108 CHI。冻结主胜概率 40.70%，Brier 0.3516。冻结里面的同包描述性预览为主队 -1，人工净修正 -2 后主队 -3。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。",
      "verdict": "missed"
    }
  },
  "errors": [
    {
      "code": "E14",
      "finding": "同包描述性预览主队−1，缺阵与体能修正把主队劣势加到−3。公牛实际两人各8助攻，需检验是否低估替代组织，不能从一分结局估计缺阵因果。",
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
        "finding": "原冻结 CHI防守篮板率69.0%，IND需要祖巴茨把机会兑现。。本场主队三分 32.43%，客队 34.48%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。",
        "item_id": "EV_FOUR_FACTORS",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：历史伤停字段空；当天名单取正式PDF。。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_INJURY_HISTORY",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "not_testable"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：IND预计传统五人样本146回合净−12.74；CHI常用219回合组多人缺。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_LINEUPS_PAIRS",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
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
        "finding": "逐个区间对账见 players。公牛吉迪赛前确认缺阵，正式球员行无出场。步行者麦康奈尔实际11.983分钟8分2助攻，二阵得到部分组织。琼斯、希尔德各8助攻表明公牛并非只剩一个发起口。",
        "item_id": "EV_PLAYERS",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：无全面11类球队PPP。。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_PLAYTYPES",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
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
        "finding": "原冻结判断：公牛近10和近5估算净效率为正；步行者近5约−9.68。。实际主队分差 +1。冻结主胜概率 40.70%，Brier 0.3516。冻结里面的同包描述性预览为主队 -1，人工净修正 -2 后主队 -3。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_RECENT_FORM",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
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
        "finding": "原冻结 投篮空间分箱用于观察护筐和弱侧空位，不能确认最近一次对位。。本场主队三分 32.43%，客队 34.48%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。",
        "item_id": "EV_SHOT_ZONES",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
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
        "finding": "原冻结判断：赛季步行者净效率−3.96、公牛−5.97。。实际主队分差 +1。冻结主胜概率 40.70%，Brier 0.3516。冻结里面的同包描述性预览为主队 -1，人工净修正 -2 后主队 -3。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_STRENGTH",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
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
        "finding": "原冻结判断：明确IND打第二晚，CHI休两天；CHI主场8场2胜。。实际主队分差 +1。冻结主胜概率 40.70%，Brier 0.3516。冻结里面的同包描述性预览为主队 -1，人工净修正 -2 后主队 -3。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_VENUE_REST",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "missed"
      },
      {
        "actual_result_paths": [],
        "finding": "公牛吉迪赛前确认缺阵，正式球员行无出场。步行者麦康奈尔实际11.983分钟8分2助攻，二阵得到部分组织。琼斯、希尔德各8助攻表明公牛并非只剩一个发起口。",
        "item_id": "EV_CHI_INJ",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：吉迪谈到与布泽利斯在上场末节重新参与，并认为团队执行改善。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_CHI_GID",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "公牛吉迪赛前确认缺阵，正式球员行无出场。步行者麦康奈尔实际11.983分钟8分2助攻，二阵得到部分组织。琼斯、希尔德各8助攻表明公牛并非只剩一个发起口。",
        "item_id": "EV_IND_INJ",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：卡莱尔表示上场有改善空间，需快速转向次日比赛。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_IND_CAR",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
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
        "finding": "原冻结判断：主队−6、客队−4。芝加哥新确认吉迪缺阵，叠加鲍威尔与威尔逊缺阵，预期主动推进和弱侧启动减少。步行者已有哈利伯顿和后场缺口，又为客场背靠背。两项是明确的场景假设，不是拟合的球员因果系数。。实际主队分差 +1。冻结主胜概率 40.70%，Brier 0.3516。冻结里面的同包描述性预览为主队 -1，人工净修正 -2 后主队 -3。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_MATCH",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "missed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结回读：双方本场知识上下文逐队核对，无可回读的正式针对性历史条目。。本场可追溯反例或支持点：吉迪缺阵时琼斯和希尔德各8助攻，末节希尔德突破和布泽利斯持球两次反超。下次检查对手是否同样允许第二侧直线切入。。类比只在相似人员/回合条件下再检验。",
        "item_id": "EV_CONTEXT",
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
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
        "lesson": "吉迪缺阵且琼斯、希尔德、布泽利斯可用；失效条件：吉迪恢复、三位球员轮换退出或反例出现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      }
    ],
    "summary": "同包描述性预览主队−1，缺阵与体能修正把主队劣势加到−3。公牛实际两人各8助攻，需检验是否低估替代组织，不能从一分结局估计缺阵因果。"
  },
  "game_id": "0022600299",
  "hypothesis_checks": {
    "H1": {
      "finding": "西亚卡姆14分及Q4接Nembhard三分；轮换内祖巴茨并无足够标注来区分顺下与前板。预测的一个回合优势未维持到终场。",
      "verdict": "mixed"
    },
    "H2": {
      "finding": "芝加哥首节仅21分并落后11，末节30–23有突破；缺前8秒出手汇总，不能把翻盘归因客队体能。",
      "verdict": "mixed"
    },
    "H3": {
      "finding": "琼斯、希尔德各19分和8助攻。最后反超之一来自希尔德突破，不限于外线补位。",
      "verdict": "supported"
    }
  },
  "media_intelligence": {
    "impact_summary": "官方结果和实有赛后报道补充事实。未读取可确认发言原文处按实际缺口记录，不从赛后媒体倒推赛前可知性。",
    "pregame_checks": [
      {
        "finding": "公牛吉迪赛前确认缺阵，正式球员行无出场。步行者麦康奈尔实际11.983分钟8分2助攻，二阵得到部分组织。琼斯、希尔德各8助攻表明公牛并非只剩一个发起口。",
        "item_id": "CHI_INJ",
        "source_ids": [
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "Josh Giddey的赛前材料保留原意；本场回合不足以证实所述机制。实际出场见正式球员行。",
        "item_id": "CHI_GID",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "finding": "公牛吉迪赛前确认缺阵，正式球员行无出场。步行者麦康奈尔实际11.983分钟8分2助攻，二阵得到部分组织。琼斯、希尔德各8助攻表明公牛并非只剩一个发起口。",
        "item_id": "IND_INJ",
        "source_ids": [
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "Rick Carlisle的赛前材料保留原意；本场回合不足以证实所述机制。",
        "item_id": "IND_CAR",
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
            "detail": "Carlisle team video landing page, no readable statement",
            "query_or_page": "site:nba.com/pacers \"Indiana Pacers\" Indiana Pacers vs Chicago Bulls November 28 2026 postgame coach or team recap",
            "status": "unavailable"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "核对 NBA 终场来源。比赛报道、计分簿或标题不算原始访谈。",
            "query_or_page": "https://www.nba.com/watch/video/game-recap-bulls-108-pacers-107-nov-28",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "查询本场随队报道；只有结果/标题或取文失败，未使用未核实的引用。",
            "query_or_page": "Indianapolis Star Dustin Dopirak Indiana Pacers vs Chicago Bulls November 28 2026 postgame quotes game recap",
            "status": "searched_no_relevant"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "query_or_page": "\"Indiana Pacers\" Indiana Pacers vs Chicago Bulls November 28 2026 postgame player interview locker room player media November 28 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "official_action",
            "id": "IND_FINAL",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "team",
            "source_ids": [
              "LEAGUE"
            ],
            "speaker": "NBA",
            "statement_summary": "正式终场 IND 107–108 CHI。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Carlisle team video landing page, no readable statement",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com \"Indiana Pacers\" Indiana Pacers vs Chicago Bulls November 28 2026 postgame media availability coach video",
            "source_ids": [],
            "status": "unavailable"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "phase": "postgame_player",
            "query_or_page": "\"Indiana Pacers\" Indiana Pacers vs Chicago Bulls November 28 2026 postgame player interview locker room player media November 28 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "未使用可作为球队独立赛后声明的正文；官方联盟赛果另列。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/pacers \"Indiana Pacers\" Indiana Pacers vs Chicago Bulls November 28 2026 postgame coach or team recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "查询本场随队报道；只有结果/标题或取文失败，未使用未核实的引用。",
            "phase": "independent_reporting",
            "query_or_page": "Indianapolis Star Dustin Dopirak Indiana Pacers vs Chicago Bulls November 28 2026 postgame quotes game recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          }
        ],
        "summary": "赛后四类渠道已定向检索；采访文本不足。比分和回合解释以官方档案为基础。",
        "team": "IND"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "已定向搜索球队赛后页面；没有可逐段核验的本场采访正文进入研究。",
            "query_or_page": "site:nba.com/bulls \"Chicago Bulls\" Indiana Pacers vs Chicago Bulls November 28 2026 postgame coach or team recap",
            "status": "searched_no_relevant"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "核对 NBA 终场来源。比赛报道、计分簿或标题不算原始访谈。",
            "query_or_page": "https://www.nba.com/watch/video/game-recap-bulls-108-pacers-107-nov-28",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "查询本场随队报道；只有结果/标题或取文失败，未使用未核实的引用。",
            "query_or_page": "Chicago Bulls K.C. Johnson Indiana Pacers vs Chicago Bulls November 28 2026 postgame quotes game recap",
            "status": "searched_no_relevant"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "query_or_page": "\"Chicago Bulls\" Indiana Pacers vs Chicago Bulls November 28 2026 postgame player interview locker room player media November 28 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "official_action",
            "id": "CHI_FINAL",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "team",
            "source_ids": [
              "LEAGUE"
            ],
            "speaker": "NBA",
            "statement_summary": "正式终场 IND 107–108 CHI。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "没有可核验的本场教练发言原文。",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com \"Chicago Bulls\" Indiana Pacers vs Chicago Bulls November 28 2026 postgame media availability coach video",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "phase": "postgame_player",
            "query_or_page": "\"Chicago Bulls\" Indiana Pacers vs Chicago Bulls November 28 2026 postgame player interview locker room player media November 28 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "未使用可作为球队独立赛后声明的正文；官方联盟赛果另列。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/bulls \"Chicago Bulls\" Indiana Pacers vs Chicago Bulls November 28 2026 postgame coach or team recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "查询本场随队报道；只有结果/标题或取文失败，未使用未核实的引用。",
            "phase": "independent_reporting",
            "query_or_page": "Chicago Bulls K.C. Johnson Indiana Pacers vs Chicago Bulls November 28 2026 postgame quotes game recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          }
        ],
        "summary": "赛后四类渠道已定向检索；采访文本不足。比分和回合解释以官方档案为基础。",
        "team": "CHI"
      }
    ]
  },
  "missing_data": {
    "/source_references/0/published_at_utc": "来源未核实独立发布时间，记录真实检索时点。",
    "/source_references/1/published_at_utc": "来源未核实独立发布时间，记录真实检索时点。",
    "/source_references/2/published_at_utc": "来源未核实独立发布时间，记录真实检索时点。",
    "/source_references/3/published_at_utc": "来源未核实独立发布时间，记录真实检索时点。"
  },
  "original_scenario_checks": {
    "A_normal": {
      "finding": "步行者预测客胜3，实际客负1，仍是单回合误差区。",
      "verdict": "missed"
    },
    "B_favorite_cold": {
      "finding": "步行者34.48%未触发≤30%。",
      "verdict": "unknown"
    },
    "C_favorite_paint": {
      "finding": "无足够同场卡位/追踪判断。",
      "verdict": "unknown"
    },
    "D_star_limited": {
      "finding": "布泽利斯35.383分钟22分并做出制胜动作，未见出场受限证据。",
      "verdict": "unknown"
    },
    "E_role_breakout": {
      "finding": "希尔德19分8助攻及关键突破，5记定量阈值未从箱分字段确认。",
      "verdict": "mixed"
    },
    "F_pace": {
      "finding": "缺同口径回合估计。",
      "verdict": "unknown"
    }
  },
  "prediction_id": "0022600299-v202-initial",
  "reviewed_at_utc": "2026-11-29T09:03:10.896Z",
  "role_transition_review": {
    "checks": [
      {
        "actual_players": [
          "Tre Jones"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_initiator（吉迪缺阵后最可预期的起手；待确认。）。Tre Jones 35.817分钟、8助攻、2板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。",
        "lesson": "首节发起/第一过半场次数",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Tre Jones assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 8,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "CHI_ROLE_1",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Matas Buzelis",
          "Jalen Smith"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 secondary_initiator（弱侧二次出球路径。）。Matas Buzelis 35.383分钟、0助攻、7板；Jalen Smith 30.217分钟、3助攻、12板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。",
        "lesson": "二次进攻及助攻路径",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Matas Buzelis assists",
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
            "metric": "Jalen Smith assists",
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
        "role_id": "CHI_ROLE_2",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Tre Jones"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 pick_roll_handler（可能承担首套挡拆。）。Tre Jones 35.817分钟、8助攻、2板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。",
        "lesson": "挡拆持球与换防",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Tre Jones assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 8,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "CHI_ROLE_3",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Matas Buzelis"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_finisher（上一场24分，出手还会集中。）。Matas Buzelis 35.383分钟、0助攻、7板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。",
        "lesson": "投篮触球与篮下频率",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Matas Buzelis assists",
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
        "role_id": "CHI_ROLE_4",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Buddy Hield"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 off_ball（用绕掩护为替代空间。）。Buddy Hield 31.717分钟、8助攻、6板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。",
        "lesson": "接球出手和手递手",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Buddy Hield assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 8,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "CHI_ROLE_5",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Isaac Okoro",
          "Nic Claxton"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 defensive_assignment（外线施压和篮下协防。）。Isaac Okoro 23.983分钟、1助攻、2板；Nic Claxton 17.783分钟、1助攻、2板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。",
        "lesson": "正式对位和协防角度",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Isaac Okoro assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 1,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "Nic Claxton assists",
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
        "role_id": "CHI_ROLE_6",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Matas Buzelis",
          "Noa Essengue"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHI_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 development_priority（年轻人分钟机会不同，培养指令未确认。）。Matas Buzelis 35.383分钟、0助攻、7板；Noa Essengue 12.617分钟、1助攻、3板。定位对照本队回合 0022600299:657、0022600299:663，该次动作与全场角色需分别判断。",
        "lesson": "各节真实分钟",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Matas Buzelis assists",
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
            "metric": "Noa Essengue assists",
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
        "role_id": "CHI_ROLE_7",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Andrew Nembhard"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_IND_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_initiator（首发发起候选。）。Andrew Nembhard 37.567分钟、9助攻、1板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。",
        "lesson": "首次运球与掩护",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Andrew Nembhard assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 9,
            "window": "verified final box"
          }
        ],
        "media_item_ids": [],
        "role_id": "IND_ROLE_1",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Pascal Siakam"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_IND_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 secondary_initiator（错位持球主要后手。）。Pascal Siakam 29.85分钟、4助攻、5板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。",
        "lesson": "侧翼单打出球",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Pascal Siakam assists",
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
        "role_id": "IND_ROLE_2",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Andrew Nembhard",
          "T.J. McConnell"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_IND_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 pick_roll_handler（麦康奈尔状态改变替补挡拆。）。Andrew Nembhard 37.567分钟、9助攻、1板；T.J. McConnell 11.983分钟、2助攻、1板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。",
        "lesson": "轮换和持球回合",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Andrew Nembhard assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 9,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "T.J. McConnell assists",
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
        "role_id": "IND_ROLE_3",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Pascal Siakam",
          "Ivica Zubac"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_IND_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_finisher（翼侧和顺下终结。）。Pascal Siakam 29.85分钟、4助攻、5板；Ivica Zubac 34.017分钟、4助攻、16板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。",
        "lesson": "罚球与篮下出手",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Pascal Siakam assists",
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
            "metric": "Ivica Zubac assists",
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
        "role_id": "IND_ROLE_4",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Aaron Nesmith"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_IND_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 off_ball（弱侧站位和接球候选。）。Aaron Nesmith 35.233分钟、4助攻、6板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。",
        "lesson": "三分来源和空切",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Aaron Nesmith assists",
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
        "role_id": "IND_ROLE_5",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Aaron Nesmith",
          "Ivica Zubac"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_IND_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 defensive_assignment（预计分守持球和篮下。）。Aaron Nesmith 35.233分钟、4助攻、6板；Ivica Zubac 34.017分钟、4助攻、16板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。",
        "lesson": "直接对位复核",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Aaron Nesmith assists",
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
            "metric": "Ivica Zubac assists",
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
        "role_id": "IND_ROLE_6",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Jarace Walker"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_IND_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 development_priority（后卫深度下降增加观察机会。）。Jarace Walker 9.8分钟、1助攻、0板。定位对照本队回合 0022600299:564、0022600299:571，该次动作与全场角色需分别判断。",
        "lesson": "真实替补使用",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Jarace Walker assists",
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
        "role_id": "IND_ROLE_7",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      }
    ],
    "summary": "步行者首节32–21，但第三节26–28、末节23–30。Nembhard在Q4 8:25助攻西亚卡姆三分，7:33送斯劳森反手上篮。公牛的备用得分从外线转向突破，1:31希尔德上篮反超，55.1秒布泽利斯突破上篮锁定108–107。两队总篮板率各50%，不足以归因卡位或祖巴茨顺下。"
  },
  "scenario_checks": {
    "availability": {
      "finding": "麦康奈尔实际出场11.983分钟。",
      "verdict": "supported"
    },
    "fatigue_rotation": {
      "finding": "印第安纳末节23对公牛30，阵容和防守变化混在其中。",
      "verdict": "mixed"
    },
    "late_game": {
      "finding": "最后1:31后数次交换领先，布泽利斯55.1秒反超。",
      "verdict": "supported"
    },
    "pace_turnovers": {
      "finding": "缺完整快攻及估算回合数。",
      "verdict": "unknown"
    },
    "perimeter": {
      "finding": "公牛32.43%三分，希尔德仍通过突破，布泽利斯末节突破终结。",
      "verdict": "mixed"
    },
    "rebounding": {
      "finding": "总篮板率各50%，前板与祖巴茨卡位未分拆。",
      "verdict": "unknown"
    }
  },
  "source_references": [
    {
      "applies_to": "0022600299",
      "covers": [
        "evidence_review",
        "role_transition_review"
      ],
      "grade": "corroborated",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.896Z",
      "source_id": "FROZEN",
      "title": "正式冻结数据及原始 Markdown：2026-11-29T00:16:30.684743Z",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/predictions/0022600299-v202-initial/data.json"
    },
    {
      "applies_to": "0022600299",
      "covers": [
        "evidence_review",
        "role_transition_review",
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.896Z",
      "source_id": "RESULT",
      "title": "入库官方赛果：2026-11-29T04:19:52.314323Z",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/results/0022600299/data.json"
    },
    {
      "applies_to": "0022600299",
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
      "applies_to": "0022600299",
      "covers": [
        "media_intelligence",
        "evidence_review"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T08:59:09.561Z",
      "source_id": "LEAGUE",
      "title": "NBA 官方本场完赛报道或计分簿",
      "url": "https://www.nba.com/watch/video/game-recap-bulls-108-pacers-107-nov-28"
    }
  ],
  "synthetic": false
}
```
