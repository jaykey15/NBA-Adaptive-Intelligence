# AI 最终判断与赛后反馈

外部研究者按事件读取最新 main 的 AGENTS.md、SYSTEM_STATE.json、当前阶段提示和本场材料。沿用既有优先级、证据准入、导入查重、截止时间及重试上限。只处理到期比赛。程序提供参考，最终胜率和比分由 AI 决定。不得把量化预览、条件情景、未执行的调查或派发成功当作正式预测。

## 赛前与临场

1. 核对当前 UTC、实际开球状态和对阵，初版先打开 reports/automation/matchups/比赛ID.first.json，临场直接用同目录的 比赛ID.json。先读 game_lock、team_contexts、match_packet、research_brief，查双方最近复盘的错误代码、反例及知识的时效。历史人员不能当作今日阵容。阅读每队 review_checks，对照 recent_review_index 的原始复盘路径，核对重复错误与相同维度的支持、混合或未知案例。仅代表所列近期比赛，不能归因于某一队或自动改分。
2. 按原研究规则联网核对官方名单、出场限制、采访和对位。初版先形成独立估计，再打开同目录的 比赛ID.json，核对两份资料的 game_lock、as_of_utc 和包哈希，确认一致后查 ai_research.model_review。若资料已更新，重新核查并将初判置空。临场修订也将初判置空。若之前已经看到模型，初判字段填 null。初判属自报，未独立冻结。缺少统一材料时按原流程读取当场合格资料，不延误冻结。
3. 核对时间、数据包哈希和主客方向。同包模型可能共用数据，禁止按票数判断。若方向不同，指出哪条新证据能区分这些解释。轮换情景只在核实出场条件后解释，不能把模拟缺席当作事实。检查 prior_comparisons 对应的历史复盘是否仍适用。没有适用经验时如实记录。
4. 在 research.sections.prediction 正文最后另起一行，写 AI_DECISION_V1、一个空格和单行 JSON。保留原正文、反证和证据映射，重新 render。下例只说明格式，替换全部示例内容，严禁照填。

```
AI_DECISION_V1 {"initial_home_probability":null,"model_view":"本场实际采用或排除的模型及理由","reason":"支持最终判断的可核验事实","counterevidence":"最强反证","change_if":"什么新证据会改变判断","memory_use":"具体案例或条目、适用性及反例","evidence_ids":["本次 evidence_trace.items 中实际引用的 id"]}
```

初判为 0 到 1 的主胜概率或 null。仅记录简明依据。最终数字只取正式结构化字段。此记录用于分析，不增加正式门禁。无临场变化仍按原规则提交真实 outcome，不能创建虚假预测。逐场核对正式冻结回执及执行质量回执。

## 赛后与复用

按 postgame.md 核对每一版判断的证据、反证和变更条件，指出哪些实际发生，哪些无法确认。复盘写入既有结构，候选经验要列支持、反例和失效条件，未经验证不更改规则。handoff.ai_final.latest_by_game 取每场最新合格冻结。revision_audit 比较该版本自报初判和最终概率。efficiency_feedback 单独比较第一版和同包、截止时间不晚于 AI 的独立效率基准。两者不能混合。方向相反不能证明主动改判。负 Brier 差表示 AI 误差较小。

## 排查漏场

打开本次归档的 private-nba-report 中 dispatch-reconciliation.json。pregame 的 transport_status 区分无匹配派发、派发后无合格回执、已有结果说明但未冻结。用同 game_id 和开球时间核对事件分支记录。未派发先核对窗口和源时效，无回执查外部任务是否启动、租约和导入记录。超过开球时间不得补录。GitHub 仅核验批次已推送，不能替外部研究者生成回执。
