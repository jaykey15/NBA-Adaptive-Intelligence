# 赛前数据恢复和同场对照

## 运行时怎样查漏场

先看 reports/automation/latest.json 的 checked_at_utc 和 packet_recovery，再看同一次归档工作流的 private-nba-report 中的 dispatch-reconciliation.json。按比赛 ID 查 pregame 阶段。没有窗口内的运行记录时，先查调度与队列。blocked_source 时查 reason 和 reports/warehouse/source_attempt.json 中各源的实际下载状态。dispatch_due 只表示进入发送批次，还要查事件分支的 jobs/chatgpt-dispatch.json、外部研究执行回执及正式冻结。没有冻结就按漏场统计，不补录。

现有归档在新鲜赛程中查找距开球超过 15 分钟且不超过 3 小时、未冻结且尚未开始的比赛。仅在完整数据包的原始输入过期时，复用原双来源仓库下载和质量检查。整个批次共用一次下载，距上次仓库尝试不足 3 小时则等待。窗口为运维参数，预留下载时间并限制重复请求，不改变研究派发时间。恢复仍失败时记录 blocked 或 cooldown，继续正常发布和逐场校验。完整性错误不能靠重打时间戳修复。下载未取得七项核心数据不得报告刷新成功。

本机制依赖现有 GitHub Actions 实际运行和外部研究执行。调度延迟、源服务不可用及外部执行缺失仍可导致漏场。移除归档步骤的 NBA_PACKET_RECOVERY 环境变量即可停止附加刷新。原定时仓库流程不变。

## 如何读预测表现

reports/automation/handoff.json 的 rolling_comparison 随每次交接更新，独立于固定 30 场验收。按实际开球前首份正式预测去重，只用当前已知赛果。正式总表仍采用最后合格版本。各版 first_freeze_by_version 给出原概率、固定 50% 和分差按标准差 13 分的正态分布换算的 Brier 分数。换算复用效率模型的尺度，属于事后派生对照，未经校准，不是独立预测。

efficiency 只用独立发布且赛前回读的同数据包基准，保留未能配对的原因。same_packet_baseline_no_later_cutoff 允许基准信息较早，exact_same_cutoff_subset 单列截止时刻相同的比赛。差值为 AI 减对照，负数表示误差较小。即使时间相同也不能据此断定信息完全一致。零样本时不推断增益，不自动调权或改变正式规则。

## 对手强度修正模型

从首个具备新系数的仓库快照开始，opponent_ridge_v1 与现有效率基准共用赛前数据包、独立归档和远端回读。正式 AI 模型、原 30 场验收、独立试验及已有冻结记录保持原样。缺少模型的旧快照不能补算为赛前预测。

仅使用已通过仓库校验且早于美东截止日期的本赛季配对终场比分，含加时。排除主客场无法确定的场次。按比赛日分批，每日先用此前所有合格比赛拟合，再评价当天所有比赛。两队各有至少 5 场才能输出。回放只在内存中处理逐场数据。当前下载的统计可能经过修订，回放只作开发诊断。

- 分差估计为主场截距加主队实力再减客队实力。标明中立场时主场项为零，未标明时采用赛程主客标记。
- 总分估计为联盟截距加双方总分效应。两组系数分别使用岭回归，惩罚系数 10，截距不惩罚。胜率采用分差除以 13 后的标准正态累积概率，尺度尚未校准。
- 在 reports/quantitative/latest.json 查 opponent_ridge_replay。raw 对双方场均得分和对手场均失分取均值。raw_plus_fitted_home_edge 在同一分差基准上加模型估计的主场项。三组用相同比赛和相同概率转换。差异不能单独归因于对手修正，因为收缩估计也发生了变化。
- upcoming_previews 下的 models.opponent_ridge_v1 为预览。赛前实际归档并回读后才纳入 prospective。新模型和 AI 的比较在 reports/automation/handoff.json 下的 rolling_comparison.opponent_ridge_v1。只有同包且时间合格的结果可以计分，单列完全相同截止时间的子集。负差值表示 AI 误差较小。样本不足不自动晋级。

## 近期状态与三分命中率

form_experiment_v1 用同一批含加时终场比分测试近期表现能否改善预测。每队至少有 10 场历史，按美东比赛日先预测整日再更新。主客身份无法确认的比赛只进入不区分场地的历史均值。三组均取本队得分和对方失分的均值，不加主场项，按分差标准差 13 分换算胜率。窗口和权重在回放前固定，未用本轮成绩选参。

1. season_points_v1 只用赛季场均得失分。
2. recent_points_v1 用赛季均值的 75% 加近 5 场均值的 25%。赛季均值包含近 5 场。
3. recent_three_reset_v1 只改变近 5 场这部分，保留三分出手次数，把命中率换成该队赛季累计命中率。防守端对该队所遇对手的三分数据做相同处理。此差异反映命中率假设的影响，不能区分运气、投篮质量和人员变化。

reports/quantitative/latest.json 下 form_experiment_v1.replay.metrics 中，recent_minus_season 衡量近期加权的变化，reset_minus_recent 衡量三分修正的变化。负值表示误差下降。按比赛日期分组重采样 1000 次得到描述性 95% 区间，未消除跨日球队相关性。当前下载的记录可能经过修订。与其他模型比较前须核对比赛集合。三组预览进入原有独立冻结流程，正式 AI 与各组的赛前同包比较见 handoff.rolling_comparison。历史不补录，不自动调权。
