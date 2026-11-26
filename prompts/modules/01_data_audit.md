# 01_data_audit

Lock exact game_id/home/away/tip and read only its reports/automation/matchups/<game_id>.json or the corresponding index entries; load that game's immutable full PACKET and BRIEF. Follow pregame matchup_scope contract and verify official current player affiliations independently from historical logs. Compare original source timestamps and latest game dates to official schedule. Copy all required_anchors verbatim into the nine audit modules, not rounded. Every module has interpretation and limitations. No data => unavailable and empty values. Verify current injury report separately, never infer availability from empty injury history. Block stale sources; no repeated refresh if permissions pending.

### Evidence lifecycle
Read evidence_lifecycle.md and knowledge_reuse.md. Record actual packet anchors, source timestamps and prior evidence IDs; do not equate a file reference with data use.
