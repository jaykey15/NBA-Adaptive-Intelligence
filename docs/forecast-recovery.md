# 赛前数据恢复和同场对照

## 运行时怎样查漏场

先看 reports/automation/latest.json 的 checked_at_utc 和 packet_recovery，再看同一次归档工作流的 private-nba-report 中的 dispatch-reconciliation.json。按比赛 ID 查 pregame 阶段。没有窗口内的运行记录时，先查调度与队列。blocked_source 时查 reason 和 reports/warehouse/source_attempt.json 中各源的实际下载状态。dispatch_due 只表示进入发送批次，还要查事件分支的 jobs/chatgpt-dispatch.json、外部研究执行回执及正式冻结。没有冻结就按漏场统计，不补录。

现有归档在新鲜赛程中查找距开球超过 15 分钟且不超过 3 小时、未冻结且尚未开始的比赛。仅在完整数据包的原始输入过期时，复用原双来源仓库下载和质量检查。整个批次共用一次下载，距上次仓库尝试不足 3 小时则等待。窗口为运维参数，预留下载时间并限制重复请求，不改变研究派发时间。恢复仍失败时记录 blocked 或 cooldown，继续正常发布和逐场校验。完整性错误不能靠重打时间戳修复。下载未取得七项核心数据不得报告刷新成功。

本机制依赖现有 GitHub Actions 实际运行和外部研究执行。调度延迟、源服务不可用及外部执行缺失仍可导致漏场。移除归档步骤的 NBA_PACKET_RECOVERY 环境变量即可停止附加刷新。原定时仓库流程不变。

## 如何读预测表现

reports/automation/handoff.json 的 rolling_comparison 随每次交接更新，独立于固定 30 场验收。按实际开球前首份正式预测去重，只用当前已知赛果。正式总表仍采用最后合格版本。各版 first_freeze_by_version 给出原概率、固定 50% 和分差按标准差 13 分的正态分布换算的 Brier 分数。换算复用效率模型的尺度，属于事后派生对照，未经校准，不是独立预测。

efficiency 只用独立发布且赛前回读的同数据包基准，保留未能配对的原因。same_packet_baseline_no_later_cutoff 允许基准信息较早，exact_same_cutoff_subset 单列截止时刻相同的比赛。差值为 AI 减对照，负数表示误差较小。即使时间相同也不能据此断定信息完全一致。零样本时不推断增益，不自动调权或改变正式规则。
