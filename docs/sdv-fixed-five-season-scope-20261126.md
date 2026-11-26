# SportsDataverse fixed five-season advanced research scope — 2026-11-26

Status: documented narrow-scope interpretation; no separate upstream written consent obtained, no automated approval, no advanced values accessed or downloaded in this review.

## Decision and evidence

The exact proposed source is **NBA Stats team game logs**, not the similarly named team boxscores release and not ESPN.
- Release store [DESCRIPTION](https://github.com/sportsdataverse/sportsdataverse-data/blob/main/DESCRIPTION), blob 8d84b81c7c93ba642d93818d565b91386601dfd9, and [README](https://github.com/sportsdataverse/sportsdataverse-data/blob/main/README.md), blob 8b27188f09849c5d048b0c57b09487e39484bbdf: CC BY 4.0.
- Producer [LICENSE.md](https://github.com/sportsdataverse/hoopR-nba-stats-data/blob/eea79612588bf429da1935b281c4ca9048904ba8/LICENSE.md), blob 949ee4953b2622487b828ad2637c80c0c756822a: explicitly includes data, code and documentation, permits adaptation.
- Pinned producer [team_game_logs documentation](https://github.com/sportsdataverse/hoopR-nba-stats-data/blob/eea79612588bf429da1935b281c4ca9048904ba8/docs/datasets/team_game_logs.md), blob 32db5782f024088ebdb6d79399370174a152deee: direct NBA Stats LeagueGameLog team rows, season-end filenames, date, identity, shooting, rebounds, turnovers and minutes.
- [CC BY 4.0 legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en), sections 1, 2, 4 and 5: grants reproduction/adaptation and applicable database rights only within rights held by the licensor; no upstream warranty.
- [NBA Terms of Use](https://www.nba.com/termsofuse), sections 1 and 9, verified against [NBA-hosted full text](https://api-hub.nba.com/termsofuse): private noncommercial statistical use is expressly permitted with attribution; restrictions apply to gambling, commercial services, live/archived play-by-play products, and comprehensive regularly updated statistical database products absent express prior consent. No standalone prohibition on conventional private statistical regression/model fitting was identified in the retrieved terms. This is a reading of public terms, not a grant by NBA or a legal opinion.

**Scope interpretation:** a one-time, genuinely separate offline basketball-science experiment using only a fixed closed-season set of basic team factual fields, with private aggregate outcomes and no wagering/live/production association, has a substantial affirmative basis in the published terms. The mere use of historical statistical regression is not the same as operating a continuously refreshed service. Do not extrapolate this finding to the existing integrated NBA-Adaptive-Intelligence service, live research, market modules, or other releases. A separate source-specific upstream ML confirmation has not been obtained; the strict existing approval registry is not changed.

## Exact candidate manifest

Five assets previously pinned under the narrower score-only experiment; these hashes are inherited from the existing manifest, not newly computed from downloads. See config/no_key_historical.json and reports/quantitative/sdv_schema_v1866.json.

| Season | Exact URL | Bytes | SHA-256 |
|---|---|---:|---|
| 2021-22 | [team_game_logs_2022.parquet](https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_team_game_logs/team_game_logs_2022.parquet) | 79915 | `b226d146f17b0b416907d6b2157034629018dd0a47a145c5e6d5fb08eef4ef88` |
| 2022-23 | [team_game_logs_2023.parquet](https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_team_game_logs/team_game_logs_2023.parquet) | 79947 | `0391c38279a04c669b737bb3161657d71c8b9b807e2807d15125c8035514c243` |
| 2023-24 | [team_game_logs_2024.parquet](https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_team_game_logs/team_game_logs_2024.parquet) | 79822 | `6186d0357c9a1d4d4214c19da5937faa00c31c68a420664d6865e264473617a3` |
| 2024-25 | [team_game_logs_2025.parquet](https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_team_game_logs/team_game_logs_2025.parquet) | 80028 | `672039cf8b102c5cefb39ba1892fa2a46ca4971950f393125f5d92faa21f8acb` |
| 2025-26 | [team_game_logs_2026.parquet](https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_team_game_logs/team_game_logs_2026.parquet) | 79995 | `5dd9dfe8a285b89e8e054df53e77af20e4361993ad0b79fd73cf70f12773988a` |

## Proposed isolated use boundary

- One-time acquisition of those exact bytes, only by ordinary public download; abort on hash drift; no access circumvention, automatic refresh or additional season.
- Separate private local workspace, not the live/research-market system. No live API, wagering, market data, production endpoint, cross-import of fitted model/parameters or operational forecasts.
- Only regular season team identity/date/venue and required box-count facts: pts, fga, fgm, fg3a, fg3m, fta, ftm, oreb, dreb, tov, min. Exclude unrelated fields and all player, tracking and play-by-play content.
- Use temporary local storage while checking the five exact assets and 60 fixed official game references; no raw rows, PDFs, feature matrices or canonical data in Git, cloud artifacts or public output; remove temporary working inputs at conclusion.
- Fit offline fixed Pace/PPP and opponent-adjusted research baselines only after full statistical quality and 60-game acceptance. Retain private aggregate errors and audit counts/digests; no deployed coefficients or outputs connected to market/production. Attribute NBA.com via SportsDataverse / hoopR, CC BY 4.0, and note transformations.
- Formal 60-game acceptance and training are not done. No rights implied by schema checks or sample agreement.

## Remaining approval steps (not circular)

There are two different decisions: (A) raw-asset scope for a genuinely separate offline research environment, and (B) admission of exact canonical game/reference digests after quality reconciliation. The V1.8.6.7 runner enforces B. Its registry must not be populated with guessed digests before A is settled. This memo records the evidence for A, but does not mark advanced assets approved or silently change the registry's explicit ML-scope prerequisite.

If the stricter requirement for an affirmative source-specific ML statement is retained, one targeted clarification to the data publisher is sufficient to determine whether their grant covers these exact files and whether upstream permission is needed; if the publisher cannot answer for the NBA, seek the relevant upstream clarification. No repeated metadata audit is necessary. No inquiry was sent by this review.

Suggested attribution: NBA.com statistics via SportsDataverse / hoopR NBA Stats team game logs, CC BY 4.0 (publisher notice); fixed 2021–22 to 2025–26 extracts; derived approximate possessions and points per possession; no NBA endorsement.

No production rule changes. No permission to acquire new assets, perform actual model training, or use data for market activities is inferred from this memo.
