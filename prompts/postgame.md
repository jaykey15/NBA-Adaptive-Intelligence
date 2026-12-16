# 赛后复盘

同步执行 [AI 最终判断与反馈](ai-final.md) 的对应阶段。正式数字只取 AI 冻结记录。

读取实际比赛 ID 对应的所有冻结版本、回执和原始 Markdown。核对实际开球与完赛时间。先找官方最终 box score、分节比分、轮换及 play-by-play，保留结果来源和取证时间，按 result schema 导入。区分常规时间、每个加时和最终比分。

使用 score 子命令或冻结 JSON 做逐项对账。输出主队与客队误差、分差和总分的有符号误差，正号表示高估。检查球员区间与实际得分/篮板/助攻/分钟；无匹配记录说明原因，禁止把未出场或缺失行默认为零。把每节原预测与该节实际比分、比赛状态对照，逐条核实每个对位假设与六种压力路径。

按 schema 的 winner、score、margin、total、players、quarters、tactics、injuries、pressure 九项分别记录 supported、mixed、missed 或 unknown，并解释。核验篮板、护筐、效率、轮换等因果解释是否有直接证据。对无法核验的结论使用 unknown。每项错误标 E01–E15、证据 ID 与性质，区分赛前遗漏、赛前未知、可能系统性偏差、随机波动和证据不足。

按 prediction_id 保存 review，原预测保持冻结。需要提炼经验时另外提交 knowledge 请求，保留来源、有效期、球队和主题。若有可检验改进则另提 candidate；不要把原因不明的偏差直接写成正式规则。确认 reports/latest.md、逐场 performance.json 和 context 索引均已更新，分别向用户报告胜负、战术与数据缺口。

V1.1 预测还须填写 original_scenario_checks，对 A–F 分别写 verdict 与可核实观察。用同一官方回合时间线区分实开与计划开球，核查每节及护筐/篮板分母；打开 reports/imports 的成功回执后再导入依赖记录。来源无法确认时记录 unknown。用下一场 context 回读知识并贴出 entry_id。

### 自动数值复盘与知识回读
优先使用 reports/automation/handoff.json 的 postgame_numeric_audits 对账；它仅是程序计算的客观评价，不替代逐项战术复盘。先确认官方赛果已正式入库；完成正式 review/knowledge 导入后检查交接与 context_index 是否读回相应 entry_id、来源和有效期。不能读回时记录原因，过期或已被替代不视为丢失。没有足够因果证据时标 unknown。不得补造漏采时点。

### Blowout Analysis 复盘
逐项核验 expanded / normal / upset 条件与指标，区分真实实力、投篮随机性及阵容调整，记录实际单节、累计、最终分差。不得用赛果重估赛前概率。未输出概率不评分，不虚构数据。

## V1.3.4 赛后采访与球队动态
执行06模块的 Targeted interview acquisition 同一来源目录与新记录采访准入规则；赛后分别检索双方实际教练和球员，视频标题/新闻/伤病报告不算采访实际内容。未发布或无法读取如实记录现有状态，不新增赛后任务，不更改旧复盘。
官方 Final 后分别检索双方教练及球员赛后发布会、球队公告、随队记者报道。按 review schema 的 media_intelligence 保存两队四渠道检索及实际找到的证据；对新模块预测每条 item_id 写 pregame_checks verdict、finding、source_ids。核对录像/BoxScore/PBP 能支持哪些陈述，不把教练赛后归因当作独立因果证据。未找到或未发布时如实记录，后续补充可入有来源且有有效期的知识记录，不修改冻结复盘。将下一场可检验的轮换/战术/伤病线索纳入知识；区分公开表态与推断、孤例与稳定规律。旧预测可选补充该字段，但不能回填赛前信息。

V1.4：读对应冻结 data_utilization 和 media_intelligence；对实际影响预测的证据及三种路径复盘。赛后媒体阶段优先双方教练和球员原始发布会，若尚未发布记录状态并在下一次临场/赛后任务复查，将新证据另存有来源、期限的知识，不改旧复盘。不能把赛后自述视为独立因果证据。

