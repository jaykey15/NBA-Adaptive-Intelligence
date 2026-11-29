# review · 0022600298-v202-initial

- **winner** (missed) BKN 118–116 CHA。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。
- **score** (mixed) 主CHA110→116（-6），客BKN105→118（-13），以预测减实际。
- **margin** (missed) 预测主队分差 +5，实际 -2，有符号误差 +7。
- **total** (mixed) 总分 215→234，有符号误差 -19。分开核对双方，避免抵消掩盖误差。
- **players** (mixed) Brandon Miller 分钟 32.617 (预计 30–39，内)、分 4 (预计 17–34，外)、板 1 (预计 2–8，外)、助 3 (预计 2–7，内)。Naz Reid 分钟 38.183 (预计 28–39，内)、分 27 (预计 12–26，外)、板 4 (预计 4–13，内)、助 2 (预计 1–6，内)。Moussa Diabaté 缺正式出场行，未以零计分。Coby White 分钟 31.133 (预计 23–36，内)、分 37 (预计 11–23，外)、板 3 (预计 1–6，内)、助 4 (预计 3–8，内)。Julius Randle 分钟 34.9 (预计 29–38，内)、分 28 (预计 17–31，内)、板 6 (预计 3–10，内)、助 3 (预计 2–8，内)。Michael Porter Jr. 分钟 36.7 (预计 27–38，内)、分 23 (预计 10–24，内)、板 7 (预计 3–10，内)、助 3 (预计 0–5，内)。Day'Ron Sharpe 分钟 28.617 (预计 22–35，内)、分 19 (预计 6–15，外)、板 12 (预计 5–13，内)、助 5 (预计 1–6，内)。Mikel Brown Jr. 分钟 26.233 (预计 0–30，内)、分 9 (预计 0–21，内)、板 0 (预计 0–6，内)、助 5 (预计 0–7，内)
- **quarters** (mixed) Q1实际BKN39–21CHA，原文 CHA 27–27 BKN。先看兰德尔持球吸引协防后能否找到外弹射手。；Q2实际BKN34–29CHA，原文 CHA 27–24。观察篮网替补持球和黄蜂连续冲抢前板。；Q3实际BKN23–38CHA，原文 CHA 29–26。追踪篮网背靠背外线轮转及黄蜂挡拆后第二次进攻。；Q4实际BKN22–28CHA，原文 CHA 27–28。看黄蜂换防后能否护住篮板，篮网靠兰德尔打错位并寻求罚球。
- **tactics** (mixed) 篮网半场73–50，黄蜂第三节38–23、第四节28–22。Q4布朗给夏普接到三分和空切，篮网靠同一后卫—内线组合外拉或冲筐。黄蜂最后1:52怀特自创三分，12.9秒怀特转给里德切入追至2分。篮网53.5秒进攻违例，布朗24.3秒两罚不中。领先管理脆弱可见，背靠背体能机制仍与阵容/对手调度混杂。
- **injuries** (mixed) 迈克尔·波特23分、兰德尔28分，布朗26.233分钟9分5助攻，里德38.183分钟27分。出场可核，缺最后一分钟伤情及临场名单整体确认。
- **pressure** (mixed) 正常方向黄蜂+5，实为−2，篮网最大的进攻优势出现在上半场。；黄蜂30.56%未满足≤30%阈值。；无准入前板率或0–4英尺独立数据。；布朗26.233分钟并5助攻，第四节部分关键得分来自其和夏普配合；2罚不中不能反推出伤病限制。；波特23分、德明16分，空间贡献可见，弱侧持球分配未独立验证。；缺正式可比回合分母。

- E14 概率校准 · 同包效率预览篮网+1，人工向黄蜂调6分导致方向由客转主。实际黄蜂下半场优势未抵消上半场的外线差；单场需检验领先管理条件，不能把客场背靠背直接定义成全场净优势。
- E15 无法可靠归因 · 局部回合能确认球与得分如何转移；完整阵容时序、首发起点和防守策略仍不足以单独判定因果。

## 证据逐项验收

同包效率预览篮网+1，人工向黄蜂调6分导致方向由客转主。实际黄蜂下半场优势未抵消上半场的外线差；单场需检验领先管理条件，不能把客场背靠背直接定义成全场净优势。

