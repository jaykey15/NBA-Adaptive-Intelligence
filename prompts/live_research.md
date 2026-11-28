# 赛中证据动态核验

读取 evidence_lifecycle.md、实际开球前全部冻结版本与回执（注明当前比较版本）、live/observations、live/events、live/forecasts 及 reports/automation/handoff.json。核对比赛、采集时间、实际事件时间、比分/时钟一致性及缺失标记；仅使用当前可见且真实记录的观察。403、过期、分数矛盾、缺采均不可当作已观测事实。

在有效的节间、半场或显著偏差节点，对赛前 evidence_trace 的可观察指标和三类比赛情景逐项更新解释：证据ID、原预期、实际观察值及来源路径/时间、暂时支持/不符/未知、替代解释、后续待验证指标。未达到预设统计条件不提前判定。若有可核实赛中采访、教练或球队公告，注明发生时间、身份及来源，只用于当前观察解释，不能回填赛前。禁止虚构赛中采访或暂停中的战术内容。

对未冻结的比赛只记录观察，不补造前瞻预测。现有实时概率模型仍为探索性；不得自行发明校准概率，不把回放计入实时成绩。阶段总结使用已有 reports/automation/ 路径的独立说明及原始记录引用；不修改冻结预测、旧观察或赛后正式 review。赛后交给 postgame.md 统一验收。

V1.4.2 Player Role Transition: 读 player_role_transition.md，用实际追踪或标记录像核验原角色，缺直接证据则未知，不以助攻或输赢证明角色。

V1.8.5: inspect live/dynamic_v185 and reports/market/live_dynamic_v185.json as separate uncalibrated shadow research. Do not equate replay with actual live freeze. Player status flags do not numerically adjust probabilities. No verified total line, no inferred live market probabilities or real-money actions. Overtime tail not modeled.

### 双平台赛中公开网页研究
仅在现有赛中研究实际触发时，按 evidence_lifecycle.md 的 web-first 规则对照当时真实 NBA 观察和两平台公开市场状态/可见价格，分别记录来源时点。未发生赛中 GPT 研究不补造记录；不增加定时触发，不输出买卖/退出/配置建议，不推定即时可成交价格，不把未验证市场概率加入实时模型。

### 赛中读取时效与逆境恢复（正式执行约束）
每次实际赛中研究先获得当前 UTC，核验最新官方比分、节次、比赛钟及双方身份，必要时用可信独立公开实时记分页交叉核对。读取 GitHub 最后一次 observation 不是实时核验；按 config/operations.json 的 stale_seconds（当前300秒）同时计算 当前UTC-采集时间 和 当前UTC-源端事件时间。可用 scripts/live_readiness.py --as-of <实际UTC> 只读检查；不能执行脚本时直接核对原字段。快照任一时差超限、时点未知、比分/时钟冲突或质量降级时，先独立联网刷新；无法核实则明确最后观测时间、历史比分和不确定性，不称为当前比分，不输出新的实时概率、不因陈旧数据改变判断。独立网页比分如缺可核验源端时点，只作带来源的暂时显示，不冒充正式 observation、战术指标或模型输入；不得补造记录。仅当现有任务已触发或用户主动查询时核验，不增加定时AI调用。历史 checkpoint 仅对应其 observation ID；即使同一节也不能把旧检查点概率当作最新概率。正式赛前冻结不动。
每次输出分开：①赛前胜负方向（仍待终场验证）；②已结束节次的累计分差/总分偏离（不得把未结束节次与节末预期比较）；③当前剩余时间、已观察到的分差变化及反超/追回幅度；④支持或削弱原假说的直接数据、竞争解释、下一验证点；⑤在足够新鲜且一致的证据下，说明是否需要更新当前赛中判断，明确探索性，不冒充独立校准。不能以短时落后直接判定终场预测失败，亦不能用反超抹去先前分节误差；一次反超不证明球队普遍的逆境恢复能力。对未冻结但已实际存档的聊天预测可引用 reports/unscored-live 的描述性比对，永久排除正式评价与训练。

执行回执：遵循 evidence_lifecycle.md 的执行证据闭环及 docs/execution-quality.md。本阶段研究完成前核对真实取证、逐项分析与遗漏，及时提交既有合格正式记录，追加相应独立回执并读回；未执行不得写成证据不足。现有准入、模型、复盘时间窗不变。
