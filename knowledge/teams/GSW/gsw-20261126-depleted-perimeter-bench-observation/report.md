# knowledge · gsw-20261126-depleted-perimeter-bench-observation


## 结构化明细

```json
{
  "applicability": [
    "仅用于GSW后续相似人员可用性情景的待核验提示",
    "必须在下一场截止时点重新核验阵容、角色与投篮质量",
    "不直接改变胜率、分差或正式规则"
  ],
  "claim": "在0022600062的既定人员可用性背景下，GSW以129:110击败SAC，正式结果记录GSW三分命中率45.45%；冻结预测正确判断胜方但将GSW得分低估17、总分低估26。该记录仅证明本场替代阵容与外线输出并存，不能证明缺阵导致进攻提升，也不能外推为稳定轮换优势。下一场须重新核验人员、首发、触球与投篮质量；不得自动调分。",
  "entry_id": "gsw-20261126-depleted-perimeter-bench-observation",
  "game_id": "0022600062",
  "invalidation_triggers": [
    "核心轮换或教练体系变化",
    "后续相似阵容样本不重复该外线与替补输出",
    "直接角色或投篮质量证据与本场代理解释矛盾"
  ],
  "missing_data": {
    "/source_references/0/published_at_utc": "NBA官方比赛页未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/1/published_at_utc": "仓库归档未单独声明来源发布时间；使用检索时间且不推定。",
    "/source_references/2/published_at_utc": "冻结预测是内部时点证据，未单独声明发布时刻；不推定。",
    "/source_references/3/published_at_utc": "正式复盘归档未单独声明来源发布时间；使用检索时间且不推定。"
  },
  "observed_metrics": [
    "Final SAC 110-GSW 129",
    "GSW three_pct=45.45%",
    "projected GSW points=112; actual=129",
    "projected total=213; actual=239"
  ],
  "prediction_id": "0022600062-initial",
  "recorded_at_utc": "2026-11-26T07:38:30Z",
  "source_references": [
    {
      "applies_to": "0022600062",
      "covers": [
        "claim",
        "observed_metrics"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:38:30Z",
      "source_id": "BOX",
      "title": "NBA official Final box score",
      "url": "https://www.nba.com/game/sac-vs-gsw-0022600062/box-score"
    },
    {
      "applies_to": "0022600062",
      "covers": [
        "claim",
        "observed_metrics"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:38:30Z",
      "source_id": "RESULT",
      "title": "Admitted official result and actual timing archive",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/769ac794f769e72368e05be4d5d2f796eafd5868/results/0022600062/data.json"
    },
    {
      "applies_to": "0022600062",
      "covers": [
        "claim"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:38:30Z",
      "source_id": "FROZEN",
      "title": "Original immutable pregame prediction",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/769ac794f769e72368e05be4d5d2f796eafd5868/predictions/0022600062-initial/data.json"
    },
    {
      "applies_to": "0022600062",
      "covers": [
        "claim",
        "observed_metrics"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:38:30Z",
      "source_id": "REVIEW",
      "title": "Formal postgame review with evidence review",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/769ac794f769e72368e05be4d5d2f796eafd5868/reviews/0022600062-initial/data.json"
    }
  ],
  "status": "observation",
  "subject": "GSW",
  "subject_type": "teams",
  "synthetic": false,
  "team": "GSW",
  "topic": "depleted_rotation_perimeter_and_bench_output",
  "valid_until_utc": "2026-12-10T07:38:30Z"
}
```
