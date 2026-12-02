# review · 0022600325-v202-initial

- **winner** (supported) 赛前森林狼客胜54%，实际胜。取主队胜为事件，Brier=(0.46−0)²=0.2116；此场仅一条计分记录。
- **score** (mixed) 冻结 POR 111–112 MIN，正式 POR 104–113 MIN，预测减实际 +7/−1。实际开球 2026-12-02T04:13:11.393Z，官方终场归档保守上界 2026-12-02T07:36:35.481943Z，无加时。回读唯一合格冻结 0022600325-v202-initial。
- **margin** (missed) 主减客冻结 −1、实际 −9，预测偏向主队8分。V1.8.0同包效率中心主减客−1.49，绝对误差7.51；AI为8.00，本场差0.49分，不外推模型优劣。
- **total** (mixed) 冻结总分223，实际217，有符号误差+6。V1.8.0同包效率223.29，误差+6.29。
- **players** (mixed) 17/24个球员区间命中。Ja Morant 分钟28.517（26–34，内）、分12（18–28，外）、板4（3–6，内）、助3（7–12，外）；Scoot Henderson 分钟28.183（28–35，内）、分11（12–23，外）、板3（2–6，内）、助2（3–8，外）；Donovan Clingan 分钟35.217（30–38，内）、分17（8–15，外）、板13（8–15，内）、助3（1–4，内）；Ayo Dosunmu 分钟36.517（32–39，内）、分6（16–30，外）、板4（3–7，内）、助0（4–9，外）；Rudy Gobert 分钟29.467（26–35，内）、分13（9–18，内）、板12（8–15，内）、助3（0–3，内）；Jonathan Kuminga 分钟34.517（28–36，内）、分20（11–22，内）、板7（4–9，内）、助4（1–5，内）
- **quarters** (mixed) 同序主/客，第一节预测27–28、实际29–21（误差−2/+7）；第二节27–28、30–38（−3/−10）；第三节28–28、27–28（+1/0）；第四节29–28、18–26（+11/+2）。半场59平；第三节结束POR 86–87 MIN。最大单队单节误差是高估POR末节11分。
- **tactics** (mixed) 公开箱分标注POR首发Morant、Cissoko、Avdija、Camara、Clingan。Micah Nori为球队主教练且球队本场发布他的采访，具体更换指令无法核实。 开拓者用三组传球进入纵深。第一节 #9 Morant给Clingan切入、#17早传给Camara转换三分；Gobert首休回场后，#123 Henderson、#130 Avdija仍分别喂Clingan空接。第三节 #392 Clingan封盖后，#396 Avdija助Clingan追平。两位中锋都在6:38换下（#410/#412），到4:34 POR由65–66至73–68，中间是Henderson助Camara三分#431和Avdija助其切入#439等。换人重叠、没有完整对位跟踪，不能把这段得分归因于任何一人缺席。
公开箱分标注MIN首发Dosunmu、Shannon、McDaniels、Kuminga、Gobert。Chris Finch为列示主教练，未取得足以逐条归因其本场调整的采访或指令。 森林狼Dosunmu第一节5:26–2:09离场，MIN 5–6，Hyland先有坏传#88，再助McDaniels反击#95；第二节7:36–3:58同类离场却打出16–10，Beringer两次补篮#230/#260，Kuminga自攻加罚#246/#249，Pullin助队友两次#262/#266。第三节4:34 Dosunmu与Kuminga下，Hyland投传、Beringer补篮促反超；第四节起步Dosunmu已返场#529，不能将9–0全算为其离场效应。
POR末节从86–87打到86–96；外线不中#531/#546、压到24秒#551，攻筐和跟进补篮#561/#563也失手，Gobert #567封盖。Avdija 9:28替Holiday上场#574，8:51 Camara、Holiday换下Clingan和Potter #588/#589。8:32 Holiday助Henderson突破打破3:28得分荒#590，之后#605/#640帮助Avdija和Camara，#656 Avdija反助Camara。禁区60–50领先仍不足弥补外线差。
第四节开始MIN 87–86领先，至8:52变96–86。Hyland三次助攻直接产生7分（#533 Lyles三分、#565 Gobert空接、#583 Lyles快下），另有自己前板后的补篮#579/#580。全场16分8助，Lyles 11分9板，替补40–25；Gobert #608补篮及#677接Kuminga空切抵消追分。外线领先和二次机会同时存在。
- **injuries** (mixed) Avdija从冻结时的存疑进入实际出场，34:40，20分15板7助，较条件中心28分钟多6:40；#54 首节投进、#130助Clingan。本次未核到正式升级发布时点，不据赛后首发反写冻结。Lillard缺席。MIN的Ball、Edwards、DiVincenzo无出场，Beringer 17:32。
- **pressure** (mixed) 三分 MIN 15/33（45.45%）对 POR 8/38（21.05%），净多21分。两分 MIN 28中、POR 31中，罚球命中12–18，各抵消6分，合计胜9分。Camara 6/10，其余POR合计2/28。PBP及公开箱分不足以分离空位质量、换防和命中波动。 开拓者开场领先，末节连失多种出手，明州赢9分。原临场核验留档中无此版本追加，未知可用状态精确释放时间，未回写。 备用路径分别记录：POR禁区60分（#590切入），Avdija 13罚10中，Clingan 4个前板、3帽（#392），Holiday 8助并在末节拆外压，真正教练意图未知。MIN禁区50分（#565空接），Kuminga 6罚4中，Beringer #230/#260补篮、3帽，Gobert #567护筐，Hyland第4节前3:08带出9分，未建立教练具体战术指令。二次进攻动作包含在两分/三分账内。 冻结市场字段未提供两平台可验证的比赛时点报价，本场不补算。

- E14 概率校准 · 弱化了替补第一传的应变。Dosunmu 0助而Hyland 8助。历史MIN复盘的替补失分模式有真实证据，但本场第二节与末节反例显示角色组合和同时换人改变效果。
- E15 无法可靠归因 · POR末节被高估11分。NBA/AP确认三分净影响21分，但单场无法分离防守迫使出手与自然命中起伏。V1.8.0同包也低估客胜幅度，V1.9.2.4独立配对仍缺。

## 证据逐项验收

按MIN/POR、缺主控的第二发起、Avdija分钟、三分失准，在正式索引查到 POR por-20261126-perimeter-upset-observation（对SAS 0022600063，POR 38%、SAS 27.78%），只用于设定失效路径，Avdija当时33分、本场20，不折算胜率。在同队正式复盘0022600309中，Avdija离场H1为mixed；相邻0022600311中Dosunmu头两个离场窗MIN分别净负3，本场Q1净负1、Q2净胜6，方向不复刻。未看到MIN同人员配置的独立知识条目。该对照支持下次按Hyland/Pullin出球与Beringer二次进攻分别标全回合，迭代前控制对手同时换人。 同季直接交锋先核：11月16日 0022600250 MIN 106–98 POR，Avdija在场27分；11月17日 0022600254 MIN 106–105 POR，Avdija缺、Lillard 25、Ball 18、Dosunmu三分7/11。本场POR是主队、Avdija出场、Lillard和Ball缺，旧对位用于检验第二发起与顺下，不移植分差。

EV_FOUR_FACTORS｜mixed｜三分 MIN 15/33（45.45%）对 POR 8/38（21.05%），净多21分。两分 MIN 28中、POR 31中，罚球命中12–18，各抵消6分，合计胜9分。Camara 6/10，其余POR合计2/28。PBP及公开箱分不足以分离空位质量、换防和命中波动。 每次出手罚球率 POR26.09%、MIN23.00%。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct,/team_stats/home/free_throw_rate；来源：RESULT,AP；经验：分拆命中、罚球和二次机会，估算与实测分开。

EV_INJURY_HISTORY｜unknown｜冻结基础人员历史没有关键球员同阵同对手样本。Avdija单场34:40是可用曝光；无对应伤前时点与恢复分组，不用一场推健康/身体限制。；实际字段：/player_actuals/3/minutes；来源：FROZEN,RESULT；经验：保留缺阵和上场涉及时点，并核对历史相似阵容后才外推。

