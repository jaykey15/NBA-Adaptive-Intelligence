# knowledge · orl-20261125-turnover-second-quarter-observation


## 结构化明细

```json
{
  "applicability": [
    "核验当前阵容和对手施压方式",
    "下一场仅作为失误风险提示，不自动调分"
  ],
  "claim": "本场ORL出现20次失误，第二节14:32，最终86:104；冻结预测未量化失误路径并高估ORL得分22。仅为一次观察，不能据此建立长期弱点或教练因果。",
  "entry_id": "orl-20261125-turnover-second-quarter-observation",
  "game_id": "0022600052",
  "invalidation_triggers": [
    "后续同口径样本不支持",
    "核心持球轮换变化",
    "逐回合显示失误并非结构性"
  ],
  "missing_data": {
    "/source_references/0/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/1/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/2/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/3/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。"
  },
  "observed_metrics": [
    "ORL turnovers=20",
    "Q2 score=14-32",
    "ORL final points=86",
    "projected ORL points=108"
  ],
  "prediction_id": "0022600052-v12-initial",
  "recorded_at_utc": "2026-11-25T08:40:54.275Z",
  "source_references": [
    {
      "applies_to": "0022600052",
      "covers": [
        "claim"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T02:51:16.490104Z",
      "source_id": "BOX",
      "title": "Archived NBA Final box observation",
      "url": "https://www.nba.com/game/det-vs-orl-0022600052/box-score"
    },
    {
      "applies_to": "0022600052",
      "covers": [
        "claim"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "RESULT",
      "title": "Admitted official result",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/dd979479b928705ebaba45342a2f81a3075f0789/results/0022600052/data.json"
    },
    {
      "applies_to": "0022600052",
      "covers": [
        "claim"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "FROZEN",
      "title": "Original immutable pregame prediction",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/dd979479b928705ebaba45342a2f81a3075f0789/predictions/0022600052-v12-initial/data.json"
    },
    {
      "applies_to": "0022600052",
      "covers": [
        "claim"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T04:10:18Z",
      "source_id": "ORL_OFFICIAL",
      "title": "Orlando Magic official postgame report",
      "url": "https://www.nba.com/magic/news/turnovers-poor-shooting-trouble-orlando-magic-in-nba-cup-loss-to-detroit-pistons-20261124"
    }
  ],
  "status": "observation",
  "subject": "ORL",
  "subject_type": "teams",
  "synthetic": false,
  "team": "ORL",
  "topic": "turnover_and_second_quarter_fragility",
  "valid_until_utc": "2026-12-25T08:40:54.275Z"
}
```
