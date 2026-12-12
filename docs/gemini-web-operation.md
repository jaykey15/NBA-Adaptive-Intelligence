# Gemini Web + GitHub Automatic Render Operation (Scheme A)

本规范用于以 **Gemini 网页端（通过远程 GitHub MCP）+ GitHub Actions 确定性渲染入库** 替代原 ChatGPT 自动研究执行端，实现 **0 付费 API 调用、0 Antigravity 额度消耗、0 新增 Workflow**，同时完整保留 V2.0.2 全部数据、时效、人员归属、反证、账本对账与历史保护门禁。

---

## 一、职责边界（严禁降级）

1. **Gemini 网页端负责全部真实取证与语义推理**：
   - 通过 GitHub MCP 读取最新 `main` 的 `schedules/`、`jobs/`、`reports/automation/latest.json` 及最新 `warehouse` 提交中的 `research_briefs/<game_id>/<sha>.json`。
   - 赛前实时联网核查：NBA 官网赛事页（确认 `game_id`、主客与 `scheduled_tipoff_utc`）、两队 NBA 官网 Roster（`https://www.nba.com/team/<TEAM_ID>/roster`）、距截止 6 小时内的最新 NBA 官方伤病报告 PDF，以及双队 4 渠道 × 4 时段媒体情报。
   - 完成 01–10 阶段完整推理、`matchup_scope` 球员归属定位、`evidence_trace` 分差账本与预注册数值检验、七类 `role_transition`（无直接 tracking 证据时如实标 `unknown` / `insufficient`，且不关联带 `margin_delta` 的证据项）及可选的 30 场 `execution_receipt`。
2. **复用既有 `File import`（`.github/workflows/import.yml`）完成确定性编译与原子入库**：
   - `import.yml` 原生已监听 `jobs/import-requests/*.json`，且已绑定 `nba-main-archive-writer-${{ github.ref_name }}` 串行队列（`cancel-in-progress: false`, `queue: max`），无需新增第四个归档写入工作流。
   - 当 Gemini 网页端通过 MCP 推送单文件 `jobs/import-requests/draft-<unique-stem>.json`（保留 `retry-*.json` 供原导入重试机制使用），`scripts/cloud_import.sh` 先调用 `scripts/compile_gemini_draft.py`：
     - 从本库不可变 `match_packets` / `research_briefs` 原样填入 9 模块浮点锚点（若命中允许的 `limited_shot_coverage` 则自动隔离 `shot_zones`）；
     - 计算实时 `blowout_analysis.distribution`，同步所有 `null` 路径至 `missing_data`，并调用 `research.narrative(d)` 逐字节生成 `analysis_markdown`；
     - 内存预检（含 `forecast_coherence`、`preflight_inbox`、全套 V2.0.2 门禁及 `execution_quality` 回执校验）**100% 通过后**，才写入 `inbox/draft-<unique-stem>.json`，随后同事务由 `ingest.py` + `nba.py check` + `reindex_courtside.py` 冻结并发布回执；校验失败仅写入 `reports/imports/gemini-drafts/draft-<unique-stem>.json`，绝不污染 `inbox/` 或修改历史记录。

---

## 二、草案精简字段约定（`jobs/import-requests/draft-<unique-stem>.json`）

外层支持 `{"kind": "prediction" | "review" | ..., "data": {...}, "execution_receipt": {...}}`：

- `source_references` 中 `PACKET` 与 `BRIEF` 的 `url` 可填 `"auto"`（编译器按 `game_id` 与 `packet_sha256` 绑定并校验 SHA-256）。
- `data_utilization`：
  - `packet_sha256`、`source_freshness` 可填 `"auto"`；
  - `modules` 支持直接传 `{module_name: {"interpretation": "...", "limitations": "..."}}` 字典，编译器自动补齐 60+ 项未四舍五入锚点与 `used/unavailable` 状态。
- `evidence_trace.items[*].anchor_paths` 可填 `["auto"]`，自动展开对应模块的有效审计锚点（被隔离或空模块自动解析为 `[]`）。
- `blowout_analysis.favorite` 与 `blowout_analysis.distribution` 可填 `"auto"`。
- `analysis_markdown` 可省略或填 `"auto"`，由 `narrative(d)` 统一生成。
- 赛后 `kind: "review"` 中，`evidence_review.checks[*].numeric_result` 可填 `"auto"`，由编译器对照原冻结 `numeric_test` 与已入库官方 `result` 精确计算并补齐 `actual_result_paths`。
- `missing_data` 可仅填写特殊自定义说明，其余 `null` 路径由编译器通过 `leaves(d)` 自动精确对齐。

---

## 三、日常网页端触发口令

- **赛前冻结（建议在开球前 120–20 分钟窗口内发送）**：
  > 检查 `jaykey15/NBA-Adaptive-Intelligence` 当前未冻结的到期赛程，按 V2.0.2 规范联网核验最新官方伤病与双队媒体情报，通过 `jobs/import-requests/draft-*.json` 逐场推送草案完成冻结，并回读入库回执。
- **赛后复盘（终场满 2 小时且官方 `results/<game_id>` 已入库后发送）**：
  > 检查 `jaykey15/NBA-Adaptive-Intelligence` 已入库赛果但尚未复盘的正式预测版本，按 V2.0.2 赛后规范联网检索双队赛后采访并核对回合证据，通过 `jobs/import-requests/draft-*.json` 提交复盘草案并回读回执。