EV_LINEUPS_PAIRS｜mixed｜开拓者用三组传球进入纵深。第一节 #9 Morant给Clingan切入、#17早传给Camara转换三分；Gobert首休回场后，#123 Henderson、#130 Avdija仍分别喂Clingan空接。第三节 #392 Clingan封盖后，#396 Avdija助Clingan追平。两位中锋都在6:38换下（#410/#412），到4:34 POR由65–66至73–68，中间是Henderson助Camara三分#431和Avdija助其切入#439等。换人重叠、没有完整对位跟踪，不能把这段得分归因于任何一人缺席。 原假说要求Dosunmu下场后每回合更差。Q1出场窗口5:26–2:09明州5–6；Q2 7:36–3:58却16–10，两段合计21–16。后段McDaniels出球、Kuminga自攻、Beringer前板、Pullin两助分摊职责；Q3 4:34后还有Hyland二次发起。缺同口径回合分母及完整活球失误总计，两窗已反证简单‘离场即跌’，强度的每回合命题仍未定。；实际字段：；来源：PBP,RESULT；经验：按同时换人分组后补阵容回合分母，避免单人净效结论。

EV_PLAYERS｜mixed｜17/24区间命中。Ja Morant 分钟28.517（26–34，内）、分12（18–28，外）、板4（3–6，内）、助3（7–12，外）；Scoot Henderson 分钟28.183（28–35，内）、分11（12–23，外）、板3（2–6，内）、助2（3–8，外）；Donovan Clingan 分钟35.217（30–38，内）、分17（8–15，外）、板13（8–15，内）、助3（1–4，内）；Ayo Dosunmu 分钟36.517（32–39，内）、分6（16–30，外）、板4（3–7，内）、助0（4–9，外）；Rudy Gobert 分钟29.467（26–35，内）、分13（9–18，内）、板12（8–15，内）、助3（0–3，内）；Jonathan Kuminga 分钟34.517（28–36，内）、分20（11–22，内）、板7（4–9，内）、助4（1–5，内）；实际字段：/player_actuals/4/assists,/player_actuals/13/points,/player_actuals/14/assists；来源：RESULT；经验：保留原区间；下次有替补组织证据时分开首发分钟、组织和终结。

EV_PLAYTYPES｜mixed｜支持部分路径：Gobert在场时PORTLAND仍由Morant推进（Q1 #9/#17），Gobert回场后由Henderson/Avdija喂Clingan（#123/#130）。第三节双中锋同退后POR净胜4，实际由侧翼接应及多人员共同变化解释；POR全场禁区+10而输9，无掩护标签与对位回合分母，不能归因于靠顺下就足够。 备选 #565 明州Hyland给Gobert空接，#677 Kuminga给Gobert空切，二次动作有多发起人。；实际字段：；来源：PBP；经验：逐回合按可见动作记发生，缺挡拆类型分母则不出PPP。

EV_RECENT_FORM｜mixed｜同序主/客，第一节预测27–28、实际29–21（误差−2/+7）；第二节27–28、30–38（−3/−10）；第三节28–28、27–28（+1/0）；第四节29–28、18–26（+11/+2）。半场59平；第三节结束POR 86–87 MIN。最大单队单节误差是高估POR末节11分。 前一场明州0022600311的主控产量不能直接预测本场。；实际字段：/period_scores/0/away,/period_scores/1/away,/period_scores/3/home；来源：RESULT,MIN_311；经验：以比赛内容截止核近期事实，拆出首节和末节不同执行。

EV_SHOT_ZONES｜mixed｜NBA禁区60–50（POR领先），5个原标签短投/空接示例在#9/#123/#130/#396/#565。三分 MIN 15/33（45.45%）对 POR 8/38（21.05%），净多21分。两分 MIN 28中、POR 31中，罚球命中12–18，各抵消6分，合计胜9分。Camara 6/10，其余POR合计2/28。PBP及公开箱分不足以分离空位质量、换防和命中波动。；实际字段：/team_stats/home/three_pct,/team_stats/away/three_pct；来源：NBA,PBP,AP；经验：禁区优势可被外线净差抵消，未来核对投篮防守距离。

EV_STRENGTH｜mixed｜V1.8.0仓库中同包效率快照截止 03:42:28.861771 UTC，读回 03:43:14.952205 UTC；Pace 102.46，POR/MIN PPP 1.0824/1.0969，比分110.8992/112.3899，主胜45.44%，固定尺度未拟合。该同包Elo主胜59.23%仅主2/客1有效样本，无分差总分，未采纳。AI派生Pace 102.59、PPP 1.0788/1.0893、比分111/112、主胜46%；主分差−1→−1，人工0分。最近数据已部分吸收人员缺阵，两次同季交锋承载方向反证但无可定位独立幅度。反事实若POR有Avdija组织并非自动给分（其34:40输出真实，但队友外线未跟上），或MIN替补第一传中断则应收窄客队优势。未找到V1.9.2.4当场合格独立冻结和回执，分开记缺项。；实际字段：/final_score/home,/final_score/away；来源：QUANT,QUANT_RC,RESULT,FROZEN；经验：需要独立同版本配对才能谈研究增量；缺证据保持0分修正。

EV_VENUE_REST｜supported｜Portland Moda Center，实测开球 2026-12-02T04:13:11.393Z。双方前场11月29日，主队留在同球馆、客队萨克拉门托到波特兰，均非本场背靠背。；实际字段：/actual_tipoff_utc；来源：NBA,RESULT,FROZEN；经验：避免用下一场背靠背推断本场限时或最后一节体能。

EV_POR_INJ｜mixed｜Avdija从冻结时的存疑进入实际出场，34:40，20分15板7助，较条件中心28分钟多6:40；#54 首节投进、#130助Clingan。本次未核到正式升级发布时点，不据赛后首发反写冻结。Lillard缺席。MIN的Ball、Edwards、DiVincenzo无出场，Beringer 17:32。 Williams III/Sharpe等无出场行。；实际字段：/player_actuals/3/assists；来源：FROZEN,BOX,RESULT,PBP；经验：区分首发、实际分钟、最新状态可证时点。

EV_MIN_INJ｜supported｜Ball、Edwards、DiVincenzo不在场，Beringer上场17:32，8分7板；两次Q2补篮定位#230/#260。；实际字段：/player_actuals/15/minutes；来源：RESULT,BOX,PBP；经验：验证缺阵后的具体职责，并与队友在场同步变化隔开。

EV_MATCH｜mixed｜同季直接交锋先核：11月16日 0022600250 MIN 106–98 POR，Avdija在场27分；11月17日 0022600254 MIN 106–105 POR，Avdija缺、Lillard 25、Ball 18、Dosunmu三分7/11。本场POR是主队、Avdija出场、Lillard和Ball缺，旧对位用于检验第二发起与顺下，不移植分差。 第四节开始MIN 87–86领先，至8:52变96–86。Hyland三次助攻直接产生7分（#533 Lyles三分、#565 Gobert空接、#583 Lyles快下），另有自己前板后的补篮#579/#580。全场16分8助，Lyles 11分9板，替补40–25；Gobert #608补篮及#677接Kuminga空切抵消追分。外线领先和二次机会同时存在。；实际字段：/period_scores/3/away；来源：H2H1,H2H2,PBP,NBA；经验：先用同对手再用相似对手；三分、前板和替补第一传是并行解释。

EV_CONTEXT｜mixed｜按MIN/POR、缺主控的第二发起、Avdija分钟、三分失准，在正式索引查到 POR por-20261126-perimeter-upset-observation（对SAS 0022600063，POR 38%、SAS 27.78%），只用于设定失效路径，Avdija当时33分、本场20，不折算胜率。在同队正式复盘0022600309中，Avdija离场H1为mixed；相邻0022600311中Dosunmu头两个离场窗MIN分别净负3，本场Q1净负1、Q2净胜6，方向不复刻。未看到MIN同人员配置的独立知识条目。该对照支持下次按Hyland/Pullin出球与Beringer二次进攻分别标全回合，迭代前控制对手同时换人。；实际字段：；来源：INDEX,POR_K,POR_309,MIN_311,PBP；经验：在下一场同队按两个首次轮换窗预先记录人员、回合和第一传。

