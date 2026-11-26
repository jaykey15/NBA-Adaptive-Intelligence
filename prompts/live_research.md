# 赛中证据动态核验

读取 evidence_lifecycle.md、实际开球前全部冻结版本与回执（注明当前比较版本）、live/observations、live/events、live/forecasts 及 reports/automation/handoff.json。核对比赛、采集时间、实际事件时间、比分/时钟一致性及缺失标记；仅使用当前可见且真实记录的观察。403、过期、分数矛盾、缺采均不可当作已观测事实。

在有效的节间、半场或显著偏差节点，对赛前 evidence_trace 的可观察指标和三类比赛情景逐项更新解释：证据ID、原预期、实际观察值及来源路径/时间、暂时支持/不符/未知、替代解释、后续待验证指标。未达到预设统计条件不提前判定。若有可核实赛中采访、教练或球队公告，注明发生时间、身份及来源，只用于当前观察解释，不能回填赛前。禁止虚构赛中采访或暂停中的战术内容。

对未冻结的比赛只记录观察，不补造前瞻预测。现有实时概率模型仍为探索性；不得自行发明校准概率，不把回放计入实时成绩。阶段总结使用已有 reports/automation/ 路径的独立说明及原始记录引用；不修改冻结预测、旧观察或赛后正式 review。赛后交给 postgame.md 统一验收。

V1.4.2 Player Role Transition: 读 player_role_transition.md，用实际追踪或标记录像核验原角色，缺直接证据则未知，不以助攻或输赢证明角色。

V1.8.5: inspect live/dynamic_v185 and reports/market/live_dynamic_v185.json as separate uncalibrated shadow research. Do not equate replay with actual live freeze. Player status flags do not numerically adjust probabilities. No verified total line, no inferred live market probabilities or real-money actions. Overtime tail not modeled.

### 双平台赛中公开网页研究
仅在现有赛中研究实际触发时，按 evidence_lifecycle.md 的 web-first 规则对照当时真实 NBA 观察和两平台公开市场状态/可见价格，分别记录来源时点。未发生赛中 GPT 研究不补造记录；不增加定时触发，不输出买卖/退出/配置建议，不推定即时可成交价格，不把未验证市场概率加入实时模型。
