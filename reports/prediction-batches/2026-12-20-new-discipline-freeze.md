# 2026-12-20 新纪律首批冻结预测（2026-12-19T21:00:04Z UTC 冻结）

公式与纪律见 docs/model-discipline.md；参数未校准，回测 n=240 命中 64.2%、Brier 0.2294，市场参照约 69.8%/0.195。70% 为目标未达到。本批为新纪律累计样本起点（4 场），不混提前版/旧 22 条。研究用，不下注。

数据时效：核心包 index 2026-12-19 22:26 CST（paired_games 410，统计截至 12-18）；supplemental/context 23:03 CST（冻结时约 5.9 小时旧，含 matchup_features 与 8 家 market_compare、6 个历史快照）；ESPN 04:54–04:57 CST 交叉核对伤病与 DraftKings 赔率（首发 ESPN 未公布）。dispatch 分支最新提交停在 12-14，无新批次，赛程以 schedules/2026-12-20.json + ESPN 为准。

## POR @ CHA（0022600396，北京时间 2026-12-20 07:00）
- 模型：mu=-8.29（主队视角），POR 胜率 70.7%（主队 29.3%）
- 输入：NetRtg 主 -5.15 / 客 3.20，avg pace 97.2，基础项 -6.89，主场 +2.2，伤病 -3.00，休息 -1.00，三分克制 +0.41
- 伤病：CHA: Brandon Miller GTD (ESPN 04:55) expected cost 1.75 + Coby White Day-To-Day (ESPN Preview only, not Gamecast; impact est. ~3.3 x0.5=1.63 from packet logs 18.1ppg) -> team cap 3.0. Kon Knueppel Out unweighted, 1 game played, baseline-absorbed, 0. POR: Lillard Out (last played 2026-11-25) and Holiday GTD (last played 2026-12-03), Sharpe/Krejci/Yang long-term or unweighted -> baseline-absorbed, 0; Holiday return is upside risk not counted.
- 休息：CHA back-to-back (23h tip-to-tip) -1.0; POR 47h.
- 市场：packet 8 家共识主队 38.2%（让分中位主 +4.5，总分中位 211.5，最优主价 +156 (actionnetwork_book_30)，最优客价 -179 (espn_pickcenter_draft kings)）；移动：6 snapshots 2026-12-19T05:05Z->15:04Z consensus home 38.88%->38.17% (-0.71pp), spread flat +4.5。ESPN 04:56 DraftKings 主 +136 / 客 -162，去水主队 40.7%，让分主 +3.5，总分 213.5。模型-市场差 -11.4pp（vs packet 共识 -8.9pp）
- 提前版：mu -5.2, POR 66.8% (old params)；变化拆分：HCA 2.5->2.2 (-0.3), fg3 clash new (+0.41), injury+rest now -4.0 vs early implied -0.81 (-3.19: Miller/Coby GTD cap + B2B), probability conversion sigma13.5/shrink0.90

## ORL @ ATL（0022600397，北京时间 2026-12-20 08:00）
- 模型：mu=+4.16（主队视角），ATL 胜率 60.9%（主队 60.9%）
- 输入：NetRtg 主 2.03 / 客 0.54，avg pace 99.1，基础项 +1.26，主场 +2.2，伤病 +0.00，休息 +1.00，三分克制 -0.29
- 伤病：ATL: Jalen Johnson Out (last 2026-12-12, cost 3.72) + Aaron Wiggins Out (last 2026-12-17, cost 2.51) -> cap 3.0; McCollum/Gueye/Newell/Veesaar long-term/unweighted 0. ORL: Franz Wagner Out (last 2026-12-12, cost 4.43) + Wendell Carter Jr. GTD (cost 1.42) -> cap 3.0; Banchero (2 games, Oct) / Isaac / Penda / Nelson baseline-absorbed or unweighted 0. Net 0.
- 休息：ORL back-to-back (23.5h) -> home +1.0; ATL 46h.
- 市场：packet 8 家共识主队 62.2%（让分中位主 -4.5，总分中位 216.5，最优主价 -166 (actionnetwork_book_30)，最优客价 +160 (actionnetwork_book_69)）；移动：6 snapshots consensus home 61.73%->62.15% (+0.42pp), spread flat -4.5。ESPN 04:56 DraftKings 主 -173 / 客 +145，去水主队 60.8%，让分主 -4.5，总分 216.5。模型-市场差 +0.1pp（vs packet 共识 -1.3pp）
- 提前版：mu +5.4, ATL 67.4% (old params)；变化拆分：HCA -0.3, fg3 clash -0.29, injury net 0 vs early implied +0.64 (-0.64, both teams cap-bound), conversion shrink

