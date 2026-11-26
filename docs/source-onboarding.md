# V1.5.1 多源数据接入与权利审计（2026-11-25）
本仓库仅为私有非商业篮球研究。候选源与正式 warehouse.json 分离。数据供应商/发布者的代码许可不能自动授权上游综合数据库。NBA 条款 https://www.nba.com/termsofuse；WalrusQuant README 明确保留数据源条款 https://github.com/WalrusQuant/sportsleader-data/blob/main/README.md。未批准来源只做公开元数据检查，不新增原始数据镜像。当前既有快照继续遵守原36小时门禁；不重置来源时效。

## 首轮实际 GitHub API 元数据核验（2026-11-25）
- SDV NBA player_game_logs_2027.parquet: 131249 bytes; updated 2026-11-24T18:34:39Z.
- SDV ESPN team_box_2027.parquet: 50079 bytes; 2026-11-24T12:39:17Z.
- SDV ESPN player_box_2027.parquet: 154065 bytes; 2026-11-24T12:39:37Z.
- SDV ESPN play_by_play_2027.parquet: 4454066 bytes; 2026-11-24T12:38:56Z.
- WalrusQuant nba_games/2027.parquet: 13393 bytes; 2026-11-24T10:17:00Z.
- WalrusQuant nba_player_game_logs/2027.parquet: 105001 bytes; 2026-11-24T10:17:06Z.
- WalrusQuant nba_team_box_scores/2027.parquet: 14354 bytes; 2026-11-24T10:17:09Z.
- SDV nba_stats_leaguedash lists player_tracking_{possessions,passing,catchshoot,drives,defense,pullupshot,speeddistance,efficiency,elbowtouch,painttouch,posttouch,rebounding}_2027.parquet. Actual schema/cutoff and game-level tracking coverage unverified.
- llimllib data dictionary: game_rotations keyed by game_id/player_id/in_time; game_events keyed by game_id/action_id; rotations with matches_box_score=false cannot support validated rotation inference. See https://github.com/llimllib/nba_data/blob/main/docs/DATA_DICTIONARY.md. Files use season end year. HEAD availability to be checked by workflow. 
- Eoin Moore nightly pipeline uses NBA.com; Kaggle declares CC0; repo code publication is not data permission. Shufinskiy and HoopsHype historical PBP/shot/matchup mirrors declare Apache-2.0, upstream scope unresolved.
- BDL free games requires an account key; not a complete free boxscore/rotation feed. No credential registered or call performed here.

## Planned promotion gate
1. Obtain documented permission scope for specific provider and asset, including recurring collection, retention, derived use; no automatic promotion by metadata status.
2. Approved bounded sample download; validate hash, actual columns, row counts, date coverage and source observation times. Missing data remains null. 
3. Keep NBA and ESPN ID namespaces. Crosswalk requires exact designated teams, schedule/time, league/season, unique fixture and verified result reconciliation; player name alone cannot join. Record ambiguous fixtures separately.
4. Per-game reconcile team score, period sum, player score sum, 240+25*OT aggregate minutes (allow documented rounding tolerance), valid team identity and non-overlapping stints. Missing/DNP distinct. Validate source coverage before incorporating; do not claim complete PBP from partial event feed.
5. Tracking season aggregates are not game-level tracking. Need actual per-game/time-window rows for role change; defensive tracking is not necessarily direct matchup. No substitution for observed role assignments.
6. Incremental approved refresh keyed by immutable source version/hash, quarantine conflicts, preserve old snapshots; no overwrite of frozen prediction or result.
7. Test in cloud with real approved sample and compare coverage; only then enable production ingestion and daily update. 
The source inventory workflow checks public metadata daily. It never downloads a statistical payload or alters source permission. A successful inventory run means metadata accessibility only.

## 实现入口
`python scripts/source_sample.py <asset_id> --output <metadata.json>`：只有在候选资产自身记录批准范围、证据、批准日期及上游权利审查后才能调用；未批准在任何联网前失败。只读取有界 Parquet 并输出字段、行数、键覆盖与 SHA-256，不持久化统计行。
`scripts/source_reconcile.py` 提供规范化输入的跨源唯一赛程匹配和分节、球员得分、分钟、轮换五人覆盖的检查函数。当前没有从候选源自动转换成规范化逐场文件；需在批准后的实际字段样本上实现映射，不能把合成测试当真实数据验收。

## V1.6.0 free multi-source staging
The source inventory workflow now runs `python scripts/free_source_engine.py` after metadata inventory. No paid service. The engine checks per-asset approval before payload access, caps bytes/rows, verifies release digest, explicitly maps NBA team/player logs and Bill Mill rotation/event fields, summarizes each game, quarantines score/minute/duplicate conflicts, and separates NBA/ESPN namespaces. SportsLeader mappings remain schema-pending until approved sample/manifest verification. A new report `reports/warehouse/free_source_engine.json` is a staging diagnostic, not a production packet or result. Same upstream mirrors are not independent. Existing production warehouse remains unchanged until reviewed integration; no timestamps are reconstructed. Identical digest may reuse verified summary with original retrieval time. Failed or revoked sources are excluded from current staging; earlier reports remain in Git history. Run `python -m unittest discover -s tests -q`. Public documentation: https://github.com/llimllib/nba_data/blob/main/docs/DATA_DICTIONARY.md and https://github.com/WalrusQuant/sportsleader-data/blob/main/README.md.

Rights recheck on 2026-11-25: [source-rights-review-20261125.md](source-rights-review-20261125.md). New historical facts-only candidate is not a live data supplier. No approval state was changed.