EV_SOURCE｜mixed｜冻结与正式结果回执已按SHA读回，球队正式比赛材料与AP正文可核；双方原始采访未读到发言，不替代实际取证。旧缺陷项04阵容数据、07独立同版、06原话仍有复发；前置知识已查并明确适用边界。；实际字段：；来源：FROZEN,RESULT_RC,INITIAL_EXEC,NBA,AP；经验：同时保留原发布链接、实际可访问内容和缺口；已冻结档案不改写。

## 球员战术角色验收

两队14项义务分别用实测箱分或具体回合作为代理，角色执行或净影响须有跟踪、标记录像等准入证据。对照时先核轮换重叠和伤停前提。

POR_ROLE_1｜执行：unknown；影响：unknown；Q1 #9切入助攻、#17先手推进转三分；正式3助，低于预测7–12。；替代解释：Avdija和Holiday分走后续创造，无法凭助攻计首次发起。；经验：下一场标转换和半场第一触球。

POR_ROLE_2｜执行：unknown；影响：unknown；Holiday正式8助，#605接续快下；Avdija #656助Camara突破上篮，Henderson 2助。；替代解释：赛后传球归属只能说明分担，未量化错开时间。；经验：分别统计三人首传与第二攻。

POR_ROLE_3｜执行：unknown；影响：unknown；#192 Morant助Clingan抛投率先到35–26；动作未标掩护。；替代解释：可能是传切接球，无法确认屏风位置或沉退。；经验：补掩护起点、追防与滚筐样本。

POR_ROLE_4｜执行：unknown；影响：unknown；#123/#130均为空接协作，Clingan17分、13篮板。；替代解释：接球终结不同于补篮，个人篮板不自动转为二次分。；经验：空接、切入、前板后终结分别编码。

POR_ROLE_5｜执行：unknown；影响：unknown；Q3 #431 Henderson助Camara三分，#439 Avdija助Camara切入；Cissoko #617外线未进。；替代解释：Camara 6/10偏热，队友外线2/28，平均效率无从推断创造质量。；经验：留同类接球机会与命中分别记。

POR_ROLE_6｜执行：unknown；影响：unknown；Dosunmu仅6分0助，事件只可核其第四节#529远投不中，不足以确认防守执行者。；替代解释：Dosunmu出手结构、分球责任与Hyland同场可能同样驱动低助攻。；经验：下次标右路真实主防人及换防链。

POR_ROLE_7｜执行：unknown；影响：unknown；实际28:11、11分2助；第四节8:32 Holiday助其突破结束开局得分荒 #590。；替代解释：该回合是队友给球后终结，Avdija出场34:40，缺席前提未触发。；经验：拆同Morant和错开两组持球。

MIN_ROLE_1｜执行：unknown；影响：unknown；36:31出场，6分0助，Q1、Q2下场#77/#219，第四节起已回#529。；替代解释：Hyland打出8助，0助不是所有早期传球或持球数据。；经验：比较领先与落后下的首次突破及二传。

MIN_ROLE_2｜执行：unknown；影响：unknown；Q2 #222 Kuminga投外线、#246/#249自攻，#262/#266由Pullin出第二传；Q3 #468/#483 Hyland独立后撤步。；替代解释：多替补和对手中锋换人一起发生。；经验：给三类替代职责分配独立回合标签。

MIN_ROLE_3｜执行：unknown；影响：unknown；Q4 #565可确认Hyland喂Gobert空接，原Dosunmu—Gobert掩护组合缺同口径样本。；替代解释：空接只核得分动作与助攻，未知起手是否是高挡拆。；经验：同时对比首发2人及Hyland与Gobert的挡拆实测。

MIN_ROLE_4｜执行：unknown；影响：unknown；Beringer第二节#230/#260补进两球，Gobert末节#608补篮；Gobert 6进攻板。；替代解释：两人面对不同对手组合，补篮不代表等价护筐。；经验：同步记录进攻与防守二次回合。

MIN_ROLE_5｜执行：unknown；影响：unknown；第一节#95接Hyland转换上篮，第二节#262接Pullin传球跳投；两类和上一场末段空切不同。；替代解释：转换与阵地空切机会不可合并为同种效率。；经验：分场景记录无球接应起点。

MIN_ROLE_6｜执行：unknown；影响：unknown；Gobert第四节#567封盖有明确场记；Morant全场12分，尚不能验证McDaniels是其每段首防。；替代解释：开拓者仍打出60禁区分，对位分工需跟踪或录像。；经验：登记掩护碰撞、第一防守与协防。

MIN_ROLE_7｜执行：unknown；影响：unknown；Shannon Q3 #502突破打成84–82，Pullin #511接Hyland长三分；MIN进第三节末领先。；替代解释：单次二波与球员发展角色无长期因果，且无自然实验。；经验：下次对齐主控休息段、活球丢失及第二次发起。

## 结构化明细

