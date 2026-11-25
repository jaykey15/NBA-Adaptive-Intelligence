# V1.8.9 Four Factors incremental historical study

Owner requested the next research version. Reuse the exact canonical admitted V1.8.7–1.8.8 dataset and the V1.8.8 selected 30-game, 60-calendar-day half-life, lambda20 baseline. No new raw source or deployment permission.

## Feature definitions and timing

For each team in each completed eligible game:
- eFG=(FGM+.5*3PM)/FGA
- ORB rate=ORB/(ORB+opponent DRB)
- TOV rate=TOV/(FGA+.44*FTA+TOV)
- FTr=FTA/FGA (attempt rate, not made free throws)
 
Before each game's calendar date, form weighted offensive and allowed profiles over at most 30 previous eligible appearances. Weight each by 2^(-age_days/60), add five pseudo-games at fixed reference centers [.53,.25,.13,.25]. Divide by fixed feature scales [.05,.06,.035,.09] after centering. Pair each offensive profile with opponent allowed profile. Interaction is their centered standardized product; not a causal effect. Missing early history uses fixed centers. All historical feature rows are computed as of their own date, not recomputed from the current forecast date. No same-day updates.

## Models and scoring

All direct models preserve V1.8.8 team offense/defense/home indicator design and weighted daily fit. Keep the V1.8.7 Pace prediction fixed. Compare baseline, four single-factor models, all additive, all interaction, four leave-one-factor-out variants, and a mediated model. The latter forecasts factors with a multi-response ridge, stores forecasts transiently, then learns PPP residual from earlier forward-generated predictions; the outcome game's actual factors never enter pregame features. Require earlier OOF history, no in-sample predicted factors in the second-stage fit. Factor forecasts compared to average of lagged offense/allowed profiles. Separate report for factor errors, bounds, and incremental PPP/score performance.

Select one candidate by 2024-25 joint objective (half mean relative home/away PPP MAE, half relative margin MAE), with baseline in candidate list. Report all results, including negative ablations; 2025-26 is already seen, exploratory. Compare same 1,098 retrospective non-OT games to fixed score Ridge and prior blend; not a pregame filter. No prospective performance claims. Historical same-day block intervals exploratory, no multiplicity correction. No raw rows, per-game forecasts or learned coefficients committed. Preserve failed first receipt; retry corrects reporting import only, not model/selection configuration.
