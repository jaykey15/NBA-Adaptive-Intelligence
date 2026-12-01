# NBA 比赛研究

比分均按主队在前。静态快照并非实时比分；读取时必须另行核验当前比赛钟与源端时间。

正式完赛样本 20 场 · 胜负准确率 0.45 · Brier 0.26622915。

[累计成绩](../reports/latest.md) · [赛中独立评价](../live/evaluation/latest.json) · [最新采集时间与异常](../reports/automation/latest.json)

## 2026-11-30 · 北京时间

覆盖 published，赛程 10 场，已冻结 10 场，复盘已入库 10 场，质量合格 0 场。

| 比赛（客 @ 主） | 开球 | 赛前主胜率 | 赛前主–客 | 观测主–客 | 比赛状态 | 快照同点主胜率（探索） | 复盘 |
|---|---|---:|---|---|---|---:|---|
| [MIA @ CLE](../predictions/0022600305-v202-initial/report.md) | 04:30 | 59% | 117–113 | 119–124 | Final | — | pending_audit |
| [LAL @ MEM](../predictions/0022600302-v202-initial/report.md) | 05:00 | 52% | 114–113 | 95–103 | Final | — | pending_audit |
| [BOS @ SAS](../predictions/0022600303-v202-initial/report.md) | 05:00 | 53% | 107–106 | 126–105 | Final | — | pending_audit |
| [PHX @ UTA](../predictions/0022600304-v202-initial/report.md) | 06:00 | 42% | 110–113 | 112–105 | Final | — | pending_audit |
| [ORL @ DET](../predictions/0022600306-v202-initial/report.md) | 07:00 | 54% | 110–109 | 101–108 | Final | — | pending_audit |
| [ATL @ NYK](../predictions/0022600307-v202-initial/report.md) | 07:00 | 57% | 109–107 | 108–132 | Final | — | pending_audit |
| [DEN @ TOR](../predictions/0022600308-v202-initial/report.md) | 07:00 | 51% | 111–110 | 118–105 | Final | — | pending_audit |
| [NOP @ POR](../predictions/0022600309-v202-initial/report.md) | 07:00 | 67% | 119–109 | 112–109 | Final | — | pending_audit |
| [LAC @ GSW](../predictions/0022600310-v202-initial/report.md) | 09:30 | 66% | 118–104 | 105–103 | Final | — | pending_audit |
| [MIN @ SAC](../predictions/0022600311-v202-initial/report.md) | 10:00 | 34% | 107–117 | 98–116 | Final | — | pending_audit |

## 2026-12-01 · 北京时间

覆盖 published，赛程 7 场，已冻结 0 场，复盘已入库 0 场，质量合格 0 场。

| 比赛（客 @ 主） | 开球 | 赛前主胜率 | 赛前主–客 | 观测主–客 | 比赛状态 | 快照同点主胜率（探索） | 复盘 |
|---|---|---:|---|---|---|---:|---|
| WAS @ CHA | 08:00 | — | — | 115–103 | Final | — | not_archived |
| DEN @ DET | 08:00 | — | — | 112–99 | Final | — | not_archived |
| OKC @ BKN | 08:30 | — | — | 101–109 | Final | — | not_archived |
| LAL @ HOU | 08:30 | — | — | 110–105 | Final | — | not_archived |
| BOS @ DAL | 09:00 | — | — | 101–125 | Final | — | not_archived |
| SAS @ MIL | 09:00 | — | — | 132–125 | Final | — | not_archived |
| NOP @ SAC | 11:00 | — | — | 105–113 | Final | — | not_archived |

## 2026-12-02 · 北京时间

覆盖 published，赛程 8 场，已冻结 0 场，复盘已入库 0 场，质量合格 0 场。

| 比赛（客 @ 主） | 开球 | 赛前主胜率 | 赛前主–客 | 观测主–客 | 比赛状态 | 快照同点主胜率（探索） | 复盘 |
|---|---|---:|---|---|---|---:|---|
| IND @ CLE | 08:00 | — | — | — | Scheduled | — | not_archived |
| MEM @ PHI | 08:00 | — | — | — | Scheduled | — | not_archived |
| ATL @ MIA | 08:30 | — | — | — | Scheduled | — | not_archived |
| NYK @ CHI | 09:00 | — | — | — | Scheduled | — | not_archived |
| TOR @ HOU | 09:30 | — | — | — | Scheduled | — | not_archived |
| LAC @ PHX | 10:00 | — | — | — | Scheduled | — | not_archived |
| UTA @ GSW | 11:00 | — | — | — | Scheduled | — | not_archived |
| MIN @ POR | 12:00 | — | — | — | Scheduled | — | not_archived |

[自动研究交接：待办、逐版数值复盘和知识回读](../reports/automation/handoff.json)
