# 01_data_audit

Read current main warehouse/index.json and warehouse/research_index.json; load immutable full PACKET and BRIEF. Compare original source timestamps and latest game dates to official schedule. Copy all required_anchors verbatim into the nine audit modules, not rounded. Every module has interpretation and limitations. No data => unavailable and empty values. Verify current injury report separately, never infer availability from empty injury history. Block stale sources; no repeated refresh if permissions pending.
