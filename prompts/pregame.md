# NBA 单场比赛深度预测与反向验证｜研究模板 V1.0 · 数据格式 1.1

输入双方和北京时间。先锁定本场身份，再读 SYSTEM_STATE、正式规则、本场独立上下文、双队有效条目及相关案例；只读取精确索引项。核对时间，已开赛只做赛中/历史研究。逐节填写 research.sections，分析正文用 render 生成，结构化数值与证据同步提交。


## 强制单场信息隔离（所有新正式预测及影子挑战者）
先锁定 game_id、home_team、away_team、scheduled_tipoff_utc、实际截点；必须与官方赛程、PACKET/BRIEF 完全一致。优先打开 `reports/automation/matchups/<game_id>.json`（由现有运行自动生成）；若尚未生成，仅按该 game_id 精确查索引的对应条目和 PACKET/BRIEF，不加载其他场次内容。每场独立工作区，切换比赛时丢弃上一场的临时数据、球队名、球员名、比分和证据编号；公共规则和来源可以复用，其他比赛事实不能复用为当前事实。主客队分别建表；两队历史对手只用于近期表现/赛程强度，明确原 game_id、原球队和时点。全联盟统计或外队规律仅在有明确用途时调用，不混入本场当前阵容。
新预测必须填写 schema 的 `matchup_scope`：game_id、home_team、away_team、scheduled_tipoff_utc、roster_status（两队代码分别 complete/partial/unavailable）、players、limitations。players 只收录已核验当前归属的球员，每项 team、player（统一官方姓名）、source_id、source_kind（team_roster/game_roster/injury_report）、locator（标注本队NBA代码、官方姓名及原网页或报告行定位）；如来源明确给 NBA player_id，再填数字字符串并在 locator 记录原官方ID或球员链接，不能猜测。源需是实际读取的 NBA 官方对应球队 roster URL（含官方 team ID）、本场 game URL 或当前官方伤病报告实际 PDF（不使用索引页替代）；source_references 的 covers 包含 matchup_scope，applies_to 为本场 game_id、该队代码或 game_id:team，且源 ID 纳入 research.audit.checks.player_affiliation.source_ids。球队名单来源实际检索不超过24小时，伤病报告检索不超过6小时，同时遵守原始发布时效和截止；完整 roster 必须实际核验完整当日名单，不把部分伤病名单当完整阵容。旧统计、历史出场、另一队历史阵容不证明当前归属。
所有当前结构化球员（伤病、预测、research.players、首发、轮换、expected_players）必须能在本场 matchup_scope.players 同队唯一对应，程序拒绝未核验名字、跨队重复身份和错误队伍来源。历史 baseline_players 仅历史背景。当前归属无法核验则不列入当前结构化球员，相关字段用既有 null/unknown 表示并说明；不因缺完整名单阻塞球队级研究，不将未知写成健康/可用。证据检查不自动证明网页真实性或AI正文语义，必须实际核对原文。两队都读取与核验后，先做交叉检查（主客方向、球员归属、指标日期、来源绑定），再生成本场判断和预测。禁止为通过校验编造名单或来源。

## 执行门禁：当前正式版本与覆盖对账（V2.0 运维修复，非模型升级）

- 每次任务开始和每个 inbox 提交前，直接读取当前 main 的 `config/policy.json`、`SYSTEM_STATE.json`、当前 schema 与实际开球时间。新正式记录的 system_version 使用 policy.system_version、rule_version 使用 policy.rule_version、schema_version 使用当前 prediction_schema；若版本记录冲突先停止写入并报告。研究模板版本、研究候选 V1.9.2.4/V2.0、战术模块版本 1.4.2 均不是 rule_version；model_name 另按有效注册研究要求填写。不得更改 policy 来放行请求。当前例：1.2.0 / 1.0.0 / 1.1，实际以本次读取为准。
- 每次外部执行必须先核对最新可核验赛程（官方网页和独立来源，记录当前UTC、game_id、开球UTC、状态），以实际0–120分钟窗口枚举所有尚未开球、没有合格初版的比赛；不要因 reliability.json 的 tasks 为空或心跳新鲜便直接结束。即便快照陈旧或官方 API 返回403，也需尝试已有允许的替代来源；不能核验赛程时单列阻塞而非推断没有比赛。
- 按最早开球优先，逐场记录：eligible_frozen（回读冻结回执）、pending_import（尚未冻结，继续核验）、active_claim（有效租约与到期时刻）、blocked（具体门禁/数据/时点原因及证据）、not_attempted_capacity（未能处理的原因）、late_missed（实际已开球）。逐场状态互斥；在任务结束前用本次赛程全集对账，缺回执不能计为成功，不能把失败或未尝试当作空队列静默。仅真正无到期且无异常场次时静默。
- 对仍在赛前的可纠正 Inactive version，复核最新 policy 后使用新唯一请求/预测ID（若原ID已有冻结则按规则新增版本），保留旧失败请求与回执；重新生成实际 cutoff/creation、证据及内容，核验所有既有门禁，禁止通过更改时钟或重复提交过时预测补登。对已开球的失败，只记漏场/根因，不补录。临场补漏和主任务继续使用既有 CAS 租约，避免重复执行。
- V2.0 独立信息研究不得阻塞正常正式赛前研究。保持正式AI预测、历史量化基准和未来 V2.0 影子评估分开；不制造量化预测或试验回执，不更改正式评分规则。

