# Full V2.0.2 data supply recovery — 2026-11-28

Status: **blocked, no downgrade permitted**. In actual main warehouse run 46094145299, all 30 source assets remained permission_pending; seven mandatory core downloads did not start. The provider is publishing: public GitHub release metadata checked on 2026-11-28 (UTC). Metadata only, not downloaded payloads, coverage proof, or permission.

| Core asset | Release tag | Published asset updated UTC | Bytes |
| --- | --- | --- | ---: |
| team_log | nba_stats_team_game_logs | 2026-11-27T17:12:34Z | 88142 |
| player_log | nba_stats_player_game_logs | 2026-11-27T17:11:51Z | 1026928 |
| team_advanced | nba_stats_leaguedash | 2026-11-26T15:18:41Z | 22622 |
| team_fourfactors | nba_stats_leaguedash | 2026-11-26T15:18:46Z | 14649 |
| player_advanced | nba_stats_leaguedash | 2026-11-27T15:17:51Z | 121457 |
| lineups | nba_stats_leaguedash | 2026-11-26T15:17:51Z | 780288 |
| shots | nba_stats_shots | 2026-11-26T17:35:15Z | 887607 |

Metadata source: https://github.com/sportsdataverse/sportsdataverse-data/releases; existing exact asset URLs in config/warehouse.json. Publisher license: https://github.com/sportsdataverse/sportsdataverse-data/blob/main/README.Rmd (CC BY 4.0). NBA upstream terms section 9: https://www.nba.com/termsofuse. Rights to a comprehensive recurring private database remain unresolved under existing project policy; not proof of unlawful use, and not permission to flip the registry. A written scope confirmation from rights holder/authorized supplier is needed. No new approval claimed.

Candidate checks (documentation only; no accounts created or paid calls):
- LUMA https://lumahoops.org/developers and https://lumahoops.org/changelog: free no-key sample (25 queries/day) or email key (1500/day, 250000 rows/day); box scores, lineups, on/off four factors, own ARC metrics, CC BY 4.0 published outputs only. Does not establish complete current NBA shot-by-shot coverage, source-equivalent team/player advanced stats, or upstream scope. Candidate supplemental source, not a full replacement.
- DunkAPI https://dunkapi.com/docs/timing-and-rights and https://dunkapi.com/pricing: provider permits internal model research to extent it controls rights; not official league rights, daily 10:00 UTC refresh, 500 credits/month requires key, 10 credits/game for plays or shot chart. The free plan cannot sustain even 1230 regular-season games' shot charts; complete source-equivalence/lineup/permission not verified. No integration or purchase.
- SportsDataIO https://sportsdata.io/help/data-rights-and-licensing-questions and https://sportsdata.io/developers : free trial uses scrambled data; real last-season replay is not fresh full live data; license/coverage quote needed for current use. Not qualified under free no-key constraint.
- Sportradar https://developer.sportradar.com/basketball/reference/nba-overview : official NBA stats provider, trial/paid contract, not established free continuous seven-core coverage. https://developer.sportradar.com/sportradar-updates/page/terms-and-conditions.

Shortest route is to obtain explicit recurring-scope permission for existing SportsDataverse/NBA-derived assets; otherwise qualify an independently permitted equivalent supplier. Before enabling a source, verify actual permitted downloads, seven core tables and tactical depth, current season/time/IDs, published data through last completed games, sampled 60-game official cross-check already required by project, row uniqueness, per-team completeness, shot/lineup denominators and independent as-of cutoff. Content checksum, row counts, actual latest covered game and retrieval/publication dates are distinct. Complete successful refresh, new immutable per-fixture packet/brief, and real V2.0.2 freeze are required for acceptance. No fake freshness, no empty-statistics/web-only forecasts, no automatic approval, no historic backfill. Until then keep blocker visible and preserve version and existing tasks.

Scheduler follow-up: repository run history query for 2026-11-27 19:25 to 2026-11-28 01:30 UTC returned only two courtside runs, 46056873350 at 19:27:55 UTC and 46093358897 at 01:29:32 UTC, both succeeded. No recorded scheduled court run in between; exact upstream reason unknown. Sharing writer queue prevents the demonstrated merge conflict but cannot guarantee cron delivery. Do not assume fixed task cancellation caused it or claim this alone restores full coverage.
