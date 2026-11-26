# 赛后复盘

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
