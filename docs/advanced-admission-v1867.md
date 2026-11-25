# V1.8.6.7 — advanced data admission and runnable isolated evaluation

This patch does not approve any data source. It does not download an advanced asset, change production rules, or train on historical advanced data.

## Remaining blocker

The five pinned SDV score-only files have schema coverage, but no authorization for advanced statistical values, no 60-game advanced reconciliation, and no advanced model fit. The 66/66 development-fixture comparison is not annual-release validation.

Rechecked alternatives: [Discovery Lab NBA](https://discoverylab.sportsdata.io/personal-use-apis/nba) advertises free previous-season schedules, rosters and results, not five complete seasons of team box scores; its [terms](https://discoverylab.sportsdata.io/terms-of-service) do not establish this wider use. [Hugging Face player game logs](https://huggingface.co/datasets/Sangameshsb/nba-game-logs) explicitly distinguish the CC0 packaging from NBA underlying terms; player rows also cannot alone establish nonplayer team turnovers. Neither is admitted. No account, purchase, credential, or payload was created.

## Correct the reference contract

The previous advanced reference validator only accepted an ordinary NBA game URL, inconsistent with the verified distinction between player turnovers and FINAL BOX TOT TO. New references require:

- source_url: official statsdmz.nba.com/pdfs/YYYYMMDD/YYYYMMDD_*.pdf (local game date).
- identity_url: separate official NBA game page with exact 10-digit game ID.
- reference_kind=official_final_box_pdf; verification_status=verified_official_final_box_pdf.
- Actual retrieval time, SHA-256 of PDF bytes and evidence_location of FINAL BOX including TOT TO and minutes.
- overtime_periods, both team_minutes, duration_minutes; require both sides 240+25*k and duration 48+5*k.
- Explicit stat_scope from V1.8.6.4 and venue_type (home_court or neutral).
- All canonical statistical fields and fixture labels; check each against actual source, not just URL. Program only checks metadata and consistency; human verification of report content/digest and actual site is still necessary.

No fabricated reference hashes, no ordinary player sum as substitute. Full quality and fixed random/OT sampling remain mandatory.

## Offline entrypoint

After independently confirming scope, a reviewed registry approval in config/pace_source_review_v1861.json must pin approval_id, status=approved_private_noncommercial_ml, canonical asset_sha256 and reference_sha256 (records.encode), license_evidence_url, upstream_scope_evidence_url, and input_assets (each exact source URL + raw SHA-256). Underlying source files and adapter provenance must be independently verified before registering canonical inputs. Registry is currently empty; never create a synthetic approval in main.

Prepare authorized canonical games and official references JSON outside the repository. Run:

    python scripts/advanced_training.py --approval-id APPROVAL_ID --games /local/games.json --references /local/refs.json

Only after acceptance, rerun with --evaluate. This repeats digest/full quality/sample checks. No network fetching or production writes. Neutral games are included in validation but excluded from oriented fitting and evaluation; unresolved venue blocks admission, not silently guessed. Keep same frozen chronology and fixed protocol (league mean, raw team averages, opponent-adjusted team effects). Existing historical seasons remain exploratory and not fresh independent validation. The output is aggregate research JSON to stdout. No automatic promotion.

Synthetic regression tests cover blocked input access, digest mismatch, missing venue, failure before model fit, neutral exclusion, invalid reference provenance and duration. These are not actual historical training results.
