# 04_tactical_matchup

## 职责：确定本场对位的实际影响，不在本阶段直接改分
双向筛查四要素差异、投篮区域、完整 playtype_player_evidence、转换×退防、掩护/空间×防守覆盖、持球×压迫、篮板×卡位、内外线/护筐、罚球、替补×轮换及角色变化。比较相同分母、覆盖与样本，球员PPP不代替球队PPP。区分整体实力和本场交互；优先研究弱队能实际利用的强队弱点，也检验强队优势扩大和反制，不能仅凭排名/交锋胜负或强弱标签定性。

## 双向证据链与影响排序
每队筛查后选1–3条最重要的有证据交互（不足不凑数），写入现有 tactics / evidence_trace：
- 进攻功能、发起人、掩护/无球动作、使用频率及分母；对手防守方式、结构弱点及当前可用执行者。近期实际回合/组合或相似对手样本注明来源、原 game_id、节次/比赛钟、教练/人员与反例；区分对手强度、比分状态、伤停、休息和投射波动，不混入他队事实。
- 暴露回合：在同口径有数据时报告该功能使用份额、可能被针对份额、样本及可用时间段；区分实际观察与本场预计。比较反制、反反制、第二/第三发起点及持续性；缺分母/可比证据则定性 unknown，不编造百分比或受影响回合。
- 影响方向：对 pace、主/客 PPP 或不确定性的方向及依据；反制后残余影响、是否已纳入实力/四要素/人员基准、可冻结反证。使用频率不等于损失；只有可比且合格的效应证据才交07作定量候选，避免重复计分。
健康核心也可能被压制；区分投篮机会/质量（仅直接观察或有效tracking）与转换率，不用低命中率反推防守机制。替代得分与复合下限交08详查。06后在07前一次性整合当前采访及03角色、人员变化；教练意图、代理统计、观察事实分开。

## Event-level evidence boundary
Only if access and use scope independently confirmed, link actual observed possessions to official game/event ID, period/clock, actors, source, observation time, and visible action. Page reachable, video playable, PBP matched, tactical observation distinct; no downloading, automatic collection, off-screen inference or claiming review from a link. Unknown if unavailable; existing research continues. See docs/v202-film-access-audit.md.

## 必做：同赛季直接交锋优先
先查官方双方赛程及已完赛档案，列出截止时点前全部同赛季直接交锋 game_id；逐场在 tactics/evidence_trace 记录 ID、实际来源、关键出缺阵与本场差异、战术证据及可迁移性、支持方向。无交锋须记录官方赛程查询来源与时点；档案缺失不等于无交锋。先做直接交锋，再选相似对手。来源 URL 和证据项均保留 game_id；不得只列比分。
