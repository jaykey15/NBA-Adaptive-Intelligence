# review · 0022600300-v202-initial

- **winner** (missed) OKC 111–119 MIL。冻结主胜概率 18.20%，Brier 0.6691。冻结里面的场地效率基线为主队 -5，人工净修正 -7 后主队 -12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。
- **score** (mixed) 主MIL102→119（-17），客OKC114→111（+3），以预测减实际。
- **margin** (missed) 预测主队分差 -12，实际 +8，有符号误差 -20。
- **total** (mixed) 总分 216→230，有符号误差 -14。分开核对双方，避免抵消掩盖误差。
- **players** (mixed) Ryan Rollins 分钟 38.333 (预计 28–40，内)、分 28 (预计 8–19，外)、板 4 (预计 1–6，内)、助 6 (预计 3–9，内)。Brayden Burries 分钟 37.1 (预计 27–39，内)、分 20 (预计 12–26，内)、板 7 (预计 3–10，内)、助 5 (预计 2–7，内)。Myles Turner 分钟 14.9 (预计 25–36，外)、分 8 (预计 8–20，内)、板 3 (预计 4–12，外)、助 1 (预计 0–5，内)。Shai Gilgeous-Alexander 分钟 35.15 (预计 31–41，内)、分 31 (预计 26–42，内)、板 1 (预计 2–9，外)、助 8 (预计 3–10，内)。Ajay Mitchell 分钟 33.3 (预计 27–39，内)、分 24 (预计 11–25，内)、板 4 (预计 1–8，内)、助 6 (预计 2–8，内)。Isaiah Hartenstein 分钟 31.5 (预计 26–38，内)、分 2 (预计 5–15，外)、板 12 (预计 7–16，内)、助 4 (预计 2–8，内)
- **quarters** (mixed) Q1实际OKC26–27MIL，原文 27–29，雄鹿双塔能否阻碍SGA半场起手；Q2实际OKC38–31MIL，原文 24–28，布里斯和勒韦尔衔接对雷霆前场防守；Q3实际OKC18–34MIL，原文 24–29，看雄鹿第二晚防守轮转、雷霆造罚球；Q4实际OKC29–27MIL，原文 27–28，观察领先轮换、前板与节奏放缓
- **tactics** (mixed) 雷霆半场64–58领先，雄鹿第三节34–18。SGA与哈滕在Q3相互送助攻，短区终结与回传三分均有实例。雄鹿用布里斯创造给迪昂外线，再以迪昂吊传给韦尔空接，阵地侧不仅依赖双塔篮板。雄鹿罚球出手率31.08%，雷霆9.18%，雷霆虽三分41.86%仍失利。何种协防和罚球差的可重复性未核定。
- **injuries** (mixed) 哈滕31.5分钟、12篮板及4助攻，SGA35.15分钟31分8助攻。雄鹿希罗原已记缺阵；罗林斯28分6助攻、布里斯20分5助攻、迪昂9助攻显示有多条已执行发起路径。
- **pressure** (mixed) 雷霆正常路径依赖大量罚球，实际罚球出手率9.18%且主队获胜。；雷霆41.86%未触发低于30%。；哈滕31.5分钟12板，特定协防受限未经识别。；SGA出场35.15分钟31分8助攻，夹击频率未知。；布里斯20分未到24，韦尔30分13板；团队前板条件还需分母。；缺统一回合数。

- E14 概率校准 · 场地效率估计MIL−5，人工净下调7至−12，严重低估雄鹿第三节实际轮换与多点发起。需要下一场预先验证罚球错配和替补第一发起，不能给单场爆冷自动加权。
- E15 无法可靠归因 · 局部回合能确认球与得分如何转移；完整阵容时序、首发起点和防守策略仍不足以单独判定因果。

## 证据逐项验收

场地效率估计MIL−5，人工净下调7至−12，严重低估雄鹿第三节实际轮换与多点发起。需要下一场预先验证罚球错配和替补第一发起，不能给单场爆冷自动加权。