V1.4 新复盘（含旧预测的首次复盘）必须提供 media_intelligence，每队四个 phase_checks: postgame_coach、postgame_player、postgame_team_news、independent_reporting；found 关联真实条目及来源，教练/球员身份匹配。实际检索在 Final 后、reviewed_at_utc 前6小时内。未找到或尚未发布可保留空 source_ids 并如实记录；旧预测没有 media item 时 pregame_checks=[]。后续新采访写独立知识，不回填原预测或复盘。

V1.4.1：读取本版本 evidence_trace.items，逐 id 完成 evidence_review.checks：supported/mixed/missed/unknown/not_testable，finding、赛后 source_ids、已知结果 actual_result_paths、关联赛后采访 media_item_ids、lesson。若赛前 numeric_test，按已入库结果计算 numeric_result.status（met/not_met/unavailable）及已知 actual；不可事后新增阈值。媒体自述只能证实表态，不能独立证明战术原因。记录哪些证据没有改变预测、哪些预测判断被支持/推翻及仍未知，后续有证据的经验另存知识。旧版本没有追踪字段不补造。

### Evidence lifecycle
执行 `prompts/evidence_lifecycle.md` 与 `prompts/knowledge_reuse.md` 的归档和回读要求。优先复用真实赛中阶段报告及当时观测；不得将缺采当作支持。

V1.4.2 Player Role Transition: 对含 role_transition 的冻结预测，逐项填写 role_transition_review，分别核验角色执行与影响，遵守 player_role_transition.md。旧版仅记录可溯源遗漏，不回填。

### V1.6.3 durable review loop
Use reports/automation/reliability.json review tasks across all dates, not just today's slate. Recheck ledger and receipt before CAS claim; process every eligible version independently. Score all matched player intervals (unique same-team Unicode name normalization), compare original triggers exactly, use archived official final observation for underlying counts, verify source-linked media. If causal mechanism untested, retain unknown. Import review first, then observation knowledge and proposed candidate when warranted, then preregister study only when prospective design fixed; verify each digest-matched receipt and context readback. Do not make every loss a rule. Do not fabricate postgame interviews. Bounded final upper is conservative for postgame checks, not actual buzzer time.

### 量化研究影子复盘（不进入正式计分）
读取 handoff.quantitative_shadow。对 numeric_review_ready 的同场双模型比较，报告分差/总分有符号及绝对误差、人员修正的独立变化；有同定义官方计数才读取 pace/PPP 和误差拆解。把本场原始预测、冻结回执、官方结果作为证据；区分数值误差与真实原因。若仅有影子预测，不编造正式 prediction_id 或 review。产出可读的研究观察、替代解释及下一场可检验的问题，留给知识回读；不自动晋升规则。

### 检验本场实际应用过的历史认知
针对赛前已注明原案例的判断，用原有 evidence_review / hypothesis_checks 逐项核验当前观察及反证条件。区分原观察能否迁移、本场结果是否与该机制一致、以及预测是否改善（没有同截点独立对照时不得声称增量）。成功和失败都保留，优先更新已有知识的适用条件、反例或失效情况；不为每场新增泛泛规律。若只有相关性或无直接证据，保留为候选问题。不得事后补写赛前未做的认知应用。

### 知识取舍
所有合格预测仍须复盘；不是所有复盘都需要新增知识条目。若只是重复已有观察，将证据留在原 review 并关联原知识；若有可检验的新发现、实质反例、适用条件变化或失效证据，才在现有知识账本追加观察/修订/retired，并保留原记录。对球队与球员事实注明有效期与触发复核条件，不把单场波动升为长期规律。