## 一、核实赛前基础信息
用 NBA 比赛页和第二来源交叉确认官方 game_id、当地时间、北京时间、UTC、主客场、球馆、战绩。列双方伤病报告的发布时间、出战/存疑/限时与教练确认的情况；区别预计和已确认的首发与轮换。

## 二、比较球队基础实力
分赛季、近10、近5、主场和客场列出实际场数、对手及赛程强度。比较 ORtg/DRtg/NetRtg、每48分钟节奏、eFG%、TS%、三分出手率、篮下出手率及终结效率、失误率、罚球率、进攻与防守篮板率及二次进攻得分。记录投篮区域定义、分母、含加时与否、来源窗口。区分每场回合与每48分钟节奏；无法换算的字段留空。

## 三、实际阵容和球员表现分析
列预计首发、主要替补、全队常规时间240人分钟分配、伤员替代路径。给主力出场时间、得分、篮板和助攻区间，解释使用率、投篮区域、失误、对位/防守分工、阵容组合及替代功能。核心存疑给两种分配。

## 四、双方战术克制分析
分别分析内外线、挡拆、换防、协防、护筐、进攻篮板/退防、投射质量及罚球。分别列谁获益、谁受限、为什么；为每项关键假设预注册赛后可核对的测量或阈值。
**风格相克（每场必查）**：先区分整体实力基准与本场相对对位，不能把战绩、排名或纸面实力直接等同于胜负。双向研究进攻风格×对手防守覆盖、节奏/转换×退防、篮板×卡位、持球发起×压迫、无球/掩护×轮转、替补组合×对手轮换。特别寻找纸面弱队能实际利用的强队结构性弱点，也查强队反制及弱队执行条件；若证据支持，应同时考虑缩小分差、逆转、正常发挥及强队反制后扩大优势，不机械增加弱队概率。结合本场双方近期真实回合/阵容、相似风格对手的表现、最新采访及可用人员；相似对手仅为标注来源的对照，不带入无关球队上下文。胜负记录或单次爆冷不是相克证明，区分投射波动、伤病、主客/休息、垃圾时间和样本不足。写出可执行战术、触发条件、对手反制、预期对 pace/PPP/分差/总分的方向与赛后可观测反证，未知如实记录。没有可靠定量效应不编造权重；不重复计算已纳入基准的实力或四要素。

## 五、赛程、体能及外部变量
核对背靠背、前一场实际分钟、连续客场、旅行距离方向、休息日、主客因素与重要性。分别写事实和体能估计。说清对上半场、末节和轮换的预期影响。

## 六、反向压力测试
在 original_scenarios 逐条填 A 正常发挥、B 热门球队外线失准、C 热门球队内线被针对、D 核心球员受限、E 对方角色球员爆发、F 节奏偏离（分别说明慢/快）。每条写受影响球队、事前触发条件、作用机制、可验证观测指标、来源、条件胜率和分差；无法量化填 null 并解释。另保留已有 availability、rebounding、perimeter、pace_turnovers、fatigue_rotation、late_game 六项。

## 七、建立预测结果
给胜负概率、主队减客队分差、两队比分、总分及区间，解释估计方法与校准状态。列同一时点两侧盘口、去水方式、市场与自身分歧。报价、历史报道、可执行价分别注明。正式模型与候选影子模型分别存档。

## 八、四节走势推演
Q1首发对位、Q2衔接轮换、Q3调整、Q4体能及关键回合。给可观察的领先/追分路径、可验证条件与主要球员角色。

## 九、赛前反方审查
写出质疑热门球队的最强证据、可能解释同一现象的替代机制、最大的证据缺口及什么新信息会使结论改变。对官方事实、第三方统计、AI估计、待检验战术假设分级。复读来源，核查身份、阵容归属、伤停更新时间、统计口径、字段与文本；记录审阅者、URL/表格行、冲突和取证时点。结构通过不能代替原文核验。

