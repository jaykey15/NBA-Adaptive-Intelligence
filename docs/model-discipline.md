# Model discipline (audit 2026-12-19)

Status: uncalibrated prior. Historical frozen sample is ~21-22 games and
performed worse than a coin flip (Brier 0.2636); no parameter below is
fitted or validated. Probabilities are research references only.

## Three-layer structure (overview)

The prediction system is three layers chained together, not a single
formula competing with the market on accuracy:

1. **Model probability** — the margin formula and probability conversion
   below produce a model win probability from repository data (NetRtg,
   pace, injury, rest). This is the system's own view.
2. **Market comparison** — multi-book odds comparison, slow line-movement
   tracking and divergence review (see "Market comparison" below) put the
   model view next to the market consensus. A large divergence triggers a
   mandatory input review; it is a prompt to check for missing
   information, not evidence the market is wrong.
3. **Freeze and review** — predictions freeze at T-120 (120 minutes
   before tipoff) and are stored in the repository; after the game the
   result is reviewed (Brier / log loss vs market and baselines) so the
   frozen sample grows toward the 100+ games needed before any parameter
   calibration claim (see "Sample discipline").

Positioning: research system for model-vs-market divergence and
mispricing review, paper only, no trading. It does not claim to beat
closing market odds on raw accuracy (see backtest baseline below).

## Margin formula and probability conversion

Expected home margin:

    mu = 0.85 * (home NetRtg - away NetRtg) * avg_pace / 100
         + home_court (2.2; 0.0 neutral site)
         + injury_adjustment
         + rest_adjustment (back-to-back: -1.0 for the B2B team)
         + fg3_clash_adjustment (see matchup layer below)

- `avg_pace` is the mean of the two teams' pace; NetRtg/pace come from
  the warehouse core snapshot.
- `injury_adjustment` follows the injury rules below (only absences not
  already absorbed in the season baseline, single-team cap 3.0 points).
- `rest_adjustment`: a team on a back-to-back (second game in ~24h)
  takes -1.0 points; if both are on a B2B the adjustments cancel.
- `fg3_clash_adjustment` = clip(0.20 * fg3_clash, -0.5, +0.5) points,
  home perspective, from packet `matchup_features`
  (`mu_adjustment_fg3_clash`); omitted (not zero-filled from missing
  data) when fg3_clash is unavailable. Small-weight, capped,
  UNCALIBRATED prior — see matchup layer below for evidence.

Home win probability:

    p = 0.50 + 0.90 * (Phi(mu / 13.5) - 0.50), clipped to [0.18, 0.82]

where Phi is the standard normal CDF and 13.5 is the margin SD in
points. The 0.90 shrinkage applies to the probability (toward 0.50)
after the CDF, not to the NetRtg term.

## Probability conversion (use repository discipline, not ad-hoc)
- Home-court adjustment: +2.2 points (0.0 neutral site).
- Margin SD: 13.5 points.
- Shrinkage: 0.90 toward 0.50 after the normal CDF.
- Truncation: final probability clipped to [0.18, 0.82].
- Do not use SD=12 / HCA=2.5 / unshrunk conversions; they are
  systematically more extreme than this discipline.

## Backtest baseline (2026-12-19, walk-forward)

Walk-forward backtest on repository team_log data: each game uses only
prior games (rolling NetRtg/pace, same-day games updated as a batch, no
look-ahead). Main sample n=240 (both teams >=10 prior games,
2026-11-09 to 2026-12-17). Neither variant includes injury or rest
terms; the comparison isolates the probability-conversion discipline.

| Model | Hit rate | Brier | Log loss |
|---|---|---|---|
| Old conversion (SD 12 / HCA 2.5, unshrunk) | 62.9% | 0.2373 | 0.6792 |
| Current discipline (SD 13.5 / HCA 2.2 / 0.90 shrink / clip) | 64.2% | 0.2294 | 0.6502 |
| Coin flip | 49.6% | 0.2500 | 0.6931 |
| Home-win prior | 50.4% | 0.2510 | 0.6952 |

- Current-minus-old Brier difference -0.0079, bootstrap 95% CI
  [-0.0135, -0.0017] (excludes 0); same conclusion at >=5 prior games
  (n=319: 0.2223 vs 0.2290). Margin MAE 11.38 points.