EV_FOUR_FACTORS｜mixed｜原冻结 雷霆赛季失误约12.3%，雄鹿16.2%，支持控球差假设。。本场主队三分 36.36%，客队 41.86%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_INJURY_HISTORY｜not_testable｜原冻结：历史轨迹无有效锚点。。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_LINEUPS_PAIRS｜unknown｜原冻结判断：雄鹿高频五人组+7.19但少三人；雷霆可用组142回合+2.82。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_PLAYERS｜mixed｜逐个区间对账见 players。哈滕31.5分钟、12篮板及4助攻，SGA35.15分钟31分8助攻。雄鹿希罗原已记缺阵；罗林斯28分6助攻、布里斯20分5助攻、迪昂9助攻显示有多条已执行发起路径。；实际字段：/final_score/home；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_PLAYTYPES｜not_testable｜原冻结：无可比球队PPP。。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_RECENT_FORM｜missed｜原冻结判断：雷霆近5约−4.10，雄鹿约−5.89；短期差距小于赛季。。实际主队分差 +8。冻结主胜概率 18.20%，Brier 0.6691。冻结里面的场地效率基线为主队 -5，人工净修正 -7 后主队 -12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_SHOT_ZONES｜mixed｜原冻结 MIL指定区域覆盖不足，隔离双方区域比较。。本场主队三分 36.36%，客队 41.86%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_STRENGTH｜missed｜原冻结判断：雷霆赛季净+2.59，雄鹿−11.19。。实际主队分差 +8。冻结主胜概率 18.20%，Brier 0.6691。冻结里面的场地效率基线为主队 -5，人工净修正 -7 后主队 -12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_VENUE_REST｜missed｜原冻结判断：雄鹿背靠背从底特律回主，雷霆两天休息。。实际主队分差 +8。冻结主胜概率 18.20%，Brier 0.6691。冻结里面的场地效率基线为主队 -5，人工净修正 -7 后主队 -12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_MIL_INJ｜mixed｜哈滕31.5分钟、12篮板及4助攻，SGA35.15分钟31分8助攻。雄鹿希罗原已记缺阵；罗林斯28分6助攻、布里斯20分5助攻、迪昂9助攻显示有多条已执行发起路径。；实际字段：；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_MIL_JENK｜unknown｜原冻结判断：詹金斯称布里斯上场能抗压、选时机下坡，同时兼顾得分和组织。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_OKC_INJ｜mixed｜哈滕31.5分钟、12篮板及4助攻，SGA35.15分钟31分8助攻。雄鹿希罗原已记缺阵；罗林斯28分6助攻、布里斯20分5助攻、迪昂9助攻显示有多条已执行发起路径。；实际字段：；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_OKC_DAI｜unknown｜原冻结判断：戴格诺特认为近期近分落败与整场几个可控执行回合有关。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_MATCH｜missed｜原冻结判断：以两侧各自场景具体下调：雄鹿−9，因前三种半场/轮换发起路径同时受损与背靠背；雷霆−2，少霍姆格伦、杰伦和若干替补的空间/衔接损耗。调整幅度未校准、所以客胜中心仍需以摆出何种防守验证。。实际主队分差 +8。冻结主胜概率 18.20%，Brier 0.6691。冻结里面的场地效率基线为主队 -5，人工净修正 -7 后主队 -12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_CONTEXT｜unknown｜原冻结回读：双方本场知识上下文逐队核对，无可回读的正式针对性历史条目。。本场可追溯反例或支持点：雄鹿在希罗缺阵背景下，罗林斯、布里斯、迪昂分别送出6、5、9助攻。Q3布里斯给迪昂外线、迪昂再给韦尔空接是两种可观察的接续路径。若轮换仍类似，下一场逐回合区分第一发起和二次接应。。类比只在相似人员/回合条件下再检验。；实际字段：；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

EV_SOURCE｜unknown｜原冻结判断：确认沿用真实赛程、阵容来源和公开胜负市场比赛匹配。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现

## 球员战术角色验收

雷霆半场64–58领先，雄鹿第三节34–18。SGA与哈滕在Q3相互送助攻，短区终结与回传三分均有实例。雄鹿用布里斯创造给迪昂外线，再以迪昂吊传给韦尔空接，阵地侧不仅依赖双塔篮板。雄鹿罚球出手率31.08%，雷霆9.18%，雷霆虽三分41.86%仍失利。何种协防和罚球差的可重复性未核定。

MIL_ROLE_1｜执行：unknown；影响：unknown；冻结角色 primary_initiator（首发发起候选。）。Ryan Rollins 38.333分钟、6助攻、4板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：比较第一过球

MIL_ROLE_2｜执行：unknown；影响：unknown；冻结角色 secondary_initiator（上场突破表现获教练关注。）。Brayden Burries 37.1分钟、5助攻、7板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：核对顶弧和次弱边起手

MIL_ROLE_3｜执行：unknown；影响：unknown；冻结角色 pick_roll_handler（不同组可能主打中路。）。Ryan Rollins 38.333分钟、6助攻、4板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：每班挡拆发起

MIL_ROLE_4｜执行：unknown；影响：unknown；冻结角色 primary_finisher（内外压力条件。）。Myles Turner 14.9分钟、1助攻、3板；Brayden Burries 37.1分钟、5助攻、7板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：罚球/外弹终结