## 十、最终报告格式
报告首行给胜率、预计比分、分差和总分，随后给十部分与来源；明确风险、置信程度及临场修订条件。使用 schemas/prediction-1.1.schema.json，事实指向 source_id；每个 null 附 JSON 路径和原因。将 `python scripts/nba.py render draft.json` 的正文（去掉输出换行）放入 analysis_markdown。提交独立 inbox 请求，等待成功状态并回读回执、Markdown、上下文索引。临场新证据使用新 prediction_id。

### 外部调度交接
读取 reports/automation/matchups/<game_id>.json（双方独立工作记忆）；仅缺失时从 handoff 精确定位本场 pregame_contexts，禁止将全局交接正文带入本场。交接是缓存，需与当前 main 的本场索引条目和最新回执核对，过期时直接读取原始条目。在报告明确列出实际使用的知识 entry_id 和历史 game_id，若为空如实记录。覆盖全部赛程，不把执行时间不足或暂时网络故障当成数据不足弃判。

## V1.3 强制赛前数据包
预测前读取 `warehouse/index.json` 中本场 packets 条目，再读取对应 `match_packets/<game_id>/<sha256>.json`；核对球队、开球时间、生成时间、统计窗口、来源与覆盖状态。每份新正式预测必须在 source_references 中加入 source_id=PACKET，url 为该不可变文件的 GitHub blob/main 完整路径，covers 包含 research，retrieved_at_utc 为实际读取时间；research.sections.team_strength 必须明确写完整 SHA-256 和 coverage_status。不得把空数据包当作已经获得统计；若 degraded_no_approved_external_data，则明示该状态、逐项补充当前可核验数据及缺口。数据包超过36小时或缺失，触发仓库刷新并重试，不伪造回执。原有伤病、首发、球队身份及临场核验要求不变。按数据包四要素、球员日志、阵容及战术球员证据生成可观测假设。禁止使用单打等球员样本直接冒充全队战术效率。

### V1.3.2 比赛状态与战术证据
读取 fixture_context、schedule_features、shot_zone_profile、tactics_coverage、player_pair_evidence。主客场、背靠背及休息分组须展示样本量并核对最新赛程、实际时间和上场负荷；连续胜负只描述状态，结合对手强度、净效率、投篮回归和人员变化提出延续/反转两种假设。不得因连败直接提高胜率。球员搭档必须比较双人在场、仅A、仅B、均不在场四组回合及净效率，未调整交互差不得作为真实加成或直接加分；不足则说明。全部11种战术分别标记攻防可用性，球员样本不是全队PPP。投篮区域用实际出手数及分母，区分允许对手出手与防守对位。没有观测时保留unknown。数据包没有外部数据时不得称完整。

## V1.3.3 Blowout Analysis（新预测必填）
保留原六类压力测试，新增根字段 blowout_analysis（见 schema）：favorite 由预计分差方向确定；scenarios expanded / normal / upset 三项，每项 conditions、mechanism、observable_indicators、source_ids。分别研究优势扩大（≥10/20分大胜路径、投射恢复、压制、替补）、正常（基础效率）、缩小/冷门（伤病、体能、投射、战术调整）。任何调整要写原始值、方向、幅度、来源及理由，不因保守或近期连胜败主观折减。distribution 由 python scripts/blowout.py draft.json 生成；当前零合格样本可用 docs/blowout-unvalidated.json，须核对 reports/blowout/latest.json 中的 sample_games、tail_status 和 quarter_status。样本不足时更新模板 sample_games 和相应状态，所有概率及区间保留 null；不能使用已过期的零样本模板。没有验证不得自行填写数字；每个 null 依原 missing_data 规则逐路径解释。主客队各自净胜≥10/20概率、Q1–Q4 单节与累计主队减客队分差 p10/p50/p90。正式胜率和规则不自动改变，重新 render 后冻结，不回填旧记录。

