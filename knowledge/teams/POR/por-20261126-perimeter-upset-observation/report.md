# knowledge · por-20261126-perimeter-upset-observation


## 结构化明细

```json
{
  "applicability": [
    "仅用于POR或其对手下一场外线波动压力测试提示",
    "必须在新截止时点重新核验人员、角色及三分出手质量",
    "不直接改变胜率、分差或正式规则"
  ],
  "claim": "在0022600063中，POR以116:111击败SAS；正式结果记录POR三分命中率38.00%、SAS为27.78%，与冻结赛前压力测试中“热门方三分低于30%”路径一致。Wembanyama实际44分16板仍未阻止SAS落败，Avdija实际33分12板7助攻。该记录只支持本场压力路径被观察到，不证明三分差是唯一因果，也不构成长期规则。下一场须核验人员、角色与直接战术证据；不得自动调分。",
  "entry_id": "por-20261126-perimeter-upset-observation",
  "game_id": "0022600063",
  "invalidation_triggers": [
    "核心人员或教练体系变化",
    "后续同类情景不重复该压力路径",
    "逐回合或投篮质量证据否定外线差解释"
  ],
  "missing_data": {
    "/source_references/0/published_at_utc": "NBA官方比赛页未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/1/published_at_utc": "仓库归档未单独声明来源发布时间；使用检索时间且不推定。",
    "/source_references/2/published_at_utc": "冻结预测是内部时点证据，未单独声明发布时刻；不推定。",
    "/source_references/3/published_at_utc": "正式复盘归档未单独声明来源发布时间；使用检索时间且不推定。"
  },
  "observed_metrics": [
    "Final SAS 111-POR 116",
    "POR three_pct=38.00%; SAS three_pct=27.78%",
    "Wembanyama points=44 rebounds=16",
    "Avdija points=33 rebounds=12 assists=7"
  ],
  "prediction_id": "0022600063-initial",
  "recorded_at_utc": "2026-11-26T07:38:30Z",
  "source_references": [
    {
      "applies_to": "0022600063",
      "covers": [
        "claim",
        "observed_metrics"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:38:30Z",
      "source_id": "BOX",
      "title": "NBA official Final box score",
      "url": "https://www.nba.com/game/sas-vs-por-0022600063/box-score"
    },
    {
      "applies_to": "0022600063",
      "covers": [
        "claim",
        "observed_metrics"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:38:30Z",
      "source_id": "RESULT",
      "title": "Admitted official result and actual timing archive",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/769ac794f769e72368e05be4d5d2f796eafd5868/results/0022600063/data.json"
    },
    {
      "applies_to": "0022600063",
      "covers": [
        "claim"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:38:30Z",
      "source_id": "FROZEN",
      "title": "Original immutable pregame prediction",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/769ac794f769e72368e05be4d5d2f796eafd5868/predictions/0022600063-initial/data.json"
    },
    {
      "applies_to": "0022600063",
      "covers": [
        "claim",
        "observed_metrics"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:38:30Z",
      "source_id": "REVIEW",
      "title": "Formal postgame review with evidence review",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/769ac794f769e72368e05be4d5d2f796eafd5868/reviews/0022600063-initial/data.json"
    }
  ],
  "status": "observation",
  "subject": "POR",
  "subject_type": "teams",
  "synthetic": false,
  "team": "POR",
  "topic": "perimeter_and_secondary_creation_upset_path",
  "valid_until_utc": "2026-12-10T07:38:30Z"
}
```
