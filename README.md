# NBA Adaptive Intelligence

A lightweight, source-backed NBA research system using online AI, GitHub memory, and reproducible evaluation. Research and paper simulation only; no live orders or real-money integration.

## Workflow

1. Read current state, approved rules, relevant knowledge and prior reviews.
2. Verify current pregame evidence; save a timestamped prediction before tipoff.
3. Record independently sourced actual results after the game.
4. Review errors and evaluate probabilities, score margins and totals.
5. Propose changes; validate on chronological held-out samples before approval.

## Planned layout

- `predictions/`: immutable, timestamped pregame records
- `results/`: verified game outcomes
- `reviews/`: error analysis
- `knowledge/`: dated team/player/tactical evidence
- `evolution/`: candidate, validated and rejected rule changes
- `calibration/`: reproducible evaluation
- `schemas/`, `prompts/`, `scripts/`, `tests/`: implementation

## Status

Repository bootstrap only. The MVP implementation, schemas, ingestion, evaluation and CI tests are not yet complete. See `AGENTS.md` and `SYSTEM_STATE.json` as they become available.

Do not store credentials, private data, or sensitive research records in a public repository. External data services are optional; validated file import must work without them.