## V1.3.4 赛前采访与球队动态（必填）
读取 config/media_intelligence.json 和 context.prior_media_intelligence。对双方分别检索最近72小时、上一场赛后、训练及当日赛前四类渠道 official_team、league_media、beat_reporting、player_media（可用英文球队/教练姓名 + pregame / postgame / practice / shootaround / rotation）。逐渠道记录实际查询或网页、检查时间和找到/无相关/不可访问/尚未发布状态；不要求每队一定找到采访。根字段 media_intelligence 按 schema 填两队 checks、items、summary 及 impact_summary。每条事实/采访用原文页面或视频具体时间点，注明发言者、身份、观察时间、已确认或不确定、source_ids（covers 含 media_intelligence），以简短自行转述保存，不存整篇文章或全文字幕。仅标题不能推断讲话内容。区分官方行为、直接表态、记者转述及未证实消息；公开表态不是已执行战术，球队氛围仅为待证实线索，不推断心理或私下关系。查证上场时间限制、人员轮换、战术变化、球员职责及可检验指标；无依据不直接改变分差或胜率。关联既有战术假设、三种大胜/正常/冷门路径。T-120 至 T-60 及 T-60 至开球前再查最新采访和公告；不能跨越截止时点、不能因找不到采访编造。历史赛后采访仅用当时已入库的记录，不能补入旧预测。

## V1.4 强制多阶段研究
先读 config/research_pipeline.json 的 stage_order 及 prompts/modules/ 全部10个文件，再读取 warehouse/index.json 和 warehouse/research_index.json 的本场最新入口。后者为索引，不替代全量 PACKET。引用不可变 BRIEF（source_id=BRIEF，covers 含 data_utilization，实际读取UTC）；新根字段 data_utilization 必须逐模块复制 brief.required_anchors 的全部 JSON pointer/值（精确数值，不四舍五入），无值则 unavailable，解释和限制必填。对照 key_differences 识别重点而非赋予未经验证的影响权重；必须阅读原包其余数据。current_injury_check 记录最新核验来源及状态。source_freshness 使用最旧原始检索时点，不靠重新生成文件刷时间；若超过36h且无获准刷新来源，报告 blocked_stale_sources 并停止重复空刷新，不提交不符合门禁的正式预测。独立媒体阶段为必做，上一场赛后采访、当天教练和球员表态、训练、临场公告分别查证；如实记录检索状态与时间，不因无结果编造。把情报影响落实到阵容、战术和三种情景。最终保留所有原有门禁与冻结记录。

V1.4 媒体时段门禁：每队另有 phase_checks，四项 previous_game_postgame、practice_shootaround、current_pregame、latest_team_news，使用实际 query_or_page、checked_at_utc、status、detail、source_ids。found 必须关联真实 item 和来源，未找到 source_ids 空列表；检查时点距 cutoff 不超过6小时，当前赛前采访发生时间不超过24小时。四类渠道与四个时段分别记录，不能只用一条旧新闻代替当日赛前及上一场赛后采访。

### 滚动赛前研究调度（覆盖原前一日批量初版时点）
每日可提前准备数据库与赛程索引，但不提前一天冻结初版。以官方最新开球时间为基准 T-120min 开始全量10阶段研究；每小时扫描实际未来0–120分钟尚未开球且无初版的比赛，按开球时间优先，逐场独立提交并核验回执。允许小时调度导致开始时点晚于T-120，诚实记录实际时点。T-120至T-60伤病及最新媒体核验，T-60至开球前首发与教练采访更新；重要新证据另冻版本。不得为赶时间删掉数据审计、采访或情景研究。已开球绝不补录。原始来源过期且未获准更新时记录阻塞。保持私有非商业篮球研究，不执行交易。

### V1.4.1 证据—判断追踪（每场必填）
在 data_utilization 与 media_intelligence 后填 evidence_trace。逐条稳定 id，modules、anchor_paths 指向实际审计字段；source_ids 覆盖全部来源（包括只作背景而未改变判断的来源），media_item_ids 覆盖每条采访，说明 finding、interpretation、target、impact、limitation、verification。每个九类模块至少一条（缺失如实说明）；有数据的模块必须引用实际 anchor。把未经证实/上下文采访只作假设或不调整。区分定量调整与定性影响，不强迫给每条证据分配分值。若预计分差已知，margin_accounting 给基础分差、计算方法及来源、最终分差；有独立依据的调整写 signed margin_delta（主队减客队），之和严格对账，避免重复计入；无法量化时不虚构分差调整。对可直接由 result schema 检验的假说，赛前冻结 numeric_test（result_path、ge/le、threshold），其他说明可检验指标。每条说明如何证伪；不把单场赛果等同机制证明。保持原规则、时点、所有冻结记录。

### Evidence lifecycle
执行全生命周期证据契约 `prompts/evidence_lifecycle.md`，并在数据准备阶段执行 `prompts/knowledge_reuse.md`。临场复核另读 `prompts/pretip.md`。

V1.4.2 Player Role Transition: 每场必须读 prompts/player_role_transition.md，输出双方七类角色 role_transition，并关联 evidence_trace、媒体情报及三种比赛情景。

