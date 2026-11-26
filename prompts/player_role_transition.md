# Player Role Transition｜球员战术角色变化（V1.4.2 必填）

每场两队逐项核验七类角色：primary_initiator 第一进攻发起点、secondary_initiator 第二发起点、pick_roll_handler 挡拆持球、primary_finisher 主要终结、off_ball 无球职责、defensive_assignment 防守对位、development_priority 培养优先级。不是只列位置或首发。对每类填写基线球员、基线窗口/依据、预计或已观察角色球员、状态、变更依据、来源/采访/证据ID、可用测量、战术机制、对手克制、替代解释及验证指标。没有证据则 unknown，不捏造角色。

读取 PACKET 球员日志、advanced、playtype、阵容与 prior_role_transitions；比较赛季与近3/5/10场、同阵容和同可用球员（若可用），寻找转折日期。联网检索双方 coach/player role / ball handling / initiate / off ball / development / defensive assignment；核验原始采访的时间、发言人、适用比赛。可合法访问的 tracking（touches、time of possession、potential assists、catch-and-shoot、matchups）或原始录像标记优先；不可获取明确缺失。赛季使用率、助攻、出手、球员战术PPP是代理，不能独自证明第一持球点、无球跑位或防守职责。挡拆持球可用对应 playtype 回合，样本和口径明示。培养策略仅使用可归因的明确表态或行为，不推测故意输球。

stable / observed_change 需要直接 tracking 或标记视频等证据（挡拆可用适当playtype数据）；coach_intent 只支持 expected_change，不能当作已执行。预计角色变动如果基线未知必须写清楚。仅采访、转述或代理不得直接量化分差调整。每条关联 evidence_trace 实际 id；source_ids 的 covers 含 role_transition；media_item_ids 关联对应球队采访。允许多个角色共用适当的证据条目，避免重复计分。测量写 metric/value/unit/window/sample_definition/method/source_ids；无数值用 []，不编造 tracking。

赛前指定实际发起回合/触球时间/挡拆分配/无球出手/对位回合等及效率、失误的时间段、分母、可替代指标和证伪条件。临场核实新表态，重大变化再冻。赛中只使用真实观察。赛后 role_transition_review 逐条检查原角色ID，分别评价执行与影响；直接证据不足 execution=unknown/not_testable，不以采访或输赢证明原因。对应 evidence_review_ids，引用 role_transition_review 来源，实际测量和替代解释。旧预测不回填。长期知识写已有 knowledge，下一场读 prior_role_transitions 并重新查证。正式规则不变。
