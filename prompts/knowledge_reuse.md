# 下一场研究前的知识回读

读取 evidence_lifecycle.md、reports/context_index.json、最新 handoff 的本场 pregame_contexts、相关球队与球员知识、prior_media_intelligence、相关正式 review 和 evidence_trace/evidence_review。交接可能滞后，核对当前 main 原始记录及回执。若没有历史案例，如实写无记录。

对每条实际使用的知识列出 entry_id、原比赛 game_id、prediction_id、原证据ID（若存在）、赛后验证状态、源链接、有效期、适用条件、与当前阵容/教练/战术的差异。检查反例和更新证据；过期、条件不匹配或冲突时不沿用，注明原因。旧预测没有 evidence_trace 时不要编造ID。把所用知识纳入本场 evidence_trace 的来源与判断解释；不把知识中的旧伤病视为当前出战状态。

赛后采访若在正式复盘后才发布，可按现有 knowledge schema 另行提交有来源和有效期的补充知识，依赖此前已正式入库的复盘。尚无合格复盘则先在阶段报告留待核验，不绕过入库门禁。新经验必须说明是单场观察还是已验证规律。独立检验前不晋升为正式规则。

V1.4.2 Player Role Transition: 读取 context/handoff.prior_role_transitions，核对原角色ID、复盘、来源、当前阵容与教练及适用条件。

### 量化研究反馈
读取 handoff 本场 quantitative_shadow_current 与 quantitative_shadow_prior_feedback（若存在），明确标注研究影子，不当作正式预测或已验证规律。对当前比赛，先独立完成AI战术判断，之后才比较量化基准与人员调整，避免机械锚定。引用原预测、回执及结果路径。仅用在当前截点之前已冻结/已入库的记录；历史反馈须检查适用性。不得因单场表现改变模型。
