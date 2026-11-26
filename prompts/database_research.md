# V1.5 动态数据库研究
先读本场独立上下文；必要时只定位 warehouse/index.json、warehouse/research_index.json、reports/warehouse/longitudinal.json 的本场或双方对应条目，source_attempt.json 仅用于明确的数据更新阻塞；区分更新尝试时间、原始来源获取时间、最后比赛日期及入库时间。读取当前两队在 teams 下的比赛ID并检查对应游戏条目、来源路径及验证状态；只使用 cutoff 前正式入库资料。verified_result 与 unverified_final_observed/partial_observation 不混用；score 观察不代替最终赛果，不将不完整 PBP 当作完整回合。历史球队快照的 paired_games 不是完整逐场 BoxScore。媒体与角色按比赛、版本及时间回读，去重且核对原始引用，未知不填零。缺 tracking、分节、轮换、比赛数据应如实标记，合法联网补充当前单场研究并在正式记录中保存实际来源。新赛程允许复用未过期的原快照；禁止刷新日期伪造新统计。现有36小时门禁保持，未取得合法更新则明确 blocked_stale_sources。不要把修复数据索引当成独立预测效果验证。

V1.5.1：读取 config/source_candidates.json 与 reports/warehouse/source_inventory.json（存在时）。asset_listed/head_accessible 只说明候选元数据可访问，不能当作已读数据、已授权、最新比赛覆盖或正式统计。实际许可批准前不下载或入库。不要将 ESPN 与 NBA game/player ID 混用，不用角色追踪赛季汇总代替本场观测。