```json
{
  "assessment": {
    "injuries": {
      "finding": "Avdija从冻结时的存疑进入实际出场，34:40，20分15板7助，较条件中心28分钟多6:40；#54 首节投进、#130助Clingan。本次未核到正式升级发布时点，不据赛后首发反写冻结。Lillard缺席。MIN的Ball、Edwards、DiVincenzo无出场，Beringer 17:32。",
      "verdict": "mixed"
    },
    "margin": {
      "finding": "主减客冻结 −1、实际 −9，预测偏向主队8分。V1.8.0同包效率中心主减客−1.49，绝对误差7.51；AI为8.00，本场差0.49分，不外推模型优劣。",
      "verdict": "missed"
    },
    "players": {
      "finding": "17/24个球员区间命中。Ja Morant 分钟28.517（26–34，内）、分12（18–28，外）、板4（3–6，内）、助3（7–12，外）；Scoot Henderson 分钟28.183（28–35，内）、分11（12–23，外）、板3（2–6，内）、助2（3–8，外）；Donovan Clingan 分钟35.217（30–38，内）、分17（8–15，外）、板13（8–15，内）、助3（1–4，内）；Ayo Dosunmu 分钟36.517（32–39，内）、分6（16–30，外）、板4（3–7，内）、助0（4–9，外）；Rudy Gobert 分钟29.467（26–35，内）、分13（9–18，内）、板12（8–15，内）、助3（0–3，内）；Jonathan Kuminga 分钟34.517（28–36，内）、分20（11–22，内）、板7（4–9，内）、助4（1–5，内）",
      "verdict": "mixed"
    },
    "pressure": {
      "finding": "三分 MIN 15/33（45.45%）对 POR 8/38（21.05%），净多21分。两分 MIN 28中、POR 31中，罚球命中12–18，各抵消6分，合计胜9分。Camara 6/10，其余POR合计2/28。PBP及公开箱分不足以分离空位质量、换防和命中波动。 开拓者开场领先，末节连失多种出手，明州赢9分。原临场核验留档中无此版本追加，未知可用状态精确释放时间，未回写。 备用路径分别记录：POR禁区60分（#590切入），Avdija 13罚10中，Clingan 4个前板、3帽（#392），Holiday 8助并在末节拆外压，真正教练意图未知。MIN禁区50分（#565空接），Kuminga 6罚4中，Beringer #230/#260补篮、3帽，Gobert #567护筐，Hyland第4节前3:08带出9分，未建立教练具体战术指令。二次进攻动作包含在两分/三分账内。 冻结市场字段未提供两平台可验证的比赛时点报价，本场不补算。",
      "verdict": "mixed"
    },
    "quarters": {
      "finding": "同序主/客，第一节预测27–28、实际29–21（误差−2/+7）；第二节27–28、30–38（−3/−10）；第三节28–28、27–28（+1/0）；第四节29–28、18–26（+11/+2）。半场59平；第三节结束POR 86–87 MIN。最大单队单节误差是高估POR末节11分。",
      "verdict": "mixed"
    },
    "score": {
      "finding": "冻结 POR 111–112 MIN，正式 POR 104–113 MIN，预测减实际 +7/−1。实际开球 2026-12-02T04:13:11.393Z，官方终场归档保守上界 2026-12-02T07:36:35.481943Z，无加时。回读唯一合格冻结 0022600325-v202-initial。",
      "verdict": "mixed"
    },
    "tactics": {
      "finding": "公开箱分标注POR首发Morant、Cissoko、Avdija、Camara、Clingan。Micah Nori为球队主教练且球队本场发布他的采访，具体更换指令无法核实。 开拓者用三组传球进入纵深。第一节 #9 Morant给Clingan切入、#17早传给Camara转换三分；Gobert首休回场后，#123 Henderson、#130 Avdija仍分别喂Clingan空接。第三节 #392 Clingan封盖后，#396 Avdija助Clingan追平。两位中锋都在6:38换下（#410/#412），到4:34 POR由65–66至73–68，中间是Henderson助Camara三分#431和Avdija助其切入#439等。换人重叠、没有完整对位跟踪，不能把这段得分归因于任何一人缺席。\n公开箱分标注MIN首发Dosunmu、Shannon、McDaniels、Kuminga、Gobert。Chris Finch为列示主教练，未取得足以逐条归因其本场调整的采访或指令。 森林狼Dosunmu第一节5:26–2:09离场，MIN 5–6，Hyland先有坏传#88，再助McDaniels反击#95；第二节7:36–3:58同类离场却打出16–10，Beringer两次补篮#230/#260，Kuminga自攻加罚#246/#249，Pullin助队友两次#262/#266。第三节4:34 Dosunmu与Kuminga下，Hyland投传、Beringer补篮促反超；第四节起步Dosunmu已返场#529，不能将9–0全算为其离场效应。\nPOR末节从86–87打到86–96；外线不中#531/#546、压到24秒#551，攻筐和跟进补篮#561/#563也失手，Gobert #567封盖。Avdija 9:28替Holiday上场#574，8:51 Camara、Holiday换下Clingan和Potter #588/#589。8:32 Holiday助Henderson突破打破3:28得分荒#590，之后#605/#640帮助Avdija和Camara，#656 Avdija反助Camara。禁区60–50领先仍不足弥补外线差。\n第四节开始MIN 87–86领先，至8:52变96–86。Hyland三次助攻直接产生7分（#533 Lyles三分、#565 Gobert空接、#583 Lyles快下），另有自己前板后的补篮#579/#580。全场16分8助，Lyles 11分9板，替补40–25；Gobert #608补篮及#677接Kuminga空切抵消追分。外线领先和二次机会同时存在。",
      "verdict": "mixed"
    },
    "total": {
      "finding": "冻结总分223，实际217，有符号误差+6。V1.8.0同包效率223.29，误差+6.29。",
      "verdict": "mixed"
    },
    "winner": {
      "finding": "赛前森林狼客胜54%，实际胜。取主队胜为事件，Brier=(0.46−0)²=0.2116；此场仅一条计分记录。",
      "verdict": "supported"
    }
  },
  "errors": [
    {
      "code": "E14",
      "finding": "弱化了替补第一传的应变。Dosunmu 0助而Hyland 8助。历史MIN复盘的替补失分模式有真实证据，但本场第二节与末节反例显示角色组合和同时换人改变效果。",
      "kind": "systematic_candidate",
      "source_ids": [
        "MIN_311",
        "FROZEN",
        "RESULT",
        "PBP"
      ]
    },
    {
      "code": "E15",
      "finding": "POR末节被高估11分。NBA/AP确认三分净影响21分，但单场无法分离防守迫使出手与自然命中起伏。V1.8.0同包也低估客胜幅度，V1.9.2.4独立配对仍缺。",
      "kind": "uncertain",
      "source_ids": [
        "FROZEN",
        "QUANT",
        "QUANT_RC",
        "AP",
        "RESULT",
        "PBP"
      ]
    }
  ],
  "evidence_review": {
    "checks": [
      {
        "actual_result_paths": [
          "/team_stats/home/three_pct",
          "/team_stats/away/three_pct",
          "/team_stats/home/free_throw_rate"
        ],
        "finding": "三分 MIN 15/33（45.45%）对 POR 8/38（21.05%），净多21分。两分 MIN 28中、POR 31中，罚球命中12–18，各抵消6分，合计胜9分。Camara 6/10，其余POR合计2/28。PBP及公开箱分不足以分离空位质量、换防和命中波动。 每次出手罚球率 POR26.09%、MIN23.00%。",
        "item_id": "EV_FOUR_FACTORS",
        "lesson": "分拆命中、罚球和二次机会，估算与实测分开。",
        "media_item_ids": [],
        "source_ids": [
          "RESULT",
          "AP"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/player_actuals/3/minutes"
        ],
        "finding": "冻结基础人员历史没有关键球员同阵同对手样本。Avdija单场34:40是可用曝光；无对应伤前时点与恢复分组，不用一场推健康/身体限制。",
        "item_id": "EV_INJURY_HISTORY",
        "lesson": "保留缺阵和上场涉及时点，并核对历史相似阵容后才外推。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "开拓者用三组传球进入纵深。第一节 #9 Morant给Clingan切入、#17早传给Camara转换三分；Gobert首休回场后，#123 Henderson、#130 Avdija仍分别喂Clingan空接。第三节 #392 Clingan封盖后，#396 Avdija助Clingan追平。两位中锋都在6:38换下（#410/#412），到4:34 POR由65–66至73–68，中间是Henderson助Camara三分#431和Avdija助其切入#439等。换人重叠、没有完整对位跟踪，不能把这段得分归因于任何一人缺席。 原假说要求Dosunmu下场后每回合更差。Q1出场窗口5:26–2:09明州5–6；Q2 7:36–3:58却16–10，两段合计21–16。后段McDaniels出球、Kuminga自攻、Beringer前板、Pullin两助分摊职责；Q3 4:34后还有Hyland二次发起。缺同口径回合分母及完整活球失误总计，两窗已反证简单‘离场即跌’，强度的每回合命题仍未定。",
        "item_id": "EV_LINEUPS_PAIRS",
        "lesson": "按同时换人分组后补阵容回合分母，避免单人净效结论。",
        "media_item_ids": [],
        "source_ids": [
          "PBP",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/player_actuals/4/assists",
          "/player_actuals/13/points",
          "/player_actuals/14/assists"
        ],
        "finding": "17/24区间命中。Ja Morant 分钟28.517（26–34，内）、分12（18–28，外）、板4（3–6，内）、助3（7–12，外）；Scoot Henderson 分钟28.183（28–35，内）、分11（12–23，外）、板3（2–6，内）、助2（3–8，外）；Donovan Clingan 分钟35.217（30–38，内）、分17（8–15，外）、板13（8–15，内）、助3（1–4，内）；Ayo Dosunmu 分钟36.517（32–39，内）、分6（16–30，外）、板4（3–7，内）、助0（4–9，外）；Rudy Gobert 分钟29.467（26–35，内）、分13（9–18，内）、板12（8–15，内）、助3（0–3，内）；Jonathan Kuminga 分钟34.517（28–36，内）、分20（11–22，内）、板7（4–9，内）、助4（1–5，内）",
        "item_id": "EV_PLAYERS",
        "lesson": "保留原区间；下次有替补组织证据时分开首发分钟、组织和终结。",
        "media_item_ids": [],
        "source_ids": [
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "支持部分路径：Gobert在场时PORTLAND仍由Morant推进（Q1 #9/#17），Gobert回场后由Henderson/Avdija喂Clingan（#123/#130）。第三节双中锋同退后POR净胜4，实际由侧翼接应及多人员共同变化解释；POR全场禁区+10而输9，无掩护标签与对位回合分母，不能归因于靠顺下就足够。 备选 #565 明州Hyland给Gobert空接，#677 Kuminga给Gobert空切，二次动作有多发起人。",
        "item_id": "EV_PLAYTYPES",
        "lesson": "逐回合按可见动作记发生，缺挡拆类型分母则不出PPP。",
        "media_item_ids": [],
        "source_ids": [
          "PBP"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/period_scores/0/away",
          "/period_scores/1/away",
          "/period_scores/3/home"
        ],
        "finding": "同序主/客，第一节预测27–28、实际29–21（误差−2/+7）；第二节27–28、30–38（−3/−10）；第三节28–28、27–28（+1/0）；第四节29–28、18–26（+11/+2）。半场59平；第三节结束POR 86–87 MIN。最大单队单节误差是高估POR末节11分。 前一场明州0022600311的主控产量不能直接预测本场。",
        "item_id": "EV_RECENT_FORM",
        "lesson": "以比赛内容截止核近期事实，拆出首节和末节不同执行。",
        "media_item_ids": [],
        "source_ids": [
          "RESULT",
          "MIN_311"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/team_stats/home/three_pct",
          "/team_stats/away/three_pct"
        ],
        "finding": "NBA禁区60–50（POR领先），5个原标签短投/空接示例在#9/#123/#130/#396/#565。三分 MIN 15/33（45.45%）对 POR 8/38（21.05%），净多21分。两分 MIN 28中、POR 31中，罚球命中12–18，各抵消6分，合计胜9分。Camara 6/10，其余POR合计2/28。PBP及公开箱分不足以分离空位质量、换防和命中波动。",
        "item_id": "EV_SHOT_ZONES",
        "lesson": "禁区优势可被外线净差抵消，未来核对投篮防守距离。",
        "media_item_ids": [],
        "source_ids": [
          "NBA",
          "PBP",
          "AP"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/final_score/home",
          "/final_score/away"
        ],
        "finding": "V1.8.0仓库中同包效率快照截止 03:42:28.861771 UTC，读回 03:43:14.952205 UTC；Pace 102.46，POR/MIN PPP 1.0824/1.0969，比分110.8992/112.3899，主胜45.44%，固定尺度未拟合。该同包Elo主胜59.23%仅主2/客1有效样本，无分差总分，未采纳。AI派生Pace 102.59、PPP 1.0788/1.0893、比分111/112、主胜46%；主分差−1→−1，人工0分。最近数据已部分吸收人员缺阵，两次同季交锋承载方向反证但无可定位独立幅度。反事实若POR有Avdija组织并非自动给分（其34:40输出真实，但队友外线未跟上），或MIN替补第一传中断则应收窄客队优势。未找到V1.9.2.4当场合格独立冻结和回执，分开记缺项。",
        "item_id": "EV_STRENGTH",
        "lesson": "需要独立同版本配对才能谈研究增量；缺证据保持0分修正。",
        "media_item_ids": [],
        "source_ids": [
          "QUANT",
          "QUANT_RC",
          "RESULT",
          "FROZEN"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/actual_tipoff_utc"
        ],
        "finding": "Portland Moda Center，实测开球 2026-12-02T04:13:11.393Z。双方前场11月29日，主队留在同球馆、客队萨克拉门托到波特兰，均非本场背靠背。",
        "item_id": "EV_VENUE_REST",
        "lesson": "避免用下一场背靠背推断本场限时或最后一节体能。",
        "media_item_ids": [],
        "source_ids": [
          "NBA",
          "RESULT",
          "FROZEN"
        ],
        "verdict": "supported"
      },
      {
        "actual_result_paths": [
          "/player_actuals/3/assists"
        ],
        "finding": "Avdija从冻结时的存疑进入实际出场，34:40，20分15板7助，较条件中心28分钟多6:40；#54 首节投进、#130助Clingan。本次未核到正式升级发布时点，不据赛后首发反写冻结。Lillard缺席。MIN的Ball、Edwards、DiVincenzo无出场，Beringer 17:32。 Williams III/Sharpe等无出场行。",
        "item_id": "EV_POR_INJ",
        "lesson": "区分首发、实际分钟、最新状态可证时点。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "BOX",
          "RESULT",
          "PBP"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/player_actuals/15/minutes"
        ],
        "finding": "Ball、Edwards、DiVincenzo不在场，Beringer上场17:32，8分7板；两次Q2补篮定位#230/#260。",
        "item_id": "EV_MIN_INJ",
        "lesson": "验证缺阵后的具体职责，并与队友在场同步变化隔开。",
        "media_item_ids": [],
        "source_ids": [
          "RESULT",
          "BOX",
          "PBP"
        ],
        "verdict": "supported"
      },
      {
        "actual_result_paths": [
          "/period_scores/3/away"
        ],
        "finding": "同季直接交锋先核：11月16日 0022600250 MIN 106–98 POR，Avdija在场27分；11月17日 0022600254 MIN 106–105 POR，Avdija缺、Lillard 25、Ball 18、Dosunmu三分7/11。本场POR是主队、Avdija出场、Lillard和Ball缺，旧对位用于检验第二发起与顺下，不移植分差。 第四节开始MIN 87–86领先，至8:52变96–86。Hyland三次助攻直接产生7分（#533 Lyles三分、#565 Gobert空接、#583 Lyles快下），另有自己前板后的补篮#579/#580。全场16分8助，Lyles 11分9板，替补40–25；Gobert #608补篮及#677接Kuminga空切抵消追分。外线领先和二次机会同时存在。",
        "item_id": "EV_MATCH",
        "lesson": "先用同对手再用相似对手；三分、前板和替补第一传是并行解释。",
        "media_item_ids": [],
        "source_ids": [
          "H2H1",
          "H2H2",
          "PBP",
          "NBA"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "按MIN/POR、缺主控的第二发起、Avdija分钟、三分失准，在正式索引查到 POR por-20261126-perimeter-upset-observation（对SAS 0022600063，POR 38%、SAS 27.78%），只用于设定失效路径，Avdija当时33分、本场20，不折算胜率。在同队正式复盘0022600309中，Avdija离场H1为mixed；相邻0022600311中Dosunmu头两个离场窗MIN分别净负3，本场Q1净负1、Q2净胜6，方向不复刻。未看到MIN同人员配置的独立知识条目。该对照支持下次按Hyland/Pullin出球与Beringer二次进攻分别标全回合，迭代前控制对手同时换人。",
        "item_id": "EV_CONTEXT",
        "lesson": "在下一场同队按两个首次轮换窗预先记录人员、回合和第一传。",
        "media_item_ids": [],
        "source_ids": [
          "INDEX",
          "POR_K",
          "POR_309",
          "MIN_311",
          "PBP"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "冻结与正式结果回执已按SHA读回，球队正式比赛材料与AP正文可核；双方原始采访未读到发言，不替代实际取证。旧缺陷项04阵容数据、07独立同版、06原话仍有复发；前置知识已查并明确适用边界。",
        "item_id": "EV_SOURCE",
        "lesson": "同时保留原发布链接、实际可访问内容和缺口；已冻结档案不改写。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT_RC",
          "INITIAL_EXEC",
          "NBA",
          "AP"
        ],
        "verdict": "mixed"
      }
    ],
    "summary": "按MIN/POR、缺主控的第二发起、Avdija分钟、三分失准，在正式索引查到 POR por-20261126-perimeter-upset-observation（对SAS 0022600063，POR 38%、SAS 27.78%），只用于设定失效路径，Avdija当时33分、本场20，不折算胜率。在同队正式复盘0022600309中，Avdija离场H1为mixed；相邻0022600311中Dosunmu头两个离场窗MIN分别净负3，本场Q1净负1、Q2净胜6，方向不复刻。未看到MIN同人员配置的独立知识条目。该对照支持下次按Hyland/Pullin出球与Beringer二次进攻分别标全回合，迭代前控制对手同时换人。 同季直接交锋先核：11月16日 0022600250 MIN 106–98 POR，Avdija在场27分；11月17日 0022600254 MIN 106–105 POR，Avdija缺、Lillard 25、Ball 18、Dosunmu三分7/11。本场POR是主队、Avdija出场、Lillard和Ball缺，旧对位用于检验第二发起与顺下，不移植分差。"
  },
  "game_id": "0022600325",
  "hypothesis_checks": {
    "H1": {
      "finding": "原假说要求Dosunmu下场后每回合更差。Q1出场窗口5:26–2:09明州5–6；Q2 7:36–3:58却16–10，两段合计21–16。后段McDaniels出球、Kuminga自攻、Beringer前板、Pullin两助分摊职责；Q3 4:34后还有Hyland二次发起。缺同口径回合分母及完整活球失误总计，两窗已反证简单‘离场即跌’，强度的每回合命题仍未定。",
      "verdict": "mixed"
    },
    "H2": {
      "finding": "支持部分路径：Gobert在场时PORTLAND仍由Morant推进（Q1 #9/#17），Gobert回场后由Henderson/Avdija喂Clingan（#123/#130）。第三节双中锋同退后POR净胜4，实际由侧翼接应及多人员共同变化解释；POR全场禁区+10而输9，无掩护标签与对位回合分母，不能归因于靠顺下就足够。",
      "verdict": "mixed"
    }
  },
  "media_intelligence": {
    "impact_summary": "赛后事实和媒体交叉验证已执行。教练及球员原话未核到，本场教练指令、第一拍角色意图与心态归因保留未知。",
    "pregame_checks": [
      {
        "finding": "Avdija从冻结时的存疑进入实际出场，34:40，20分15板7助，较条件中心28分钟多6:40；#54 首节投进、#130助Clingan。本次未核到正式升级发布时点，不据赛后首发反写冻结。Lillard缺席。MIN的Ball、Edwards、DiVincenzo无出场，Beringer 17:32。",
        "item_id": "POR_INJ",
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "冻结列的主要MIN缺阵实际未出场，Beringer出场17:32。该场未观察到Ball在阵的对照。",
        "item_id": "MIN_INJ",
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "supported"
      }
    ],
    "teams": [
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "球队首页列出本场104–113、Camara投中6记三分集锦及赛后访谈入口。",
            "query_or_page": "https://www.nba.com/blazers/",
            "status": "found"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "实读联盟分节、替补得分、禁区得分和AP转载赛后战报。",
            "query_or_page": "https://www.nba.com/game/0022600325?watchLive=",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "该独立战报为AP。按比赛日、比分、球员及Oregonian/Blazers Edge检索，无跟队同场可读采访。",
            "query_or_page": "https://www.cbssports.com/nba/gametracker/recap/NBA_20261201_MIN@POR/",
            "status": "searched_no_relevant"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "球队比赛栏目查到Camara赛事集锦，无可读本场球员原话。",
            "query_or_page": "https://www.nba.com/blazers/",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "POR_TEAM",
            "interpretation": "比赛或战报的可读内容，具体发表秒点未核，战术判断以比赛事件为准。",
            "observed_at_utc": "2026-12-02T20:09:46.760Z",
            "role": "team",
            "source_ids": [
              "POR_TEAM"
            ],
            "speaker": "Portland Trail Blazers",
            "statement_summary": "球队首页列出本场104–113、Camara投中6记三分集锦及赛后访谈入口。",
            "test_indicator": "和比赛数据、分节及回合核对。",
            "topic": "other"
          },
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "POR_AP",
            "interpretation": "比赛或战报的可读内容，具体发表秒点未核，战术判断以比赛事件为准。",
            "observed_at_utc": "2026-12-02T20:09:46.760Z",
            "role": "reporter",
            "source_ids": [
              "AP"
            ],
            "speaker": "Associated Press",
            "statement_summary": "报道Avdija20分15板7助、Camara26分及球队8/38三分。",
            "test_indicator": "与官档对应球员及回合核查。",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "原发布页定位Micah Nori，只有标题和8:10时长，实际说话内容及发布时间不可核实。",
            "phase": "postgame_coach",
            "query_or_page": "https://www.nba.com/blazers/videos/micah-nori-postgame-interview-portland-trail-blazers-104-minnesota-timberwolves-113-dec-1-2026",
            "source_ids": [],
            "status": "unavailable"
          },
          {
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "确认Camara集锦入口；未找到可核本场球员采访文字。",
            "phase": "postgame_player",
            "query_or_page": "https://www.nba.com/blazers/",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "球队首页列出本场104–113、Camara投中6记三分集锦及赛后访谈入口。",
            "phase": "postgame_team_news",
            "query_or_page": "https://www.nba.com/blazers/",
            "source_ids": [
              "POR_TEAM"
            ],
            "status": "found"
          },
          {
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "读完AP本场独立战报，与联盟箱分核实；NBA页面的转载不另计独立来源。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.cbssports.com/nba/gametracker/recap/NBA_20261201_MIN@POR/",
            "source_ids": [
              "AP"
            ],
            "status": "found"
          }
        ],
        "summary": "在球队比赛页及联盟比赛页核对本场。原始 Micah Nori 视频为8:10，页面只展示标题/时长，无法实核发言或段落。球队可读素材是比赛及 Camara 集锦，未取得本场球员原话。AP完整战报有赛果和外线数据，检索当地跟队渠道未找到本场可读原话。",
        "team": "POR"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "从球队入口定位已验证官方YouTube频道的Hyland视频标题，并核对联盟本场官方战报。",
            "query_or_page": "https://www.nba.com/game/min-vs-por-0022600325?teamName=timberwolves",
            "status": "found"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "实读联盟分节、替补得分、禁区得分和AP转载赛后战报。",
            "query_or_page": "https://www.nba.com/game/0022600325?watchLive=",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "该独立战报为AP。按比赛日、比分、球员及Star Tribune/Canis Hoopus检索，无跟队同场可读采访。",
            "query_or_page": "https://www.cbssports.com/nba/gametracker/recap/NBA_20261201_MIN@POR/",
            "status": "searched_no_relevant"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "已读到原球队频道发布项标题，视频网页正文/字幕不可读取。",
            "query_or_page": "https://www.youtube.com/watch?v=uTwfaE07jug",
            "status": "unavailable"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "MIN_TEAM",
            "interpretation": "比赛或战报的可读内容，具体发表秒点未核，战术判断以比赛事件为准。",
            "observed_at_utc": "2026-12-02T20:09:46.760Z",
            "role": "team",
            "source_ids": [
              "NBA"
            ],
            "speaker": "NBA比赛战报",
            "statement_summary": "联盟本场战报及官方集锦确认客场获胜、第三节末领先和40分替补贡献。",
            "test_indicator": "和比赛数据、分节及回合核对。",
            "topic": "other"
          },
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "MIN_AP",
            "interpretation": "比赛或战报的可读内容，具体发表秒点未核，战术判断以比赛事件为准。",
            "observed_at_utc": "2026-12-02T20:09:46.760Z",
            "role": "reporter",
            "source_ids": [
              "AP"
            ],
            "speaker": "Associated Press",
            "statement_summary": "报道Kuminga20分、Gobert13分12篮板、Hyland替补16分和Shannon第三节超前抛投。",
            "test_indicator": "与官档对应球员及回合核查。",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "实际按球队、对手、比赛日及Chris Finch检索；未找到含可核时点的本场教练原话。",
            "phase": "postgame_coach",
            "query_or_page": "https://www.nba.com/timberwolves/",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "官方频道定位Bones Hyland，视频内容未取得，无可确认引语段。",
            "phase": "postgame_player",
            "query_or_page": "https://www.youtube.com/watch?v=uTwfaE07jug",
            "source_ids": [],
            "status": "unavailable"
          },
          {
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "联盟本场战报及官方集锦确认客场获胜、第三节末领先和40分替补贡献。",
            "phase": "postgame_team_news",
            "query_or_page": "https://www.nba.com/game/0022600325?watchLive=",
            "source_ids": [
              "NBA"
            ],
            "status": "found"
          },
          {
            "checked_at_utc": "2026-12-02T20:09:46.760Z",
            "detail": "读完AP本场独立战报，与联盟箱分核实；NBA页面的转载不另计独立来源。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.cbssports.com/nba/gametracker/recap/NBA_20261201_MIN@POR/",
            "source_ids": [
              "AP"
            ],
            "status": "found"
          }
        ],
        "summary": "从球队媒体入口和已验证球队频道找到 Hyland 本场采访，视频原页读取失败，仅可见频道及标题；未取得可核原话、时码。赛后联盟页和AP战报提供比赛事实；同场教练采访原话及明州跟队采访未找到。",
        "team": "MIN"
      }
    ]
  },
  "missing_data": {
    "/source_references/0/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/1/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/10/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/11/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/12/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/13/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/14/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/15/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/16/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/17/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/18/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/19/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/2/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/3/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/4/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/5/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/6/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/7/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/8/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。",
    "/source_references/9/published_at_utc": "来源无可核的精确UTC发布时点。已用实际回读时点，赛前和入库时点按原回执。"
  },
  "original_scenario_checks": {
    "A_normal": {
      "finding": "关键缺阵部分如实延续且MIN赢；Dosunmu 0助，主控第一传解释证据弱。Gobert 12板、Beringer 7板与替补出球共同出现。",
      "verdict": "mixed"
    },
    "B_favorite_cold": {
      "finding": "MIN 三分15/33，高于30%，预设触发未发生；空接和Kuminga突破仍有个别回合。",
      "verdict": "missed"
    },
    "C_favorite_paint": {
      "finding": "Gobert 29:28、3犯，第三节与Clingan同退，无法核实是否犯规压缩分钟，不能把正常轮换算触发。",
      "verdict": "unknown"
    },
    "D_star_limited": {
      "finding": "Avdija实打34:40，超过28分钟条件中心，末段仍出球；显著限时或缺席没有发生。",
      "verdict": "missed"
    },
    "E_role_breakout": {
      "finding": "Henderson整场11分，已低于预设非垃圾时间20分，即使失误达标亦不触发。",
      "verdict": "missed"
    },
    "F_pace": {
      "finding": "正式节奏字段缺失：公开技术统计估算（FGA+0.44×FTA−个人前板+TOV）MIN 96.12、POR 101.56，均值98.84。TOV采公开箱分7/12、球队与个人失误口径可能不同，不能当冻结所需官方回合或判F阈值。快攻MIN 13、POR 9；#88是出界坏传，不计为活球转换证据；#551是计时违例。",
      "verdict": "unknown"
    }
  },
  "prediction_id": "0022600325-v202-initial",
  "reviewed_at_utc": "2026-12-02T20:09:46.760Z",
  "role_transition_review": {
    "checks": [
      {
        "actual_players": [
          "Ja Morant"
        ],
        "alternative_explanation": "Avdija和Holiday分走后续创造，无法凭助攻计首次发起。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_POR_INJ"
        ],
        "execution": "unknown",
        "finding": "Q1 #9切入助攻、#17先手推进转三分；正式3助，低于预测7–12。",
        "lesson": "下一场标转换和半场第一触球。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Ja Morant助攻",
            "sample_definition": "全场官方球员行的一项统计，角色执行频率需要录像或跟踪。",
            "source_ids": [
              "RESULT"
            ],
            "unit": "次",
            "value": 3,
            "window": "本场全场技术统计"
          }
        ],
        "media_item_ids": [],
        "role_id": "POR_ROLE_1",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Jrue Holiday",
          "Deni Avdija",
          "Scoot Henderson"
        ],
        "alternative_explanation": "赛后传球归属只能说明分担，未量化错开时间。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_POR_INJ"
        ],
        "execution": "unknown",
        "finding": "Holiday正式8助，#605接续快下；Avdija #656助Camara突破上篮，Henderson 2助。",
        "lesson": "分别统计三人首传与第二攻。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Jrue Holiday助攻",
            "sample_definition": "全场官方球员行的一项统计，角色执行频率需要录像或跟踪。",
            "source_ids": [
              "RESULT"
            ],
            "unit": "次",
            "value": 8,
            "window": "本场全场技术统计"
          }
        ],
        "media_item_ids": [],
        "role_id": "POR_ROLE_2",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Ja Morant",
          "Donovan Clingan"
        ],
        "alternative_explanation": "可能是传切接球，无法确认屏风位置或沉退。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_POR_INJ"
        ],
        "execution": "unknown",
        "finding": "#192 Morant助Clingan抛投率先到35–26；动作未标掩护。",
        "lesson": "补掩护起点、追防与滚筐样本。",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "POR_ROLE_3",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Donovan Clingan"
        ],
        "alternative_explanation": "接球终结不同于补篮，个人篮板不自动转为二次分。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_POR_INJ"
        ],
        "execution": "unknown",
        "finding": "#123/#130均为空接协作，Clingan17分、13篮板。",
        "lesson": "空接、切入、前板后终结分别编码。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Donovan Clingan得分",
            "sample_definition": "全场官方球员行的一项统计，角色执行频率需要录像或跟踪。",
            "source_ids": [
              "BOX"
            ],
            "unit": "分",
            "value": 17,
            "window": "本场全场技术统计"
          }
        ],
        "media_item_ids": [],
        "role_id": "POR_ROLE_4",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Toumani Camara",
          "Sidy Cissoko"
        ],
        "alternative_explanation": "Camara 6/10偏热，队友外线2/28，平均效率无从推断创造质量。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_POR_INJ"
        ],
        "execution": "unknown",
        "finding": "Q3 #431 Henderson助Camara三分，#439 Avdija助Camara切入；Cissoko #617外线未进。",
        "lesson": "留同类接球机会与命中分别记。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Camara三分命中",
            "sample_definition": "全场官方球员行的一项统计，角色执行频率需要录像或跟踪。",
            "source_ids": [
              "AP"
            ],
            "unit": "次",
            "value": 6,
            "window": "本场全场技术统计"
          }
        ],
        "media_item_ids": [],
        "role_id": "POR_ROLE_5",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Toumani Camara",
          "Jrue Holiday"
        ],
        "alternative_explanation": "Dosunmu出手结构、分球责任与Hyland同场可能同样驱动低助攻。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_POR_INJ"
        ],
        "execution": "unknown",
        "finding": "Dosunmu仅6分0助，事件只可核其第四节#529远投不中，不足以确认防守执行者。",
        "lesson": "下次标右路真实主防人及换防链。",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "POR_ROLE_6",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Scoot Henderson"
        ],
        "alternative_explanation": "该回合是队友给球后终结，Avdija出场34:40，缺席前提未触发。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_POR_INJ"
        ],
        "execution": "unknown",
        "finding": "实际28:11、11分2助；第四节8:32 Holiday助其突破结束开局得分荒 #590。",
        "lesson": "拆同Morant和错开两组持球。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Scoot Henderson得分",
            "sample_definition": "全场官方球员行的一项统计，角色执行频率需要录像或跟踪。",
            "source_ids": [
              "RESULT"
            ],
            "unit": "分",
            "value": 11,
            "window": "本场全场技术统计"
          }
        ],
        "media_item_ids": [],
        "role_id": "POR_ROLE_7",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Ayo Dosunmu"
        ],
        "alternative_explanation": "Hyland打出8助，0助不是所有早期传球或持球数据。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIN_INJ"
        ],
        "execution": "unknown",
        "finding": "36:31出场，6分0助，Q1、Q2下场#77/#219，第四节起已回#529。",
        "lesson": "比较领先与落后下的首次突破及二传。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Ayo Dosunmu助攻",
            "sample_definition": "全场官方球员行的一项统计，角色执行频率需要录像或跟踪。",
            "source_ids": [
              "RESULT"
            ],
            "unit": "次",
            "value": 0,
            "window": "本场全场技术统计"
          }
        ],
        "media_item_ids": [],
        "role_id": "MIN_ROLE_1",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Bones Hyland",
          "Jonathan Kuminga",
          "Zyon Pullin"
        ],
        "alternative_explanation": "多替补和对手中锋换人一起发生。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIN_INJ"
        ],
        "execution": "unknown",
        "finding": "Q2 #222 Kuminga投外线、#246/#249自攻，#262/#266由Pullin出第二传；Q3 #468/#483 Hyland独立后撤步。",
        "lesson": "给三类替代职责分配独立回合标签。",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "MIN_ROLE_2",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Bones Hyland",
          "Rudy Gobert"
        ],
        "alternative_explanation": "空接只核得分动作与助攻，未知起手是否是高挡拆。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIN_INJ"
        ],
        "execution": "unknown",
        "finding": "Q4 #565可确认Hyland喂Gobert空接，原Dosunmu—Gobert掩护组合缺同口径样本。",
        "lesson": "同时对比首发2人及Hyland与Gobert的挡拆实测。",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "MIN_ROLE_3",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Rudy Gobert",
          "Joan Beringer"
        ],
        "alternative_explanation": "两人面对不同对手组合，补篮不代表等价护筐。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIN_INJ"
        ],
        "execution": "unknown",
        "finding": "Beringer第二节#230/#260补进两球，Gobert末节#608补篮；Gobert 6进攻板。",
        "lesson": "同步记录进攻与防守二次回合。",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "Rudy Gobert进攻篮板",
            "sample_definition": "全场官方球员行的一项统计，角色执行频率需要录像或跟踪。",
            "source_ids": [
              "BOX"
            ],
            "unit": "次",
            "value": 6,
            "window": "本场全场技术统计"
          }
        ],
        "media_item_ids": [],
        "role_id": "MIN_ROLE_4",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Jaden McDaniels"
        ],
        "alternative_explanation": "转换与阵地空切机会不可合并为同种效率。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIN_INJ"
        ],
        "execution": "unknown",
        "finding": "第一节#95接Hyland转换上篮，第二节#262接Pullin传球跳投；两类和上一场末段空切不同。",
        "lesson": "分场景记录无球接应起点。",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "MIN_ROLE_5",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Jaden McDaniels",
          "Rudy Gobert"
        ],
        "alternative_explanation": "开拓者仍打出60禁区分，对位分工需跟踪或录像。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIN_INJ"
        ],
        "execution": "unknown",
        "finding": "Gobert第四节#567封盖有明确场记；Morant全场12分，尚不能验证McDaniels是其每段首防。",
        "lesson": "登记掩护碰撞、第一防守与协防。",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "MIN_ROLE_6",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      },
      {
        "actual_players": [
          "Terrence Shannon Jr",
          "Zyon Pullin"
        ],
        "alternative_explanation": "单次二波与球员发展角色无长期因果，且无自然实验。",
        "basis": "playbyplay_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_PLAYERS",
          "EV_MIN_INJ"
        ],
        "execution": "unknown",
        "finding": "Shannon Q3 #502突破打成84–82，Pullin #511接Hyland长三分；MIN进第三节末领先。",
        "lesson": "下次对齐主控休息段、活球丢失及第二次发起。",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "MIN_ROLE_7",
        "source_ids": [
          "PBP",
          "RESULT",
          "BOX",
          "AP"
        ]
      }
    ],
    "summary": "两队14项义务分别用实测箱分或具体回合作为代理，角色执行或净影响须有跟踪、标记录像等准入证据。对照时先核轮换重叠和伤停前提。"
  },
  "scenario_checks": {
    "availability": {
      "finding": "Avdija从冻结时的存疑进入实际出场，34:40，20分15板7助，较条件中心28分钟多6:40；#54 首节投进、#130助Clingan。本次未核到正式升级发布时点，不据赛后首发反写冻结。Lillard缺席。MIN的Ball、Edwards、DiVincenzo无出场，Beringer 17:32。",
      "verdict": "mixed"
    },
    "fatigue_rotation": {
      "finding": "原假说要求Dosunmu下场后每回合更差。Q1出场窗口5:26–2:09明州5–6；Q2 7:36–3:58却16–10，两段合计21–16。后段McDaniels出球、Kuminga自攻、Beringer前板、Pullin两助分摊职责；Q3 4:34后还有Hyland二次发起。缺同口径回合分母及完整活球失误总计，两窗已反证简单‘离场即跌’，强度的每回合命题仍未定。 双方只有一日间隔，缺体能数据。",
      "verdict": "mixed"
    },
    "late_game": {
      "finding": "POR末节从86–87打到86–96；外线不中#531/#546、压到24秒#551，攻筐和跟进补篮#561/#563也失手，Gobert #567封盖。Avdija 9:28替Holiday上场#574，8:51 Camara、Holiday换下Clingan和Potter #588/#589。8:32 Holiday助Henderson突破打破3:28得分荒#590，之后#605/#640帮助Avdija和Camara，#656 Avdija反助Camara。禁区60–50领先仍不足弥补外线差。 第四节开始MIN 87–86领先，至8:52变96–86。Hyland三次助攻直接产生7分（#533 Lyles三分、#565 Gobert空接、#583 Lyles快下），另有自己前板后的补篮#579/#580。全场16分8助，Lyles 11分9板，替补40–25；Gobert #608补篮及#677接Kuminga空切抵消追分。外线领先和二次机会同时存在。",
      "verdict": "mixed"
    },
    "pace_turnovers": {
      "finding": "公开技术统计估算（FGA+0.44×FTA−个人前板+TOV）MIN 96.12、POR 101.56，均值98.84。TOV采公开箱分7/12、球队与个人失误口径可能不同，不能当冻结所需官方回合或判F阈值。快攻MIN 13、POR 9；#88是出界坏传，不计为活球转换证据；#551是计时违例。",
      "verdict": "mixed"
    },
    "perimeter": {
      "finding": "三分 MIN 15/33（45.45%）对 POR 8/38（21.05%），净多21分。两分 MIN 28中、POR 31中，罚球命中12–18，各抵消6分，合计胜9分。Camara 6/10，其余POR合计2/28。PBP及公开箱分不足以分离空位质量、换防和命中波动。 POR Henderson末节突破是局部替代，仅11分。",
      "verdict": "supported"
    },
    "rebounding": {
      "finding": "进攻篮板 MIN 21、POR 13，Gobert个人6个进攻篮板，Clingan 17分13板，首节两次空接和第四节#608的补篮分开记。NBA联盟页禁区MIN 50、POR 60，篮板统计不等于禁区控制；共同下场窗口难隔离。",
      "verdict": "mixed"
    }
  },
  "source_references": [
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "FROZEN",
      "title": "冻结原始预测与条件",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/predictions/0022600325-v202-initial/data.json"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "RESULT",
      "title": "正式终场及个人和分节数据",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/results/0022600325/data.json"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "RESULT_RC",
      "title": "终场结果正式入库回执",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/results/0022600325/receipt.json"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "PBP",
      "title": "NBA全场逐回合归档和换人",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/live/events/2026-12-02T07-36-37.911707Z-f39edba6e927a6041fa3aa07.jsonl"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "NBA",
      "title": "NBA比赛战报及分节、团队统计",
      "url": "https://www.nba.com/game/0022600325?watchLive="
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "BOX",
      "title": "官方球队赛后技术统计",
      "url": "https://www.nba.com/blazers/game/0022600325-timberwolves-vs-blazers-portland-or-12-01-2026/box-score"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "corroborated",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "AP",
      "title": "AP独立战报与赛事箱分",
      "url": "https://www.cbssports.com/nba/gametracker/recap/NBA_20261201_MIN@POR/"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "POR_TEAM",
      "title": "开拓者比赛、集锦、访谈聚合",
      "url": "https://www.nba.com/blazers/"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "QUANT",
      "title": "同包赛前V1.8.0量化输出",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/warehouse/quant_forecasts/0022600325/ccdc3a2a4e210a32206dd1ea5e98d01d05e1333c0c453ffd1670ecc876726e53.json"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "QUANT_RC",
      "title": "同包V1.8.0赛前计算回执",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/warehouse/quant_receipts/0022600325/ccdc3a2a4e210a32206dd1ea5e98d01d05e1333c0c453ffd1670ecc876726e53.json"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "H2H1",
      "title": "11月16日同季交锋",
      "url": "https://www.nba.com/game/por-vs-min-0022600250"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "H2H2",
      "title": "11月17日同季交锋",
      "url": "https://www.nba.com/game/por-vs-min-0022600254"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "INDEX",
      "title": "正式知识索引",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/reports/context_index.json"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "POR_K",
      "title": "POR已纳入知识记录",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/knowledge/teams/POR/por-20261126-perimeter-upset-observation/data.json"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "POR_309",
      "title": "POR历史复盘0022600309",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/reviews/0022600309-v202-initial/data.json"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "MIN_311",
      "title": "MIN历史复盘0022600311",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/reviews/0022600311-v202-initial/data.json"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "hypothesis_checks",
        "scenario_checks",
        "original_scenario_checks",
        "errors",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "INITIAL_EXEC",
      "title": "原冻结执行回执",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/d82ac19ab6a4034d15f4ae341ac918a84642aca7/reports/automation/execution/0022600325/pregame/0022600325-v202-initial/2026-12-02T03-51-27-000Z.json"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "COACH_POR",
      "title": "NBA教练协会 Nori 任职页",
      "url": "https://nbacoaches.com/micah-nori/"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "COACH_POR_GAME",
      "title": "开拓者官方本场Nori赛后采访页面（无可核文字）",
      "url": "https://www.nba.com/blazers/videos/micah-nori-postgame-interview-portland-trail-blazers-104-minnesota-timberwolves-113-dec-1-2026"
    },
    {
      "applies_to": "0022600325",
      "covers": [
        "assessment"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-12-02T20:09:46.760Z",
      "source_id": "COACH_MIN",
      "title": "对阵首发名单转录中的本场教练列示",
      "url": "https://moptt.tw/p/NBA.M.1796182204.A.62F"
    }
  ],
  "synthetic": false
}
```
