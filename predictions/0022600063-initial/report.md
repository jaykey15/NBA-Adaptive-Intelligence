# prediction · 0022600063-initial

SAS @ POR | 主队胜率 0.32 | 主队 112，客队 118 | 主队分差 -6 | 总分 230

## 1. 核实赛前基础信息

At 2026-11-26T01:03:23Z, NBA official page still showed SAS@POR scheduled for 2026-11-26T03:00:00Z at Moda Center; no eligible freeze or pending import existed before the CAS claim.

## 2. 比较球队基础实力

PACKET 480c926e119a35e5e6fc65c1ceec9ddf2a09521e045db364dd42e1fef9a3d0d0 (populated_bounded_research_snapshot) and BRIEF were fully read. Season net ratings and rolling windows support a baseline home-minus-away margin of -6; the estimate is bounded and not independently calibrated.

## 3. 实际阵容和球员表现分析

Official 7:45 PM ET report lists Wembanyama and Fox questionable; Harper and Harris out; Portland lists Morant and Sharpe out. Starters and 240-minute allocations were not confirmed, so projections use wide ranges and conditional role paths.

## 4. 双方战术克制分析

SAS owns the stronger season and recent net rating, with a major rim-finishing advantage in the packet. POR's free-throw pressure and home context provide resistance, while Wembanyama/Fox status determines the exact pick-and-roll and rim-protection structure.

## 5. 赛程、体能及外部变量

Both teams have a two-day-or-greater date gap proxy and are not identified as back-to-back in the packet; travel and exact workload remain incompletely measured.

## 6. 反向压力测试

A-F scenarios and the original six pressure tests are retained; unvalidated conditional probabilities remain null.

## 7. 建立预测结果

Projected POR 112-118 SAS, home margin -6, total 230. Probability uses a declared logistic mapping scale 8.0 on the same margin; this mapping is a transparent research heuristic, not fitted calibration.

## 8. 四节走势推演

Q1 verify starters and initial role allocation; Q2 monitor bench creation; Q3 test adjustment and shot-zone response; Q4 evaluate late-game turnover, rebounding and foul path.

## 9. 赛前反方审查

If Wembanyama and Fox are both unavailable or limited, the -6 away baseline can materially overstate SAS; POR can narrow the gap through free throws, offensive rebounding and forcing secondary creators.

## 10. 最终报告格式

Low-confidence production estimate only. A verified important availability/starting-lineup change before tip requires a distinct pretip version; no post-tip backfill. No paid API was used.

## 11. 强弱差距与大胜路径（Blowout Analysis）

优势方：SAS

### 优势扩大
Favorite maintains expected available creators, wins turnover/rebound margin and converts normal-quality shots.；Possession and efficiency advantages compound into double-digit separation.。观测：margin reaches 10 and 20；eFG differential；turnover and offensive rebound rates。来源：PACKET,BRIEF,INJ

### 正常比赛
Availability and shooting remain near the cutoff assumptions.；Season efficiency baseline produces the central estimate.。观测：final margin near projected margin；estimated possessions；team eFG。来源：PACKET,BRIEF

### 优势缩小/冷门
Questionable players are limited/out or underdog wins perimeter and extra-possession variance.；Creation loss and variance erase the baseline gap.。观测：final active list and minutes；underdog three-point rate；turnover and rebound differential。来源：INJ,PACKET,BRIEF

分差概率状态：insufficient_history；分节状态：insufficient_history；历史场数：0

主队/客队净胜≥10/20分：away_ge10=未知；away_ge20=未知；home_ge10=未知；home_ge20=未知

Q1 单节=未知；累计=未知

Q2 单节=未知；累计=未知

Q3 单节=未知；累计=未知

Q4 单节=未知；累计=未知

home minus away; final includes OT; quarters regulation only; p10/p50/p90; first eligible production freeze; research only

## 12. 赛前采访及球队动态

### SAS

检索覆盖：official_team=found（Official game/team page and current NBA injury report checked.）；league_media=found（NBA official game page and 7:45 PM ET injury report checked.）；beat_reporting=found（Attributed preview/report located and read.）；player_media=searched_no_relevant（No accessible same-day player interview with verifiable content was located before cutoff.）

时段核验：previous_game_postgame=searched_no_relevant（Search completed; no accessible previous-game postgame coach/player item used.）；practice_shootaround=searched_no_relevant（No accessible team-specific practice/shootaround item with verifiable content used.）；current_pregame=found（Current 7:45 PM ET official injury designations checked; starters not yet confirmed.）；latest_team_news=found（Official/attributed game preview checked.）

SAS has unresolved Wembanyama/Fox availability; coach context supports adaptability only as a hypothesis.

SAS_INJURY｜NBA injury report｜availability｜Wembanyama and Fox are questionable; Harper, Harris and Quaintance are out.；解读：Final star availability and role structure remain unresolved.；用途：verified_fact；待核验：Final status, starters and actual minutes.；来源：INJ

SAS_COACH_CONTEXT｜Mitch Johnson｜rotation｜Johnson said prior experience without Wembanyama and time together help chemistry, while style can look different with major pieces out.；解读：Supports a conditional replacement framework, not confirmed identical execution or a quantitative adjustment.；用途：conditional_hypothesis；待核验：Actual initiation, frontcourt minutes, pace and rim protection if stars sit.；来源：NBA_PREVIEW,REUTERS_PREVIEW

### POR

检索覆盖：official_team=found（Official game/team page and current NBA injury report checked.）；league_media=found（NBA official game page and 7:45 PM ET injury report checked.）；beat_reporting=found（Attributed preview/report located and read.）；player_media=searched_no_relevant（No accessible same-day player interview with verifiable content was located before cutoff.）

时段核验：previous_game_postgame=searched_no_relevant（Search completed; no accessible previous-game postgame coach/player item used.）；practice_shootaround=searched_no_relevant（No accessible team-specific practice/shootaround item with verifiable content used.）；current_pregame=found（Current 7:45 PM ET official injury designations checked; starters not yet confirmed.）；latest_team_news=found（Official/attributed game preview checked.）

POR's major guard/wing absences are confirmed; no accessible same-day player interview was used.

POR_INJURY｜NBA injury report｜availability｜Morant, Sharpe, Krejci and Youngblood are out.；解读：Confirmed absences narrow perimeter creation and require role redistribution.；用途：verified_fact；待核验：Final starters, Avdija/Lillard/Clingan minutes and initiation.；来源：INJ

Current official availability changes conditional rotation paths; attributed statements are treated as context or hypotheses and receive no automatic point adjustment.

## 13. 数据使用审计

four_factors｜used｜16项核对值；Copied verbatim from BRIEF and used as bounded evidence for four_factors; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.

injury_history｜unavailable｜0项核对值；No immutable anchor was available for this module; current status was checked separately where applicable.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.

lineups_pairs｜used｜20项核对值；Copied verbatim from BRIEF and used as bounded evidence for lineups_pairs; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.

players｜used｜8项核对值；Copied verbatim from BRIEF and used as bounded evidence for players; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.

playtypes｜used｜12项核对值；Copied verbatim from BRIEF and used as bounded evidence for playtypes; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.

recent_form｜used｜12项核对值；Copied verbatim from BRIEF and used as bounded evidence for recent_form; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.

shot_zones｜used｜16项核对值；Copied verbatim from BRIEF and used as bounded evidence for shot_zones; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.

strength｜used｜10项核对值；Copied verbatim from BRIEF and used as bounded evidence for strength; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.

venue_rest｜used｜14项核对值；Copied verbatim from BRIEF and used as bounded evidence for venue_rest; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.

伤病核验：verified；NBA 7:45 PM ET injury report read at actual cutoff; starters remained unconfirmed.

综合：All nine BRIEF modules were copied verbatim where populated; current injury evidence was separately checked. No stale-source refresh was needed.；反方：Player playtype rows are not team PPP, lineup contrasts are observational, injury designations are not starter confirmations, and net-rating gaps are not causal weights.

## 14. 证据—判断追踪

分差账本（主队减客队）：quantified；基础方法：Rounded BRIEF season net-rating home-minus-away gap; no unvalidated injury points added.；No independently quantified current-availability delta was available, so baseline equals final; uncertainty is represented in wide intervals and low confidence.

基础分差 -6 → 最终 -6

EV_FOUR_FACTORS｜Immutable four_factors anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/windows/season/efg_pct,/away/windows/season/fta_rate,/away/windows/season/opp_efg_pct,/away/windows/season/opp_fta_rate,/away/windows/season/opp_orb_pct,/away/windows/season/opp_tov_per_est_possession,/away/windows/season/orb_pct,/away/windows/season/tov_per_est_possession,/home/windows/season/efg_pct,/home/windows/season/fta_rate,/home/windows/season/opp_efg_pct,/home/windows/season/opp_fta_rate,/home/windows/season/opp_orb_pct,/home/windows/season/opp_tov_per_est_possession,/home/windows/season/orb_pct,/home/windows/season/tov_per_est_possession；采访：；解释：Evidence informs four_factors context without being treated as an independent additive weight.；影响：margin/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.

EV_INJURY_HISTORY｜No injury_history anchor was available.；依据：PACKET,BRIEF；数据库字段：；采访：；解释：Missing evidence increases uncertainty and is not filled with zero.；影响：data_quality/uncertain；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.

EV_LINEUPS_PAIRS｜Immutable lineups_pairs anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/player_pair_evidence/pairs/0/cells/a_only/poss,/away/player_pair_evidence/pairs/0/cells/b_only/poss,/away/player_pair_evidence/pairs/0/cells/both/poss,/away/player_pair_evidence/pairs/0/cells/neither/poss,/away/player_pair_evidence/pairs/0/player_ids/0,/away/player_pair_evidence/pairs/0/player_ids/1,/away/player_pair_evidence/pairs/0/raw_interaction_contrast,/away/top_five_player_lineups_by_reported_poss/0/group_name,/away/top_five_player_lineups_by_reported_poss/0/net_rating,/away/top_five_player_lineups_by_reported_poss/0/poss,/home/player_pair_evidence/pairs/0/cells/a_only/poss,/home/player_pair_evidence/pairs/0/cells/b_only/poss,/home/player_pair_evidence/pairs/0/cells/both/poss,/home/player_pair_evidence/pairs/0/cells/neither/poss,/home/player_pair_evidence/pairs/0/player_ids/0,/home/player_pair_evidence/pairs/0/player_ids/1,/home/player_pair_evidence/pairs/0/raw_interaction_contrast,/home/top_five_player_lineups_by_reported_poss/0/group_name,/home/top_five_player_lineups_by_reported_poss/0/net_rating,/home/top_five_player_lineups_by_reported_poss/0/poss；采访：；解释：Evidence informs lineups_pairs context without being treated as an independent additive weight.；影响：rotation/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.

EV_PLAYERS｜Immutable players anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/players_from_logs/0/last5/games,/away/players_from_logs/0/last5/min,/away/players_from_logs/0/last5/pts,/away/players_from_logs/0/player_name,/home/players_from_logs/0/last5/games,/home/players_from_logs/0/last5/min,/home/players_from_logs/0/last5/pts,/home/players_from_logs/0/player_name；采访：；解释：Evidence informs players context without being treated as an independent additive weight.；影响：rotation/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.

EV_PLAYTYPES｜Immutable playtypes anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/player_name,/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/poss,/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/ppp,/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/player_name,/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/poss,/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/ppp,/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/player_name,/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/poss,/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/ppp,/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/player_name,/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/poss,/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/ppp；采访：；解释：Evidence informs playtypes context without being treated as an independent additive weight.；影响：tactics/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.

EV_RECENT_FORM｜Immutable recent_form anchors were read at cutoff.；依据：PACKET,BRIEF,NBA；数据库字段：/away/windows/last10/games,/away/windows/last10/net_rating_est,/away/windows/last15/games,/away/windows/last15/net_rating_est,/away/windows/last5/games,/away/windows/last5/net_rating_est,/home/windows/last10/games,/home/windows/last10/net_rating_est,/home/windows/last15/games,/home/windows/last15/net_rating_est,/home/windows/last5/games,/home/windows/last5/net_rating_est；采访：；解释：Evidence informs recent_form context without being treated as an independent additive weight.；影响：margin/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.