EV_FOUR_FACTORS｜mixed｜原冻结 篮网进攻造罚球与黄蜂抢前板是两支球队不同的备用得分。。本场主队三分 30.56%，客队 43.59%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_INJURY_HISTORY｜not_testable｜原冻结：历史伤病轨迹没有可用锚点；当前官方另核。。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_LINEUPS_PAIRS｜unknown｜原冻结判断：篮网最常见五人113回合+4.16，黄蜂替代控卫组合115回合−8.61。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_PLAYERS｜mixed｜逐个区间对账见 players。迈克尔·波特23分、兰德尔28分，布朗26.233分钟9分5助攻，里德38.183分钟27分。出场可核，缺最后一分钟伤情及临场名单整体确认。；实际字段：/final_score/home；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_PLAYTYPES｜not_testable｜原冻结：阵容与战术桶比对后无独立可比球队战术PPP。。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_RECENT_FORM｜missed｜原冻结判断：最近10场净效率几乎相同，黄蜂最近5场优于篮网约8分。。实际主队分差 -2。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_SHOT_ZONES｜mixed｜原冻结 黄蜂赛季允许对手非底角三分476投196中，篮网可将这一弱点作为反制。。本场主队三分 30.56%，客队 43.59%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_STRENGTH｜missed｜原冻结判断：篮网赛季攻效高约6分，黄蜂防效较少失分。。实际主队分差 -2。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_VENUE_REST｜missed｜原冻结判断：黄蜂3–6主场，篮网3–8客场；两队分别最近11月25、27日打球。。实际主队分差 -2。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_CHA_INJ｜mixed｜迈克尔·波特23分、兰德尔28分，布朗26.233分钟9分5助攻，里德38.183分钟27分。出场可核，缺最后一分钟伤情及临场名单整体确认。；实际字段：；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_CHA_LEE｜unknown｜原冻结判断：李把输公牛时末节的问题指向突破后过早进入油漆区以及未结束的防守回合。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_BKN_INJ｜mixed｜迈克尔·波特23分、兰德尔28分，布朗26.233分钟9分5助攻，里德38.183分钟27分。出场可核，缺最后一分钟伤情及临场名单整体确认。；实际字段：；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_BKN_BROWN｜unknown｜原冻结判断：报道将布朗列为需留意的背靠背出场因素；非官宣伤停。。本场证据未提供与该判断同口径的因果检验。；实际字段：；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_ID｜supported｜同一NBA game_id与主客队匹配，正式预测早于实际跳球。；实际字段：/game_id,/away_team,/home_team；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_BASELINE｜missed｜原冻结判断：同包统计预览109.25–109.79，回合99.46。。实际主队分差 -2。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_DELTA｜missed｜原冻结判断：启发式由黄蜂+1、篮网−5构成主队净分+6，黄蜂增加的主要是内线二次回合，篮网的衔接和效率风险来自客场背靠背。。实际主队分差 -2。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_CONTEXT｜unknown｜原冻结回读：精确game_id的两队知识档案均未列入合适的历史正式复盘或知识条目。。本场可追溯反例或支持点：布朗在末节同一段给夏普创造外线三分与空切，但篮网随后出现进攻违例和两罚失手。下一场同阵容逐段检验衔接端第一发起与领先5分内的最后两分钟处理。。类比只在相似人员/回合条件下再检验。；实际字段：；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

EV_MARKETS｜not_testable｜原冻结：Predict和Polymarket均按正式全场胜负和加时口径匹配身份。。未建立同口径的正式结果或先前有效市场快照，保留未知。；实际字段：；来源：FROZEN,RESULT；经验：布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时

## 球员战术角色验收

篮网半场73–50，黄蜂第三节38–23、第四节28–22。Q4布朗给夏普接到三分和空切，篮网靠同一后卫—内线组合外拉或冲筐。黄蜂最后1:52怀特自创三分，12.9秒怀特转给里德切入追至2分。篮网53.5秒进攻违例，布朗24.3秒两罚不中。领先管理脆弱可见，背靠背体能机制仍与阵容/对手调度混杂。

