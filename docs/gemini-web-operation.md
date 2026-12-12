# Gemini Web + GitHub Automatic Render Operation (Scheme A + P0/P1 Accuracy Discipline)

本规范用于以 **Gemini 网页端（通过远程 GitHub MCP）+ GitHub Actions 确定性渲染入库** 替代原 ChatGPT 自动研究执行端，实现 **0 付费 API 调用、0 Antigravity 额度消耗、0 新增 Workflow**，同时完整保留 V2.0.2 全部数据、时效、人员归属、反证、账本对账与历史保护门禁，并落实 P0/P1 定量锚定与防重复计分纪律。

---

## 一、职责边界（严禁降级）

1. **Gemini 网页端负责全部真实取证、定量锚定与语义推理**：
   - 通过 GitHub MCP 读取最新 `main` 的 `schedules/`、`daily/`、`reports/quantitative/latest.json`（含 `efficiency`、`efficiency_hca` 与全赛季 `elo` 预览）及最新 `warehouse` 提交中的 `research_briefs/<game_id>/<sha>.json`。
   - 赛前实时联网核查：NBA 官网赛事页（确认 `game_id`、主客与 `scheduled_tipoff_utc`）、两队 NBA 官网 Roster（`https://www.nba.com/team/<TEAM_ID>/roster`）、距截止 6 小时内的最新 NBA 官方伤病报告 PDF、同赛季全部已完赛直接交锋（H2H），以及双队 4 渠道 × 4 时段媒体情报。
   - 严格执行 **P0 定量纪律**：
     1. **客观效率基线锚定**：`evidence_trace.margin_accounting.baseline_margin` 严格锚定同数据包 `upcoming_previews[<game_id>].models.efficiency`（`round(m_raw)`），在 `research.sections.prediction` 与 `counterargument` 中同时对照 `efficiency`（中立 `HCA=0`）、`efficiency_hca`（非中立 `HCA=+2.2`）与全赛季 `elo`（`+60 Elo` 主场加成）的方向与冲突处置理由。
     2. **默认零调分防重复计分（`margin_delta = 0`）**：赛季效率、近期状态、四要素、五人组净效与投篮分布均已计入基线，禁止重复加减分；仅在官方伤病 PDF 确认**赛季窗口尚未吸收的核心球员新发缺阵/复出**（单队上限 `|delta| <= 3` 分；`questionable` 不得按确切缺阵扣满）或**极端休战不对称（背靠背）**（上限 `1–2` 分）时允许有界整数修正。
     3. **正态映射与收缩校准**：采用全场标准差 `sigma = 13.5` 正态累计分布并向 `0.50` 做 `0.90` 收缩（常规截断于 `[0.18, 0.82]`，`probability_method` 声明 `trial_mapping=normal;scale=13.5;shrinkage=0.90`）。
     4. **独立盘口记录（单向防火墙）**：仅在锁定 AI 分差、比分与胜率**之后**，检索公开双边独赢赔率同步写入 `research.two_way_odds` 与 `market_snapshot`（关联无 `margin_delta` 的 `MKT` 背景证据项），严禁将盘口反哺回 AI 预测。
2. **复用既有 `File import`（`.github/workflows/import.yml`）完成确定性编译与原子入库**：
   - `config/quantitative.json` 的 `prospective.window_minutes = 360`（开球前 6 小时）确保 `courtside.yml` 在早间 `07:15 HKT` 批量冻结前已提前归档当日 `08:00–11:00 HKT` 全部场次的独立 `warehouse/quant_forecasts` 与远端回读回执，实现 `paired_operational_comparison` 100% 同包同截点前配对。
   - 当 Gemini 网页端通过单次 `push_files` 批量推送 `jobs/import-requests/draft-<unique-stem>.json` 时，`scripts/compile_gemini_draft.py` 自动完成：
     - 从不可变 `match_packets` / `research_briefs` 原样填入 9 模块浮点锚点（命中允许的 `limited_shot_coverage` 时自动隔离 `shot_zones`）；
     - 自动将 `"team_form": "auto"`（或缺失的 `season` 窗口）展开为 `PACKET` 精确浮点统计，保证 `evaluation.py` 配对基准零漂移；
     - 自动扫描 `results/` 中截止前已入库的同赛季直接交锋（H2H）：若草案遗漏引用，自动挂载本库官方赛果档案并补齐无分差修正的对位核验追踪项，防止 `execution_quality.py` 误判 `04_tactical_matchup: partial`；
     - 计算 `blowout_analysis.distribution`、核算赛后 `numeric_result`、同步全部 `null` 路径至 `missing_data`、渲染规范化 `analysis_markdown`，并在内存全套校验 100% 通过后原子入库。

---

## 二、草案精简字段约定（`jobs/import-requests/draft-<unique-stem>.json`）

外层支持 `{"kind": "prediction" | "review" | ..., "data": {...}, "execution_receipt": {...}}`：

- `source_references` 中 `PACKET` 与 `BRIEF` 的 `url` 可填 `"auto"`。
- `team_form` 可直接填 `"auto"`（编译器自动从 `PACKET` 展开主客 `season` / `last10` / `last5` 精确效率、节奏、失误率与罚球率）。
- `data_utilization`：`packet_sha256`、`source_freshness` 可填 `"auto"`；`modules` 支持传 `{module_name: {"interpretation": "...", "limitations": "..."}}` 字典。
- `evidence_trace.items[*].anchor_paths` 可填 `["auto"]`。
- `blowout_analysis.favorite` 与 `blowout_analysis.distribution` 可填 `"auto"`。
- `analysis_markdown` 可省略或填 `"auto"`。
- 赛后 `kind: "review"` 中，`evidence_review.checks[*].numeric_result` 可填 `"auto"`。
- `missing_data` 可仅填写特殊自定义说明，其余 `null` 路径由编译器自动对齐。

---

## 三、日常网页端早晚固定口令（北京时间 / HKT）

- **早间赛前批（建议 `07:15 – 07:45 HKT` 新开空白对话发送）**：
  > `跑今天 NBA 赛前预测`
- **晚间赛后复盘批（建议 `16:00 – 23:00 HKT` 新开空白对话发送）**：
  > `跑 NBA 赛后复盘`
