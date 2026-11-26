# 下一场研究前的知识回读

读取 evidence_lifecycle.md、reports/context_index.json、最新 handoff 的本场 pregame_contexts、相关球队与球员知识、prior_media_intelligence、相关正式 review 和 evidence_trace/evidence_review。交接可能滞后，核对当前 main 原始记录及回执。若没有历史案例，如实写无记录。

对每条实际使用的知识列出 entry_id、原比赛 game_id、prediction_id、原证据ID（若存在）、赛后验证状态、源链接、有效期、适用条件、与当前阵容/教练/战术的差异。检查反例和更新证据；过期、条件不匹配或冲突时不沿用，注明原因。旧预测没有 evidence_trace 时不要编造ID。把所用知识纳入本场 evidence_trace 的来源与判断解释；不把知识中的旧伤病视为当前出战状态。

赛后采访若在正式复盘后才发布，可按现有 knowledge schema 另行提交有来源和有效期的补充知识，依赖此前已正式入库的复盘。尚无合格复盘则先在阶段报告留待核验，不绕过入库门禁。新经验必须说明是单场观察还是已验证规律。独立检验前不晋升为正式规则。

V1.4.2 Player Role Transition: 读取 context/handoff.prior_role_transitions，核对原角色ID、复盘、来源、当前阵容与教练及适用条件。

### 量化研究反馈
读取 handoff 本场 quantitative_shadow_current 与 quantitative_shadow_prior_feedback（若存在），明确标注研究影子，不当作正式预测或已验证规律。对当前比赛，先独立完成AI战术判断，之后才比较量化基准与人员调整，避免机械锚定。引用原预测、回执及结果路径。仅用在当前截点之前已冻结/已入库的记录；历史反馈须检查适用性。不得因单场表现改变模型。

### 正确预测与错误预测同样可回读
优先读取 handoff.pregame_contexts[game_id].review_learning_cases 和 learning_coverage。逐场去重，最新版本与早期版本分开。检查 supported_findings、unresolved_or_failed_findings、hypothesis_verdicts 与原始 review；不因胜负猜中就认定机制正确，也不因猜错就否定所有判断。对实际用于当前判断的案例说明可迁移条件和反例；无直接适用案例则说明，不强行新增知识。每个合格已复盘版本自然成为可检索案例，只有有独立来源且有适用条件的观察才追加正式 knowledge。

### 认知复利：实际应用，不增加模板负担
先读 docs/predictive-mainline.md 的当前跨场研究问题及 handoff.learning_coverage；即使本场两队没有直接历史复盘，也可从其他球队案例提取**待检验的研究问题**，但不能把其他队事实当作本队事实。每场选择最多两个最有价值的适用线索，使用既有 evidence_trace / research.sections 写清原案例 prediction_id 与原始 review 来源、当前支持或反证、对本场判断是维持/改变/无影响/不确定，以及一个赛后可观察的反证条件；没有适用案例则写无。不要求额外新字段或新报告，不因无法量化而阻塞初版，不凭案例自动加减分。先保障所有到期场次，后进行可选的深度扩展。优先研究功能替代、对手交互、节奏与效率，而非重复堆积同类数据。