CHA_R0｜执行：unknown；影响：unknown；冻结角色 primary_initiator（施罗德缺阵后怀特第一持球候选。）。Coby White 31.133分钟、4助攻、3板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

CHA_R1｜执行：unknown；影响：unknown；冻结角色 secondary_initiator（米勒兼做弱侧发起，角色量未核。）。Brandon Miller 32.617分钟、3助攻、1板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

CHA_R2｜执行：unknown；影响：unknown；冻结角色 pick_roll_handler（怀特和里德掩护预计组合，挡拆持球回合未核。）。Coby White 31.133分钟、4助攻、3板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

CHA_R3｜执行：unknown；影响：unknown；冻结角色 primary_finisher（上场35分，当前终结依赖是否被夹击。）。Brandon Miller 32.617分钟、3助攻、1板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

CHA_R4｜执行：unknown；影响：unknown；冻结角色 off_ball（已列可出场，作为弱侧射手可能释放米勒持球。）。Grayson Allen 26.433分钟、2助攻、1板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

CHA_R5｜执行：unknown；影响：unknown；冻结角色 defensive_assignment（护板及低位协防候选，直接看防对手未证实。）。冻结候选无可配对的正式球员行。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

CHA_R6｜执行：unknown；影响：unknown；冻结角色 development_priority（后场短缺可能增用，培养意图未被证实。）。Christian Anderson 16.533分钟、8助攻、2板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

BKN_R0｜执行：unknown；影响：unknown；冻结角色 primary_initiator（兰德尔为落位半场发起候选，触球占比待核。）。Julius Randle 34.9分钟、3助攻、6板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

BKN_R1｜执行：unknown；影响：unknown；冻结角色 secondary_initiator（德明可能在兰德尔后组织，布朗可用性影响二阵。）。Egor Dëmin 21.95分钟、3助攻、2板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

BKN_R2｜执行：unknown；影响：unknown；冻结角色 pick_roll_handler（布朗上场21分，是否领挡拆取决于真实背靠背分配。）。Mikel Brown Jr. 26.233分钟、5助攻、0板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

BKN_R3｜执行：unknown；影响：unknown；冻结角色 primary_finisher（位移接球和兰德尔分球后终结，份额未核。）。Michael Porter Jr. 36.7分钟、3助攻、7板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

BKN_R4｜执行：unknown；影响：unknown；冻结角色 off_ball（弱侧射手候选，可通过夹击回合独立观察。）。Michael Porter Jr. 36.7分钟、3助攻、7板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

BKN_R5｜执行：unknown；影响：unknown；冻结角色 defensive_assignment（禁区与篮板保护候选，是否被里德拉走待验。）。Day'Ron Sharpe 28.617分钟、5助攻、12板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

BKN_R6｜执行：unknown；影响：unknown；冻结角色 development_priority（近期表现不等于管理方培养使用指令。）。Mikel Brown Jr. 26.233分钟、5助攻、0板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。；替代解释：对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。；经验：按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。

## 结构化明细

