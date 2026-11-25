# Blowout Analysis validation protocol

Primary: four separate binary events: home final margin >=10 and >=20; away final margin >=10 and >=20. Overtime included. Brier scores must beat a training-only unconditional reference on validation and test; report events and non-events; >=5 each is a preliminary engineering floor, not statistical proof. Research only, never automatically replace official rules.

Secondary: Q1–Q4 single-quarter and cumulative home-minus-away margins, regulation only. p10/p50/p90 are marginal quantiles, not independent paths and not additive. Evaluate coverage, median MAE and width. No interval if regulation period evidence is missing or held-out checks fail.

Forecast-residual cohort: first eligible frozen production forecast under the same rule with the v1 distribution contract, one per game, only results known before the next forecast cutoff. Chronological 60/20/20 by date, purge delayed outcomes. Minimum 60/20/40 usually requires ~200 or more games. No late forecast, no duplicate version weighting. Exact final and quarter probabilities remain unreported when evidence is insufficient.

Retrospective score-log benchmark is a separate experiment: a fixed pregame strength estimate based on prior dates only, using past per-game margins shrunk by five prior zero-margin games, and a fixed home +2 points. It must not be interpreted as calibration of frozen AI forecasts. No quarter estimates are inferred from final scores. No betting application, no raw source mirror.

Do not retune after inspecting test results. Future formal promotion requires a separately preregistered prospective study, uncertainty intervals, independent holdout, and owner approval under existing governance.
