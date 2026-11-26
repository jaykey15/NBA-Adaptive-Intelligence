# V1.9.0.2 player information bottleneck diagnostic

Reuse exact admitted five-season team and player digests and three verified official seconds overlays. No new sources, no persistent player rows, no production or market linkage. Require 1.9.0.1 minute metrics, team baseline and selected form_rotation score metrics to reproduce on the identical 1037 validation and 1040 historical test games.

## Oracle controls
1. Team-only V1.8.9.3 baseline, and original learned rotation + form_rotation residual correction.
2. Positive-minute participant oracle: restrict candidate set to actual participants, including previously unseen players; calculate each player's same prior-only features, apply same historical rotation ridge and allocate 240 regulation-equivalent minutes. No observed target-game minutes used as weights.
3. Minute oracle: use actual regulation-equivalent allocation, with same historical rate features and same original score residual coefficients.
4. Separate chronological refits for participant and minute oracle features, identical 180-day windows, lambda and minimum samples. Coefficients fit only on earlier game days, never on current outcomes. These are hypothetical postgame-information models, not pregame models or mathematically guaranteed upper bounds.
5. Value representation probe: subtract from the weighted historical rate vector the same rates weighted by previous team game's minutes, retaining rotation change and concentration. Compare historical predicted versus actual allocations with the same rolling residual fits. This isolates one relative roster-change representation from absolute rates; it does not estimate causal player impact or exhaust possible value models.
6. No target-day actual player shooting/scoring rates, plus-minus, injury facts, or current-box performance in model features. Actual participants and minutes may depend on game score and game events; actual participation is not identical to pre-tip availability. 2025-26 historical test already examined. No selection of new candidate, no deployment. Paired date-block bootstrap comparisons exploratory, no multiplicity adjustment. Preserve all negative findings.
