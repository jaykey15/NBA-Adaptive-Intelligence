# NBA 比赛研究

比分均按主队在前。静态快照并非实时比分；读取时必须另行核验当前比赛钟与源端时间。

正式完赛样本 14 场 · 胜负准确率 0.35714285714285715 · Brier 0.2948487857142857。

[累计成绩](../reports/latest.md) · [赛中独立评价](../live/evaluation/latest.json) · [最新采集时间与异常](../reports/automation/latest.json)

## 2026-11-29 · 北京时间

覆盖 published，赛程 5 场，已冻结 5 场，已复盘 5 场。

| 比赛（客 @ 主） | 开球 | 赛前主胜率 | 赛前主–客 | 观测主–客 | 比赛状态 | 快照同点主胜率（探索） | 复盘 |
|---|---|---:|---|---|---|---:|---|
| [ORL @ WAS](../predictions/0022600297-v202-initial/report.md) | 06:00 | 56% | 112–110 | 91–116 | Final | — | complete |
| [BKN @ CHA](../predictions/0022600298-v202-initial/report.md) | 07:00 | 65% | 110–105 | 116–118 | Final | — | complete |
| [IND @ CHI](../predictions/0022600299-v202-initial/report.md) | 09:00 | 41% | 109–112 | 108–107 | Final | — | complete |
| [OKC @ MIL](../predictions/0022600300-v202-initial/report.md) | 09:00 | 18% | 102–114 | 119–111 | Final | — | complete |
| [PHI @ HOU](../predictions/0022600301-v202-initial/report.md) | 09:30 | 82% | 117–105 | 131–93 | Final | — | complete |

## 2026-11-30 · 北京时间

覆盖 published，赛程 10 场，已冻结 10 场，已复盘 0 场。

| 比赛（客 @ 主） | 开球 | 赛前主胜率 | 赛前主–客 | 观测主–客 | 比赛状态 | 快照同点主胜率（探索） | 复盘 |
|---|---|---:|---|---|---|---:|---|
| [MIA @ CLE](../predictions/0022600305-v202-initial/report.md) | 04:30 | 59% | 117–113 | 119–124 | Final | — | waiting_media |
| [LAL @ MEM](../predictions/0022600302-v202-initial/report.md) | 05:00 | 52% | 114–113 | 95–103 | Final | — | waiting_media |
| [BOS @ SAS](../predictions/0022600303-v202-initial/report.md) | 05:00 | 53% | 107–106 | 126–105 | Final | — | waiting_media |
| [PHX @ UTA](../predictions/0022600304-v202-initial/report.md) | 06:00 | 42% | 110–113 | 112–105 | Final | — | waiting_media |
| [ORL @ DET](../predictions/0022600306-v202-initial/report.md) | 07:00 | 54% | 110–109 | 67–63 | Q3 4:20 | — | awaiting_final |
| [ATL @ NYK](../predictions/0022600307-v202-initial/report.md) | 07:00 | 57% | 109–107 | 74–91 | Q3 4:04 | — | awaiting_final |
| [DEN @ TOR](../predictions/0022600308-v202-initial/report.md) | 07:00 | 51% | 111–110 | 75–85 | Q3 4:24 | — | awaiting_final |
| [NOP @ POR](../predictions/0022600309-v202-initial/report.md) | 07:00 | 67% | 119–109 | 54–56 | Q3 9:54 | — | awaiting_final |
| [LAC @ GSW](../predictions/0022600310-v202-initial/report.md) | 09:30 | 66% | 118–104 | — | Scheduled | — | awaiting_final |
| [MIN @ SAC](../predictions/0022600311-v202-initial/report.md) | 10:00 | 34% | 107–117 | — | Scheduled | — | awaiting_final |

## 2026-12-01 · 北京时间

覆盖 published，赛程 7 场，已冻结 0 场，已复盘 0 场。

| 比赛（客 @ 主） | 开球 | 赛前主胜率 | 赛前主–客 | 观测主–客 | 比赛状态 | 快照同点主胜率（探索） | 复盘 |
|---|---|---:|---|---|---|---:|---|
| WAS @ CHA | 08:00 | — | — | — | Scheduled | — | awaiting_final |
| DEN @ DET | 08:00 | — | — | — | Scheduled | — | awaiting_final |
| OKC @ BKN | 08:30 | — | — | — | Scheduled | — | awaiting_final |
| LAL @ HOU | 08:30 | — | — | — | Scheduled | — | awaiting_final |
| BOS @ DAL | 09:00 | — | — | — | Scheduled | — | awaiting_final |
| SAS @ MIL | 09:00 | — | — | — | Scheduled | — | awaiting_final |
| NOP @ SAC | 11:00 | — | — | — | Scheduled | — | awaiting_final |

[自动研究交接：待办、逐版数值复盘和知识回读](../reports/automation/handoff.json)