## CHI @ DAL（0022600398，北京时间 2026-12-20 09:00）
- 模型：mu=+7.32（主队视角），DAL 胜率 68.5%（主队 68.5%）
- 输入：NetRtg 主 1.23 / 客 -3.71，avg pace 100.0，基础项 +4.19，主场 +2.2，伤病 +0.00，休息 +1.00，三分克制 -0.08
- 伤病：DAL: Kyrie Irving Out (last 2026-12-16, cost 3.51) + P.J. Washington Out (last 2026-12-14, cost 2.94) -> cap 3.0; others long-term/unweighted 0. CHI (ESPN 04:55, new vs packet): Jalen Smith GTD, Tre Jones GTD, Patrick Williams GTD, Noa Essengue GTD (cost 0.35), Drake Powell GTD unweighted/not in logs; Smith/Jones/Williams impact est. from packet logs (~0.18xppg) x0.5 GTD = ~1.15+1.09+0.58, total with Essengue ~3.17 -> cap 3.0. Caleb Wilson Out unweighted, last 2026-11-11, absorbed 0. Net 0.
- 休息：CHI back-to-back (24h) -> home +1.0; DAL 49h.
- 市场：packet 8 家共识主队 66.9%（让分中位主 -6.5，总分中位 227.5，最优主价 -225 (actionnetwork_book_71)，最优客价 +210 (actionnetwork_book_69)）；移动：6 snapshots consensus home 67.78%->66.87% (-0.91pp), spread flat -6.5 (brief -5.5 at 14:26Z snapshot)。ESPN 04:56 DraftKings 主 -238 / 客 +196，去水主队 67.6%，让分主 -6.5，总分 227.5。模型-市场差 +1.0pp（vs packet 共识 +1.7pp）
- 提前版：mu +5.0, DAL 66.3% (old params)；变化拆分：HCA -0.3, fg3 clash -0.08, injury net 0 vs early -2.69 (+2.69: ESPN CHI GTD cluster now cap-bound, offsetting DAL cap), conversion shrink

## LAL @ DEN（0022600399，北京时间 2026-12-20 10:00）
- 模型：mu=-0.20（主队视角），LAL 胜率 50.5%（主队 49.5%）
- 输入：NetRtg 主 -0.91 / 客 6.02，avg pace 99.3，基础项 -5.85，主场 +2.2，伤病 +1.89，休息 +1.50，三分克制 +0.06
- 伤病：LAL: Luka Doncic OUT confirmed ESPN 04:55 (packet only had RotoWire questionable proxy 50%; no packet weight, impact >> cap) + Matisse Thybulle GTD cost 0.82 -> team cap 3.0 binds and likely under-deducts Doncic. DEN: Trevon Brazile Out cost 1.11 (last 2026-12-17). Rui Hachimura / Derrick Jones Jr. / Kris Dunn: trade arrivals, NOT in DEN season baseline, cleared to debut for DEN per ESPN news 04:55 -> no deduction; their addition is unquantified upside for DEN not in mu. Jokic not on injury report. Net injury adj = -1.11 + 3.0 = +1.89.
- 休息：LAL back-to-back (25h) at altitude in Denver -> home +1.5 (1-2 range); DEN 48h.
- 市场：packet 8 家共识主队 64.3%（让分中位主 -5.5，总分中位 233.5，最优主价 -141 (actionnetwork_book_30, stale outlier; most books -197..-215)，最优客价 +176 (actionnetwork_book_69)）；移动：6 snapshots consensus home 58.24%->64.31% (+6.07pp), spread -3.5->-5.5, total 231.5->233.5; ESPN 04:56 further to DEN -7.5。ESPN 04:56 DraftKings 主 -264 / 客 +217，去水主队 69.7%，让分主 -7.5，总分 231.5。模型-市场差 -20.2pp（vs packet 共识 -14.8pp）
- 提前版：mu -3.8, LAL 62.5% (old params, incl. erroneous DEN deductions); audit-corrected DEN ~54%；变化拆分：HCA -0.3, fg3 clash +0.06, injury+rest now +3.39 vs early implied -0.45 (+3.84: Doncic OUT cap, altitude B2B, no deduction for DEN trade arrivals), conversion shrink

