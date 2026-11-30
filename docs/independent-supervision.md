# 独立监督试验｜30场实战
用户批准（2026-11-28）：独立研究者与独立监督任务，仍用原 Evidence-driven Execution 30场队列。独立监督自动任务已创建并返回不同对话标识；身份见 config/supervision.json。只有真实任务运行、实际审核文件及来源核验才能算独立审核，角色扮演、自审、程序校验均不算。当前平台不提供即时子Agent/任意事件派发接口，采用一天两个批量窗口（东京09:15/23:15，即北京时间08:15/22:15），可能延迟，不承诺覆盖每场开球前。没有新模型、付费API或每场重复研究。

## 审核顺序
- 早间：读取当前官方赛程与真实当前UTC，按开球时间顺序查已冻结预测，最迟开球前10分钟放行，单场约2分钟；不等待监督、不更改原冻结。execution_quality 只列已到计划开球的槽位；早间核对该30场 cohort 剩余额度，并从实际赛程补入未开球的候选，不挑成功场次。未赶上、未冻结分别记录；赛后审查只核对当时存在的冻结证据，不算及时赛前审核。
- 下午：优先每个已入库且满2小时的正式复盘版本；查原始数据、回执和研究报告，实际抽查每队关键回合/轮换/采访/反证。没有实际查到的环节填 not_examined，未查不能写成证据不足。已到期缺复盘由执行队列继续处理，独立监督不伪造预测或复盘。没有正式预测的描述性研究可另审，不计正式分母。
- 逐项判断：verified=实质分析经原始证据抽查支持；documented_gap=确实检索仍不可获得；omission=必要工作没有执行；unsupported_claim=结论/完成声明不受实际证据支持；not_examined=监督者尚未核验。不能以格式通过代替语义审查。每个缺项写具体可操作修复；只引用实际读取的来源定位，不虚构录像、采访或执行时点。

## 追加回执（不覆盖）
每个正式 prediction_id 或 review 对应同一个 record_id，存 reports/automation/supervision/<game_id>/<pregame|postgame>/<record_id>/<真实唯一UTC>.json。以下是格式，不是实际审核：
```json
{"version":"1.0","game_id":"<真实ID>","phase":"postgame","record_id":"<真实prediction_id>","teams":["<主>","<客>"],"round":1,"reviewer_task_id":"<配置中的实际任务>","reviewer_conversation_id":"<配置中的实际独立对话>","run_id":null,"snapshot_sha":"<实际读取的main提交>","record_blob_sha":"<GitHub contents API返回的原data.json blob sha>","checked_at_utc":"<真实UTC>","research_receipt_path":null,"receipt_gap":"<具体回执缺失原因>","assessment":{"home_key_plays":{"verdict":"omission","finding":"<核验到的遗漏>","evidence_locator":"<原报告定位和原始源>","repair":"<可执行的补做项>"}}}
```
assessment 必须覆盖 scripts/execution_quality.py STAGES 对应阶段全部键。run_id 无法核实填null；不得猜测。真实研究回执存在时写实际相对路径而非null；实际 data.json 路径 predictions/<record_id>/data.json 或 reviews/<record_id>/data.json，必须固定在审阅的 main SHA 上并核对 blob SHA，时间不早于真实入库。审阅时给用户报告真实任务/证据缺口；不得仅填配置身份就宣称独立执行完成。程序校验不是平台签名，运行历史另由用户/监督任务核验。

## 监督—研究返工
研究任务读 handoff.supervision.repair_queue 及实际最新审核文件；本场尚未开球的缺陷若可及时纠正，按原有临场更新规则新增合法版本，不改变原冻结、不等待审核；已开球只记失败。正式赛后复盘保持不变，当前及后续已获准正常研究批次在所有到期预测优先完成后，最多补做一个最有价值的旧赛后监督缺项批（优先同队下一场相关）；不新建派发、不延误到期任务。另存 reports/automation/supervision-corrections/<game_id>/postgame/<record_id>/<真实唯一UTC>.json：game_id, phase, record_id, audit_path（原审核路径）, submitted_at_utc, repairs（以阶段为键，每项 finding 和 evidence_locator）。未补做如实留队列。监督任务下次看到真实补充文件才最多独立复验一次，round=2，完整 assessment，prior_audit_path=首次审核路径，correction_path=实际补充路径；没有补充证据不能声称解决。未解决继续标明，不能无限重复。现有事件机制不支持已完成旧任务自动立即重派，人工/既有批次补做不保证立即完成。所有审核和补充只追加，不回填原始赛前/赛后数据或正式知识，不改预测入库门禁。

## 30场验收
使用原 execution_quality 的连续30槽位分母，缺预测、缺赛果、缺复盘不能排除。监督报告手段：及时赛前审核覆盖率、合格正式复盘版本审核覆盖率（目标全部）、实际检查阶段数、首次遗漏/无证据结论数及率、已独立确认修复数/首次缺陷数、仍未审/未解决、预测及时覆盖及额外实际调用。分开赛前/赛后；缺证据的实际检索不等于遗漏。不能将首次发现缺陷和事后真实修正的配对改善解释为相对单Agent的独立因果增益。30场实际赛程和到期复盘成熟后给结论，随后停止实质审核并提示停用监督任务；无资格的任务不算成功。若容量或调度限制致未全审，报告不合格或待核验，不扩大系统。

30场实战试验期间，独立监督的早间窗口与研究兜底错开（东京09:15/23:15），仍每天最多两次，不等待其审核才冻结。独立监督如发现实际到期漏派发且无有效租约、导入中、相关在途工作流，只能使用原UTC小时唯一的 jobs/requests/watchdog-YYYYMMDD-HH.json 确定性恢复（CAS，真实原因，scope=current，requested_by=chatgpt_watchdog），不代替研究者、不产生额外人工预测；条件不具备仅报告。与研究自动任务仍为不同对话。每场没有及时审核如实记录。

## 直接交锋与决策冲突专项（沿用现有30场）
04核对官方同赛季双方赛程与冻结前交锋ID、来源及人员/战术可迁移性；遗漏记 omission，只有比分记 unsupported_claim。07与09核查相反证据逐项处置及基准选择理由，不能以零分差调整或章节存在判 verified。程序仅识别档案中已知交锋缺少来源/追踪的情况，监督另查官方赛程完整性；不得事后回填预测。

## 复盘交付与质量状态
每日报告 completed_reviews 仅为入库数；quality_accepted_reviews 仅为全部正式复盘版本有有效独立审核且无开放缺陷、无未审阶段的场数。pending_audit 不得称质量通过。晚间窗口移至东京23:15；早间先处理仍有合法赛前窗口的比赛，再补审昨晚之后入库的复盘。晚间仍未入库的留待下一窗口，不增加次数，不改变冻结门禁。身份配置以实际任务所属对话为准。