MIL_ROLE_5｜执行：unknown；影响：unknown；冻结角色 off_ball（无球掩护与定点拉开空间。）。Gary Trent Jr. 19.517分钟、1助攻、2板；AJ Green 23.6分钟、3助攻、2板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：接球出手

MIL_ROLE_6｜执行：unknown；影响：unknown；冻结角色 defensive_assignment（双塔对篮下和护板的不同作用。）。Myles Turner 14.9分钟、1助攻、3板；Kel'el Ware 30.833分钟、1助攻、13板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：实际重叠分钟和协防

MIL_ROLE_7｜执行：unknown；影响：unknown；冻结角色 development_priority（替代路径可能集中年轻球员。）。Brayden Burries 37.1分钟、5助攻、7板；Nate Ament 19.617分钟、1助攻、7板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：实际高度竞争回合

OKC_ROLE_1｜执行：unknown；影响：unknown；冻结角色 primary_initiator（第一发起候选，持球分配缺。）。Shai Gilgeous-Alexander 35.15分钟、8助攻、1板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：检验每节第一发起

OKC_ROLE_2｜执行：unknown；影响：unknown；冻结角色 secondary_initiator（杰伦缺阵时第二侧可能上升。）。Ajay Mitchell 33.3分钟、6助攻、4板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：看次攻和强侧夹击出球

OKC_ROLE_3｜执行：unknown；影响：unknown；冻结角色 pick_roll_handler（哈滕施泰因掩护角色可观测。）。Shai Gilgeous-Alexander 35.15分钟、8助攻、1板；Ajay Mitchell 33.3分钟、6助攻、4板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：标注挡拆配对

OKC_ROLE_4｜执行：unknown；影响：unknown；冻结角色 primary_finisher（篮下中投两种终结。）。Shai Gilgeous-Alexander 35.15分钟、8助攻、1板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：罚球和出手类型

OKC_ROLE_5｜执行：unknown；影响：unknown；冻结角色 off_ball（接球投射拉宽空间。）。Jared McCain 30.983分钟、1助攻、4板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：看助攻来源

OKC_ROLE_6｜执行：unknown；影响：unknown；冻结角色 defensive_assignment（外围防守和协防功能。）。Alex Caruso 24.283分钟、4助攻、3板；Isaiah Hartenstein 31.5分钟、4助攻、12板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：实际双人覆盖

OKC_ROLE_7｜执行：unknown；影响：unknown；冻结角色 development_priority（替补机会受缺阵驱动。）。Bennett Stirtz 17.083分钟、0助攻、1板；Micah Peavy 24.233分钟、1助攻、9板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：实际出场角色

## 结构化明细