### V1.6.2–1.6.3 execution and trial
Read docs/operations-v162-v163.md and reports/automation/reliability.json; check main, actual UTC, eligible freeze, pending imports and CAS lease before research. Confirm receipt and release by expiry; never retry terminal late freeze. Read any registered study and candidate from evolution before starting. For functional-replacement-margin-v1-prospective only after registered test start, use exact baseline model_name NBA-AI-production-v1.6; when trigger and original mapping are fully available, freeze independent challenger NBA-AI-functional-replacement-shadow-v1 with same cutoff and candidate_rule_id functional-replacement-margin-v1. Otherwise log missing trigger evidence or not triggered; no synthetic pair. Never apply shadow result to production. Read admitted case knowledge and invalidation conditions.

Functional trial: see docs/operations-v162-v163.md deterministic shadow gate; in eligible baseline state actually used numeric mapping before freeze (`trial_mapping=normal;scale=...` or logistic if actually used). Do not force a probability method or fit it backwards. For shadow only add `shadow_trial` per schema with selected trace IDs, all three coverage flags, explicit reason, exact original mapping, earlier frozen baseline ID. Use scripts/shadow_trial.py or identical verified arithmetic; retain source/data/injury/player/role/media and all nonselected margin adjustments. If not triggered/unsupported/unavailable or no time, log unpaired; do not delay production. No score-based tuning.

### V1.7–V1.8 independent quantitative research
Read prompts/quantitative_research.md and only the matching game_id entry in reports/quantitative/latest.json upcoming_previews. Compare actual available Elo/efficiency baselines with the AI estimate; preserve different assumptions and clearly report missing/stale baselines. No automatic blending, retrospective benchmark admission, or changes to current production rule.

V1.8.3 market comparison: read reports/market/prospective.json and config/market_benchmark.json. Separate market effective timestamp from actual retrieval and source publication. Existing two_way_odds observation timestamp alone is not strict evidence. Do not invent time or use close as T-120/T-60. Continue production independent of unavailable market data. No financial actions, automatic blends, or retrospective edits.

### 覆盖率主线
同批先覆盖所有到期比赛的合格初版，再增加单场可选分析；只使用实际截止前证据，不降低既有正式门禁。读取 policy 的 system_version / rule_version、SYSTEM_STATE 的 prediction_schema，禁止把研究模块版本当成正式规则版本。对每场记真实冻结回执或具体阻塞，不因同批第一场深入研究而遗漏其余比赛。已完成研究可共享本批同一时点合法通用来源，不重复全库读取；球队专属证据仍逐场核验。
### 战术经验与最新采访必须进入实际预测（既有阶段，不新增调度）
锁定本场双方后，在形成预测前分别完成两队的「历史实际执行 → 当前人员与采访 → 本场对位 → 可验证判断」闭环。先执行 knowledge_reuse，检索双方近期正式复盘、有效知识及可用的同队补充回合观察；再执行06媒体阶段，对双方的上场赛后采访、训练/投篮训练、当日赛前教练和球员采访及最新公告实际检索。优先原始官方发布会/文字或可实际查看的视频，其次有明确署名和原话归属的随队记者；记录来源时点与查不到/不可访问/未发布，标题或搜索摘要不能当原话。重点查首发、轮换/分钟、持球分工、掩护组合、无球跑位、空间、防守覆盖及教练针对本场对手的调整；不推断未公开的战术或私下意图。
对双方分别提取可适用的近期回合/组合，注明原比赛ID、节次/比赛钟、原始来源/复盘、证据级别、教练及球员可用条件和反例；可用历史线索按已有总预算优先每队一条，若一方无适用证据则明确原因而非强行凑数。历史两条预算不限制当前重要采访、伤停及角色信息的核验与使用。结合本场对手实际防守和阵容，分别分析「己方如何进攻、对手可能如何防、己方如何反制」以及失效情境；缺少真实战术证据的环节仅列假说或 unknown，不用助攻、得分等反推跑位。
06阶段完成后、07预测前必须回读并修订03/04的人员和对位判断（同一场内部整合，不再次联网轮询）。在 research.sections.personnel / tactics 与 evidence_trace 中逐队记录：历史证据、当前采访（或实际检索无结果）、两者一致/冲突/未知、是否适用、对轮换/球员分钟/回合数/攻防效率/分差/总分或情景的判断变化及反证指标。原案例引用使用已有 entry_id / prediction_id 或补充观察路径和实际 game_id，不给未冻结比赛虚构 prediction_id。仅有定性线索就定性说明，不强制修改胜率或编造分值；实际无影响必须说明原因。未取得证据可以继续球队级预测，但不能跳过双方检索和归属检查。保留全部原有时点、冻结、数据及身份门禁。
