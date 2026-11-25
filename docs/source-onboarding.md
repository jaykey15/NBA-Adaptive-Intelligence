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
