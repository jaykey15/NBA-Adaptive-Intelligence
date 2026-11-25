# knowledge · bos-20261125-robinson-out-rebound-risk-observation


## 结构化明细

```json
{
  "applicability": [
    "BOS内线轮换相近且主要中锋缺阵时",
    "下一场需同时核对替代中锋、对手前场篮板和二次进攻"
  ],
  "claim": "Mitchell Robinson缺席的本场，WAS进攻篮板率为14/(14+33)=29.79%，触发冻结的28%风险阈值；BOS仍以15分获胜。该单场只证明风险情景出现，不证明缺阵造成篮板率或胜负变化。",
  "entry_id": "bos-20261125-robinson-out-rebound-risk-observation",
  "game_id": "0022600053",
  "invalidation_triggers": [
    "Robinson或同功能中锋回归",
    "阵容/教练体系变化",
    "后续同类样本不支持"
  ],
  "missing_data": {
    "/source_references/0/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/1/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/2/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/3/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。"
  },
  "observed_metrics": [
    "WAS OREB=14",
    "BOS DREB=33",
    "WAS ORB rate=29.79%",
    "final margin BOS +15"
  ],
  "prediction_id": "0022600053-pre02",
  "recorded_at_utc": "2026-11-25T08:40:54.275Z",
  "source_references": [
    {
      "applies_to": "0022600053",
      "covers": [
        "claim"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T04:07:42.313197Z",
      "source_id": "BOX",
      "title": "Archived NBA Final box observation",
      "url": "https://www.nba.com/game/bos-vs-was-0022600053/box-score"
    },
    {
      "applies_to": "0022600053",
      "covers": [
        "claim"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "RESULT",
      "title": "Admitted official result",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/dd979479b928705ebaba45342a2f81a3075f0789/results/0022600053/data.json"
    },
    {
      "applies_to": "0022600053",
      "covers": [
        "claim"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "FROZEN",
      "title": "Original immutable pregame prediction",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/dd979479b928705ebaba45342a2f81a3075f0789/predictions/0022600053-pre02/data.json"
    },
    {
      "applies_to": "0022600053",
      "covers": [
        "claim"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "BOS_REPORT",
      "title": "CelticsBlog game report",
      "url": "https://www.celticsblog.com/celtics-scores-results/150959/celtics-survive-late-scare-in-nba-cup-beat-wizards-131-116"
    }
  ],
  "status": "observation",
  "subject": "BOS",
  "subject_type": "teams",
  "synthetic": false,
  "team": "BOS",
  "topic": "center_absence_and_rebound_risk",
  "valid_until_utc": "2026-12-25T08:40:54.275Z"
}
```
