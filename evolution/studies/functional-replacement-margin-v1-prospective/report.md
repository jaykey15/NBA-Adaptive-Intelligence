# study · functional-replacement-margin-v1-prospective


## 结构化明细

```json
{
  "baseline_model": "NBA-AI-production-v1.6",
  "challenger_model": "NBA-AI-functional-replacement-shadow-v1",
  "development_games": [
    "0022600054"
  ],
  "hypothesis": "在缺少替代功能及失误/转换证据的比赛中，去除缺证据的独立伤停分差调整可改善分差MAE且不过度损害概率和总分。只对满足事前触发条件的同截止配对评分，未触发不生成影子。",
  "maximum_brier_harm": 0.01,
  "maximum_margin_harm": 0,
  "maximum_total_harm": 1,
  "minimum_pairs": 30,
  "primary": "margin_mae",
  "registered_at_utc": "2026-11-25T06:28:01Z",
  "rule_id": "functional-replacement-margin-v1",
  "study_id": "functional-replacement-margin-v1-prospective",
  "synthetic": false,
  "test_end_utc": "2027-01-31T00:00:00Z",
  "test_start_utc": "2026-11-26T00:00:00Z"
}
```
