# V1.8.9.1 schedule load research protocol

Reuse exact approved five-season canonical team-game cohort, 16 neutral and 2 estimator exceptions excluded only from the model targets and efficiency profiles, not the schedule histories. V1.8.9 selected PPP (interaction_without_efg) and V1.8.7 Pace are exact baselines; require prior validation/test MAEs to reproduce. Scope remains isolated research only.

## Date-level workload features

Use actual completed regular-season appearances strictly before each game date, including neutral and estimator-exception games. Reset workload history at season boundary; first appearance gets explicit first-game indicator and capped rest placeholder 7. Prior games in 4/7/14 calendar days exclude target day; back-to-back means last appearance one calendar day earlier; rest gap is day difference minus one, capped at seven. Prior seven-day overtime minutes are team-game extra duration, not player minutes. No playoffs/preseason, travel route, clock-hour rest, injuries or real fatigue measurements. Calendar timing is a proxy.

Pace model adds symmetric sum and absolute gap of side features to original team indicator ridge (lambda20, unweighted daily union of prior 30 team appearances). PPP model adds own-side and opponent-side load features to selected four-factor model (lambda20, normalized 60-day half-life weights); schedule features are calculated as of each historical row. Interaction adds both-B2B and B2B x opponent seven-day density terms. Keep all other inputs, sample definitions and training dates fixed. Separate pace-only/PPP-only, rest-only/density-only, joint, OT removal and interaction ablations. No target-day outcomes or durations enter predictors.

## Evaluation

12 frozen candidates, including no-change baseline. Descriptive 2022-23/2023-24, 2024-25 validation selects one by equal quarters of relative Pace MAE, mean relative home/away PPP MAEs, relative total MAE, relative margin MAE; 2025-26 previously seen exploratory evaluation. Report all results and paired day-bootstrap intervals, no multiplicity adjustment. Prespecified B2B groups, high density (at least one team played 4+ prior games in 7 days), same 1098 retrospective non-OT comparisons with score Ridge and prior blend. Neither actual OT status nor postgame fatigue is a deployable selector. Report both positive and negative changes. No official deployment, no prospective evidence, no market linkage, no row-level or coefficient persistence.