### 教练决策与阵容组合认知（每场双方，证据优先）
复盘不仅评价预测对错，还研究实际由谁执教、教练在何种约束下如何组织球队。先核对本场实际执教者（包括代理教练）、可用阵容、对手、比赛阶段、比分状态、犯规/伤病与垃圾时间；严格按当前 game_id 和两队分别取证，不把对手事实写成本队事实。基于本场已合法获取的官方 BoxScore、换人/PBP、可核验的阵容/战术统计、原始采访及直接可用录像标记，优先回答：
- 战术选择：进攻发起点、挡拆/手递手/无球/转换/低位等实际使用，防守换防/沉退/夹击/联防等实际使用及针对对象；何时切换、可能的触发条件、对回合数与攻防效率的影响。只有直接战术证据才确认实际采用；助攻、得分等代理不证明战术频率。
- 用人和配对：实际首发、主要替补搭配、双人/三人/五人共同在场、错峰带队、核心缺阵的功能替代、收官组合和关键换人。关注有预测价值的1–2个组合/队（若有证据），注明球员身份、在场时段、共同分钟/回合及分母、对手和比分条件。仅同场出场不等于同时在场；必须有明确阵容记录或完整可重建的换人时间线才计算共同分钟/回合，无法重建则 unknown，不用个人分钟相加或主观猜测。
- 临场调整：对手改变策略、核心犯规或落后时，教练如何调整组合、持球职责、暂停前后与末节选择；区分主动选择和阵容受限、伤病、犯规、对手、比分及随机投射所迫。教练采访只证明本人陈述，不独立证明执行及效果。
- 效果和边界：有可靠在场回合时分别记录使用频率、共同回合、在场攻防效率/净效率及样本；频繁使用不等于有效，净效率差异不等于因果。比较同一执教者在相似可用阵容、比分、对位和比赛阶段下的近期观察；包含不符合偏好的反例和缺失情况。单场只能写观察/候选问题，不能从赢球或一次换人认定稳定偏好。多场重复仅支持条件性倾向，不自动标为 validated，仍须按原有前瞻检验规则验证预测价值。
执行与归档：在既有 review.assessment.tactics/players/quarters.finding 按双方分别记录实际观察、来源ID/定位、适用条件、未知与下一场可检验问题；维持原有 verdict（评价冻结预测而非事后新增假说）。用 source_references.covers 映射 assessment；已冻结的相关角色/证据照常逐项核验，不补写赛前预测。无可靠证据时简洁写 unknown，不阻塞正式复盘或重复无效搜集。优先复用已获取的数据，不为此增加轮询、强制全量录像或全组合枚举。
只有能影响下一场预测的新发现、反例或失效条件才另存既有 team knowledge：subject=球队代码，topic=稳定的教练+战术/组合主题，claim 写教练、球员、实际条件、观察场数/窗口、证据强度；applicability 与 invalidation_triggers 明确阵容、教练、角色、对手和比赛情境；按既有有效期、来源和版本规则更新同主题。保留单场证据于原 review；不为重复观察造新主题，不自动改变模型、概率或权重。多版本复盘共享本场事实，不将其重复计作多场。