```json
{
  "assessment": {
    "injuries": {
      "finding": "迈克尔·波特23分、兰德尔28分，布朗26.233分钟9分5助攻，里德38.183分钟27分。出场可核，缺最后一分钟伤情及临场名单整体确认。",
      "verdict": "mixed"
    },
    "margin": {
      "finding": "预测主队分差 +5，实际 -2，有符号误差 +7。",
      "verdict": "missed"
    },
    "players": {
      "finding": "Brandon Miller 分钟 32.617 (预计 30–39，内)、分 4 (预计 17–34，外)、板 1 (预计 2–8，外)、助 3 (预计 2–7，内)。Naz Reid 分钟 38.183 (预计 28–39，内)、分 27 (预计 12–26，外)、板 4 (预计 4–13，内)、助 2 (预计 1–6，内)。Moussa Diabaté 缺正式出场行，未以零计分。Coby White 分钟 31.133 (预计 23–36，内)、分 37 (预计 11–23，外)、板 3 (预计 1–6，内)、助 4 (预计 3–8，内)。Julius Randle 分钟 34.9 (预计 29–38，内)、分 28 (预计 17–31，内)、板 6 (预计 3–10，内)、助 3 (预计 2–8，内)。Michael Porter Jr. 分钟 36.7 (预计 27–38，内)、分 23 (预计 10–24，内)、板 7 (预计 3–10，内)、助 3 (预计 0–5，内)。Day'Ron Sharpe 分钟 28.617 (预计 22–35，内)、分 19 (预计 6–15，外)、板 12 (预计 5–13，内)、助 5 (预计 1–6，内)。Mikel Brown Jr. 分钟 26.233 (预计 0–30，内)、分 9 (预计 0–21，内)、板 0 (预计 0–6，内)、助 5 (预计 0–7，内)",
      "verdict": "mixed"
    },
    "pressure": {
      "finding": "正常方向黄蜂+5，实为−2，篮网最大的进攻优势出现在上半场。；黄蜂30.56%未满足≤30%阈值。；无准入前板率或0–4英尺独立数据。；布朗26.233分钟并5助攻，第四节部分关键得分来自其和夏普配合；2罚不中不能反推出伤病限制。；波特23分、德明16分，空间贡献可见，弱侧持球分配未独立验证。；缺正式可比回合分母。",
      "verdict": "mixed"
    },
    "quarters": {
      "finding": "Q1实际BKN39–21CHA，原文 CHA 27–27 BKN。先看兰德尔持球吸引协防后能否找到外弹射手。；Q2实际BKN34–29CHA，原文 CHA 27–24。观察篮网替补持球和黄蜂连续冲抢前板。；Q3实际BKN23–38CHA，原文 CHA 29–26。追踪篮网背靠背外线轮转及黄蜂挡拆后第二次进攻。；Q4实际BKN22–28CHA，原文 CHA 27–28。看黄蜂换防后能否护住篮板，篮网靠兰德尔打错位并寻求罚球。",
      "verdict": "mixed"
    },
    "score": {
      "finding": "主CHA110→116（-6），客BKN105→118（-13），以预测减实际。",
      "verdict": "mixed"
    },
    "tactics": {
      "finding": "篮网半场73–50，黄蜂第三节38–23、第四节28–22。Q4布朗给夏普接到三分和空切，篮网靠同一后卫—内线组合外拉或冲筐。黄蜂最后1:52怀特自创三分，12.9秒怀特转给里德切入追至2分。篮网53.5秒进攻违例，布朗24.3秒两罚不中。领先管理脆弱可见，背靠背体能机制仍与阵容/对手调度混杂。",
      "verdict": "mixed"
    },
    "total": {
      "finding": "总分 215→234，有符号误差 -19。分开核对双方，避免抵消掩盖误差。",
      "verdict": "mixed"
    },
    "winner": {
      "finding": "BKN 118–116 CHA。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。",
      "verdict": "missed"
    }
  },
  "errors": [
    {
      "code": "E14",
      "finding": "同包效率预览篮网+1，人工向黄蜂调6分导致方向由客转主。实际黄蜂下半场优势未抵消上半场的外线差；单场需检验领先管理条件，不能把客场背靠背直接定义成全场净优势。",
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
        "finding": "原冻结 篮网进攻造罚球与黄蜂抢前板是两支球队不同的备用得分。。本场主队三分 30.56%，客队 43.59%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。",
        "item_id": "EV_FOUR_FACTORS",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：历史伤病轨迹没有可用锚点；当前官方另核。。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_INJURY_HISTORY",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "not_testable"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：篮网最常见五人113回合+4.16，黄蜂替代控卫组合115回合−8.61。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_LINEUPS_PAIRS",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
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
        "finding": "逐个区间对账见 players。迈克尔·波特23分、兰德尔28分，布朗26.233分钟9分5助攻，里德38.183分钟27分。出场可核，缺最后一分钟伤情及临场名单整体确认。",
        "item_id": "EV_PLAYERS",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：阵容与战术桶比对后无独立可比球队战术PPP。。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_PLAYTYPES",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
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
        "finding": "原冻结判断：最近10场净效率几乎相同，黄蜂最近5场优于篮网约8分。。实际主队分差 -2。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_RECENT_FORM",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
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
        "finding": "原冻结 黄蜂赛季允许对手非底角三分476投196中，篮网可将这一弱点作为反制。。本场主队三分 30.56%，客队 43.59%。具体篮下、角区、防板或二次得分分母不由全队三分率替代。",
        "item_id": "EV_SHOT_ZONES",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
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
        "finding": "原冻结判断：篮网赛季攻效高约6分，黄蜂防效较少失分。。实际主队分差 -2。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_STRENGTH",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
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
        "finding": "原冻结判断：黄蜂3–6主场，篮网3–8客场；两队分别最近11月25、27日打球。。实际主队分差 -2。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_VENUE_REST",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "missed"
      },
      {
        "actual_result_paths": [],
        "finding": "迈克尔·波特23分、兰德尔28分，布朗26.233分钟9分5助攻，里德38.183分钟27分。出场可核，缺最后一分钟伤情及临场名单整体确认。",
        "item_id": "EV_CHA_INJ",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：李把输公牛时末节的问题指向突破后过早进入油漆区以及未结束的防守回合。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_CHA_LEE",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "迈克尔·波特23分、兰德尔28分，布朗26.233分钟9分5助攻，里德38.183分钟27分。出场可核，缺最后一分钟伤情及临场名单整体确认。",
        "item_id": "EV_BKN_INJ",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结判断：报道将布朗列为需留意的背靠背出场因素；非官宣伤停。。本场证据未提供与该判断同口径的因果检验。",
        "item_id": "EV_BKN_BROWN",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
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
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "supported"
      },
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "原冻结判断：同包统计预览109.25–109.79，回合99.46。。实际主队分差 -2。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_BASELINE",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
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
        "finding": "原冻结判断：启发式由黄蜂+1、篮网−5构成主队净分+6，黄蜂增加的主要是内线二次回合，篮网的衔接和效率风险来自客场背靠背。。实际主队分差 -2。冻结主胜概率 65.10%，Brier 0.4238。冻结里面的同包描述性预览为主队 -1，人工净修正 +6 后主队 +5。本组未见冻结记录包含可独立计入的 V1.9.2.4 对照，不用赛后重算作配对。 赛季、场地和人员影响不能由一场因果拆分。",
        "item_id": "EV_DELTA",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "missed"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结回读：精确game_id的两队知识档案均未列入合适的历史正式复盘或知识条目。。本场可追溯反例或支持点：布朗在末节同一段给夏普创造外线三分与空切，但篮网随后出现进攻违例和两罚失手。下一场同阵容逐段检验衔接端第一发起与领先5分内的最后两分钟处理。。类比只在相似人员/回合条件下再检验。",
        "item_id": "EV_CONTEXT",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "原冻结：Predict和Polymarket均按正式全场胜负和加时口径匹配身份。。未建立同口径的正式结果或先前有效市场快照，保留未知。",
        "item_id": "EV_MARKETS",
        "lesson": "布朗与夏普同时出场、对方收缩需要二次接应时；失效条件：当阵容改变或下一次同窗口数据反驳该连接效果时",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "not_testable"
      }
    ],
    "summary": "同包效率预览篮网+1，人工向黄蜂调6分导致方向由客转主。实际黄蜂下半场优势未抵消上半场的外线差；单场需检验领先管理条件，不能把客场背靠背直接定义成全场净优势。"
  },
  "game_id": "0022600298",
  "hypothesis_checks": {
    "H1": {
      "finding": "里德27分和最后12.9秒冲筐，黄蜂末节有第二进攻线路。全场进攻篮板率与二次得分未正式核准，不能用里德得分认定前板因果。",
      "verdict": "mixed"
    },
    "H2": {
      "finding": "BKN三分43.59%对CHA30.56%，波特23分；夏普Q4接布朗三分命中给弱侧传导假设一条回合证据，未获完整角区频率。",
      "verdict": "mixed"
    },
    "H3": {
      "finding": "第三节黄蜂38–23，下半场险追平；布朗打了26.233分钟并5助攻。最后出现进攻违例与两罚失手，不能区分疲劳、领先管理和防守反制。",
      "verdict": "mixed"
    }
  },
  "media_intelligence": {
    "impact_summary": "官方结果和实有赛后报道补充事实。未读取可确认发言原文处按实际缺口记录，不从赛后媒体倒推赛前可知性。",
    "pregame_checks": [
      {
        "finding": "迈克尔·波特23分、兰德尔28分，布朗26.233分钟9分5助攻，里德38.183分钟27分。出场可核，缺最后一分钟伤情及临场名单整体确认。",
        "item_id": "CHA_INJ",
        "source_ids": [
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "Charles Lee的赛前材料保留原意；本场回合不足以证实所述机制。",
        "item_id": "CHA_LEE",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "finding": "迈克尔·波特23分、兰德尔28分，布朗26.233分钟9分5助攻，里德38.183分钟27分。出场可核，缺最后一分钟伤情及临场名单整体确认。",
        "item_id": "BKN_INJ",
        "source_ids": [
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "Brian Fleurantin的赛前材料保留原意；本场回合不足以证实所述机制。实际出场见正式球员行。",
        "item_id": "BKN_BROWN",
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
            "query_or_page": "site:nba.com/nets \"Brooklyn Nets\" Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame coach or team recap",
            "status": "searched_no_relevant"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "核对 NBA 终场来源。比赛报道、计分簿或标题不算原始访谈。",
            "query_or_page": "https://statsdmz.nba.com/pdfs/20261128/20261128_BKNCHA_book.pdf",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "查询本场随队报道；只有结果/标题或取文失败，未使用未核实的引用。",
            "query_or_page": "NetsDaily Brooklyn Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame quotes game recap",
            "status": "searched_no_relevant"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "query_or_page": "\"Brooklyn Nets\" Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame player interview locker room player media November 28 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "official_action",
            "id": "BKN_FINAL",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "team",
            "source_ids": [
              "LEAGUE"
            ],
            "speaker": "NBA",
            "statement_summary": "正式终场 BKN 118–116 CHA。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "没有可核验的本场教练发言原文。",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com \"Brooklyn Nets\" Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame media availability coach video",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "本场球员媒体定向检索未读到可核验发言正文。",
            "phase": "postgame_player",
            "query_or_page": "\"Brooklyn Nets\" Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame player interview locker room player media November 28 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "未使用可作为球队独立赛后声明的正文；官方联盟赛果另列。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/nets \"Brooklyn Nets\" Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame coach or team recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "查询本场随队报道；只有结果/标题或取文失败，未使用未核实的引用。",
            "phase": "independent_reporting",
            "query_or_page": "NetsDaily Brooklyn Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame quotes game recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          }
        ],
        "summary": "赛后四类渠道已定向检索；采访文本不足。比分和回合解释以官方档案为基础。",
        "team": "BKN"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Charles Lee media page located; no verified transcript",
            "query_or_page": "site:nba.com/hornets \"Charlotte Hornets\" Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame coach or team recap",
            "status": "unavailable"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "核对 NBA 终场来源。比赛报道、计分簿或标题不算原始访谈。",
            "query_or_page": "https://statsdmz.nba.com/pdfs/20261128/20261128_BKNCHA_book.pdf",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "查询本场随队报道；只有结果/标题或取文失败，未使用未核实的引用。",
            "query_or_page": "Charlotte Observer Rod Boone Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame quotes game recap",
            "status": "searched_no_relevant"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Coby White / Ryan Kalkbrenner media pages located; no verified transcript",
            "query_or_page": "\"Charlotte Hornets\" Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame player interview locker room player media November 28 2026",
            "status": "unavailable"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "official_action",
            "id": "CHA_FINAL",
            "interpretation": "用于确认事实和阶段线索，不能单独建立战术因果。",
            "observed_at_utc": "2026-11-29T08:59:09.561Z",
            "role": "team",
            "source_ids": [
              "LEAGUE"
            ],
            "speaker": "NBA",
            "statement_summary": "正式终场 BKN 118–116 CHA。",
            "test_indicator": "以已入库比分、球员数据或实际回合核对",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Charles Lee media page located; no verified transcript",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com \"Charlotte Hornets\" Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame media availability coach video",
            "source_ids": [],
            "status": "unavailable"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "Coby White / Ryan Kalkbrenner media pages located; no verified transcript",
            "phase": "postgame_player",
            "query_or_page": "\"Charlotte Hornets\" Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame player interview locker room player media November 28 2026",
            "source_ids": [],
            "status": "unavailable"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "未使用可作为球队独立赛后声明的正文；官方联盟赛果另列。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/hornets \"Charlotte Hornets\" Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame coach or team recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-29T08:59:09.561Z",
            "detail": "查询本场随队报道；只有结果/标题或取文失败，未使用未核实的引用。",
            "phase": "independent_reporting",
            "query_or_page": "Charlotte Observer Rod Boone Brooklyn Nets vs Charlotte Hornets November 28 2026 postgame quotes game recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          }
        ],
        "summary": "赛后四类渠道已定向检索；采访文本不足。比分和回合解释以官方档案为基础。",
        "team": "CHA"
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
      "finding": "正常方向黄蜂+5，实为−2，篮网最大的进攻优势出现在上半场。",
      "verdict": "missed"
    },
    "B_favorite_cold": {
      "finding": "黄蜂30.56%未满足≤30%阈值。",
      "verdict": "unknown"
    },
    "C_favorite_paint": {
      "finding": "无准入前板率或0–4英尺独立数据。",
      "verdict": "unknown"
    },
    "D_star_limited": {
      "finding": "布朗26.233分钟并5助攻，第四节部分关键得分来自其和夏普配合；2罚不中不能反推出伤病限制。",
      "verdict": "mixed"
    },
    "E_role_breakout": {
      "finding": "波特23分、德明16分，空间贡献可见，弱侧持球分配未独立验证。",
      "verdict": "mixed"
    },
    "F_pace": {
      "finding": "缺正式可比回合分母。",
      "verdict": "unknown"
    }
  },
  "prediction_id": "0022600298-v202-initial",
  "reviewed_at_utc": "2026-11-29T09:03:10.896Z",
  "role_transition_review": {
    "checks": [
      {
        "actual_players": [
          "Coby White"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHA_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_initiator（施罗德缺阵后怀特第一持球候选。）。Coby White 31.133分钟、4助攻、3板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Coby White assists",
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
        "role_id": "CHA_R0",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Brandon Miller"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHA_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 secondary_initiator（米勒兼做弱侧发起，角色量未核。）。Brandon Miller 32.617分钟、3助攻、1板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Brandon Miller assists",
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
        "role_id": "CHA_R1",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Coby White"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHA_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 pick_roll_handler（怀特和里德掩护预计组合，挡拆持球回合未核。）。Coby White 31.133分钟、4助攻、3板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Coby White assists",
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
        "role_id": "CHA_R2",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Brandon Miller"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHA_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_finisher（上场35分，当前终结依赖是否被夹击。）。Brandon Miller 32.617分钟、3助攻、1板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Brandon Miller assists",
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
        "role_id": "CHA_R3",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Grayson Allen"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHA_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 off_ball（已列可出场，作为弱侧射手可能释放米勒持球。）。Grayson Allen 26.433分钟、2助攻、1板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Grayson Allen assists",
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
        "role_id": "CHA_R4",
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
          "EV_CHA_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 defensive_assignment（护板及低位协防候选，直接看防对手未证实。）。冻结候选无可配对的正式球员行。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "CHA_R5",
        "source_ids": [
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Christian Anderson"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_CHA_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 development_priority（后场短缺可能增用，培养意图未被证实。）。Christian Anderson 16.533分钟、8助攻、2板。定位对照本队回合 0022600298:663、0022600298:702，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Christian Anderson assists",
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
        "role_id": "CHA_R6",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Julius Randle"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_BKN_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_initiator（兰德尔为落位半场发起候选，触球占比待核。）。Julius Randle 34.9分钟、3助攻、6板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Julius Randle assists",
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
        "role_id": "BKN_R0",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Egor Dëmin"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_BKN_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 secondary_initiator（德明可能在兰德尔后组织，布朗可用性影响二阵。）。Egor Dëmin 21.95分钟、3助攻、2板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Egor Dëmin assists",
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
        "role_id": "BKN_R1",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Mikel Brown Jr."
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_BKN_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 pick_roll_handler（布朗上场21分，是否领挡拆取决于真实背靠背分配。）。Mikel Brown Jr. 26.233分钟、5助攻、0板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Mikel Brown Jr. assists",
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
        "role_id": "BKN_R2",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Michael Porter Jr."
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_BKN_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 primary_finisher（位移接球和兰德尔分球后终结，份额未核。）。Michael Porter Jr. 36.7分钟、3助攻、7板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Michael Porter Jr. assists",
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
        "role_id": "BKN_R3",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Michael Porter Jr."
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_BKN_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 off_ball（弱侧射手候选，可通过夹击回合独立观察。）。Michael Porter Jr. 36.7分钟、3助攻、7板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Michael Porter Jr. assists",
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
        "role_id": "BKN_R4",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Day'Ron Sharpe"
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_BKN_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 defensive_assignment（禁区与篮板保护候选，是否被里德拉走待验。）。Day'Ron Sharpe 28.617分钟、5助攻、12板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Day'Ron Sharpe assists",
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
        "role_id": "BKN_R5",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      },
      {
        "actual_players": [
          "Mikel Brown Jr."
        ],
        "alternative_explanation": "对手协防、领先状态或二次传导也可产生同一代理值；不能用单场箱分判定战术职责。",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_BKN_INJ"
        ],
        "execution": "unknown",
        "finding": "冻结角色 development_priority（近期表现不等于管理方培养使用指令。）。Mikel Brown Jr. 26.233分钟、5助攻、0板。定位对照本队回合 0022600298:579、0022600298:606，该次动作与全场角色需分别判断。",
        "lesson": "按实际首发、分组分钟、带掩护持球和弱侧接应/协防回合核对。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Mikel Brown Jr. assists",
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
        "role_id": "BKN_R6",
        "source_ids": [
          "RESULT",
          "PBP"
        ]
      }
    ],
    "summary": "篮网半场73–50，黄蜂第三节38–23、第四节28–22。Q4布朗给夏普接到三分和空切，篮网靠同一后卫—内线组合外拉或冲筐。黄蜂最后1:52怀特自创三分，12.9秒怀特转给里德切入追至2分。篮网53.5秒进攻违例，布朗24.3秒两罚不中。领先管理脆弱可见，背靠背体能机制仍与阵容/对手调度混杂。"
  },
  "scenario_checks": {
    "availability": {
      "finding": "布朗与里德实际出场，布朗5助攻，阿伦16分。",
      "verdict": "supported"
    },
    "fatigue_rotation": {
      "finding": "篮网下半场45–66，但轮换和领先策略也可解释。",
      "verdict": "mixed"
    },
    "late_game": {
      "finding": "53.5秒篮网进攻违例、24.3秒布朗两罚失手、12.9秒里德追至2分。",
      "verdict": "supported"
    },
    "pace_turnovers": {
      "finding": "末段进攻违例可复核，未获统一回合或活球转快攻统计。",
      "verdict": "mixed"
    },
    "perimeter": {
      "finding": "黄蜂外线30.56%，篮网43.59%，篮网外线先建立优势。",
      "verdict": "supported"
    },
    "rebounding": {
      "finding": "入库总篮板率不能替代32%前板阈值。",
      "verdict": "unknown"
    }
  },
  "source_references": [
    {
      "applies_to": "0022600298",
      "covers": [
        "evidence_review",
        "role_transition_review"
      ],
      "grade": "corroborated",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.896Z",
      "source_id": "FROZEN",
      "title": "正式冻结数据及原始 Markdown：2026-11-28T22:40:28.894346Z",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/predictions/0022600298-v202-initial/data.json"
    },
    {
      "applies_to": "0022600298",
      "covers": [
        "evidence_review",
        "role_transition_review",
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T09:03:10.896Z",
      "source_id": "RESULT",
      "title": "入库官方赛果：2026-11-29T02:59:32.195922Z",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/results/0022600298/data.json"
    },
    {
      "applies_to": "0022600298",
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
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/4fbe76aac04ed204a5968d45a9916811507c8454/live/events/2026-11-29T02-59-23.213387Z-7fea19312a1d76cd6c634fe3.jsonl"
    },
    {
      "applies_to": "0022600298",
      "covers": [
        "media_intelligence",
        "evidence_review"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-29T08:59:09.561Z",
      "source_id": "LEAGUE",
      "title": "NBA 官方本场完赛报道或计分簿",
      "url": "https://statsdmz.nba.com/pdfs/20261128/20261128_BKNCHA_book.pdf"
    }
  ],
  "synthetic": false
}
```
