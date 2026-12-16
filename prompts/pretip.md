# 临场证据差异研究（T-120 至开球前）

同步执行 [AI 最终判断与反馈](ai-final.md) 的对应阶段。正式数字只取 AI 冻结记录。

读取 evidence_lifecycle.md、pregame.md、全部10阶段模块、仅本场独立上下文、精确数据索引条目和最新冻结预测及回执。按 pregame 的强制单场信息隔离重新验证 matchup_scope、球员归属和来源，不沿用旧场或旧名单。核实比赛尚未开始；先处理到期未完成初版。重新核对实际名单、最新官方伤病、预计/确认首发、分钟限制、两队主教练和球员采访、随队记者及球队公告。

在真实 T-25 至开球前，使用 NBA 当季官方伤病报告索引定位截至本次核验已可读取的最新适用版次，打开原报告并同时复核双方核心球员及首发、分钟限制。记录实际读取的报告 URL、发布时间与核验时点。最新版不可取时，尝试本场球队公告或官方比赛名单；仍无法核实会改变原判断的球员状态时，按现有流程记录具体来源阻塞，不签发 `no_material_change`。核心球员变为缺阵或出现有实质影响的限制，按已有证据重分其分钟、重估受影响的攻防对位及分差、总分和胜率；同时考虑对手变化。更新原先依赖出场的推断，避免用固定减分代替角色分析或仅因状态更新就机械翻转方向。

逐条比较上一版：证据ID、此前判断、新来源及实际获取时间、新事实/表态、是否冲突、影响的原假说或球员分钟、保留或调整原因、赛后验证指标。若证据没有实质变化，记录核查结果而不重复冻结。若变化足以修改预测，重新执行完整 schema 与全部门禁：保留旧版、用新 prediction_id，重新对账 data_utilization 与 evidence_trace，更新两队 media_intelligence 的实际检索时点，重算有依据的分差账本并说明新版与旧版差异。证据ID是版本内标识，跨版本对应关系以旧 prediction_id + 旧证据ID 明示。临场更新不得凭采访或传闻随意调分。核验回执；已开球不得补录。源数据过期且无法合法刷新时如实报告阻塞。

V1.4.2 Player Role Transition: 读 player_role_transition.md，核验双方教练最新角色表态及与旧预测的差异。
Compare newly available coach/player statements, confirmed lineups and tactical intent with both teams' prior applicable possession/rotation observations and the frozen first forecast. Reopen only material changed evidence and affected assumptions, not the entire archive; explicitly record consistency/conflict, applicability and postgame check. Use existing T-25 window and freeze a revision only for substantive changes. No new polling or schedule.

Media follow-up: apply stage 06 targeted team source registry and interview content admission to both teams. Reuse still-valid evidence, focus on newly published actual statements and roster changes. Do not turn injury report/video shell into an interview found; no new polling.

### 双平台临场公开网页核验
现有 T-25 任务中按 evidence_lifecycle.md 的 web-first 规则分别核验两平台页面状态与可见价格；与本场此前有效记录作同口径描述性比较。不重复生成预测，仅价格变化不构成正式概率修订理由。实际时间超窗或开球后不得记为赛前；不新增轮询。

执行回执：遵循 evidence_lifecycle.md 的执行证据闭环及 docs/execution-quality.md。本阶段研究完成前核对真实取证、逐项分析与遗漏，及时提交既有合格正式记录，追加相应独立回执并读回；未执行不得写成证据不足。现有准入、模型、复盘时间窗不变。