### 回合级战术复盘质量要求（补足实际跑位，而不是技术统计复述）
每队优先选取至少2个有预测意义、可定位的实际回合（若证据可得；否则明确不足），包括成功和失败/对方反制；记录比赛ID、节次与比赛钟（来源提供时）、比分状态、持球发起者、掩护者、无球移动/空切/顺下/外弹、传球链、终结、防守反应与结果。区分 direct_video/tracking（实际查看）、official_pbp（只确认其明示事件）、attributed_tactical_report（实际读到的原文，搜索摘录另标）、box_proxy（只能描述结果）。严禁将助攻或命中率推定为挡拆、手递手、Spain PnR、联防或特定站位；没有直接证据的动作标unknown。对有实际文字或视觉证据的战术记录可复核来源和定位，具体战术名称需与结构匹配；没有录像/完整逐回合不得声称完成跑位复盘或计算频次。优先研究真实结构如何克制对方、何种人员条件可重复；单场不晋升长期偏好。复用现有review与knowledge，不新增任务、模型、强制下载或数据库；证据不足不阻塞正式复盘。
### 与下一场预测直接衔接
赛后复盘必须对照赛前实际采用的历史回合、教练组合认知和采访证据，逐项比较预期意图与实际执行、对手反制、效果及反例，使用既有 evidence_review/hypothesis_checks；不重写旧预测或事后阈值。每队把最有预测价值的1–2个观察/条件性问题留在现有 review 中，注明实际比赛ID、来源/回合定位、适用教练/球员及失效条件、下一场验证指标。只有新知识有独立可追溯证据且具有实质信息增量才按既有 knowledge 审核追加；赛后采访不能独立证明实际战术。晚发布采访依旧有单独补充路径，不修改冻结复盘；无直接战术证据明确 unknown。验证下一场实际回读和应用，而非以条目数评价学习。多版本共享事实，不重复计作多场。未冻结比赛的观察仅归档为研究材料，不补计正式样本。
### 风格相克验证
用冻结的对位假设和情景触发条件核验双方实际采用的战术、人员组合、对手反制及效率/节奏变化。弱队获胜不等于战术克制成立，弱队输球也不自动否定局部克制。记录有证据支持的机制、未执行/被反制/证据不足、投射随机性等替代解释和可比较条件；有直接证据才提炼条件性观察，不把单场胜负写成永久相克关系。优先更新同一知识主题，下一场按当前人员和教练回读；不事后修改冻结假说或阈值。
### 功能依赖与投射波动的反向验证
对照冻结的人员/战术与投射压力情景，核查关键功能是否实际受限、何时受限、是缺阵/限时/犯规/对手压制还是其他原因、替代组合是否补足，并用已核实的在场/回合证据区分机制与结果。分别检查实际投篮次数、类型、质量（若有可靠数据）及命中率；区分机会创造下降、相似质量下转化不佳、二者并存与证据不足，不因单场低命中率推定状态、体能或防守原因。逐队核查赛前提出的六类备用渠道（篮下终结、制造罚球、二次进攻、防守兜底、教练战术调整、其他组织点/组合替代）是否真实可用、实际启用、有效或被对手切断；无证据用 unknown。比较触发前后实际回合、对手和人员、比分/垃圾时间等条件，优先核验赛前固定的触发和观测指标；无法重建时间线时只做全场描述，不倒推教练应变。以实际篮下出手及命中、FTA/FGA和FTM、进攻篮板率及二次进攻分、对手PPP及失误等可用分母、真实换人/动作、其他发起点证据为依据。可用全场三分/两分/罚球净得分恒等式对账，但不将二次进攻重复相加、不把得分构成等同于因果补偿。只有在相近条件下有重复证据才提炼条件性抗风险能力，记录失败反例和替代方案不可用的边界；不建立未经验证的韧性分数。弱队输赢本身不证明机制。记录赛前可识别风险、未能预知的随机波动和反例；只保留有新信息价值的条件性知识，不因赛后结果改阈值、不自动加权、不把一次冷手当长期属性。

### 实力下限与弱点放大验证
依据赛前冻结的正常/上行/下行情景，核查低表现触发条件是否出现、关键功能是否受损、备用手段是否实际可用、对手是否通过具体回合放大弱点并转化为净胜分优势。区分单场随机投射、己方结构性风险、对手战术和共同作用；区分实际低得分与实际低分差，不以一场最低分作为球队实力下限。保留成功兜底与对手未能利用弱点的反例，只有跨场条件相符的证据才更新现有知识。赛前未给出经验证的低尾概率时不补造、不事后选阈值。按既有复盘/证据字段归档。

### 双平台赛后描述性复盘
在现有赛后任务读本场 reports/automation/<game_id>-market-web-* 实际归档（两平台、原始时点、市场语义、比赛状态及缺口），与已验证终场赛果、原冻结预测及误差对照。仅使用当时留存的快照；未采集不回填；同场多版本不重复计样本。无报价/不可比则明确缺失。执行 evidence_lifecycle.md 规则，不新增任务或交易/资金配置，不改变正式复盘计分。

### 默认终场后120分钟深度复盘（2026-11-28）
赛果核验、正式结果入库、自动数值对账仍在现有采集任务中即时执行。单次深度AI复盘默认在已核实终场时间+120分钟后的首个现有派发机会进行；有终场上下界用上界，已延迟入库且窗口已过立即进入原队列，不从回执重复等待。现有赛前优先、24小时复盘目标和有界补派不变。等待窗口用于增加双方赛后采访、官方报道、完整BoxScore及PBP的公开可用性，不保证全部发布。届时双方四渠道实际检索，未取得明确记录；不因媒体缺失无限延期、不新增AI任务或强制补采。用户主动要求的临时赛后观察可提前进行，明确是独立阶段性研究。正式预测/结果准入及既有归档不改。

执行回执：遵循 evidence_lifecycle.md 的执行证据闭环及 docs/execution-quality.md。本阶段研究完成前核对真实取证、逐项分析与遗漏，及时提交既有合格正式记录，追加相应独立回执并读回；未执行不得写成证据不足。现有准入、模型、复盘时间窗不变。