```json
{
  "assessment": {
    "injuries": {
      "finding": "哈滕31.5分钟、12篮板及4助攻，SGA35.15分钟31分8助攻。雄鹿希罗原已记缺阵；罗林斯28分6助攻、布里斯20分5助攻、迪昂9助攻显示有多条已执行发起路径。",
      "verdict": "mixed"
    },
    "margin": {
      "finding": "预测主队分差 -12，实际 +8，有符号误差 -20。",
      "verdict": "missed"
    },
    "players": {
      "finding": "Ryan Rollins 分钟 38.333 (预计 28–40，内)、分 28 (预计 8–19，外)、板 4 (预计 1–6，内)、助 6 (预计 3–9，内)。Brayden Burries 分钟 37.1 (预计 27–39，内)、分 20 (预计 12–26，内)、板 7 (预计 3–10，内)、助 5 (预计 2–7，内)。Myles Turner 分钟 14.9 (预计 25–36，外)、分 8 (预计 8–20，内)、板 3 (预计 4–12，外)、助 1 (预计 0–5，内)。Shai Gilgeous-Alexander 分钟 35.15 (预计 31–41，内)、分 31 (预计 26–42，内)、板 1 (预计 2–9，外)、助 8 (预计 3–10，内)。Ajay Mitchell 分钟 33.3 (预计 27–39，内)、分 24 (预计 11–25，内)、板 4 (预计 1–8，内)、助 6 (预计 2–8，内)。Isaiah Hartenstein 分钟 31.5 (预计 26–38，内)、分 2 (预计 5–15，外)、板 12 (预计 7–16，内)、助 4 (预计 2–8，内)",
      "verdict": "mixed"
    },
    "pressure": {
      "finding": "雷霆正常路径依赖大量罚球，实际罚球出手率9.18%且主队获胜。；雷霆41.86%未触发低于30%。；哈滕31.5分钟12板，特定协防受限未经识别。；SGA出场35.15分钟31分8助攻，夹击频率未知。；布里斯20分未到24，韦尔30分13板；团队前板条件还需分母。；缺统一回合数。",
      "verdict": "mixed"
    },
    "quarters": {
      "finding": "Q1实际OKC26–27MIL，原文 27–29，雄鹿双塔能否阻碍SGA半场起手；Q2实际OKC38–31MIL，原文 24–28，布里斯和勒韦尔衔接对雷霆前场防守；Q3实际OKC18–34MIL，原文 24–29，看雄鹿第二晚防守轮转、雷霆造罚球；Q4实际OKC29–27MIL，原文 27–28，观察领先轮换、前板与节奏放缓",
      "verdict": "mixed"
    },
    "score": {
      "finding": "主MIL102→119（-17），客OKC114→111（+3），以预测减实际。",
      "verdict": "mixed"
    },
    "tactics": {
      "finding": "雷霆半场64–58领先，雄鹿第三节34–18。SGA与哈滕在Q3相互送助攻，短区终结与回传三分均有实例。雄鹿用布里斯创造给迪昂外线，再以迪昂吊传给韦尔空接，阵地侧不仅依赖双塔篮板。雄鹿罚球出手率31.08%，雷霆9.18%，雷霆虽三分41.86%仍失利。何种协防和罚球差的可重复性未核定。",
      "verdict": "mixed"
    },
    "total": {
      "finding": "总分 216→230，有符号误差 -14。分开核对双方，避免抵消掩盖误差。",
      "verdict": "mixed"
    },
    "winner": {
      "finding": "OKC 111–119 MIL。冻结主胜概率 18.20%，Brier 0.6691。冻结里面的场地效率基线为主队 -5，人工净修正 -7 后主队 -12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。",
      "verdict": "missed"
    }
  },
  "errors": [
    {
      "code": "E14",
      "finding": "场地效率估计MIL−5，人工净下调7至−12，严重低估雄鹿第三节实际轮换与多点发起。需要下一场预先验证罚球错配和替补第一发起，不能给单场爆冷自动加权。",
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
        "finding": "原冻结 雷霆赛季失误约12.3%，雄鹿16.2%，支持控球差假设。。本场主队三分 36.36%，客队 41.86%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。",
        "item_id": "EV_FOUR_FACTORS",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：历史轨迹无有效锚点。。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_INJURY_HISTORY",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "not_testable"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：雄鹿高频五人组+7.19但少三人；雷霆可用组142回合+2.82。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_LINEUPS_PAIRS",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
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
        "finding": "逐个区间对账见 players。哈滕31.5分钟、12篮板及4助攻，SGA35.15分钟31分8助攻。雄鹿希罗原已记缺阵；罗林斯28分6助攻、布里斯20分5助攻、迪昂9助攻显示有多条已执行发起路径。",
        "item_id": "EV_PLAYERS",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：无可比球队PPP。。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_PLAYTYPES",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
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
        "finding": "原冻结判断：雷霆近5约−4.10，雄鹿约−5.89；短期差距小于赛季。。实际主队分差 +8。冻结主胜概率 18.20%，Brier 0.6691。冻结里面的场地效率基线为主队 -5，人工净修正 -7 后主队 -12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_RECENT_FORM",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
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
        "finding": "原冻结 MIL指定区域覆盖不足，隔离双方区域比较。。本场主队三分 36.36%，客队 41.86%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。",
        "item_id": "EV_SHOT_ZONES",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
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
        "finding": "原冻结判断：雷霆赛季净+2.59，雄鹿−11.19。。实际主队分差 +8。冻结主胜概率 18.20%，Brier 0.6691。冻结里面的场地效率基线为主队 -5，人工净修正 -7 后主队 -12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_STRENGTH",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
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
        "finding": "原冻结判断：雄鹿背靠背从底特律回主，雷霆两天休息。。实际主队分差 +8。冻结主胜概率 18.20%，Brier 0.6691。冻结里面的场地效率基线为主队 -5，人工净修正 -7 后主队 -12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_VENUE_REST",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "missed"
      },
      {
        "actual_result_paths": [],
        "finding": "哈滕31.5分钟、12篮板及4助攻，SGA35.15分钟31分8助攻。雄鹿希罗原已记缺阵；罗林斯28分6助攻、布里斯20分5助攻、迪昂9助攻显示有多条已执行发起路径。",
        "item_id": "EV_MIL_INJ",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：詹金斯称布里斯上场能抗压、选时机下坡，同时兼顾得分和组织。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_MIL_JENK",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "哈滕31.5分钟、12篮板及4助攻，SGA35.15分钟31分8助攻。雄鹿希罗原已记缺阵；罗林斯28分6助攻、布里斯20分5助攻、迪昂9助攻显示有多条已执行发起路径。",
        "item_id": "EV_OKC_INJ",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：戴格诺特认为近期近分落败与整场几个可控执行回合有关。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_OKC_DAI",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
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
        "finding": "原冻结判断：以两侧各自场景具体下调：雄鹿−9，因前三种半场/轮换发起路径同时受损与背靠背；雷霆−2，少霍姆格伦、杰伦和若干替补的空间/衔接损耗。调整幅度未校准、所以客胜中心仍需以摆出何种防守验证。。实际主队分差 +8。冻结主胜概率 18.20%，Brier 0.6691。冻结里面的场地效率基线为主队 -5，人工净修正 -7 后主队 -12。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_MATCH",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "missed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结回读：双方本场知识上下文逐队核对，无可回读的正式针对性历史条目。。本场可追溯反例或支持点：雄鹿在希罗缺阵背景下，罗林斯、布里斯、迪昂分别送出6、5、9助攻。Q3布里斯给迪昂外线、迪昂再给韦尔空接是两种可观察的接续路径。若轮换仍类似，下一场逐回合区分第一发起和二次接应。。类比只在相似人员/回合条件下再检验。",
        "item_id": "EV_CONTEXT",
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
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
        "lesson": "希罗缺阵且布里斯、迪昂、韦尔可共同担任轮换中枢；失效条件：伤员回归、同场组合变化或实际回合不复现",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      }
    ],
    "summary": "场地效率估计MIL−5，人工净下调7至−12，严重低估雄鹿第三节实际轮换与多点发起。需要下一场预先验证罚球错配和替补第一发起，不能给单场爆冷自动加权。"
  },
  "game_id": "0022600300",
  "hypothesis_checks": {
    "H1": {
      "finding": "SGA与哈滕Q3 10:54和3:05双向助攻确有实例，SGA31分8助攻。OKC低罚球率及第三节18分反驳该组合足以维持进攻。",
      "verdict": "mixed"
    },
    "H2": {
      "finding": "MIL总篮板率54.84%，韦尔13板并有内线空接实例；双塔同场前板和二次得分需独立分母。",
      "verdict": "mixed"
    },
    "H3": {
      "finding": "罗林斯6助攻、布里斯5助攻、迪昂9助攻，雄鹿第三节取34分。缺首侧责任归因及失误分组，不支持整体组织只剩一条线。",
      "verdict": "missed"
    }
  },
  "media_intelligence": {
    "impact_summary": "官方结果和实有赛后报道补充事实。未读取可确认发言原文处按实际缺口记录，不从赛后媒体倒推赛前可知性。",
    "pregame_checks": [
      {
        "finding": "哈滕31.5分钟、12篮板及4助攻，SGA35.15分钟31分8助攻。雄鹿希罗原已记缺阵；罗林斯28分6助攻、布里斯20分5助攻、迪昂9助攻显示有多条已执行发起路径。",
        "item_id": "MIL_INJ",
        "source_ids": [
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "Taylor Jenkins的赛前材料保留原意；本场回合不足以证实所述机制。实际出场见正式球员行。",
        "item_id": "MIL_JENK",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "finding": "哈滕31.5分钟、12篮板及4助攻，SGA35.15分钟31分8助攻。雄鹿希罗原已记缺阵；罗林斯28分6助攻、布里斯20分5助攻、迪昂9助攻显示有多条已执行发起路径。",
        "item_id": "OKC_INJ",
        "source_ids": [
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "Mark Daigneault的赛前材料保留原意；本场回合不足以证实所述机制。",
        "item_id": "OKC_DAI",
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
            "query_or_page": "site:nba.com/thunder \"Oklahoma City Thunder\" Oklahoma City Thunder vs Milwaukee Bucks November 28 2026 postgame coach or team recap",
            "status": "searched_no_relevant"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "核对 NBA 终场来源。比赛报道、计分簿或标题不算原始访谈。",
            "query_or_page": "https://www.nba.com/watch/video/game-recap-bucks-119-thunder-111-nov-28",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "当地复盘核对雄鹿第三节转势与Ware、Rollins、Burries。作为有署名报道，只用作结果和阶段线索。",
            "query_or_page": "https://www.brewhoop.com/bucks-scores-results/82797/milwaukee-vs-oklahoma-city-thunder-final-score-recap-ryan-rollins-brayden-burries-kelel-ware",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "query_or_page": "\"Oklahoma City Thunder\" Oklahoma City Thunder vs Milwaukee Bucks November 28 2026 postgame player interview locker room player media November 28 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "official_action",
            "id": "OKC_FINAL",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "team",
            "source_ids": [
              "LEAGUE"
            ],
            "speaker": "NBA",
            "statement_summary": "正式终场 OKC 111–119 MIL。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          },
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "OKC_REPORT",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "reporter",
            "source_ids": [
              "REPORT"
            ],
            "speaker": "Brew Hoop",
            "statement_summary": "当地复盘核对雄鹿第三节转势与Ware、Rollins、Burries。作为有署名报道，只用作结果和阶段线索。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "没有可核验的本场教练发言原文。",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com \"Oklahoma City Thunder\" Oklahoma City Thunder vs Milwaukee Bucks November 28 2026 postgame media availability coach video",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "phase": "postgame_player",
            "query_or_page": "\"Oklahoma City Thunder\" Oklahoma City Thunder vs Milwaukee Bucks November 28 2026 postgame player interview locker room player media November 28 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "未使用可作为球队独立赛后声明的正文；官方联盟赛果另列。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/thunder \"Oklahoma City Thunder\" Oklahoma City Thunder vs Milwaukee Bucks November 28 2026 postgame coach or team recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "当地复盘核对雄鹿第三节转势与Ware、Rollins、Burries。作为有署名报道，只用作结果和阶段线索。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.brewhoop.com/bucks-scores-results/82797/milwaukee-vs-oklahoma-city-thunder-final-score-recap-ryan-rollins-brayden-burries-kelel-ware",
            "source_ids": [
              "REPORT"
            ],
            "status": "found"
          }
        ],
        "summary": "赛后四类渠道已定向检索；采访文本不足。比分和回合解释以官方档案为基础。",
        "team": "OKC"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "已定向搜索球队赛后页面；没有可逐段核验的本场采访正文进入研究。",
            "query_or_page": "site:nba.com/bucks \"Milwaukee Bucks\" Oklahoma City Thunder vs Milwaukee Bucks November 28 2026 postgame coach or team recap",
            "status": "searched_no_relevant"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "核对 NBA 终场来源。比赛报道、计分簿或标题不算原始访谈。",
            "query_or_page": "https://www.nba.com/watch/video/game-recap-bucks-119-thunder-111-nov-28",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "当地复盘核对雄鹿第三节转势与Ware、Rollins、Burries。作为有署名报道，只用作结果和阶段线索。",
            "query_or_page": "https://www.brewhoop.com/bucks-scores-results/82797/milwaukee-vs-oklahoma-city-thunder-final-score-recap-ryan-rollins-brayden-burries-kelel-ware",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "query_or_page": "\"Milwaukee Bucks\" Oklahoma City Thunder vs Milwaukee Bucks November 28 2026 postgame player interview locker room player media November 28 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "official_action",
            "id": "MIL_FINAL",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "team",
            "source_ids": [
              "LEAGUE"
            ],
            "speaker": "NBA",
            "statement_summary": "正式终场 OKC 111–119 MIL。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          },
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "MIL_REPORT",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "reporter",
            "source_ids": [
              "REPORT"
            ],
            "speaker": "Brew Hoop",
            "statement_summary": "当地复盘核对雄鹿第三节转势与Ware、Rollins、Burries。作为有署名报道，只用作结果和阶段线索。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "没有可核验的本场教练发言原文。",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com \"Milwaukee Bucks\" Oklahoma City Thunder vs Milwaukee Bucks November 28 2026 postgame media availability coach video",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "phase": "postgame_player",
            "query_or_page": "\"Milwaukee Bucks\" Oklahoma City Thunder vs Milwaukee Bucks November 28 2026 postgame player interview locker room player media November 28 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "未使用可作为球队独立赛后声明的正文；官方联盟赛果另列。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/bucks \"Milwaukee Bucks\" Oklahoma City Thunder vs Milwaukee Bucks November 28 2026 postgame coach or team recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "当地复盘核对雄鹿第三节转势与Ware、Rollins、Burries。作为有署名报道，只用作结果和阶段线索。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.brewhoop.com/bucks-scores-results/82797/milwaukee-vs-oklahoma-city-thunder-final-score-recap-ryan-rollins-brayden-burries-kelel-ware",
            "source_ids": [
              "REPORT"
            ],
            "status": "found"
          }
        ],
        "summary": "赛后四类渠道已定向检索；采访文本不足。比分和回合解释以官方档案为基础。",
        "team": "MIL"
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
      "finding": "雷霆正常路径依赖大量罚球，实际罚球出手率9.18%且主队获胜。",
      "verdict": "missed"
    },
    "B_favorite_cold": {
      "finding": "雷霆41.86%未触发低于30%。",
      "verdict": "unknown"
    },
    "C_favorite_paint": {
      "finding": "哈滕31.5分钟12板，特定协防受限未经识别。",
      "verdict": "unknown"
    },
    "D_star_limited": {
      "finding": "SGA出场35.15分钟31分8助攻，夹击频率未知。",
      "verdict": "mixed"
    },
    "E_role_breakout": {
      "finding": "布里斯20分未到24，韦尔30分13板；团队前板条件还需分母。",
      "verdict": "mixed"
    },
    "F_pace": {
      "finding": "缺统一回合数。",
      "verdict": "unknown"
    }
  },
  "prediction_id": "0022600300-v202-initial",
  "reviewed_at_utc": "2026-11-29T09:03:10.896Z",
  "role_transition_review": {
    "checks": [
      {
        "actual_players": [
          "Ryan Rollins"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_initiator（首发发起候选。）。Ryan Rollins 38.333分钟、6助攻、4板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。",
        "lesson": "比较第一过球",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Ryan Rollins assists",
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
        "role_id": "MIL_ROLE_1",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Brayden Burries"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 secondary_initiator（上场突破表现获教练关注。）。Brayden Burries 37.1分钟、5助攻、7板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。",
        "lesson": "核对顶弧和次弱边起手",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Brayden Burries assists",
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
        "role_id": "MIL_ROLE_2",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Ryan Rollins"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 pick_roll_handler（不同组可能主打中路。）。Ryan Rollins 38.333分钟、6助攻、4板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。",
        "lesson": "每班挡拆发起",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Ryan Rollins assists",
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
        "role_id": "MIL_ROLE_3",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Myles Turner",
          "Brayden Burries"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_finisher（内外压力条件。）。Myles Turner 14.9分钟、1助攻、3板；Brayden Burries 37.1分钟、5助攻、7板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。",
        "lesson": "罚球/外弹终结",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Myles Turner assists",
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
            "metric": "Brayden Burries assists",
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
        "role_id": "MIL_ROLE_4",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Gary Trent Jr.",
          "AJ Green"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 off_ball（无球掩护与定点拉开空间。）。Gary Trent Jr. 19.517分钟、1助攻、2板；AJ Green 23.6分钟、3助攻、2板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。",
        "lesson": "接球出手",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Gary Trent Jr. assists",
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
            "metric": "AJ Green assists",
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
        "role_id": "MIL_ROLE_5",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Myles Turner",
          "Kel'el Ware"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 defensive_assignment（双塔对篮下和护板的不同作用。）。Myles Turner 14.9分钟、1助攻、3板；Kel'el Ware 30.833分钟、1助攻、13板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。",
        "lesson": "实际重叠分钟和协防",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Myles Turner assists",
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
            "metric": "Kel'el Ware assists",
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
        "role_id": "MIL_ROLE_6",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Brayden Burries",
          "Nate Ament"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIL_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 development_priority（替代路径可能集中年轻球员。）。Brayden Burries 37.1分钟、5助攻、7板；Nate Ament 19.617分钟、1助攻、7板。定位对照本队回合 0022600300:459、0022600300:492，该次动作与全场角色需分别判断。",
        "lesson": "实际高度竞争回合",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Brayden Burries assists",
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
            "metric": "Nate Ament assists",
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
        "role_id": "MIL_ROLE_7",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Shai Gilgeous-Alexander"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_OKC_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_initiator（第一发起候选，持球分配缺。）。Shai Gilgeous-Alexander 35.15分钟、8助攻、1板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。",
        "lesson": "检验每节第一发起",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Shai Gilgeous-Alexander assists",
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
        "role_id": "OKC_ROLE_1",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Ajay Mitchell"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_OKC_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 secondary_initiator（杰伦缺阵时第二侧可能上升。）。Ajay Mitchell 33.3分钟、6助攻、4板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。",
        "lesson": "看次攻和强侧夹击出球",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Ajay Mitchell assists",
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
        "role_id": "OKC_ROLE_2",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Shai Gilgeous-Alexander",
          "Ajay Mitchell"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_OKC_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 pick_roll_handler（哈滕施泰因掩护角色可观测。）。Shai Gilgeous-Alexander 35.15分钟、8助攻、1板；Ajay Mitchell 33.3分钟、6助攻、4板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。",
        "lesson": "标注挡拆配对",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Shai Gilgeous-Alexander assists",
            "sample_definition": "Individual full-game line; assist count is a proxy and does not identify the primary role.",
            "source_ids": [
              "RESULT"
            ],
            "unit": "assists",
            "value": 8,
            "window": "verified final box"
          },
          {
            "method": "box_proxy",
            "metric": "Ajay Mitchell assists",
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
        "role_id": "OKC_ROLE_3",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Shai Gilgeous-Alexander"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_OKC_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_finisher（篮下中投两种终结。）。Shai Gilgeous-Alexander 35.15分钟、8助攻、1板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。",
        "lesson": "罚球和出手类型",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Shai Gilgeous-Alexander assists",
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
        "role_id": "OKC_ROLE_4",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Jared McCain"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_OKC_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 off_ball（接球投射拉宽空间。）。Jared McCain 30.983分钟、1助攻、4板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。",
        "lesson": "看助攻来源",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Jared McCain assists",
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
        "role_id": "OKC_ROLE_5",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Alex Caruso",
          "Isaiah Hartenstein"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_OKC_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 defensive_assignment（外围防守和协防功能。）。Alex Caruso 24.283分钟、4助攻、3板；Isaiah Hartenstein 31.5分钟、4助攻、12板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。",
        "lesson": "实际双人覆盖",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Alex Caruso assists",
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
            "metric": "Isaiah Hartenstein assists",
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
        "role_id": "OKC_ROLE_6",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Bennett Stirtz",
          "Micah Peavy"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_OKC_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 development_priority（替补机会受缺阵驱动。）。Bennett Stirtz 17.083分钟、0助攻、1板；Micah Peavy 24.233分钟、1助攻、9板。定位对照本队回合 0022600300:336、0022600300:453，该次动作与全场角色需分别判断。",
        "lesson": "实际出场角色",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Bennett Stirtz assists",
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
            "metric": "Micah Peavy assists",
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
        "role_id": "OKC_ROLE_7",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      }
    ],
    "summary": "雷霆半场64–58领先，雄鹿第三节34–18。SGA与哈滕在Q3相互送助攻，短区终结与回传三分均有实例。雄鹿用布里斯创造给迪昂外线，再以迪昂吊传给韦尔空接，阵地侧不仅依赖双塔篮板。雄鹿罚球出手率31.08%，雷霆9.18%，雷霆虽三分41.86%仍失利。何种协防和罚球差的可重复性未核定。"
  },
  "scenario_checks": {
    "availability": {
      "finding": "SGA和哈滕均稳定出场，韦尔出场30.833分钟。",
      "verdict": "supported"
    },
    "fatigue_rotation": {
      "finding": "原担忧雄鹿第三节轮转质量，实为34–18转折；不从单场否定背靠背影响。",
      "verdict": "missed"
    },
    "late_game": {
      "finding": "雄鹿Q4 1:12韦尔受助攻上篮后领先6分，并以最后罚球锁定。",
      "verdict": "mixed"
    },
    "pace_turnovers": {
      "finding": "无一致口径末段活球失误与转移效率。",
      "verdict": "unknown"
    },
    "perimeter": {
      "finding": "雷霆三分41.86%，可见输球并非由预设外线冰冷触发。",
      "verdict": "mixed"
    },
    "rebounding": {
      "finding": "雄鹿总篮板优势明显，前板和退防需单独核查。",
      "verdict": "mixed"
    }
  },
  "source_references": [
    {
      "applies_to": "0022600300",
      "covers": [
        "evidence_review",
        "role_transition_review"
      ],
      "grade": "corroborated",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.896Z",
      "source_id": "FROZEN",
      "title": "正式冻结数据及原始 Markdown：2026-11-29T00:19:20.627949Z",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/predictions/0022600300-v202-initial/data.json"
    },
    {
      "applies_to": "0022600300",
      "covers": [
        "evidence_review",
        "role_transition_review",
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.896Z",
      "source_id": "RESULT",
      "title": "入库官方赛果：2026-11-29T04:19:54.226688Z",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/results/0022600300/data.json"
    },
    {
      "applies_to": "0022600300",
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
      "applies_to": "0022600300",
      "covers": [
        "media_intelligence",
        "evidence_review"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T08:59:09.561Z",
      "source_id": "LEAGUE",
      "title": "NBA 官方本场完赛报道或计分簿",
      "url": "https://www.nba.com/watch/video/game-recap-bucks-119-thunder-111-nov-28"
    },
    {
      "applies_to": "0022600300",
      "covers": [
        "media_intelligence",
        "evidence_review"
      ],
      "grade": "corroborated",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T08:59:09.561Z",
      "source_id": "REPORT",
      "title": "Brew Hoop 本场赛后报道",
      "url": "https://www.brewhoop.com/bucks-scores-results/82797/milwaukee-vs-oklahoma-city-thunder-final-score-recap-ryan-rollins-brayden-burries-kelel-ware"
    }
  ],
  "synthetic": false
}
```
