# NBA 比赛研究

比分均按主队在前。静态快照并非实时比分；读取时必须另行核验当前比赛钟与源端时间。

正式完赛样本 7 场 · 胜负准确率 0.42857142857142855 · Brier 0.27116942857142856。

[累计成绩](../reports/latest.md) · [赛中独立评价](../live/evaluation/latest.json) · [最新采集时间与异常](../reports/automation/latest.json)

## 2026-11-28 · 北京时间

覆盖 published，赛程 11 场，已冻结 0 场，已复盘 0 场。

| 比赛（客 @ 主） | 开球 | 赛前主胜率 | 赛前主–客 | 观测主–客 | 比赛状态 | 快照同点主胜率（探索） | 复盘 |
|---|---|---:|---|---|---|---:|---|
| MIA @ NYK | 08:00 | — | — | 105–108 | Final | — | no_pregame_record |
| MIL @ DET | 08:30 | — | — | 113–98 | Final | — | no_pregame_record |
| PHI @ IND | 08:30 | — | — | 87–111 | Final | — | no_pregame_record |
| BKN @ TOR | 08:30 | — | — | 124–100 | Final | — | no_pregame_record |
| ATL @ BOS | 09:00 | — | — | 86–87 | Final | — | no_pregame_record |
| MEM @ MIN | 09:30 | — | — | 109–114 | Final | — | no_pregame_record |
| DAL @ PHX | 10:00 | — | — | 109–113 | Final | — | no_pregame_record |
| LAL @ SAS | 10:30 | — | — | 99–96 | Final | — | no_pregame_record |
| DEN @ UTA | 10:30 | — | — | 107–120 | Final | — | no_pregame_record |
| NOP @ LAC | 10:30 | — | — | 104–105 | Final | — | no_pregame_record |
| GSW @ POR | 10:30 | — | — | 116–94 | Final | — | no_pregame_record |

## 2026-11-29 · 北京时间

覆盖 published，赛程 5 场，已冻结 5 场，已复盘 0 场。

| 比赛（客 @ 主） | 开球 | 赛前主胜率 | 赛前主–客 | 观测主–客 | 比赛状态 | 快照同点主胜率（探索） | 复盘 |
|---|---|---:|---|---|---|---:|---|
| [ORL @ WAS](../predictions/0022600297-v202-initial/report.md) | 06:00 | 56% | 112–110 | 91–116 | Final | — | waiting_media |
| [BKN @ CHA](../predictions/0022600298-v202-initial/report.md) | 07:00 | 65% | 110–105 | 116–118 | Final | — | waiting_media |
| [IND @ CHI](../predictions/0022600299-v202-initial/report.md) | 09:00 | 41% | 109–112 | 86–88 | Q4 8:32 | — | awaiting_final |
| [OKC @ MIL](../predictions/0022600300-v202-initial/report.md) | 09:00 | 18% | 102–114 | 101–94 | Q4 6:44 | 81% | awaiting_final |
| [PHI @ HOU](../predictions/0022600301-v202-initial/report.md) | 09:30 | 82% | 117–105 | 73–60 | Q3 6:17 | 95% | awaiting_final |

## 2026-11-30 · 北京时间

覆盖 published，赛程 10 场，已冻结 0 场，已复盘 0 场。

| 比赛（客 @ 主） | 开球 | 赛前主胜率 | 赛前主–客 | 观测主–客 | 比赛状态 | 快照同点主胜率（探索） | 复盘 |
|---|---|---:|---|---|---|---:|---|
| MIA @ CLE | 04:30 | — | — | — | Scheduled | — | awaiting_final |
| LAL @ MEM | 05:00 | — | — | — | Scheduled | — | awaiting_final |
| BOS @ SAS | 05:00 | — | — | — | Scheduled | — | awaiting_final |
| PHX @ UTA | 06:00 | — | — | — | Scheduled | — | awaiting_final |
| ORL @ DET | 07:00 | — | — | — | Scheduled | — | awaiting_final |
| ATL @ NYK | 07:00 | — | — | — | Scheduled | — | awaiting_final |
| DEN @ TOR | 07:00 | — | — | — | Scheduled | — | awaiting_final |
| NOP @ POR | 07:00 | — | — | — | Scheduled | — | awaiting_final |
| LAC @ GSW | 09:30 | — | — | — | Scheduled | — | awaiting_final |
| MIN @ SAC | 10:00 | — | — | — | Scheduled | — | awaiting_final |

[自动研究交接：待办、逐版数值复盘和知识回读](../reports/automation/handoff.json)
