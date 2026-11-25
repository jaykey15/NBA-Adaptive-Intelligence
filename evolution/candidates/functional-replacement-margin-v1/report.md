# candidate · functional-replacement-margin-v1


## 结构化明细

```json
{
  "candidate_rule": "影子模型仅做预注册保守调整：当生产预测 margin_accounting 中含有对手伤停/阵容缺口方向性有利于热门队的定量调整，但未同时有双方完整预计240分钟、替代者功能数据及最近至少5场同口径失误率与转换/两分效率证据时，将该条未经充分支持的有符号 margin_delta 置零；其他分差调整保持不变。用原模型事前明确的分差到胜率映射重算，保持总分不变，双方比分按新分差对称调整；若缺原映射或可辨认独立调整则不输出影子。所有调整逐项保存；不得重估本场。",
  "conditions": "全部未来独立NBA比赛，同一截止、同一数据包、同一生产版本；仅对满足上述缺证据条件者构成有效配对；不修改生产模型，不基于最终结果选择样本。",
  "expected_metric": "主要：配对分差MAE下降；Brier与总分MAE不劣，记录覆盖和未配对原因。",
  "game_id": "0022600054",
  "missing_data": {
    "/out_of_sample_result": "来源未提供明确发布时间或该项尚无证据；不推定。",
    "/source_references/0/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。",
    "/source_references/1/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。",
    "/source_references/2/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。"
  },
  "out_of_sample_result": null,
  "prediction_id": "0022600054-v12-initial",
  "problem": "主客/内线减员主观净加约4分未经过校准，缺完整替代功能、失误和转换证据；DEN预计+5实−19。",
  "proposed_at_utc": "2026-11-25T06:28:01Z",
  "rule_id": "functional-replacement-margin-v1",
  "side_effects": "可能削弱真实伤停冲击，低估热门队；需区分有充分证据的伤停调整，记录触发率和缺失映射。",
  "source_references": [
    {
      "applies_to": "0022600054",
      "covers": [
        "problem"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T06:25:14.642312Z",
      "source_id": "BOX",
      "title": "Archived NBA Final box observation 06790bc33afc854ddda56da5",
      "url": "https://www.nba.com/game/dal-vs-den-0022600054/box-score"
    },
    {
      "applies_to": "0022600054",
      "covers": [
        "problem"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T06:28:01Z",
      "source_id": "FROZEN",
      "title": "Original immutable pregame prediction",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/5c485df34cf52322a11167d1a7e4f347a441071f/predictions/0022600054-v12-initial/data.json"
    },
    {
      "applies_to": "0022600054",
      "covers": [
        "problem"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T06:28:01Z",
      "source_id": "RESULT",
      "title": "Admitted official result and exact jump; final upper bound explicitly marked",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/5c485df34cf52322a11167d1a7e4f347a441071f/results/0022600054/data.json"
    },
    {
      "applies_to": "0022600054",
      "covers": [
        "problem"
      ],
      "grade": "single_source",
      "published_at_utc": "2026-11-25T06:12:03Z",
      "retrieved_at_utc": "2026-11-25T06:28:01Z",
      "source_id": "WIRE",
      "title": "Field Level Media recap via Reuters",
      "url": "https://www.reuters.com/sports/basketball/cooper-flagg-mavericks-strong-start-downing-nuggets--flm-2026-11-25/"
    }
  ],
  "status": "Proposed",
  "synthetic": false,
  "validation_plan": "先冻结正式study，测试开始后同一cutoff分别冻结生产与challenger，至少30场合格配对、按日期分组CI，开发样本排除；主要MAE差的95%CI上限<0，Brier伤害上限0.01、总分MAE伤害上限1分。未通过/样本不足不升级，须用户审批。",
  "validation_sample": []
}
```