- Calibration is still overconfident (favorites overestimated), just
  much less than the old conversion. Parameter scans all point toward
  "still not conservative enough", but tuning on n=240 is overfitting;
  parameters are not changed on this evidence.
- Market reference: no per-game historical odds exist in the repository
  for this season; prior-season closing odds in the market archive give
  Brier ~0.193-0.197 and ~69.8% hit rate (opening ~0.198-0.202).
  Different-season samples, magnitude reference only: the model trails
  the market by roughly 0.03 Brier / 5-6 hit-rate points, mainly from
  information the market already prices (SOS, injuries, starters).
- Injury term is NOT backtested: the injury feed was connected
  2026-12-19 and only a current snapshot exists; there are no
  historical pre-game injury records, and backfilling today's list into
  past games would be look-ahead bias. The injury adjustment, 3-point
  cap and status factors are unvalidated until frozen predictions with
  injury inputs accumulate. Rest/back-to-back was likewise excluded
  from this backtest.

## Injury adjustment
- Supplemental `expected_absence_cost_points` is an incremental estimate
  ("not automatic adjustment"), never an automatic deduction.
- Only deduct absences NOT already absorbed in the season baseline
  (new/recent absences). Long-term absences already in NetRtg: no
  additional deduction (avoid double counting).
- Players not in the team's season baseline (e.g. trade-pending
  arrivals who have not played for the team) must not be deducted from
  that team; directionally wrong.
- Single-team injury adjustment cap: 3.0 points.
- Status factors: Out 1.0, Doubtful 0.85, Questionable/Day-To-Day 0.5,
  Probable 0.15, Available 0. Unknown status is not charged.

## Market divergence review (mandatory)
If model margin differs from market-implied margin by >4 points, or the
model and market disagree on the favorite, complete this checklist
before freezing and record it:
1. Schedule strength (SOS) — see limitation below.
2. Injury attribution: baseline-absorbed? trade-pending? core GTD
   missing from the cost?
3. Rest/back-to-back, travel, altitude.
4. Confirmed starters vs expected; late status changes.
5. Snapshot ages (core stats, injury, odds) and odds tipoff match.

## Known limitation: NetRtg has no SOS adjustment
Season NetRtg is not adjusted for opponent strength; weak-schedule
teams are inflated and strong-schedule teams deflated (audit example:
LAL@DEN 2026-12-20, ~3.3 points of the model/market gap).
No validated SOS field exists in the current packet. An opponent
win-rate approximation is a candidate only — it must be validated on
held-out games before use; until then, flag SOS as an explicit unknown
in divergence reviews instead of inventing an adjustment.

## Sample discipline
Stabilize frozen predictions + reviews to 100+ games before any
parameter calibration claim. Report Brier/log loss vs market and
simple baselines with sample size.

## Market comparison, slow tracking, divergence review
`scripts/market_compare.py` compares multiple books per game
(Action Network public API books + ESPN pickcenter DraftKings):
per-book de-vigged probabilities, median consensus, best home/away
prices, spread/total ranges and dispersion. Odds snapshots ride the
supplemental cadence (hours), so line movement is first-snapshot ->
latest-snapshot slow tracking, not minute-level sharp-money
detection. `divergence_review` flags model-vs-consensus gaps
(>=8 probability points, >=4 spread points, or opposite favorite)
and emits the review checklist above; divergence is a prompt to
review inputs, not evidence the market is wrong. Paper research
only, no trading.

## Matchup / style-clash layer (fg3 clash small-weight in mu; rest observation only, 2026-12-19)

Packets carry `matchup_features` (scripts/matchup_features.py): each
team's style (three-point and rim frequency/accuracy from shot zones,
FTA rate, turnover and forced-turnover rates, offensive/defensive
rebounding, pace, coach rotation size and minute concentration from
player logs) plus home-perspective clash terms (fg3_clash, rim_clash,
fta_clash, tov_clash, rebound_clash, pace/rotation diffs). Use them in
divergence review to explain *how* a matchup could break (e.g. a
three-heavy team vs weak perimeter defense, short rotation vs pace).