## 分歧复核

- 0022600396：TRIGGERED vs ESPN live market: model CHA 29.3% vs ESPN devig 40.7% (-11.4pp), mu -8.29 vs market margin -3.5 (diff 4.8). Review: SOS not adjusted (known limitation); injury attribution - Miller GTD + Coby White DTD (Preview-only, conflicts with Gamecast absence) cap-bound CHA deduction may overstate if either plays; Holiday GTD return upside for POR not counted (baseline-absorbed); CHA B2B counted; starters unconfirmed; packet consensus 38.2% at 23:03 CST moved toward CHA by 04:56 (POR -4.5->-3.5) suggesting market expects Miller/Holiday availability better than model assumption. Observation layer: fg3 clash +0.41 already in mu; rim clash +2.05 favors CHA (observation only). Retain model, flag high risk; divergence is review prompt, not evidence market is wrong.
- 0022600397：Not triggered: model ATL 60.9% vs ESPN 60.8% (+0.1pp), vs packet consensus 62.2% (-1.3pp). Both teams injury cap-bound; Carter GTD swing inside cap. fg3 clash -0.29 in mu.
- 0022600398：Not triggered vs ESPN: model DAL 68.5% vs ESPN 67.6% (+1.0pp), vs packet consensus 66.9% (+1.6pp). Key swing: CHI GTD cluster (Smith/Jones/Williams/Essengue/Powell) - if most play, CHI cost falls below cap and mu drops toward ~5; if most sit, cap stands. fg3 clash -0.08 in mu.
- 0022600399：TRIGGERED, largest: model DEN 49.5% vs ESPN devig 69.7% (-20.2pp), mu -0.20 vs market margin +7.5 (diff 7.7), favorite direction differs from ESPN market. Review: (1) SOS - LAL NetRtg +6.02 unadjusted for schedule strength, discipline doc cites ~3.3pts of this gap as SOS; (2) injury cap 3.0 under-deducts Doncic OUT (36.4ppg) - true cost above cap; (3) DEN trade arrivals Hachimura/Jones/Dunn debut, not in DEN baseline, unquantified DEN upside; (4) LAL B2B at altitude +1.5 counted; (5) Jokic not on injury report; starters unconfirmed; (6) market moved DEN -3.5->-5.5 (packet history) ->-7.5 (ESPN 04:56) on Doncic news, snapshot freshness explains part. Observation: fg3 clash +0.06 in mu; rim clash +1.20 DEN, rebound clash -0.08, tov clash +0.05 (observation only). Retain model per discipline (do not force to market), flag very high risk / model likely underrates DEN for stated structural reasons.

## 局限

- Uncalibrated parameters (0.85, HCA 2.2, sigma 13.5, shrink 0.90, fg3 0.20, injury cap 3.0, rest -1.0/altitude 1.5); injury term not backtested (no historical pregame injury records).
- NetRtg has no SOS adjustment; unweighted absences (Knueppel, Sharpe, Banchero, Isaac, Penda, Wilson, Powell, etc.) treated as baseline-absorbed/unknown, not zero-impact proof.
- Starters unconfirmed on ESPN; packet RotoWire expected lineups incomplete for CHA/ORL/DEN/LAL (4 listed).
- Core stats through 2026-12-18; supplemental 23:03 CST; odds slow snapshots (hours) cannot catch minute-level sharp moves; ESPN odds at 04:56 CST used for live comparison, packet 8-book consensus is 23:03 CST.
- GTD players (Miller, Coby White, Holiday, Carter, CHI cluster, Thybulle) are swing factors inside/above caps; freeze is pre-lineup-confirmation.
- This batch file is the external-executor frozen receipt via PR; it is not a schema-1.1 inbox prediction import (full 10-module V2.0.2 record not generated in this run).