EV_SHOT_ZONES｜Immutable shot_zones anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/shot_zone_profile/data/defense/coverage_ratio,/away/shot_zone_profile/data/defense/zones/noncorner_three/fg_pct,/away/shot_zone_profile/data/defense/zones/noncorner_three/fga,/away/shot_zone_profile/data/defense/zones/noncorner_three/frequency,/away/shot_zone_profile/data/offense/coverage_ratio,/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/fg_pct,/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/fga,/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/frequency,/home/shot_zone_profile/data/defense/coverage_ratio,/home/shot_zone_profile/data/defense/zones/noncorner_three/fg_pct,/home/shot_zone_profile/data/defense/zones/noncorner_three/fga,/home/shot_zone_profile/data/defense/zones/noncorner_three/frequency,/home/shot_zone_profile/data/offense/coverage_ratio,/home/shot_zone_profile/data/offense/zones/noncorner_three/fg_pct,/home/shot_zone_profile/data/offense/zones/noncorner_three/fga,/home/shot_zone_profile/data/offense/zones/noncorner_three/frequency；采访：；解释：Evidence informs shot_zones context without being treated as an independent additive weight.；影响：tactics/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.

EV_STRENGTH｜Immutable strength anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/official_season_advanced/def_rating,/away/official_season_advanced/gp,/away/official_season_advanced/net_rating,/away/official_season_advanced/off_rating,/away/official_season_advanced/pace,/home/official_season_advanced/def_rating,/home/official_season_advanced/gp,/home/official_season_advanced/net_rating,/home/official_season_advanced/off_rating,/home/official_season_advanced/pace；采访：；解释：Evidence informs strength context without being treated as an independent additive weight.；影响：margin/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.

EV_VENUE_REST｜Immutable venue_rest anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/schedule_features/current_streak,/away/schedule_features/last_game_date,/away/windows/away/games,/away/windows/away/net_rating_est,/away/windows/away/wins,/fixture_context/POR/log_based/b2b_date_proxy,/fixture_context/POR/log_based/date_gap_to_fixture,/fixture_context/SAS/log_based/b2b_date_proxy,/fixture_context/SAS/log_based/date_gap_to_fixture,/home/schedule_features/current_streak,/home/schedule_features/last_game_date,/home/windows/home/games,/home/windows/home/net_rating_est,/home/windows/home/wins；采访：；解释：Evidence informs venue_rest context without being treated as an independent additive weight.；影响：margin/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.

EV_INJURY_CURRENT｜Official 7:45 PM ET report lists Wembanyama and Fox questionable; Harper and Harris out; Portland lists Morant and Sharpe out.；依据：INJ,PACKET,NBA_PREVIEW,REUTERS_PREVIEW；数据库字段：/away/players_from_logs/0/last5/games；采访：SAS_INJURY,SAS_COACH_CONTEXT,POR_INJURY；解释：Official designations materially affect conditional rotations, but no separate point adjustment is made without an independently quantified effect.；影响：rotation/changes_rotation；限制：Questionable is not confirmed active/inactive and starters were not yet official.；赛后检验：Recheck final status and starters before tip; compare actual minutes and role allocation.

## 15. 球员战术角色变化

Fourteen required roles were checked. Direct tracking/tagged-video confirmation was unavailable; injury-driven changes remain conditional and are not converted to margin points.

### POR｜POR: current role allocation remains conditional on official availability and is not assigned an unvalidated point value.

POR_ROLE_1｜primary_initiator｜expected_change｜Deni Avdija, Donovan Clingan → Deni Avdija, Donovan Clingan；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：official_assignment；机制：Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

POR_ROLE_2｜secondary_initiator｜expected_change｜Deni Avdija, Donovan Clingan → Deni Avdija, Donovan Clingan；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：official_assignment；机制：Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

POR_ROLE_3｜pick_roll_handler｜expected_change｜Deni Avdija, Donovan Clingan → Deni Avdija, Donovan Clingan；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：official_assignment；机制：Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

POR_ROLE_4｜primary_finisher｜expected_change｜Deni Avdija, Donovan Clingan → Deni Avdija, Donovan Clingan；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：official_assignment；机制：Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

POR_ROLE_5｜off_ball｜unknown｜Deni Avdija, Donovan Clingan → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

POR_ROLE_6｜defensive_assignment｜unknown｜Deni Avdija, Donovan Clingan → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

POR_ROLE_7｜development_priority｜unknown｜Deni Avdija, Donovan Clingan → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

### SAS｜SAS: current role allocation remains conditional on official availability and is not assigned an unvalidated point value.

SAS_ROLE_1｜primary_initiator｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

SAS_ROLE_2｜secondary_initiator｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

SAS_ROLE_3｜pick_roll_handler｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

SAS_ROLE_4｜primary_finisher｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

SAS_ROLE_5｜off_ball｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

SAS_ROLE_6｜defensive_assignment｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ

SAS_ROLE_7｜development_priority｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ


## 结构化明细

