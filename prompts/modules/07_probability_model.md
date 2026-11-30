# 07_probability_model

## 职责与边界
Read current rule, calibration, prompts/quantitative_research.md and only matching game_id preview/eligible forecast. This module organizes estimation and evidence accounting, not a new production model. Preserve approved formal rule, model_name, shadow registration and scoring. No automatic blending, refitting, parameter change or market decisions.

## 1. 基准与口径
Separately identify the actual formal AI unadjusted estimate and any available same-game, same-cutoff quantitative comparator: method/version, original source times, coverage, actual freeze/preview status, score basis and calibration. Read V1924 only as a historical research reference until current-season inference and admission gates pass; no reconstructed/pseudo live forecast. Elo/efficiency previews are not frozen evaluations. If comparator unavailable, document why, continue eligible formal AI under existing rule; never substitute an unapproved model. Retain baseline before new adjustments.

## 2. 从研究证据到中心预测
Use reconciled 03/04/06 outputs. For each material item record what is new relative to baseline, supported direction, evidence/applicability, and target: pace, home PPP, away PPP, distribution/conditional scenario or no change. Separate estimated from observed; use same units, sample, timing and context. Only defensible numerical effect under the existing approved method may change center; no arbitrary compression, fabricated weights or duplicated factors. If evidence is qualitative only, record risk/conditional mechanism and why no numeric adjustment; no forced change. Preserve actual prior method, not a new universal no-adjustment rule.
For a legitimately available shared regulation-equivalent pace P (possessions/48 min) and both per-possession efficiencies h,a, audit or explore S_home=P*h, S_away=P*a, margin=S_home-S_away, total=S_home+S_away. Do not silently substitute this accounting identity for the approved production model. If using an authorized changed-parameter shadow, compute scores from changed inputs once; interaction terms are included by recomputation, not additive double counting. Missing P or PPP stays unknown, not back-solved and labeled observation.

## 3. 概率与终点
Formal score/winner include overtime, Q1–Q4 regulation only; V1924 score research is 48-minute regulation-equivalent. Keep those endpoints separate unless an authorized validated overtime/outcome mapping exists. Preserve actual formal estimation method; disclose unfitted probability/intervals, no invented calibration, fixed variance or confidence. An expected margin alone does not identify P(win), and marginal score intervals do not identify joint margin tails. Use only eligible fitted mappings/distribution for calibrated claims; if unavailable label existing estimate heuristic or null where schema permits, and record probability_method. Record final home/away score, signed margin, total, complementary probabilities, uncertainty, and baseline vs final difference. Reconcile score basis and rounding via 09. After 08/09 revisit only affected terms and verify consequences; retain unsupported conditional risks outside numeric adjustment.

## 4. 影子验证，不改变正式规则
A frozen official prediction, same-cutoff eligible quantitative reference and any authorized preregistered challenger stay distinct. Compare identical outcomes on paired games (Brier/log loss, margin/total MAE, coverage); no forced challenger, retrospective pair or test-based tuning. Use existing V2.0.2 preregistration and functional trial gates; P0 live input readiness unchanged. New estimation rules require independent validation and specific user approval. No additional per-game task or schedule.

### V1.4.1 证据—判断追踪（每场必填）
在 data_utilization 与 media_intelligence 后填 evidence_trace。逐条稳定 id，modules、anchor_paths 指向实际审计字段；source_ids 覆盖全部来源（包括只作背景而未改变判断的来源），media_item_ids 覆盖每条采访，说明 finding、interpretation、target、impact、limitation、verification。每个九类模块至少一条（缺失如实说明）；有数据的模块必须引用实际 anchor。把未经证实/上下文采访只作假设或不调整。区分定量调整与定性影响，不强迫给每条证据分配分值。若预计分差已知，margin_accounting 给基础分差、计算方法及来源、最终分差；有独立依据的调整写 signed margin_delta（主队减客队），之和严格对账，避免重复计入；无法量化时不虚构分差调整。对可直接由 result schema 检验的假说，赛前冻结 numeric_test（result_path、ge/le、threshold），其他说明可检验指标。每条说明如何证伪；不把单场赛果等同机制证明。保持原规则、时点、所有冻结记录。

## 必做：冲突决策
在 prediction 段明确列出每个可用基准的方向、分差、口径及选择理由；对相反方向的近期状态、人员、直接交锋、战术证据逐项写明采纳、已计入、拒绝或仅影响不确定性的具体理由。若基准方向冲突，必须重新比较双方胜负路径并说明为何最终方向更可信；不强迫数值调整，不虚构校准。保留原始基准和最终结果，不能以零修正代替冲突审查。
