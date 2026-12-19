# Model discipline (audit 2026-12-19)

Status: uncalibrated prior. Historical frozen sample is ~21-22 games and
performed worse than a coin flip (Brier 0.2636); no parameter below is
fitted or validated. Probabilities are research references only.

## Probability conversion (use repository discipline, not ad-hoc)
- Home-court adjustment: +2.2 points (0.0 neutral site).
- Margin SD: 13.5 points.
- Shrinkage: 0.90 toward 0.50 after the normal CDF.
- Truncation: final probability clipped to [0.18, 0.82].
- Do not use SD=12 / HCA=2.5 / unshrunk conversions; they are
  systematically more extreme than this discipline.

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