```json
{
  "analysis_markdown": "SAS @ POR | 主队胜率 0.32 | 主队 112，客队 118 | 主队分差 -6 | 总分 230\n\n## 1. 核实赛前基础信息\n\nAt 2026-11-26T01:03:23Z, NBA official page still showed SAS@POR scheduled for 2026-11-26T03:00:00Z at Moda Center; no eligible freeze or pending import existed before the CAS claim.\n\n## 2. 比较球队基础实力\n\nPACKET 480c926e119a35e5e6fc65c1ceec9ddf2a09521e045db364dd42e1fef9a3d0d0 (populated_bounded_research_snapshot) and BRIEF were fully read. Season net ratings and rolling windows support a baseline home-minus-away margin of -6; the estimate is bounded and not independently calibrated.\n\n## 3. 实际阵容和球员表现分析\n\nOfficial 7:45 PM ET report lists Wembanyama and Fox questionable; Harper and Harris out; Portland lists Morant and Sharpe out. Starters and 240-minute allocations were not confirmed, so projections use wide ranges and conditional role paths.\n\n## 4. 双方战术克制分析\n\nSAS owns the stronger season and recent net rating, with a major rim-finishing advantage in the packet. POR's free-throw pressure and home context provide resistance, while Wembanyama/Fox status determines the exact pick-and-roll and rim-protection structure.\n\n## 5. 赛程、体能及外部变量\n\nBoth teams have a two-day-or-greater date gap proxy and are not identified as back-to-back in the packet; travel and exact workload remain incompletely measured.\n\n## 6. 反向压力测试\n\nA-F scenarios and the original six pressure tests are retained; unvalidated conditional probabilities remain null.\n\n## 7. 建立预测结果\n\nProjected POR 112-118 SAS, home margin -6, total 230. Probability uses a declared logistic mapping scale 8.0 on the same margin; this mapping is a transparent research heuristic, not fitted calibration.\n\n## 8. 四节走势推演\n\nQ1 verify starters and initial role allocation; Q2 monitor bench creation; Q3 test adjustment and shot-zone response; Q4 evaluate late-game turnover, rebounding and foul path.\n\n## 9. 赛前反方审查\n\nIf Wembanyama and Fox are both unavailable or limited, the -6 away baseline can materially overstate SAS; POR can narrow the gap through free throws, offensive rebounding and forcing secondary creators.\n\n## 10. 最终报告格式\n\nLow-confidence production estimate only. A verified important availability/starting-lineup change before tip requires a distinct pretip version; no post-tip backfill. No paid API was used.\n\n## 11. 强弱差距与大胜路径（Blowout Analysis）\n\n优势方：SAS\n\n### 优势扩大\nFavorite maintains expected available creators, wins turnover/rebound margin and converts normal-quality shots.；Possession and efficiency advantages compound into double-digit separation.。观测：margin reaches 10 and 20；eFG differential；turnover and offensive rebound rates。来源：PACKET,BRIEF,INJ\n\n### 正常比赛\nAvailability and shooting remain near the cutoff assumptions.；Season efficiency baseline produces the central estimate.。观测：final margin near projected margin；estimated possessions；team eFG。来源：PACKET,BRIEF\n\n### 优势缩小/冷门\nQuestionable players are limited/out or underdog wins perimeter and extra-possession variance.；Creation loss and variance erase the baseline gap.。观测：final active list and minutes；underdog three-point rate；turnover and rebound differential。来源：INJ,PACKET,BRIEF\n\n分差概率状态：insufficient_history；分节状态：insufficient_history；历史场数：0\n\n主队/客队净胜≥10/20分：away_ge10=未知；away_ge20=未知；home_ge10=未知；home_ge20=未知\n\nQ1 单节=未知；累计=未知\n\nQ2 单节=未知；累计=未知\n\nQ3 单节=未知；累计=未知\n\nQ4 单节=未知；累计=未知\n\nhome minus away; final includes OT; quarters regulation only; p10/p50/p90; first eligible production freeze; research only\n\n## 12. 赛前采访及球队动态\n\n### SAS\n\n检索覆盖：official_team=found（Official game/team page and current NBA injury report checked.）；league_media=found（NBA official game page and 7:45 PM ET injury report checked.）；beat_reporting=found（Attributed preview/report located and read.）；player_media=searched_no_relevant（No accessible same-day player interview with verifiable content was located before cutoff.）\n\n时段核验：previous_game_postgame=searched_no_relevant（Search completed; no accessible previous-game postgame coach/player item used.）；practice_shootaround=searched_no_relevant（No accessible team-specific practice/shootaround item with verifiable content used.）；current_pregame=found（Current 7:45 PM ET official injury designations checked; starters not yet confirmed.）；latest_team_news=found（Official/attributed game preview checked.）\n\nSAS has unresolved Wembanyama/Fox availability; coach context supports adaptability only as a hypothesis.\n\nSAS_INJURY｜NBA injury report｜availability｜Wembanyama and Fox are questionable; Harper, Harris and Quaintance are out.；解读：Final star availability and role structure remain unresolved.；用途：verified_fact；待核验：Final status, starters and actual minutes.；来源：INJ\n\nSAS_COACH_CONTEXT｜Mitch Johnson｜rotation｜Johnson said prior experience without Wembanyama and time together help chemistry, while style can look different with major pieces out.；解读：Supports a conditional replacement framework, not confirmed identical execution or a quantitative adjustment.；用途：conditional_hypothesis；待核验：Actual initiation, frontcourt minutes, pace and rim protection if stars sit.；来源：NBA_PREVIEW,REUTERS_PREVIEW\n\n### POR\n\n检索覆盖：official_team=found（Official game/team page and current NBA injury report checked.）；league_media=found（NBA official game page and 7:45 PM ET injury report checked.）；beat_reporting=found（Attributed preview/report located and read.）；player_media=searched_no_relevant（No accessible same-day player interview with verifiable content was located before cutoff.）\n\n时段核验：previous_game_postgame=searched_no_relevant（Search completed; no accessible previous-game postgame coach/player item used.）；practice_shootaround=searched_no_relevant（No accessible team-specific practice/shootaround item with verifiable content used.）；current_pregame=found（Current 7:45 PM ET official injury designations checked; starters not yet confirmed.）；latest_team_news=found（Official/attributed game preview checked.）\n\nPOR's major guard/wing absences are confirmed; no accessible same-day player interview was used.\n\nPOR_INJURY｜NBA injury report｜availability｜Morant, Sharpe, Krejci and Youngblood are out.；解读：Confirmed absences narrow perimeter creation and require role redistribution.；用途：verified_fact；待核验：Final starters, Avdija/Lillard/Clingan minutes and initiation.；来源：INJ\n\nCurrent official availability changes conditional rotation paths; attributed statements are treated as context or hypotheses and receive no automatic point adjustment.\n\n## 13. 数据使用审计\n\nfour_factors｜used｜16项核对值；Copied verbatim from BRIEF and used as bounded evidence for four_factors; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.\n\ninjury_history｜unavailable｜0项核对值；No immutable anchor was available for this module; current status was checked separately where applicable.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.\n\nlineups_pairs｜used｜20项核对值；Copied verbatim from BRIEF and used as bounded evidence for lineups_pairs; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.\n\nplayers｜used｜8项核对值；Copied verbatim from BRIEF and used as bounded evidence for players; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.\n\nplaytypes｜used｜12项核对值；Copied verbatim from BRIEF and used as bounded evidence for playtypes; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.\n\nrecent_form｜used｜12项核对值；Copied verbatim from BRIEF and used as bounded evidence for recent_form; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.\n\nshot_zones｜used｜16项核对值；Copied verbatim from BRIEF and used as bounded evidence for shot_zones; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.\n\nstrength｜used｜10项核对值；Copied verbatim from BRIEF and used as bounded evidence for strength; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.\n\nvenue_rest｜used｜14项核对值；Copied verbatim from BRIEF and used as bounded evidence for venue_rest; differences are not additive weights.；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.\n\n伤病核验：verified；NBA 7:45 PM ET injury report read at actual cutoff; starters remained unconfirmed.\n\n综合：All nine BRIEF modules were copied verbatim where populated; current injury evidence was separately checked. No stale-source refresh was needed.；反方：Player playtype rows are not team PPP, lineup contrasts are observational, injury designations are not starter confirmations, and net-rating gaps are not causal weights.\n\n## 14. 证据—判断追踪\n\n分差账本（主队减客队）：quantified；基础方法：Rounded BRIEF season net-rating home-minus-away gap; no unvalidated injury points added.；No independently quantified current-availability delta was available, so baseline equals final; uncertainty is represented in wide intervals and low confidence.\n\n基础分差 -6 → 最终 -6\n\nEV_FOUR_FACTORS｜Immutable four_factors anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/windows/season/efg_pct,/away/windows/season/fta_rate,/away/windows/season/opp_efg_pct,/away/windows/season/opp_fta_rate,/away/windows/season/opp_orb_pct,/away/windows/season/opp_tov_per_est_possession,/away/windows/season/orb_pct,/away/windows/season/tov_per_est_possession,/home/windows/season/efg_pct,/home/windows/season/fta_rate,/home/windows/season/opp_efg_pct,/home/windows/season/opp_fta_rate,/home/windows/season/opp_orb_pct,/home/windows/season/opp_tov_per_est_possession,/home/windows/season/orb_pct,/home/windows/season/tov_per_est_possession；采访：；解释：Evidence informs four_factors context without being treated as an independent additive weight.；影响：margin/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.\n\nEV_INJURY_HISTORY｜No injury_history anchor was available.；依据：PACKET,BRIEF；数据库字段：；采访：；解释：Missing evidence increases uncertainty and is not filled with zero.；影响：data_quality/uncertain；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.\n\nEV_LINEUPS_PAIRS｜Immutable lineups_pairs anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/player_pair_evidence/pairs/0/cells/a_only/poss,/away/player_pair_evidence/pairs/0/cells/b_only/poss,/away/player_pair_evidence/pairs/0/cells/both/poss,/away/player_pair_evidence/pairs/0/cells/neither/poss,/away/player_pair_evidence/pairs/0/player_ids/0,/away/player_pair_evidence/pairs/0/player_ids/1,/away/player_pair_evidence/pairs/0/raw_interaction_contrast,/away/top_five_player_lineups_by_reported_poss/0/group_name,/away/top_five_player_lineups_by_reported_poss/0/net_rating,/away/top_five_player_lineups_by_reported_poss/0/poss,/home/player_pair_evidence/pairs/0/cells/a_only/poss,/home/player_pair_evidence/pairs/0/cells/b_only/poss,/home/player_pair_evidence/pairs/0/cells/both/poss,/home/player_pair_evidence/pairs/0/cells/neither/poss,/home/player_pair_evidence/pairs/0/player_ids/0,/home/player_pair_evidence/pairs/0/player_ids/1,/home/player_pair_evidence/pairs/0/raw_interaction_contrast,/home/top_five_player_lineups_by_reported_poss/0/group_name,/home/top_five_player_lineups_by_reported_poss/0/net_rating,/home/top_five_player_lineups_by_reported_poss/0/poss；采访：；解释：Evidence informs lineups_pairs context without being treated as an independent additive weight.；影响：rotation/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.\n\nEV_PLAYERS｜Immutable players anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/players_from_logs/0/last5/games,/away/players_from_logs/0/last5/min,/away/players_from_logs/0/last5/pts,/away/players_from_logs/0/player_name,/home/players_from_logs/0/last5/games,/home/players_from_logs/0/last5/min,/home/players_from_logs/0/last5/pts,/home/players_from_logs/0/player_name；采访：；解释：Evidence informs players context without being treated as an independent additive weight.；影响：rotation/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.\n\nEV_PLAYTYPES｜Immutable playtypes anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/player_name,/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/poss,/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/ppp,/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/player_name,/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/poss,/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/ppp,/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/player_name,/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/poss,/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/ppp,/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/player_name,/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/poss,/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/ppp；采访：；解释：Evidence informs playtypes context without being treated as an independent additive weight.；影响：tactics/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.\n\nEV_RECENT_FORM｜Immutable recent_form anchors were read at cutoff.；依据：PACKET,BRIEF,NBA；数据库字段：/away/windows/last10/games,/away/windows/last10/net_rating_est,/away/windows/last15/games,/away/windows/last15/net_rating_est,/away/windows/last5/games,/away/windows/last5/net_rating_est,/home/windows/last10/games,/home/windows/last10/net_rating_est,/home/windows/last15/games,/home/windows/last15/net_rating_est,/home/windows/last5/games,/home/windows/last5/net_rating_est；采访：；解释：Evidence informs recent_form context without being treated as an independent additive weight.；影响：margin/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.\n\nEV_SHOT_ZONES｜Immutable shot_zones anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/shot_zone_profile/data/defense/coverage_ratio,/away/shot_zone_profile/data/defense/zones/noncorner_three/fg_pct,/away/shot_zone_profile/data/defense/zones/noncorner_three/fga,/away/shot_zone_profile/data/defense/zones/noncorner_three/frequency,/away/shot_zone_profile/data/offense/coverage_ratio,/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/fg_pct,/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/fga,/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/frequency,/home/shot_zone_profile/data/defense/coverage_ratio,/home/shot_zone_profile/data/defense/zones/noncorner_three/fg_pct,/home/shot_zone_profile/data/defense/zones/noncorner_three/fga,/home/shot_zone_profile/data/defense/zones/noncorner_three/frequency,/home/shot_zone_profile/data/offense/coverage_ratio,/home/shot_zone_profile/data/offense/zones/noncorner_three/fg_pct,/home/shot_zone_profile/data/offense/zones/noncorner_three/fga,/home/shot_zone_profile/data/offense/zones/noncorner_three/frequency；采访：；解释：Evidence informs shot_zones context without being treated as an independent additive weight.；影响：tactics/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.\n\nEV_STRENGTH｜Immutable strength anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/official_season_advanced/def_rating,/away/official_season_advanced/gp,/away/official_season_advanced/net_rating,/away/official_season_advanced/off_rating,/away/official_season_advanced/pace,/home/official_season_advanced/def_rating,/home/official_season_advanced/gp,/home/official_season_advanced/net_rating,/home/official_season_advanced/off_rating,/home/official_season_advanced/pace；采访：；解释：Evidence informs strength context without being treated as an independent additive weight.；影响：margin/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.\n\nEV_VENUE_REST｜Immutable venue_rest anchors were read at cutoff.；依据：PACKET,BRIEF；数据库字段：/away/schedule_features/current_streak,/away/schedule_features/last_game_date,/away/windows/away/games,/away/windows/away/net_rating_est,/away/windows/away/wins,/fixture_context/POR/log_based/b2b_date_proxy,/fixture_context/POR/log_based/date_gap_to_fixture,/fixture_context/SAS/log_based/b2b_date_proxy,/fixture_context/SAS/log_based/date_gap_to_fixture,/home/schedule_features/current_streak,/home/schedule_features/last_game_date,/home/windows/home/games,/home/windows/home/net_rating_est,/home/windows/home/wins；采访：；解释：Evidence informs venue_rest context without being treated as an independent additive weight.；影响：margin/supports_away；限制：Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.；赛后检验：Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism.\n\nEV_INJURY_CURRENT｜Official 7:45 PM ET report lists Wembanyama and Fox questionable; Harper and Harris out; Portland lists Morant and Sharpe out.；依据：INJ,PACKET,NBA_PREVIEW,REUTERS_PREVIEW；数据库字段：/away/players_from_logs/0/last5/games；采访：SAS_INJURY,SAS_COACH_CONTEXT,POR_INJURY；解释：Official designations materially affect conditional rotations, but no separate point adjustment is made without an independently quantified effect.；影响：rotation/changes_rotation；限制：Questionable is not confirmed active/inactive and starters were not yet official.；赛后检验：Recheck final status and starters before tip; compare actual minutes and role allocation.\n\n## 15. 球员战术角色变化\n\nFourteen required roles were checked. Direct tracking/tagged-video confirmation was unavailable; injury-driven changes remain conditional and are not converted to margin points.\n\n### POR｜POR: current role allocation remains conditional on official availability and is not assigned an unvalidated point value.\n\nPOR_ROLE_1｜primary_initiator｜expected_change｜Deni Avdija, Donovan Clingan → Deni Avdija, Donovan Clingan；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：official_assignment；机制：Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nPOR_ROLE_2｜secondary_initiator｜expected_change｜Deni Avdija, Donovan Clingan → Deni Avdija, Donovan Clingan；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：official_assignment；机制：Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nPOR_ROLE_3｜pick_roll_handler｜expected_change｜Deni Avdija, Donovan Clingan → Deni Avdija, Donovan Clingan；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：official_assignment；机制：Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nPOR_ROLE_4｜primary_finisher｜expected_change｜Deni Avdija, Donovan Clingan → Deni Avdija, Donovan Clingan；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：official_assignment；机制：Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nPOR_ROLE_5｜off_ball｜unknown｜Deni Avdija, Donovan Clingan → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nPOR_ROLE_6｜defensive_assignment｜unknown｜Deni Avdija, Donovan Clingan → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nPOR_ROLE_7｜development_priority｜unknown｜Deni Avdija, Donovan Clingan → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\n### SAS｜SAS: current role allocation remains conditional on official availability and is not assigned an unvalidated point value.\n\nSAS_ROLE_1｜primary_initiator｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nSAS_ROLE_2｜secondary_initiator｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nSAS_ROLE_3｜pick_roll_handler｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nSAS_ROLE_4｜primary_finisher｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nSAS_ROLE_5｜off_ball｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nSAS_ROLE_6｜defensive_assignment｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ\n\nSAS_ROLE_7｜development_priority｜unknown｜Victor Wembanyama, De'Aaron Fox → 未知；基线：2026-27 season through immutable PACKET cutoff / PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.；依据：insufficient；机制：Direct role evidence was not available at cutoff.；对位影响：Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.；替代解释：Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.；验证：Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups.；证据：EV_INJURY_CURRENT；来源：PACKET,INJ",
  "away_team": "SAS",
  "away_win_probability": 0.68,
  "blowout_analysis": {
    "distribution": {
      "basis": "home minus away; final includes OT; quarters regulation only; p10/p50/p90; first eligible production freeze; research only",
      "margin_probabilities": {
        "away_ge10": null,
        "away_ge20": null,
        "home_ge10": null,
        "home_ge20": null
      },
      "method": "blowout-residual-v1",
      "quarter_margin_distributions": {
        "Q1": {
          "cumulative": null,
          "single": null
        },
        "Q2": {
          "cumulative": null,
          "single": null
        },
        "Q3": {
          "cumulative": null,
          "single": null
        },
        "Q4": {
          "cumulative": null,
          "single": null
        }
      },
      "quarter_status": "insufficient_history",
      "sample_games": 0,
      "status": "insufficient_history",
      "tail_status": "insufficient_history"
    },
    "favorite": "SAS",
    "scenarios": {
      "expanded": {
        "conditions": "Favorite maintains expected available creators, wins turnover/rebound margin and converts normal-quality shots.",
        "mechanism": "Possession and efficiency advantages compound into double-digit separation.",
        "observable_indicators": [
          "margin reaches 10 and 20",
          "eFG differential",
          "turnover and offensive rebound rates"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF",
          "INJ"
        ]
      },
      "normal": {
        "conditions": "Availability and shooting remain near the cutoff assumptions.",
        "mechanism": "Season efficiency baseline produces the central estimate.",
        "observable_indicators": [
          "final margin near projected margin",
          "estimated possessions",
          "team eFG"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF"
        ]
      },
      "upset": {
        "conditions": "Questionable players are limited/out or underdog wins perimeter and extra-possession variance.",
        "mechanism": "Creation loss and variance erase the baseline gap.",
        "observable_indicators": [
          "final active list and minutes",
          "underdog three-point rate",
          "turnover and rebound differential"
        ],
        "source_ids": [
          "INJ",
          "PACKET",
          "BRIEF"
        ]
      }
    }
  },
  "confidence_level": "low",
  "data_cutoff_utc": "2026-11-26T01:03:23Z",
  "data_quality": "Populated immutable packet/brief within 36h; current 7:45 PM ET injury report verified. The largest limitation is simultaneous uncertainty for SAS's two top creators/defenders and incomplete POR role confirmation.",
  "data_utilization": {
    "adversarial_check": "Player playtype rows are not team PPP, lineup contrasts are observational, injury designations are not starter confirmations, and net-rating gaps are not causal weights.",
    "current_injury_check": {
      "detail": "NBA 7:45 PM ET injury report read at actual cutoff; starters remained unconfirmed.",
      "source_ids": [
        "INJ"
      ],
      "status": "verified"
    },
    "modules": [
      {
        "interpretation": "Copied verbatim from BRIEF and used as bounded evidence for four_factors; differences are not additive weights.",
        "limitations": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "module": "four_factors",
        "status": "used",
        "values": {
          "/away/windows/season/efg_pct": 0.5340839926962873,
          "/away/windows/season/fta_rate": 0.2714546561168594,
          "/away/windows/season/opp_efg_pct": 0.5090455396132252,
          "/away/windows/season/opp_fta_rate": 0.2096069868995633,
          "/away/windows/season/opp_orb_pct": 0.24154589371980675,
          "/away/windows/season/opp_tov_per_est_possession": 0.14214836117758117,
          "/away/windows/season/orb_pct": 0.29207920792079206,
          "/away/windows/season/tov_per_est_possession": 0.12678097078000483,
          "/home/windows/season/efg_pct": 0.5538039753255655,
          "/home/windows/season/fta_rate": 0.3276216586703221,
          "/home/windows/season/opp_efg_pct": 0.5128465179175118,
          "/home/windows/season/opp_fta_rate": 0.30425963488843816,
          "/home/windows/season/opp_orb_pct": 0.2536327608982827,
          "/home/windows/season/opp_tov_per_est_possession": 0.13889209064293784,
          "/home/windows/season/orb_pct": 0.28251748251748254,
          "/home/windows/season/tov_per_est_possession": 0.15963945688005718
        }
      },
      {
        "interpretation": "No immutable anchor was available for this module; current status was checked separately where applicable.",
        "limitations": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "module": "injury_history",
        "status": "unavailable",
        "values": {}
      },
      {
        "interpretation": "Copied verbatim from BRIEF and used as bounded evidence for lineups_pairs; differences are not additive weights.",
        "limitations": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "module": "lineups_pairs",
        "status": "used",
        "values": {
          "/away/player_pair_evidence/pairs/0/cells/a_only/poss": 182,
          "/away/player_pair_evidence/pairs/0/cells/b_only/poss": 286,
          "/away/player_pair_evidence/pairs/0/cells/both/poss": 757,
          "/away/player_pair_evidence/pairs/0/cells/neither/poss": 416,
          "/away/player_pair_evidence/pairs/0/player_ids/0": "1630170",
          "/away/player_pair_evidence/pairs/0/player_ids/1": "1642264",
          "/away/player_pair_evidence/pairs/0/raw_interaction_contrast": -12.457316972987384,
          "/away/top_five_player_lineups_by_reported_poss/0/group_name": "D. Fox - D. Vassell - V. Wembanyama - S. Castle - D. Harper",
          "/away/top_five_player_lineups_by_reported_poss/0/net_rating": 35,
          "/away/top_five_player_lineups_by_reported_poss/0/poss": 267,
          "/home/player_pair_evidence/pairs/0/cells/a_only/poss": 144,
          "/home/player_pair_evidence/pairs/0/cells/b_only/poss": 195,
          "/home/player_pair_evidence/pairs/0/cells/both/poss": 779,
          "/home/player_pair_evidence/pairs/0/cells/neither/poss": 314,
          "/home/player_pair_evidence/pairs/0/player_ids/0": "1641739",
          "/home/player_pair_evidence/pairs/0/player_ids/1": "203081",
          "/home/player_pair_evidence/pairs/0/raw_interaction_contrast": -23.75035315767879,
          "/home/top_five_player_lineups_by_reported_poss/0/group_name": "D. Lillard - D. Avdija - S. Cissoko - T. Camara - D. Clingan",
          "/home/top_five_player_lineups_by_reported_poss/0/net_rating": -3.9,
          "/home/top_five_player_lineups_by_reported_poss/0/poss": 132
        }
      },
      {
        "interpretation": "Copied verbatim from BRIEF and used as bounded evidence for players; differences are not additive weights.",
        "limitations": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "module": "players",
        "status": "used",
        "values": {
          "/away/players_from_logs/0/last5/games": 5,
          "/away/players_from_logs/0/last5/min": 31.2,
          "/away/players_from_logs/0/last5/pts": 19,
          "/away/players_from_logs/0/player_name": "Dylan Harper",
          "/home/players_from_logs/0/last5/games": 5,
          "/home/players_from_logs/0/last5/min": 33.2,
          "/home/players_from_logs/0/last5/pts": 28,
          "/home/players_from_logs/0/player_name": "Deni Avdija"
        }
      },
      {
        "interpretation": "Copied verbatim from BRIEF and used as bounded evidence for playtypes; differences are not additive weights.",
        "limitations": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "module": "playtypes",
        "status": "used",
        "values": {
          "/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/player_name": "Victor Wembanyama",
          "/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/poss": 189,
          "/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/ppp": 0.635,
          "/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/player_name": "Stephon Castle",
          "/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/poss": 92,
          "/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/ppp": 1.12,
          "/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/player_name": "Donovan Clingan",
          "/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/poss": 158,
          "/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/ppp": 0.835,
          "/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/player_name": "Damian Lillard",
          "/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/poss": 108,
          "/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/ppp": 1.176
        }
      },
      {
        "interpretation": "Copied verbatim from BRIEF and used as bounded evidence for recent_form; differences are not additive weights.",
        "limitations": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "module": "recent_form",
        "status": "used",
        "values": {
          "/away/windows/last10/games": 10,
          "/away/windows/last10/net_rating_est": 15.424631018630533,
          "/away/windows/last15/games": 15,
          "/away/windows/last15/net_rating_est": 14.512537772358586,
          "/away/windows/last5/games": 5,
          "/away/windows/last5/net_rating_est": 9.509934846829347,
          "/home/windows/last10/games": 10,
          "/home/windows/last10/net_rating_est": 3.1456432840515887,
          "/home/windows/last15/games": 15,
          "/home/windows/last15/net_rating_est": 3.992303362697488,
          "/home/windows/last5/games": 5,
          "/home/windows/last5/net_rating_est": 3.35385101010101
        }
      },
      {
        "interpretation": "Copied verbatim from BRIEF and used as bounded evidence for shot_zones; differences are not additive weights.",
        "limitations": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "module": "shot_zones",
        "status": "used",
        "values": {
          "/away/shot_zone_profile/data/defense/coverage_ratio": 1,
          "/away/shot_zone_profile/data/defense/zones/noncorner_three/fg_pct": 0.36796536796536794,
          "/away/shot_zone_profile/data/defense/zones/noncorner_three/fga": 462,
          "/away/shot_zone_profile/data/defense/zones/noncorner_three/frequency": 0.28820960698689957,
          "/away/shot_zone_profile/data/offense/coverage_ratio": 1.0006086427267193,
          "/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/fg_pct": 0.702355460385439,
          "/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/fga": 467,
          "/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/frequency": 0.2840632603406326,
          "/home/shot_zone_profile/data/defense/coverage_ratio": 1,
          "/home/shot_zone_profile/data/defense/zones/noncorner_three/fg_pct": 0.3333333333333333,
          "/home/shot_zone_profile/data/defense/zones/noncorner_three/fga": 456,
          "/home/shot_zone_profile/data/defense/zones/noncorner_three/frequency": 0.30831643002028397,
          "/home/shot_zone_profile/data/offense/coverage_ratio": 0.9993145990404386,
          "/home/shot_zone_profile/data/offense/zones/noncorner_three/fg_pct": 0.35611510791366907,
          "/home/shot_zone_profile/data/offense/zones/noncorner_three/fga": 556,
          "/home/shot_zone_profile/data/offense/zones/noncorner_three/frequency": 0.3813443072702332
        }
      },
      {
        "interpretation": "Copied verbatim from BRIEF and used as bounded evidence for strength; differences are not additive weights.",
        "limitations": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "module": "strength",
        "status": "used",
        "values": {
          "/away/official_season_advanced/def_rating": 106.3,
          "/away/official_season_advanced/gp": 18,
          "/away/official_season_advanced/net_rating": 12.3,
          "/away/official_season_advanced/off_rating": 118.6,
          "/away/official_season_advanced/pace": 98.6,
          "/home/official_season_advanced/def_rating": 110.4,
          "/home/official_season_advanced/gp": 17,
          "/home/official_season_advanced/net_rating": 6.4,
          "/home/official_season_advanced/off_rating": 116.8,
          "/home/official_season_advanced/pace": 99.97
        }
      },
      {
        "interpretation": "Copied verbatim from BRIEF and used as bounded evidence for venue_rest; differences are not additive weights.",
        "limitations": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "module": "venue_rest",
        "status": "used",
        "values": {
          "/away/schedule_features/current_streak": 3,
          "/away/schedule_features/last_game_date": "2026-11-23",
          "/away/windows/away/games": 8,
          "/away/windows/away/net_rating_est": 14.25712856428214,
          "/away/windows/away/wins": 8,
          "/fixture_context/POR/log_based/b2b_date_proxy": false,
          "/fixture_context/POR/log_based/date_gap_to_fixture": 2,
          "/fixture_context/SAS/log_based/b2b_date_proxy": false,
          "/fixture_context/SAS/log_based/date_gap_to_fixture": 2,
          "/home/schedule_features/current_streak": 1,
          "/home/schedule_features/last_game_date": "2026-11-23",
          "/home/windows/home/games": 5,
          "/home/windows/home/net_rating_est": 5.483529826485449,
          "/home/windows/home/wins": 3
        }
      }
    ],
    "packet_sha256": "480c926e119a35e5e6fc65c1ceec9ddf2a09521e045db364dd42e1fef9a3d0d0",
    "source_freshness": "within_age_limit",
    "synthesis": "All nine BRIEF modules were copied verbatim where populated; current injury evidence was separately checked. No stale-source refresh was needed."
  },
  "evidence_trace": {
    "items": [
      {
        "anchor_paths": [
          "/away/windows/season/efg_pct",
          "/away/windows/season/fta_rate",
          "/away/windows/season/opp_efg_pct",
          "/away/windows/season/opp_fta_rate",
          "/away/windows/season/opp_orb_pct",
          "/away/windows/season/opp_tov_per_est_possession",
          "/away/windows/season/orb_pct",
          "/away/windows/season/tov_per_est_possession",
          "/home/windows/season/efg_pct",
          "/home/windows/season/fta_rate",
          "/home/windows/season/opp_efg_pct",
          "/home/windows/season/opp_fta_rate",
          "/home/windows/season/opp_orb_pct",
          "/home/windows/season/opp_tov_per_est_possession",
          "/home/windows/season/orb_pct",
          "/home/windows/season/tov_per_est_possession"
        ],
        "finding": "Immutable four_factors anchors were read at cutoff.",
        "id": "EV_FOUR_FACTORS",
        "impact": "supports_away",
        "interpretation": "Evidence informs four_factors context without being treated as an independent additive weight.",
        "limitation": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "media_item_ids": [],
        "modules": [
          "four_factors"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "target": "margin",
        "verification": "Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism."
      },
      {
        "anchor_paths": [],
        "finding": "No injury_history anchor was available.",
        "id": "EV_INJURY_HISTORY",
        "impact": "uncertain",
        "interpretation": "Missing evidence increases uncertainty and is not filled with zero.",
        "limitation": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "media_item_ids": [],
        "modules": [
          "injury_history"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "target": "data_quality",
        "verification": "Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism."
      },
      {
        "anchor_paths": [
          "/away/player_pair_evidence/pairs/0/cells/a_only/poss",
          "/away/player_pair_evidence/pairs/0/cells/b_only/poss",
          "/away/player_pair_evidence/pairs/0/cells/both/poss",
          "/away/player_pair_evidence/pairs/0/cells/neither/poss",
          "/away/player_pair_evidence/pairs/0/player_ids/0",
          "/away/player_pair_evidence/pairs/0/player_ids/1",
          "/away/player_pair_evidence/pairs/0/raw_interaction_contrast",
          "/away/top_five_player_lineups_by_reported_poss/0/group_name",
          "/away/top_five_player_lineups_by_reported_poss/0/net_rating",
          "/away/top_five_player_lineups_by_reported_poss/0/poss",
          "/home/player_pair_evidence/pairs/0/cells/a_only/poss",
          "/home/player_pair_evidence/pairs/0/cells/b_only/poss",
          "/home/player_pair_evidence/pairs/0/cells/both/poss",
          "/home/player_pair_evidence/pairs/0/cells/neither/poss",
          "/home/player_pair_evidence/pairs/0/player_ids/0",
          "/home/player_pair_evidence/pairs/0/player_ids/1",
          "/home/player_pair_evidence/pairs/0/raw_interaction_contrast",
          "/home/top_five_player_lineups_by_reported_poss/0/group_name",
          "/home/top_five_player_lineups_by_reported_poss/0/net_rating",
          "/home/top_five_player_lineups_by_reported_poss/0/poss"
        ],
        "finding": "Immutable lineups_pairs anchors were read at cutoff.",
        "id": "EV_LINEUPS_PAIRS",
        "impact": "supports_away",
        "interpretation": "Evidence informs lineups_pairs context without being treated as an independent additive weight.",
        "limitation": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "media_item_ids": [],
        "modules": [
          "lineups_pairs"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "target": "rotation",
        "verification": "Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism."
      },
      {
        "anchor_paths": [
          "/away/players_from_logs/0/last5/games",
          "/away/players_from_logs/0/last5/min",
          "/away/players_from_logs/0/last5/pts",
          "/away/players_from_logs/0/player_name",
          "/home/players_from_logs/0/last5/games",
          "/home/players_from_logs/0/last5/min",
          "/home/players_from_logs/0/last5/pts",
          "/home/players_from_logs/0/player_name"
        ],
        "finding": "Immutable players anchors were read at cutoff.",
        "id": "EV_PLAYERS",
        "impact": "supports_away",
        "interpretation": "Evidence informs players context without being treated as an independent additive weight.",
        "limitation": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "media_item_ids": [],
        "modules": [
          "players"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "target": "rotation",
        "verification": "Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism."
      },
      {
        "anchor_paths": [
          "/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/player_name",
          "/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/poss",
          "/away/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/ppp",
          "/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/player_name",
          "/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/poss",
          "/away/playtype_player_evidence/synergy_spotup_offensive/player_rows/0/ppp",
          "/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/player_name",
          "/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/poss",
          "/home/playtype_player_evidence/synergy_prballhandler_defensive/player_rows/0/ppp",
          "/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/player_name",
          "/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/poss",
          "/home/playtype_player_evidence/synergy_prballhandler_offensive/player_rows/0/ppp"
        ],
        "finding": "Immutable playtypes anchors were read at cutoff.",
        "id": "EV_PLAYTYPES",
        "impact": "supports_away",
        "interpretation": "Evidence informs playtypes context without being treated as an independent additive weight.",
        "limitation": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "media_item_ids": [],
        "modules": [
          "playtypes"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "target": "tactics",
        "verification": "Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism."
      },
      {
        "anchor_paths": [
          "/away/windows/last10/games",
          "/away/windows/last10/net_rating_est",
          "/away/windows/last15/games",
          "/away/windows/last15/net_rating_est",
          "/away/windows/last5/games",
          "/away/windows/last5/net_rating_est",
          "/home/windows/last10/games",
          "/home/windows/last10/net_rating_est",
          "/home/windows/last15/games",
          "/home/windows/last15/net_rating_est",
          "/home/windows/last5/games",
          "/home/windows/last5/net_rating_est"
        ],
        "finding": "Immutable recent_form anchors were read at cutoff.",
        "id": "EV_RECENT_FORM",
        "impact": "supports_away",
        "interpretation": "Evidence informs recent_form context without being treated as an independent additive weight.",
        "limitation": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "media_item_ids": [],
        "modules": [
          "recent_form"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF",
          "NBA"
        ],
        "target": "margin",
        "verification": "Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism."
      },
      {
        "anchor_paths": [
          "/away/shot_zone_profile/data/defense/coverage_ratio",
          "/away/shot_zone_profile/data/defense/zones/noncorner_three/fg_pct",
          "/away/shot_zone_profile/data/defense/zones/noncorner_three/fga",
          "/away/shot_zone_profile/data/defense/zones/noncorner_three/frequency",
          "/away/shot_zone_profile/data/offense/coverage_ratio",
          "/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/fg_pct",
          "/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/fga",
          "/away/shot_zone_profile/data/offense/zones/two_0_to_lt4ft/frequency",
          "/home/shot_zone_profile/data/defense/coverage_ratio",
          "/home/shot_zone_profile/data/defense/zones/noncorner_three/fg_pct",
          "/home/shot_zone_profile/data/defense/zones/noncorner_three/fga",
          "/home/shot_zone_profile/data/defense/zones/noncorner_three/frequency",
          "/home/shot_zone_profile/data/offense/coverage_ratio",
          "/home/shot_zone_profile/data/offense/zones/noncorner_three/fg_pct",
          "/home/shot_zone_profile/data/offense/zones/noncorner_three/fga",
          "/home/shot_zone_profile/data/offense/zones/noncorner_three/frequency"
        ],
        "finding": "Immutable shot_zones anchors were read at cutoff.",
        "id": "EV_SHOT_ZONES",
        "impact": "supports_away",
        "interpretation": "Evidence informs shot_zones context without being treated as an independent additive weight.",
        "limitation": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "media_item_ids": [],
        "modules": [
          "shot_zones"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "target": "tactics",
        "verification": "Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism."
      },
      {
        "anchor_paths": [
          "/away/official_season_advanced/def_rating",
          "/away/official_season_advanced/gp",
          "/away/official_season_advanced/net_rating",
          "/away/official_season_advanced/off_rating",
          "/away/official_season_advanced/pace",
          "/home/official_season_advanced/def_rating",
          "/home/official_season_advanced/gp",
          "/home/official_season_advanced/net_rating",
          "/home/official_season_advanced/off_rating",
          "/home/official_season_advanced/pace"
        ],
        "finding": "Immutable strength anchors were read at cutoff.",
        "id": "EV_STRENGTH",
        "impact": "supports_away",
        "interpretation": "Evidence informs strength context without being treated as an independent additive weight.",
        "limitation": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "media_item_ids": [],
        "modules": [
          "strength"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "target": "margin",
        "verification": "Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism."
      },
      {
        "anchor_paths": [
          "/away/schedule_features/current_streak",
          "/away/schedule_features/last_game_date",
          "/away/windows/away/games",
          "/away/windows/away/net_rating_est",
          "/away/windows/away/wins",
          "/fixture_context/POR/log_based/b2b_date_proxy",
          "/fixture_context/POR/log_based/date_gap_to_fixture",
          "/fixture_context/SAS/log_based/b2b_date_proxy",
          "/fixture_context/SAS/log_based/date_gap_to_fixture",
          "/home/schedule_features/current_streak",
          "/home/schedule_features/last_game_date",
          "/home/windows/home/games",
          "/home/windows/home/net_rating_est",
          "/home/windows/home/wins"
        ],
        "finding": "Immutable venue_rest anchors were read at cutoff.",
        "id": "EV_VENUE_REST",
        "impact": "supports_away",
        "interpretation": "Evidence informs venue_rest context without being treated as an independent additive weight.",
        "limitation": "Snapshot is observational and cutoff-bounded; it does not prove current availability, causality or complete tactical execution.",
        "media_item_ids": [],
        "modules": [
          "venue_rest"
        ],
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "target": "margin",
        "verification": "Compare against admitted result, box score and archived observations; single-game outcome does not prove mechanism."
      },
      {
        "anchor_paths": [
          "/away/players_from_logs/0/last5/games"
        ],
        "finding": "Official 7:45 PM ET report lists Wembanyama and Fox questionable; Harper and Harris out; Portland lists Morant and Sharpe out.",
        "id": "EV_INJURY_CURRENT",
        "impact": "changes_rotation",
        "interpretation": "Official designations materially affect conditional rotations, but no separate point adjustment is made without an independently quantified effect.",
        "limitation": "Questionable is not confirmed active/inactive and starters were not yet official.",
        "media_item_ids": [
          "SAS_INJURY",
          "SAS_COACH_CONTEXT",
          "POR_INJURY"
        ],
        "modules": [
          "players"
        ],
        "source_ids": [
          "INJ",
          "PACKET",
          "NBA_PREVIEW",
          "REUTERS_PREVIEW"
        ],
        "target": "rotation",
        "verification": "Recheck final status and starters before tip; compare actual minutes and role allocation."
      }
    ],
    "margin_accounting": {
      "baseline_margin": -6,
      "baseline_method": "Rounded BRIEF season net-rating home-minus-away gap; no unvalidated injury points added.",
      "baseline_source_ids": [
        "PACKET",
        "BRIEF"
      ],
      "explanation": "No independently quantified current-availability delta was available, so baseline equals final; uncertainty is represented in wide intervals and low confidence.",
      "final_margin": -6,
      "mode": "quantified"
    }
  },
  "game_id": "0022600063",
  "home_team": "POR",
  "home_win_probability": 0.32,
  "injury_status": [
    {
      "functional_impact": "Primary guard creation may be unavailable or limited.",
      "player": "De'Aaron Fox",
      "status": "questionable",
      "team": "SAS"
    },
    {
      "functional_impact": "Guard depth and secondary initiation reduced.",
      "player": "Dylan Harper",
      "status": "out",
      "team": "SAS"
    },
    {
      "functional_impact": "Forward scoring and rebounding depth reduced.",
      "player": "Tobias Harris",
      "status": "out",
      "team": "SAS"
    },
    {
      "functional_impact": "Frontcourt depth unavailable.",
      "player": "Jayden Quaintance",
      "status": "out",
      "team": "SAS"
    },
    {
      "functional_impact": "Rim protection, finishing and matchup structure remain conditional.",
      "player": "Victor Wembanyama",
      "status": "questionable",
      "team": "SAS"
    },
    {
      "functional_impact": "Wing depth reduced.",
      "player": "Vit Krejci",
      "status": "out",
      "team": "POR"
    },
    {
      "functional_impact": "Primary guard pressure and creation unavailable.",
      "player": "Ja Morant",
      "status": "out",
      "team": "POR"
    },
    {
      "functional_impact": "Scoring wing unavailable.",
      "player": "Shaedon Sharpe",
      "status": "out",
      "team": "POR"
    },
    {
      "functional_impact": "Depth unavailable.",
      "player": "Chris Youngblood",
      "status": "out",
      "team": "POR"
    }
  ],
  "key_matchup_hypotheses": [
    {
      "claim": "SAS's rim-finishing and season efficiency edge can produce an away advantage if at least one primary star is functional.",
      "id": "H1",
      "test": "Check final availability, paint/rim finishing proxy, eFG and margin."
    },
    {
      "claim": "POR's free-throw pressure and home offensive rebounding can keep the game competitive.",
      "id": "H2",
      "test": "Check FTA rate, offensive rebound rate and second-chance scoring."
    },
    {
      "claim": "Wembanyama status changes POR's rim access and SAS pick-and-roll defense.",
      "id": "H3",
      "test": "Compare active status, minutes, opponent rim attempts/efficiency where available; score alone is not causal proof."
    }
  ],
  "market_snapshot": null,
  "media_intelligence": {
    "impact_summary": "Current official availability changes conditional rotation paths; attributed statements are treated as context or hypotheses and receive no automatic point adjustment.",
    "teams": [
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "Official game/team page and current NBA injury report checked.",
            "query_or_page": "SAS previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "status": "found"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "NBA official game page and 7:45 PM ET injury report checked.",
            "query_or_page": "SAS previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "Attributed preview/report located and read.",
            "query_or_page": "SAS previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "No accessible same-day player interview with verifiable content was located before cutoff.",
            "query_or_page": "SAS previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "verified_fact",
            "event_time_status": "confirmed",
            "evidence_type": "official_action",
            "id": "SAS_INJURY",
            "interpretation": "Final star availability and role structure remain unresolved.",
            "observed_at_utc": "2026-11-26T00:45:00Z",
            "role": "team",
            "source_ids": [
              "INJ"
            ],
            "speaker": "NBA injury report",
            "statement_summary": "Wembanyama and Fox are questionable; Harper, Harris and Quaintance are out.",
            "test_indicator": "Final status, starters and actual minutes.",
            "topic": "availability"
          },
          {
            "application": "conditional_hypothesis",
            "event_time_status": "confirmed",
            "evidence_type": "direct_statement",
            "id": "SAS_COACH_CONTEXT",
            "interpretation": "Supports a conditional replacement framework, not confirmed identical execution or a quantitative adjustment.",
            "observed_at_utc": "2026-11-25T02:45:31Z",
            "role": "coach",
            "source_ids": [
              "NBA_PREVIEW",
              "REUTERS_PREVIEW"
            ],
            "speaker": "Mitch Johnson",
            "statement_summary": "Johnson said prior experience without Wembanyama and time together help chemistry, while style can look different with major pieces out.",
            "test_indicator": "Actual initiation, frontcourt minutes, pace and rim protection if stars sit.",
            "topic": "rotation"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "Search completed; no accessible previous-game postgame coach/player item used.",
            "phase": "previous_game_postgame",
            "query_or_page": "SAS previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "No accessible team-specific practice/shootaround item with verifiable content used.",
            "phase": "practice_shootaround",
            "query_or_page": "SAS previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "Current 7:45 PM ET official injury designations checked; starters not yet confirmed.",
            "phase": "current_pregame",
            "query_or_page": "SAS previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "source_ids": [
              "INJ"
            ],
            "status": "found"
          },
          {
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "Official/attributed game preview checked.",
            "phase": "latest_team_news",
            "query_or_page": "SAS previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "source_ids": [
              "INJ",
              "NBA_PREVIEW",
              "REUTERS_PREVIEW"
            ],
            "status": "found"
          }
        ],
        "summary": "SAS has unresolved Wembanyama/Fox availability; coach context supports adaptability only as a hypothesis.",
        "team": "SAS"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "Official game/team page and current NBA injury report checked.",
            "query_or_page": "POR previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "status": "found"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "NBA official game page and 7:45 PM ET injury report checked.",
            "query_or_page": "POR previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "Attributed preview/report located and read.",
            "query_or_page": "POR previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "No accessible same-day player interview with verifiable content was located before cutoff.",
            "query_or_page": "POR previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "verified_fact",
            "event_time_status": "confirmed",
            "evidence_type": "official_action",
            "id": "POR_INJURY",
            "interpretation": "Confirmed absences narrow perimeter creation and require role redistribution.",
            "observed_at_utc": "2026-11-26T00:45:00Z",
            "role": "team",
            "source_ids": [
              "INJ"
            ],
            "speaker": "NBA injury report",
            "statement_summary": "Morant, Sharpe, Krejci and Youngblood are out.",
            "test_indicator": "Final starters, Avdija/Lillard/Clingan minutes and initiation.",
            "topic": "availability"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "Search completed; no accessible previous-game postgame coach/player item used.",
            "phase": "previous_game_postgame",
            "query_or_page": "POR previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "No accessible team-specific practice/shootaround item with verifiable content used.",
            "phase": "practice_shootaround",
            "query_or_page": "POR previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "Current 7:45 PM ET official injury designations checked; starters not yet confirmed.",
            "phase": "current_pregame",
            "query_or_page": "POR previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "source_ids": [
              "INJ"
            ],
            "status": "found"
          },
          {
            "checked_at_utc": "2026-11-26T01:03:23Z",
            "detail": "Official/attributed game preview checked.",
            "phase": "latest_team_news",
            "query_or_page": "POR previous game postgame practice shootaround current pregame latest team news November 25 2026",
            "source_ids": [
              "INJ",
              "NBA_PREVIEW"
            ],
            "status": "found"
          }
        ],
        "summary": "POR's major guard/wing absences are confirmed; no accessible same-day player interview was used.",
        "team": "POR"
      }
    ]
  },
  "missing_data": {
    "/blowout_analysis/distribution/margin_probabilities/away_ge10": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/margin_probabilities/away_ge20": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/margin_probabilities/home_ge10": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/margin_probabilities/home_ge20": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/quarter_margin_distributions/Q1/cumulative": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/quarter_margin_distributions/Q1/single": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/quarter_margin_distributions/Q2/cumulative": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/quarter_margin_distributions/Q2/single": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/quarter_margin_distributions/Q3/cumulative": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/quarter_margin_distributions/Q3/single": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/quarter_margin_distributions/Q4/cumulative": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/blowout_analysis/distribution/quarter_margin_distributions/Q4/single": "No eligible completed historical sample; deterministic zero-sample template requires null.",
    "/market_snapshot": "No strict same-cutoff two-sided market source was used; production remains market-independent.",
    "/projected_lineups/away": "Official starting lineup and complete 240-minute allocation were not confirmed at the cutoff.",
    "/projected_lineups/home": "Official starting lineup and complete 240-minute allocation were not confirmed at the cutoff.",
    "/research/candidate_rule_id": "The registered prospective candidate did not form an eligible same-cutoff paired trial for this production record.",
    "/research/original_scenarios/B_favorite_cold/home_margin": "Scenario was retained qualitatively but not assigned an evidence-supported numeric output.",
    "/research/original_scenarios/B_favorite_cold/home_probability": "Scenario was retained qualitatively but not assigned an evidence-supported numeric output.",
    "/research/original_scenarios/C_favorite_paint/home_margin": "Scenario was retained qualitatively but not assigned an evidence-supported numeric output.",
    "/research/original_scenarios/C_favorite_paint/home_probability": "Scenario was retained qualitatively but not assigned an evidence-supported numeric output.",
    "/research/original_scenarios/D_star_limited/home_margin": "Scenario was retained qualitatively but not assigned an evidence-supported numeric output.",
    "/research/original_scenarios/D_star_limited/home_probability": "Scenario was retained qualitatively but not assigned an evidence-supported numeric output.",
    "/research/original_scenarios/E_role_breakout/home_margin": "Scenario was retained qualitatively but not assigned an evidence-supported numeric output.",
    "/research/original_scenarios/E_role_breakout/home_probability": "Scenario was retained qualitatively but not assigned an evidence-supported numeric output.",
    "/research/original_scenarios/F_pace/home_margin": "Scenario was retained qualitatively but not assigned an evidence-supported numeric output.",
    "/research/original_scenarios/F_pace/home_probability": "Scenario was retained qualitatively but not assigned an evidence-supported numeric output.",
    "/research/players/0/turnover_rate": "The immutable packet and brief did not provide a directly measured current value for this player metric.",
    "/research/players/0/usage_rate": "The immutable packet and brief did not provide a directly measured current value for this player metric.",
    "/research/players/1/turnover_rate": "The immutable packet and brief did not provide a directly measured current value for this player metric.",
    "/research/players/1/usage_rate": "The immutable packet and brief did not provide a directly measured current value for this player metric.",
    "/research/two_way_odds": "No strict same-cutoff two-sided market source was used; production remains market-independent.",
    "/research/windows/away/away/drb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/away/efg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/away/opponent_strength": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/away/orb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/away/rim_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/away/rim_fg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/away/second_chance_points": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/away/strength_definition": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/away/three_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/away/ts_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/home": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/drb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/efg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/opponent_strength": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/orb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/record": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/rim_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/rim_fg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/second_chance_points": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/strength_definition": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/three_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last10/ts_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/drb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/efg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/opponent_strength": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/orb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/record": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/rim_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/rim_fg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/second_chance_points": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/strength_definition": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/three_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/last5/ts_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/season/drb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/season/opponent_strength": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/season/record": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/season/rim_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/season/rim_fg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/season/second_chance_points": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/season/strength_definition": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/season/three_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/away/season/ts_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/away": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/home/drb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/home/efg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/home/opponent_strength": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/home/orb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/home/rim_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/home/rim_fg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/home/second_chance_points": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/home/strength_definition": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/home/three_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/home/ts_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/drb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/efg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/opponent_strength": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/orb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/record": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/rim_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/rim_fg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/second_chance_points": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/strength_definition": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/three_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last10/ts_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/drb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/efg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/opponent_strength": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/orb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/record": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/rim_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/rim_fg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/second_chance_points": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/strength_definition": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/three_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/last5/ts_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/season/drb_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/season/opponent_strength": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/season/record": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/season/rim_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/season/rim_fg_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/season/second_chance_points": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/season/strength_definition": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/season/three_attempt_rate": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/research/windows/home/season/ts_pct": "The immutable packet and brief did not provide this split/window metric at the cutoff.",
    "/source_references/0/published_at_utc": "The immutable repository artifact has a generated/retrieved timestamp but no separate publication timestamp.",
    "/team_form/away/last10/def_rating": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last10/free_throw_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last10/off_rating": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last10/pace": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last10/paint_points": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last10/rebound_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last10/three_pct": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last10/turnover_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last5/def_rating": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last5/free_throw_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last5/off_rating": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last5/pace": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last5/paint_points": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last5/rebound_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last5/three_pct": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/last5/turnover_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/season/paint_points": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/away/season/three_pct": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last10/def_rating": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last10/free_throw_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last10/off_rating": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last10/pace": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last10/paint_points": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last10/rebound_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last10/three_pct": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last10/turnover_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last5/def_rating": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last5/free_throw_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last5/off_rating": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last5/pace": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last5/paint_points": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last5/rebound_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last5/three_pct": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/last5/turnover_rate": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/season/paint_points": "The immutable packet and brief did not provide this team-form metric/window at the cutoff.",
    "/team_form/home/season/three_pct": "The immutable packet and brief did not provide this team-form metric/window at the cutoff."
  },
  "model_name": "NBA-AI-production-v1.6",
  "player_projections": [
    {
      "assists": [
        0,
        6
      ],
      "minutes": [
        0,
        36
      ],
      "player": "Victor Wembanyama",
      "points": [
        0,
        34
      ],
      "rebounds": [
        0,
        16
      ],
      "team": "SAS"
    },
    {
      "assists": [
        0,
        10
      ],
      "minutes": [
        0,
        36
      ],
      "player": "De'Aaron Fox",
      "points": [
        0,
        30
      ],
      "rebounds": [
        0,
        7
      ],
      "team": "SAS"
    },
    {
      "assists": [
        4,
        10
      ],
      "minutes": [
        32,
        40
      ],
      "player": "Deni Avdija",
      "points": [
        19,
        34
      ],
      "rebounds": [
        5,
        12
      ],
      "team": "POR"
    },
    {
      "assists": [
        1,
        5
      ],
      "minutes": [
        26,
        37
      ],
      "player": "Donovan Clingan",
      "points": [
        8,
        20
      ],
      "rebounds": [
        8,
        17
      ],
      "team": "POR"
    }
  ],
  "prediction_created_at_utc": "2026-11-26T01:03:23Z",
  "prediction_id": "0022600063-initial",
  "pressure_test_scenarios": {
    "availability": "Wembanyama and/or Fox unavailable or limited; SAS initiation and rim protection shift.",
    "fatigue_rotation": "Unexpected starter minutes restriction or shortened rotation.",
    "late_game": "Last five minutes margin within five; compare turnovers, free throws and shot quality.",
    "pace_turnovers": "Estimated possessions below 94 or above 106; compare live-ball turnovers.",
    "perimeter": "Favorite below 30% from three on at least 20 attempts.",
    "rebounding": "Underdog offensive rebound rate at least 30%."
  },
  "primary_risk_factors": [
    "Wembanyama questionable.",
    "Fox questionable.",
    "Morant and Sharpe out for POR.",
    "No confirmed starters or minute limits.",
    "Zero validated blowout sample."
  ],
  "probability_method": "Production margin equals the rounded season net-rating home-minus-away baseline from BRIEF; no separate injury delta was invented. Declared trial_mapping=logistic;scale=8.0 converts the signed home margin to probability. This heuristic is not independently calibrated.",
  "projected_away_score": 118,
  "projected_home_score": 112,
  "projected_lineups": {
    "away": null,
    "home": null
  },
  "projected_margin": -6,
  "projected_total": 230,
  "quarter_projections": {
    "Q1": "Verify starters, opening matchups and first substitution.",
    "Q2": "Track bench initiation, turnover pressure and offensive rebounding.",
    "Q3": "Test halftime tactical adjustment through shot zones and pick-and-roll coverage.",
    "Q4": "Track late-game creation, foul path, turnovers and defensive rebounding."
  },
  "research": {
    "audit": {
      "checks": {
        "game_identity": {
          "classification": "official_fact",
          "finding": "NBA official page confirms game identity, teams, venue and scheduled tip.",
          "locator": "NBA official game page",
          "source_ids": [
            "NBA"
          ],
          "status": "confirmed"
        },
        "injury_time": {
          "classification": "official_fact",
          "finding": "7:45 PM ET NBA injury report used; it is not a confirmed starting lineup.",
          "locator": "Injury-Report_2026-11-25_07_45PM.pdf",
          "source_ids": [
            "INJ"
          ],
          "status": "confirmed"
        },
        "metric_definitions": {
          "classification": "third_party",
          "finding": "PACKET and BRIEF windows, samples and denominators retained; player playtype is not team PPP.",
          "locator": "immutable PACKET and BRIEF",
          "source_ids": [
            "PACKET",
            "BRIEF"
          ],
          "status": "confirmed"
        },
        "narrative_consistency": {
          "classification": "ai_estimate",
          "finding": "Score, margin and probability use the same signed home-minus-away baseline.",
          "locator": "projected scores and margin_accounting",
          "source_ids": [
            "PACKET",
            "BRIEF"
          ],
          "status": "confirmed"
        },
        "player_affiliation": {
          "classification": "official_fact",
          "finding": "Current injury report and packet player identities cross-checked; full starters remain unconfirmed.",
          "locator": "official injury report and PACKET",
          "source_ids": [
            "INJ",
            "PACKET"
          ],
          "status": "partial"
        },
        "source_mapping": {
          "classification": "third_party",
          "finding": "Every used source has an attributed ID and actual retrieval cutoff.",
          "locator": "source_references",
          "source_ids": [
            "NBA",
            "PACKET",
            "BRIEF",
            "INJ"
          ],
          "status": "confirmed"
        }
      },
      "reviewed_at_utc": "2026-11-26T01:03:23Z",
      "reviewer": "ChatGPT rolling research self-check"
    },
    "candidate_rule_id": null,
    "context_flags": {
      "away_b2b": false,
      "favorite": "SAS",
      "home_b2b": false,
      "key_absence": true,
      "pace_band": "medium"
    },
    "original_scenarios": {
      "A_normal": {
        "home_margin": -6,
        "home_probability": 0.32,
        "mechanism": "Season and recent efficiency baseline governs most possessions",
        "observable": "Final margin, estimated possessions, eFG and turnover rate",
        "source_ids": [
          "PACKET",
          "BRIEF",
          "INJ"
        ],
        "team": "SAS",
        "trigger": "Reported available players assume expected roles and team shooting remains near season profile"
      },
      "B_favorite_cold": {
        "home_margin": null,
        "home_probability": null,
        "mechanism": "Missed perimeter shots reduce half-court efficiency and increase transition chances",
        "observable": "3PM/3PA and live-ball transition possessions",
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "team": "SAS",
        "trigger": "Favorite shoots below 30% from three on at least 20 attempts"
      },
      "C_favorite_paint": {
        "home_margin": null,
        "home_probability": null,
        "mechanism": "Second chances offset baseline efficiency gap",
        "observable": "ORB/(ORB+opponent DRB), second-chance points and margin",
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "team": "POR",
        "trigger": "Underdog reaches at least 30% offensive rebound rate"
      },
      "D_star_limited": {
        "home_margin": null,
        "home_probability": null,
        "mechanism": "Creation and finishing responsibilities shift to secondary units",
        "observable": "Final availability, starter minutes and on-court role distribution",
        "source_ids": [
          "INJ",
          "PACKET"
        ],
        "team": "SAS",
        "trigger": "Wembanyama and/or Fox unavailable or limited; SAS initiation and rim protection shift."
      },
      "E_role_breakout": {
        "home_margin": null,
        "home_probability": null,
        "mechanism": "Unexpected secondary creation changes help and rotation choices",
        "observable": "Player points, threes, assisted shots and lineup minutes",
        "source_ids": [
          "PACKET"
        ],
        "team": "POR",
        "trigger": "A non-primary projected player scores at least 20 points or makes at least five threes"
      },
      "F_pace": {
        "home_margin": null,
        "home_probability": null,
        "mechanism": "Slow pace magnifies close-game variance; fast pace increases transition and depth exposure",
        "observable": "FGA + 0.44*FTA - ORB + TOV estimate",
        "source_ids": [
          "PACKET",
          "BRIEF"
        ],
        "team": "POR",
        "trigger": "Estimated possessions below 94 or above 106"
      }
    },
    "players": [
      {
        "defensive_assignment": "Expected rim protection role if active; direct matchup not confirmed.",
        "lineup_units": "Starters not confirmed.",
        "player": "Victor Wembanyama",
        "replacement_function": "If out, Kornet/Reed-type frontcourt minutes and team rim protection change; exact allocation unconfirmed.",
        "shot_locations": "PACKET shows 0-4 ft finishing and defensive pick-and-roll evidence; status remains questionable.",
        "source_ids": [
          "PACKET",
          "INJ",
          "NBA_PREVIEW"
        ],
        "team": "SAS",
        "turnover_rate": null,
        "usage_rate": null
      },
      {
        "defensive_assignment": "Primary assignment not confirmed.",
        "lineup_units": "Starters not confirmed.",
        "player": "Deni Avdija",
        "replacement_function": "Candidate primary/secondary creator with Morant and Sharpe out; exact role needs live verification.",
        "shot_locations": "PACKET logs identify recent scoring and bounded shot-zone context.",
        "source_ids": [
          "PACKET",
          "INJ"
        ],
        "team": "POR",
        "turnover_rate": null,
        "usage_rate": null
      }
    ],
    "sections": {
      "conclusion": "Low-confidence production estimate only. A verified important availability/starting-lineup change before tip requires a distinct pretip version; no post-tip backfill. No paid API was used.",
      "counterargument": "If Wembanyama and Fox are both unavailable or limited, the -6 away baseline can materially overstate SAS; POR can narrow the gap through free throws, offensive rebounding and forcing secondary creators.",
      "identity": "At 2026-11-26T01:03:23Z, NBA official page still showed SAS@POR scheduled for 2026-11-26T03:00:00Z at Moda Center; no eligible freeze or pending import existed before the CAS claim.",
      "personnel": "Official 7:45 PM ET report lists Wembanyama and Fox questionable; Harper and Harris out; Portland lists Morant and Sharpe out. Starters and 240-minute allocations were not confirmed, so projections use wide ranges and conditional role paths.",
      "prediction": "Projected POR 112-118 SAS, home margin -6, total 230. Probability uses a declared logistic mapping scale 8.0 on the same margin; this mapping is a transparent research heuristic, not fitted calibration.",
      "quarters": "Q1 verify starters and initial role allocation; Q2 monitor bench creation; Q3 test adjustment and shot-zone response; Q4 evaluate late-game turnover, rebounding and foul path.",
      "schedule": "Both teams have a two-day-or-greater date gap proxy and are not identified as back-to-back in the packet; travel and exact workload remain incompletely measured.",
      "stress": "A-F scenarios and the original six pressure tests are retained; unvalidated conditional probabilities remain null.",
      "tactics": "SAS owns the stronger season and recent net rating, with a major rim-finishing advantage in the packet. POR's free-throw pressure and home context provide resistance, while Wembanyama/Fox status determines the exact pick-and-roll and rim-protection structure.",
      "team_strength": "PACKET 480c926e119a35e5e6fc65c1ceec9ddf2a09521e045db364dd42e1fef9a3d0d0 (populated_bounded_research_snapshot) and BRIEF were fully read. Season net ratings and rolling windows support a baseline home-minus-away margin of -6; the estimate is bounded and not independently calibrated."
    },
    "two_way_odds": null,
    "variant": "production",
    "windows": {
      "away": {
        "away": {
          "drb_pct": null,
          "efg_pct": null,
          "opponent_strength": null,
          "orb_pct": null,
          "record": "8-0",
          "rim_attempt_rate": null,
          "rim_fg_pct": null,
          "sample_games": 8,
          "second_chance_points": null,
          "source_ids": [
            "PACKET"
          ],
          "strength_definition": null,
          "three_attempt_rate": null,
          "ts_pct": null
        },
        "home": null,
        "last10": {
          "drb_pct": null,
          "efg_pct": null,
          "opponent_strength": null,
          "orb_pct": null,
          "record": null,
          "rim_attempt_rate": null,
          "rim_fg_pct": null,
          "sample_games": 10,
          "second_chance_points": null,
          "source_ids": [
            "PACKET"
          ],
          "strength_definition": null,
          "three_attempt_rate": null,
          "ts_pct": null
        },
        "last5": {
          "drb_pct": null,
          "efg_pct": null,
          "opponent_strength": null,
          "orb_pct": null,
          "record": null,
          "rim_attempt_rate": null,
          "rim_fg_pct": null,
          "sample_games": 5,
          "second_chance_points": null,
          "source_ids": [
            "PACKET"
          ],
          "strength_definition": null,
          "three_attempt_rate": null,
          "ts_pct": null
        },
        "season": {
          "drb_pct": null,
          "efg_pct": 0.5340839926962873,
          "opponent_strength": null,
          "orb_pct": 0.29207920792079206,
          "record": null,
          "rim_attempt_rate": null,
          "rim_fg_pct": null,
          "sample_games": 18,
          "second_chance_points": null,
          "source_ids": [
            "PACKET"
          ],
          "strength_definition": null,
          "three_attempt_rate": null,
          "ts_pct": null
        }
      },
      "home": {
        "away": null,
        "home": {
          "drb_pct": null,
          "efg_pct": null,
          "opponent_strength": null,
          "orb_pct": null,
          "record": "3-2",
          "rim_attempt_rate": null,
          "rim_fg_pct": null,
          "sample_games": 5,
          "second_chance_points": null,
          "source_ids": [
            "PACKET"
          ],
          "strength_definition": null,
          "three_attempt_rate": null,
          "ts_pct": null
        },
        "last10": {
          "drb_pct": null,
          "efg_pct": null,
          "opponent_strength": null,
          "orb_pct": null,
          "record": null,
          "rim_attempt_rate": null,
          "rim_fg_pct": null,
          "sample_games": 10,
          "second_chance_points": null,
          "source_ids": [
            "PACKET"
          ],
          "strength_definition": null,
          "three_attempt_rate": null,
          "ts_pct": null
        },
        "last5": {
          "drb_pct": null,
          "efg_pct": null,
          "opponent_strength": null,
          "orb_pct": null,
          "record": null,
          "rim_attempt_rate": null,
          "rim_fg_pct": null,
          "sample_games": 5,
          "second_chance_points": null,
          "source_ids": [
            "PACKET"
          ],
          "strength_definition": null,
          "three_attempt_rate": null,
          "ts_pct": null
        },
        "season": {
          "drb_pct": null,
          "efg_pct": 0.5538039753255655,
          "opponent_strength": null,
          "orb_pct": 0.28251748251748254,
          "record": null,
          "rim_attempt_rate": null,
          "rim_fg_pct": null,
          "sample_games": 17,
          "second_chance_points": null,
          "source_ids": [
            "PACKET"
          ],
          "strength_definition": null,
          "three_attempt_rate": null,
          "ts_pct": null
        }
      }
    }
  },
  "role_transition": {
    "summary": "Fourteen required roles were checked. Direct tracking/tagged-video confirmation was unavailable; injury-driven changes remain conditional and are not converted to margin points.",
    "teams": [
      {
        "roles": [
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "official_assignment",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "id": "POR_ROLE_1",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.",
            "media_item_ids": [],
            "role": "primary_initiator",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "expected_change",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "official_assignment",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "id": "POR_ROLE_2",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.",
            "media_item_ids": [],
            "role": "secondary_initiator",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "expected_change",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "official_assignment",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "id": "POR_ROLE_3",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.",
            "media_item_ids": [],
            "role": "pick_roll_handler",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "expected_change",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "official_assignment",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "id": "POR_ROLE_4",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Official availability changes who can plausibly absorb initiation and finishing, but the exact allocation remains unconfirmed.",
            "media_item_ids": [],
            "role": "primary_finisher",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "expected_change",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "insufficient",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [],
            "id": "POR_ROLE_5",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Direct role evidence was not available at cutoff.",
            "media_item_ids": [],
            "role": "off_ball",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "unknown",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "insufficient",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [],
            "id": "POR_ROLE_6",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Direct role evidence was not available at cutoff.",
            "media_item_ids": [],
            "role": "defensive_assignment",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "unknown",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Deni Avdija",
              "Donovan Clingan"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "insufficient",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [],
            "id": "POR_ROLE_7",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Direct role evidence was not available at cutoff.",
            "media_item_ids": [],
            "role": "development_priority",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "unknown",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          }
        ],
        "summary": "POR: current role allocation remains conditional on official availability and is not assigned an unvalidated point value.",
        "team": "POR"
      },
      {
        "roles": [
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Victor Wembanyama",
              "De'Aaron Fox"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "insufficient",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [],
            "id": "SAS_ROLE_1",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Direct role evidence was not available at cutoff.",
            "media_item_ids": [],
            "role": "primary_initiator",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "unknown",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Victor Wembanyama",
              "De'Aaron Fox"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "insufficient",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [],
            "id": "SAS_ROLE_2",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Direct role evidence was not available at cutoff.",
            "media_item_ids": [],
            "role": "secondary_initiator",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "unknown",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Victor Wembanyama",
              "De'Aaron Fox"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "insufficient",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [],
            "id": "SAS_ROLE_3",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Direct role evidence was not available at cutoff.",
            "media_item_ids": [],
            "role": "pick_roll_handler",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "unknown",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Victor Wembanyama",
              "De'Aaron Fox"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "insufficient",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [],
            "id": "SAS_ROLE_4",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Direct role evidence was not available at cutoff.",
            "media_item_ids": [],
            "role": "primary_finisher",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "unknown",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Victor Wembanyama",
              "De'Aaron Fox"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "insufficient",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [],
            "id": "SAS_ROLE_5",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Direct role evidence was not available at cutoff.",
            "media_item_ids": [],
            "role": "off_ball",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "unknown",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Victor Wembanyama",
              "De'Aaron Fox"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "insufficient",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [],
            "id": "SAS_ROLE_6",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Direct role evidence was not available at cutoff.",
            "media_item_ids": [],
            "role": "defensive_assignment",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "unknown",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          },
          {
            "alternative_explanation": "Minutes, opponent coverage, lineup combinations and game state can create the same proxy pattern.",
            "baseline_basis": "PACKET player logs/playtype and lineup rows are indirect proxies; no tracking or tagged video establishes the complete role.",
            "baseline_players": [
              "Victor Wembanyama",
              "De'Aaron Fox"
            ],
            "baseline_window": "2026-27 season through immutable PACKET cutoff",
            "change_basis": "insufficient",
            "evidence_ids": [
              "EV_INJURY_CURRENT"
            ],
            "expected_players": [],
            "id": "SAS_ROLE_7",
            "matchup_effect": "Role effect remains a conditional hypothesis and is not assigned a separate numeric margin adjustment.",
            "measurements": [],
            "mechanism": "Direct role evidence was not available at cutoff.",
            "media_item_ids": [],
            "role": "development_priority",
            "source_ids": [
              "PACKET",
              "INJ"
            ],
            "status": "unknown",
            "verification": "Verify starters, actual minutes, possessions initiated, pick-and-roll handling, shot locations, off-ball actions and primary defensive matchups."
          }
        ],
        "summary": "SAS: current role allocation remains conditional on official availability and is not assigned an unvalidated point value.",
        "team": "SAS"
      }
    ]
  },
  "rule_version": "1.0.0",
  "schedule_context": {
    "away": "Last packet game date 2026-11-23; two-day date-gap proxy, no B2B.",
    "home": "Last packet game date 2026-11-23; two-day date-gap proxy, no B2B."
  },
  "scheduled_tipoff_utc": "2026-11-26T03:00:00Z",
  "schema_version": "1.1",
  "score_intervals": {
    "away": [
      106,
      130
    ],
    "home": [
      100,
      124
    ]
  },
  "source_references": [
    {
      "applies_to": "SAS@POR game identity and schedule",
      "covers": [
        "game_id",
        "scheduled_tipoff_utc",
        "venue",
        "research",
        "evidence_trace"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T01:03:23Z",
      "source_id": "NBA",
      "title": "NBA official game page",
      "url": "https://www.nba.com/game/sas-vs-por-0022600063"
    },
    {
      "applies_to": "team strength, form, players, lineups, playtypes, shot zones and schedule",
      "covers": [
        "team_form",
        "schedule_context",
        "player_projections",
        "research",
        "data_utilization",
        "evidence_trace",
        "role_transition",
        "blowout_analysis"
      ],
      "grade": "official",
      "published_at_utc": "2026-11-25T02:26:10.993129Z",
      "retrieved_at_utc": "2026-11-26T01:03:23Z",
      "source_id": "PACKET",
      "title": "Immutable match packet 0022600063",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/main/match_packets/0022600063/480c926e119a35e5e6fc65c1ceec9ddf2a09521e045db364dd42e1fef9a3d0d0.json"
    },
    {
      "applies_to": "required anchors and key differences",
      "covers": [
        "research",
        "data_utilization",
        "evidence_trace"
      ],
      "grade": "official",
      "published_at_utc": "2026-11-25T02:26:10.993129Z",
      "retrieved_at_utc": "2026-11-26T01:03:23Z",
      "source_id": "BRIEF",
      "title": "Immutable research brief 0022600063",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/main/research_briefs/0022600063/480c926e119a35e5e6fc65c1ceec9ddf2a09521e045db364dd42e1fef9a3d0d0.json"
    },
    {
      "applies_to": "SAS@POR current availability",
      "covers": [
        "injury_status",
        "research",
        "media_intelligence",
        "data_utilization",
        "evidence_trace",
        "role_transition"
      ],
      "grade": "official",
      "published_at_utc": "2026-11-26T00:45:00Z",
      "retrieved_at_utc": "2026-11-26T01:03:23Z",
      "source_id": "INJ",
      "title": "NBA injury report 2026-11-25 7:45 PM ET",
      "url": "https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-11-25_07_45PM.pdf"
    },
    {
      "applies_to": "SAS/POR game context and attributed coach statement",
      "covers": [
        "research",
        "media_intelligence",
        "evidence_trace",
        "role_transition",
        "blowout_analysis"
      ],
      "grade": "official",
      "published_at_utc": "2026-11-25T02:45:31Z",
      "retrieved_at_utc": "2026-11-26T01:03:23Z",
      "source_id": "NBA_PREVIEW",
      "title": "NBA official Spurs-Trail Blazers preview",
      "url": "https://www.nba.com/game/sas-vs-por-0022600063"
    },
    {
      "applies_to": "SAS availability and coach context",
      "covers": [
        "research",
        "media_intelligence",
        "evidence_trace",
        "role_transition"
      ],
      "grade": "corroborated",
      "published_at_utc": "2026-11-25T02:45:31Z",
      "retrieved_at_utc": "2026-11-26T01:03:23Z",
      "source_id": "REUTERS_PREVIEW",
      "title": "Attributed Spurs-Trail Blazers preview",
      "url": "https://www.reuters.com/sports/basketball/spurs-hope-get-victor-wembanyama-back-against-trail-blazers--flm-2026-11-25/"
    }
  ],
  "synthetic": false,
  "system_version": "1.2.0",
  "team_form": {
    "away": {
      "last10": {
        "def_rating": null,
        "free_throw_rate": null,
        "net_rating": 15.424631018630533,
        "off_rating": null,
        "pace": null,
        "paint_points": null,
        "rebound_rate": null,
        "three_pct": null,
        "turnover_rate": null
      },
      "last5": {
        "def_rating": null,
        "free_throw_rate": null,
        "net_rating": 9.509934846829347,
        "off_rating": null,
        "pace": null,
        "paint_points": null,
        "rebound_rate": null,
        "three_pct": null,
        "turnover_rate": null
      },
      "season": {
        "def_rating": 106.3,
        "free_throw_rate": 0.2714546561168594,
        "net_rating": 12.3,
        "off_rating": 118.6,
        "pace": 98.6,
        "paint_points": null,
        "rebound_rate": 0.29207920792079206,
        "three_pct": null,
        "turnover_rate": 0.12678097078000483
      }
    },
    "home": {
      "last10": {
        "def_rating": null,
        "free_throw_rate": null,
        "net_rating": 3.1456432840515887,
        "off_rating": null,
        "pace": null,
        "paint_points": null,
        "rebound_rate": null,
        "three_pct": null,
        "turnover_rate": null
      },
      "last5": {
        "def_rating": null,
        "free_throw_rate": null,
        "net_rating": 3.35385101010101,
        "off_rating": null,
        "pace": null,
        "paint_points": null,
        "rebound_rate": null,
        "three_pct": null,
        "turnover_rate": null
      },
      "season": {
        "def_rating": 110.4,
        "free_throw_rate": 0.3276216586703221,
        "net_rating": 6.4,
        "off_rating": 116.8,
        "pace": 99.97,
        "paint_points": null,
        "rebound_rate": 0.28251748251748254,
        "three_pct": null,
        "turnover_rate": 0.15963945688005718
      }
    }
  },
  "venue": "Moda Center"
}
```