Backtest verdict: NO robust margin gain for the full feature set.
Compromise adopted (owner decision 2026-12-19): the three-point
clash term — the only feature that helped consistently across
seasons, and only slightly — enters mu at small weight:
fg3_clash_adjustment = clip(0.20 * fg3_clash, -0.5, +0.5) points.
fg3_clash units are (3P frequency x opponent 3P% deviation from
0.36) x100, home perspective, typical |value| ~1-2, so the term
usually moves mu by ~0.2-0.4 points and never more than 0.5. The
0.20 coefficient is a shrunk, uncalibrated prior, not a fitted
optimum; do not raise it on current-season evidence alone. All
other clash/rotation features remain descriptive observation only
(no mu term) pending re-validation on 100+ frozen games.
Walk-forward (rolling prior-games only, same-day batch update,
both teams >=10 prior games, ridge on residual margin):
- Current season to 2026-12-17 (n=242): baseline hit 64.5%,
  Brier 0.2283 in this replication (official baseline 64.2% / 0.2294,
  n=240); matchup+rotation trained on prior two seasons: hit 64.9%,
  Brier 0.2245.
- Prior-season holdout (train 2024-25, test 2025-26, n=1071):
  baseline hit 69.6%, Brier 0.2049; matchup+rotation hit 69.9%,
  Brier 0.2052 (worse). Within-season walk-forward likewise mixed
  across seasons; only the three-point clash terms helped consistently
  and by a small amount.
Style is already largely priced into NetRtg and market odds, which
is why the full set does not help and the fg3 term is kept small
and capped. Revisit the observation-only features, and the fg3
coefficient, only with 100+ frozen games or a pre-registered
single-feature test; do not tune clash coefficients on the current
sample. Like an alpha factor, a current-season-only gain (n=242)
without cross-season stability is treated as likely overfit noise,
not evidence to scale up.

## Shortboard review 2026-12-19 (SOS / calibration / archive / freshness)

### SOS adjustment: tested, NOT adopted
SRS-style opponent adjustment (r = m + W*r on pre-game data only,
walk-forward, both teams >=10 prior games) was backtested against the
baseline above. Replication sample n=242: baseline hit 64.5%,
Brier 0.2283; full SRS hit 59.9%, Brier 0.2326; damped/blended
variants all worse in both halves. Paired bootstrap: delta Brier
+0.0042, 95% CI [-0.0010, +0.0096], P(better)=5.6%. Prior full
seasons (n=1071 each) were neutral-to-negative. Early-season opponent
strength estimates are noisier than the signal. Conclusion: no SOS
term in mu; the "no validated SOS field" todo is closed as
tested-and-rejected. Divergence review still eyeballs schedule
manually. (Existing opponent_ridge_v1 snapshot stays research-only.)

### Calibration: keep parameters, accumulate sample
Platt/isotonic on the 240-game backtest, time-split out-of-sample:
Platt Brier improvement -0.0037/+0.0001/rolling -0.0011 (weak,
sign-unstable); isotonic overfits (hit rate -3pp, log loss explodes)
and must not be used. Shrinkage and SD are not separately
identifiable. Calibration direction flips by season phase (early
season overconfident, late season underconfident in prior seasons),
so a global refit now would likely be reversed by mid-season.
Decision: keep shrinkage 0.90 / SD 13.5. Revisit at ~500 frozen
games, preferring shrinkage that decays with games played over a
global Platt/isotonic map.

### Injury archive for future backtest
Injury term still cannot be backtested (no historical pre-game
records; backfilling is look-ahead). From 2026-12-19 every
supplemental snapshot is immutable under warehouse/supplemental/
and indexed in warehouse/index.json `supplemental_history`
(path, generated_at_utc, sha256, injury row count, original
context_generated_at_utc, carried-forward pointer). Fetch failures
append a tombstone entry (path=null) so "no data" is distinguishable
from "no injuries". scripts/supplemental_archive.py provides as-of
selection for future injury backtests once enough frozen sample
accumulates.

### Snapshot freshness
packet context now carries context_age_hours_at_tipoff and
freshness_warning (>12h recheck injury/odds, >36h stale). The 36h
attach gate remains. Warehouse runs 16:25/17:25 CST only, so the
04:50 batch uses a ~11.5h-old supplemental snapshot; adding a
03:25 CST warehouse cron (UTC '25 19 * * *', optionally '25 21'
for late games) requires editing .github/workflows/warehouse.yml,
which the Muse GitHub App cannot do -- owner must edit via web UI.
