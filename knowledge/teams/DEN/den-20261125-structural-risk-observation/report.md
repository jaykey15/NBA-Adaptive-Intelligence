# knowledge · den-20261125-structural-risk-observation


## 结构化明细

```json
{
  "applicability": [
    "同队且对手转换及组织特征相似；核验当前阵容",
    "仅作为赛前反证提示"
  ],
  "claim": "本场DEN半场39:58、终场101:120，失误18次、两分22/46、DAL进攻篮板率14/43；Jokić实际32.5分钟18分5助攻。原模型+5实际−19，主观净加约4分未校准。仅为观察，非持久克制或体能因果。",
  "entry_id": "den-20261125-structural-risk-observation",
  "game_id": "0022600054",
  "invalidation_triggers": [
    "新样本不支持",
    "人员或战术明显变化",
    "取得相反的录像证据"
  ],
  "missing_data": {
    "/source_references/0/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。",
    "/source_references/1/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。",
    "/source_references/2/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。",
    "/source_references/4/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。"
  },
  "observed_metrics": [
    "DEN turnovers=18",
    "DEN 2PM/2PA=22/46",
    "DAL ORB rate=14/43",
    "Jokic points=18, assists=5"
  ],
  "prediction_id": "0022600054-v12-initial",
  "recorded_at_utc": "2026-11-25T06:28:01Z",
  "source_references": [
    {
      "applies_to": "0022600054",
      "covers": [
        "claim"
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
        "claim"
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
        "claim"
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
        "claim"
      ],
      "grade": "single_source",
      "published_at_utc": "2026-11-25T06:12:03Z",
      "retrieved_at_utc": "2026-11-25T06:28:01Z",
      "source_id": "WIRE",
      "title": "Field Level Media recap via Reuters",
      "url": "https://www.reuters.com/sports/basketball/cooper-flagg-mavericks-strong-start-downing-nuggets--flm-2026-11-25/"
    },
    {
      "applies_to": "0022600054",
      "covers": [
        "claim"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T06:28:01Z",
      "source_id": "DENMEDIA",
      "title": "Denver Sports recap",
      "url": "https://denversports.com/nba/denver-nuggets/cupsetting-run-off-floor-mavs"
    }
  ],
  "status": "observation",
  "subject": "DEN",
  "subject_type": "teams",
  "synthetic": false,
  "team": "DEN",
  "topic": "turnover_transition_and_adjustment",
  "valid_until_utc": "2026-12-25T06:28:01Z"
}
```
