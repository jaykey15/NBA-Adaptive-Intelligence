# review · 0022600062-initial

- **winner** (supported) 预测GSW胜率0.80，实际GSW 129:110获胜；单场结果不证明校准。
- **score** (missed) SAC 101→110，低估9；GSW 112→129，低估17。
- **margin** (mixed) 主队预计+11，实际+19，有符号误差−8（预测减实际）。方向正确、幅度低估。
- **total** (missed) 预计213，实际239，低估26。
- **players** (mixed) Brandin Podziemski: points 13 (10–24 内), rebounds 2 (4–10 外), assists 6 (3–8 内), minutes 32.017 (28–38 内). Draymond Green: points 6 (6–17 内), rebounds 4 (5–12 外), assists 11 (4–10 外), minutes 26.467 (26–36 内). Darius Acuff Jr.: points 22 (18–33 内), rebounds 4 (2–8 内), assists 9 (4–10 内), minutes 36.517 (32–40 内). Domantas Sabonis: points 27 (14–28 内), rebounds 10 (9–18 内), assists 6 (4–10 内), minutes 36.667 (31–39 内).
- **quarters** (unknown) 冻结记录只有逐节观察任务，没有逐节数值预测；实际19:44、34:28、36:29、21:28，不事后补造逐节概率。
- **tactics** (mixed) GSW三分45.45%对SAC 35.00%，总篮板率50.63%对49.37%，与主队效率优势一致；但回合、失误率、内线得分及具体防守机制缺失，不能建立因果。
- **injuries** (mixed) 赛前疑问球员Lendeborg实际31.483分钟15分8板，Brandon Williams 12.733分钟14分；最终伤病和首发字段仍缺失，其他赛前状态不回填。
- **pressure** (mixed) 主队最终净胜19，符合expanded结果方向；favorite三分低于30%未触发，其他回合、末段和进攻篮板阈值缺分母。

- E02 预计分钟及轮换 · 最终首发与完整伤病状态未建立，不能复原临场阵容。
- E14 概率校准 · 总分低估26、主队得分低估17；只作为前瞻校准候选，不能据单场改权重。
- E15 无法可靠归因 · 失误、回合、内线和角色执行字段不足，无法确认胜利机制。

## 证据逐项验收

胜负方向与基线一致，但总分和主队得分显著低估；多数机制因正式字段不足仍为unknown。

EV_FOUR_FACTORS｜supported｜主队胜负与分差方向支持该基线，但单场不证明独立贡献。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT,BOX；经验：保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。

EV_INJURY_HISTORY｜not_testable｜赛前无伤病历史锚点，赛后不能补造。；实际字段：；来源：FROZEN,RESULT,BOX；经验：保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。

EV_LINEUPS_PAIRS｜unknown｜正式结果没有五人阵容时序或playtype执行数据，不能用比分替代。；实际字段：；来源：FROZEN,RESULT,BOX；经验：保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。

EV_PLAYERS｜mixed｜部分冻结球员区间可与正式球员行核对，但单场结果不能验证角色机制。；实际字段：；来源：FROZEN,RESULT,BOX；经验：保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。

EV_PLAYTYPES｜unknown｜正式结果没有五人阵容时序或playtype执行数据，不能用比分替代。；实际字段：；来源：FROZEN,RESULT,BOX；经验：保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。

EV_RECENT_FORM｜supported｜主队胜负与分差方向支持该基线，但单场不证明独立贡献。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT,BOX；经验：保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。

EV_SHOT_ZONES｜mixed｜GSW三分45.45%支持外线效率路径，但分区出手缺失。；实际字段：/team_stats/away/three_pct,/team_stats/home/three_pct；来源：FROZEN,RESULT,BOX；经验：保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。

EV_STRENGTH｜supported｜主队胜负与分差方向支持该基线，但单场不证明独立贡献。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT,BOX；经验：保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。

EV_VENUE_REST｜mixed｜主场球队获胜，但没有独立休息/旅行执行指标。；实际字段：/final_score/away,/final_score/home；来源：FROZEN,RESULT,BOX；经验：保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。

EV_INJURY_CURRENT｜mixed｜Lendeborg与Brandon Williams实际出场；其余最终伤病/首发仍未建立。；实际字段：/player_actuals/0/minutes,/player_actuals/10/minutes；来源：FROZEN,RESULT,BOX；经验：保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。

## 球员战术角色验收

Fourteen frozen role items were reviewed. Official box rows verify participation/minutes only; execution and effect remain unknown without tracking, tagged video or valid playtype evidence.

GSW_ROLE_1｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

GSW_ROLE_2｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

GSW_ROLE_3｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

GSW_ROLE_4｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

GSW_ROLE_5｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

GSW_ROLE_6｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

GSW_ROLE_7｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

SAC_ROLE_1｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

SAC_ROLE_2｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

SAC_ROLE_3｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

SAC_ROLE_4｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

SAC_ROLE_5｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

SAC_ROLE_6｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

SAC_ROLE_7｜执行：unknown；影响：unknown；Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.；替代解释：Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.；经验：Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.

## 结构化明细

```json
{
  "assessment": {
    "injuries": {
      "finding": "赛前疑问球员Lendeborg实际31.483分钟15分8板，Brandon Williams 12.733分钟14分；最终伤病和首发字段仍缺失，其他赛前状态不回填。",
      "verdict": "mixed"
    },
    "margin": {
      "finding": "主队预计+11，实际+19，有符号误差−8（预测减实际）。方向正确、幅度低估。",
      "verdict": "mixed"
    },
    "players": {
      "finding": "Brandin Podziemski: points 13 (10–24 内), rebounds 2 (4–10 外), assists 6 (3–8 内), minutes 32.017 (28–38 内). Draymond Green: points 6 (6–17 内), rebounds 4 (5–12 外), assists 11 (4–10 外), minutes 26.467 (26–36 内). Darius Acuff Jr.: points 22 (18–33 内), rebounds 4 (2–8 内), assists 9 (4–10 内), minutes 36.517 (32–40 内). Domantas Sabonis: points 27 (14–28 内), rebounds 10 (9–18 内), assists 6 (4–10 内), minutes 36.667 (31–39 内).",
      "verdict": "mixed"
    },
    "pressure": {
      "finding": "主队最终净胜19，符合expanded结果方向；favorite三分低于30%未触发，其他回合、末段和进攻篮板阈值缺分母。",
      "verdict": "mixed"
    },
    "quarters": {
      "finding": "冻结记录只有逐节观察任务，没有逐节数值预测；实际19:44、34:28、36:29、21:28，不事后补造逐节概率。",
      "verdict": "unknown"
    },
    "score": {
      "finding": "SAC 101→110，低估9；GSW 112→129，低估17。",
      "verdict": "missed"
    },
    "tactics": {
      "finding": "GSW三分45.45%对SAC 35.00%，总篮板率50.63%对49.37%，与主队效率优势一致；但回合、失误率、内线得分及具体防守机制缺失，不能建立因果。",
      "verdict": "mixed"
    },
    "total": {
      "finding": "预计213，实际239，低估26。",
      "verdict": "missed"
    },
    "winner": {
      "finding": "预测GSW胜率0.80，实际GSW 129:110获胜；单场结果不证明校准。",
      "verdict": "supported"
    }
  },
  "errors": [
    {
      "code": "E02",
      "finding": "最终首发与完整伤病状态未建立，不能复原临场阵容。",
      "kind": "unavailable_pregame",
      "source_ids": [
        "FROZEN",
        "RESULT"
      ]
    },
    {
      "code": "E14",
      "finding": "总分低估26、主队得分低估17；只作为前瞻校准候选，不能据单场改权重。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "RESULT"
      ]
    },
    {
      "code": "E15",
      "finding": "失误、回合、内线和角色执行字段不足，无法确认胜利机制。",
      "kind": "uncertain",
      "source_ids": [
        "BOX",
        "PBP"
      ]
    }
  ],
  "evidence_review": {
    "checks": [
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "主队胜负与分差方向支持该基线，但单场不证明独立贡献。",
        "item_id": "EV_FOUR_FACTORS",
        "lesson": "保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "supported"
      },
      {
        "actual_result_paths": [],
        "finding": "赛前无伤病历史锚点，赛后不能补造。",
        "item_id": "EV_INJURY_HISTORY",
        "lesson": "保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "not_testable"
      },
      {
        "actual_result_paths": [],
        "finding": "正式结果没有五人阵容时序或playtype执行数据，不能用比分替代。",
        "item_id": "EV_LINEUPS_PAIRS",
        "lesson": "保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [],
        "finding": "部分冻结球员区间可与正式球员行核对，但单场结果不能验证角色机制。",
        "item_id": "EV_PLAYERS",
        "lesson": "保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [],
        "finding": "正式结果没有五人阵容时序或playtype执行数据，不能用比分替代。",
        "item_id": "EV_PLAYTYPES",
        "lesson": "保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "unknown"
      },
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "主队胜负与分差方向支持该基线，但单场不证明独立贡献。",
        "item_id": "EV_RECENT_FORM",
        "lesson": "保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "supported"
      },
      {
        "actual_result_paths": [
          "/team_stats/away/three_pct",
          "/team_stats/home/three_pct"
        ],
        "finding": "GSW三分45.45%支持外线效率路径，但分区出手缺失。",
        "item_id": "EV_SHOT_ZONES",
        "lesson": "保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "主队胜负与分差方向支持该基线，但单场不证明独立贡献。",
        "item_id": "EV_STRENGTH",
        "lesson": "保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "supported"
      },
      {
        "actual_result_paths": [
          "/final_score/away",
          "/final_score/home"
        ],
        "finding": "主场球队获胜，但没有独立休息/旅行执行指标。",
        "item_id": "EV_VENUE_REST",
        "lesson": "保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "mixed"
      },
      {
        "actual_result_paths": [
          "/player_actuals/0/minutes",
          "/player_actuals/10/minutes"
        ],
        "finding": "Lendeborg与Brandon Williams实际出场；其余最终伤病/首发仍未建立。",
        "item_id": "EV_INJURY_CURRENT",
        "lesson": "保留赛前时点；只评价已建立字段，不把单场胜负当作因果证明。",
        "media_item_ids": [],
        "source_ids": [
          "FROZEN",
          "RESULT",
          "BOX"
        ],
        "verdict": "mixed"
      }
    ],
    "summary": "胜负方向与基线一致，但总分和主队得分显著低估；多数机制因正式字段不足仍为unknown。"
  },
  "game_id": "0022600062",
  "hypothesis_checks": {
    "H1": {
      "finding": "GSW净胜19且三分效率占优，结果方向支持；失误率、进攻篮板率和缺阵替代的独立贡献未建立。",
      "verdict": "mixed"
    },
    "H2": {
      "finding": "Acuff 22分9助攻、Sabonis 27分10板6助攻均在主要区间内，但SAC仍负19；球队失误分母缺失。",
      "verdict": "mixed"
    },
    "H3": {
      "finding": "GSW上半场72分，没有出现低得分结果；半场进攻效率及投篮质量仍不足以检验半场机制。",
      "verdict": "missed"
    }
  },
  "media_intelligence": {
    "impact_summary": "Official Final and postgame publication checks were completed. Media added factual context only; no inaccessible interview content was invented or used to alter the frozen prediction.",
    "pregame_checks": [
      {
        "finding": "赛前条目与最终出场/比分部分可对照，但没有独立证据验证其战术或因果解释。",
        "item_id": "GSW_INJURY",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "赛前条目与最终出场/比分部分可对照，但没有独立证据验证其战术或因果解释。",
        "item_id": "GSW_DEFENSE_CONTEXT",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      },
      {
        "finding": "赛前条目与最终出场/比分部分可对照，但没有独立证据验证其战术或因果解释。",
        "item_id": "SAC_INJURY",
        "source_ids": [
          "FROZEN",
          "RESULT"
        ],
        "verdict": "mixed"
      }
    ],
    "teams": [
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "Official Kings game page checked; no directly usable postgame statement found.",
            "query_or_page": "Sacramento Kings Warriors 110 129 November 25 2026 postgame coach player",
            "status": "found"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "NBA official recap found.",
            "query_or_page": "Sacramento Kings Warriors 110 129 November 25 2026 postgame coach player",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "AP recap found.",
            "query_or_page": "Sacramento Kings Warriors 110 129 November 25 2026 postgame coach player",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "No accessible direct Kings player interview located.",
            "query_or_page": "Sacramento Kings Warriors 110 129 November 25 2026 postgame coach player",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "confirmed",
            "evidence_type": "attributed_reporting",
            "id": "SAC_AP_RECAP",
            "interpretation": "Confirms the published factual recap context; it is not treated as proof of a tactical cause.",
            "observed_at_utc": "2026-11-26T07:29:23.494Z",
            "role": "reporter",
            "source_ids": [
              "AP_RECAP"
            ],
            "speaker": "Associated Press",
            "statement_summary": "AP recap reports the 129-110 Final and leading player production, cross-checked to the official result.",
            "test_indicator": "Use official box/PBP for factual scoring and separate tracking/video for mechanism.",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "No accessible direct postgame coach item located.",
            "phase": "postgame_coach",
            "query_or_page": "Sacramento Kings Warriors postgame coach November 25 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "No accessible direct postgame player item located.",
            "phase": "postgame_player",
            "query_or_page": "Sacramento Kings Warriors postgame player November 25 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "Official team event page was checked, but no attributable postgame team statement was used.",
            "phase": "postgame_team_news",
            "query_or_page": "https://www.nba.com/kings/game/0022600062-kings-vs-warriors-san-francisco-ca-11-25-2026/event-details",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "Postgame recap found; factual claims were cross-checked against the official result and not treated as causal proof.",
            "phase": "independent_reporting",
            "query_or_page": "https://qa.img.cbssports.com/nba/gametracker/playbyplay/NBA_20261125_SAC%40GS/",
            "source_ids": [
              "AP_RECAP"
            ],
            "status": "found"
          }
        ],
        "summary": "Official result and recaps found; no direct Kings coach/player statement used.",
        "team": "SAC"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "Official Steve Kerr postgame video and NBA recap found.",
            "query_or_page": "Golden State Warriors Kings 129 110 November 25 2026 postgame Steve Kerr player",
            "status": "found"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "NBA official recap found.",
            "query_or_page": "Golden State Warriors Kings 129 110 November 25 2026 postgame Steve Kerr player",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "AP recap found.",
            "query_or_page": "Golden State Warriors Kings 129 110 November 25 2026 postgame Steve Kerr player",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "No accessible direct Warriors player interview with transcript located.",
            "query_or_page": "Golden State Warriors Kings 129 110 November 25 2026 postgame Steve Kerr player",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "confirmed",
            "evidence_type": "official_action",
            "id": "GSW_POSTGAME_VIDEO",
            "interpretation": "Confirms publication of a coach postgame item only; it does not establish a tactical cause.",
            "observed_at_utc": "2026-11-26T07:29:23.494Z",
            "role": "coach",
            "source_ids": [
              "GSW_COACH"
            ],
            "speaker": "Steve Kerr",
            "statement_summary": "The official team published a 23-minute Steve Kerr postgame video; no transcript content was available in the retrieved page, so no substantive quote is attributed.",
            "test_indicator": "A transcript or directly reviewed video content would be required for any attributable statement.",
            "topic": "other"
          },
          {
            "application": "context_only",
            "event_time_status": "confirmed",
            "evidence_type": "attributed_reporting",
            "id": "GSW_AP_RECAP",
            "interpretation": "Confirms the published factual recap context; it is not treated as proof of a tactical cause.",
            "observed_at_utc": "2026-11-26T07:29:23.494Z",
            "role": "reporter",
            "source_ids": [
              "AP_RECAP"
            ],
            "speaker": "Associated Press",
            "statement_summary": "AP recap reports the 129-110 Final, Golden State's 20 threes and leading production, cross-checked to the official result.",
            "test_indicator": "Use official box/PBP for factual scoring and separate tracking/video for mechanism.",
            "topic": "other"
          },
          {
            "application": "context_only",
            "event_time_status": "confirmed",
            "evidence_type": "official_action",
            "id": "GSW_NBA_RECAP",
            "interpretation": "Confirms the published factual recap context; it is not treated as proof of a tactical cause.",
            "observed_at_utc": "2026-11-26T07:29:23.494Z",
            "role": "team",
            "source_ids": [
              "NBA_RECAP"
            ],
            "speaker": "NBA",
            "statement_summary": "NBA published an official game recap confirming the 129-110 Final.",
            "test_indicator": "Use official box/PBP for factual scoring and separate tracking/video for mechanism.",
            "topic": "other"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "Official team published a coach postgame video; page provided no transcript used here.",
            "phase": "postgame_coach",
            "query_or_page": "https://www.nba.com/warriors/videos/postgame-warriors-talk-steve-kerr-11-25-2026",
            "source_ids": [
              "GSW_COACH"
            ],
            "status": "found"
          },
          {
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "No accessible direct player item located.",
            "phase": "postgame_player",
            "query_or_page": "Warriors Kings postgame player interview November 25 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "NBA official game recap found.",
            "phase": "postgame_team_news",
            "query_or_page": "https://www.nba.com/watch/video/game-recap-warriors-129-kings-110-nov-25?collection=2026-27-game-recaps&plsrc=nba",
            "source_ids": [
              "NBA_RECAP"
            ],
            "status": "found"
          },
          {
            "checked_at_utc": "2026-11-26T07:29:23.494Z",
            "detail": "Postgame recap found; factual claims were cross-checked against the official result and not treated as causal proof.",
            "phase": "independent_reporting",
            "query_or_page": "https://qa.img.cbssports.com/nba/gametracker/playbyplay/NBA_20261125_SAC%40GS/",
            "source_ids": [
              "AP_RECAP"
            ],
            "status": "found"
          }
        ],
        "summary": "Official coach video exists, but no inaccessible content was invented; factual evaluation relies on the official result.",
        "team": "GSW"
      }
    ]
  },
  "missing_data": {
    "/source_references/0/published_at_utc": "The source page did not expose a reliable publication timestamp; no value was inferred.",
    "/source_references/1/published_at_utc": "The source page did not expose a reliable publication timestamp; no value was inferred.",
    "/source_references/2/published_at_utc": "The source page did not expose a reliable publication timestamp; no value was inferred.",
    "/source_references/3/published_at_utc": "The source page did not expose a reliable publication timestamp; no value was inferred.",
    "/source_references/4/published_at_utc": "The source page did not expose a reliable publication timestamp; no value was inferred."
  },
  "original_scenario_checks": {
    "A_normal": {
      "finding": "GSW方向实现且净胜19；具体机制仍不独立证明。",
      "verdict": "supported"
    },
    "B_favorite_cold": {
      "finding": "favorite GSW三分45.45%，未低于30%。",
      "verdict": "missed"
    },
    "C_favorite_paint": {
      "finding": "正式结果缺少篮下出手/效率。",
      "verdict": "unknown"
    },
    "D_star_limited": {
      "finding": "GSW主要缺阵结构已知，但疑问球员实际出场；功能影响未独立量化。",
      "verdict": "mixed"
    },
    "E_role_breakout": {
      "finding": "冻结版本没有可直接对账的统一角色爆发数值阈值。",
      "verdict": "unknown"
    },
    "F_pace": {
      "finding": "正式结果未建立可核验回合数。",
      "verdict": "unknown"
    }
  },
  "prediction_id": "0022600062-initial",
  "reviewed_at_utc": "2026-11-26T07:29:23.494Z",
  "role_transition_review": {
    "checks": [
      {
        "actual_players": [
          "Brandin Podziemski",
          "Draymond Green"
        ],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 32.017,
            "window": "full game"
          },
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 26.467,
            "window": "full game"
          }
        ],
        "media_item_ids": [],
        "role_id": "GSW_ROLE_1",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [
          "Brandin Podziemski",
          "Draymond Green"
        ],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 32.017,
            "window": "full game"
          },
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 26.467,
            "window": "full game"
          }
        ],
        "media_item_ids": [],
        "role_id": "GSW_ROLE_2",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [
          "Brandin Podziemski",
          "Draymond Green"
        ],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 32.017,
            "window": "full game"
          },
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 26.467,
            "window": "full game"
          }
        ],
        "media_item_ids": [],
        "role_id": "GSW_ROLE_3",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [
          "Brandin Podziemski",
          "Draymond Green"
        ],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 32.017,
            "window": "full game"
          },
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 26.467,
            "window": "full game"
          }
        ],
        "media_item_ids": [],
        "role_id": "GSW_ROLE_4",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "insufficient",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "GSW_ROLE_5",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "insufficient",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "GSW_ROLE_6",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "insufficient",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "GSW_ROLE_7",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [
          "Darius Acuff Jr.",
          "Domantas Sabonis"
        ],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 36.517,
            "window": "full game"
          },
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 36.667,
            "window": "full game"
          }
        ],
        "media_item_ids": [],
        "role_id": "SAC_ROLE_1",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [
          "Darius Acuff Jr.",
          "Domantas Sabonis"
        ],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 36.517,
            "window": "full game"
          },
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 36.667,
            "window": "full game"
          }
        ],
        "media_item_ids": [],
        "role_id": "SAC_ROLE_2",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [
          "Darius Acuff Jr.",
          "Domantas Sabonis"
        ],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 36.517,
            "window": "full game"
          },
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 36.667,
            "window": "full game"
          }
        ],
        "media_item_ids": [],
        "role_id": "SAC_ROLE_3",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [
          "Darius Acuff Jr.",
          "Domantas Sabonis"
        ],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "box_proxy",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 36.517,
            "window": "full game"
          },
          {
            "method": "box_proxy",
            "metric": "minutes",
            "sample_definition": "official player box row",
            "source_ids": [
              "BOX"
            ],
            "unit": "minutes",
            "value": 36.667,
            "window": "full game"
          }
        ],
        "media_item_ids": [],
        "role_id": "SAC_ROLE_4",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "insufficient",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "SAC_ROLE_5",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "insufficient",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "SAC_ROLE_6",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      },
      {
        "actual_players": [],
        "alternative_explanation": "Minutes and box production can arise from lineup, opponent coverage and game state without the predicted role being executed.",
        "basis": "insufficient",
        "effect": "unknown",
        "evidence_review_ids": [
          "EV_INJURY_CURRENT"
        ],
        "execution": "unknown",
        "finding": "Box score confirms only participation/minutes for matched players; it does not establish initiation, pick-and-roll handling, off-ball duty or defensive assignment.",
        "lesson": "Future validation requires tracking, tagged video or playtype evidence; do not promote a box proxy to direct role proof.",
        "measurements": [],
        "media_item_ids": [],
        "role_id": "SAC_ROLE_7",
        "source_ids": [
          "FROZEN",
          "BOX"
        ]
      }
    ],
    "summary": "Fourteen frozen role items were reviewed. Official box rows verify participation/minutes only; execution and effect remain unknown without tracking, tagged video or valid playtype evidence."
  },
  "scenario_checks": {
    "availability": {
      "finding": "Lendeborg与Brandon Williams均有出场及得分，未见该不可用路径触发；限时状态仍缺最终伤病证据。",
      "verdict": "missed"
    },
    "fatigue_rotation": {
      "finding": "没有可靠负荷或完整轮换时序。",
      "verdict": "unknown"
    },
    "late_game": {
      "finding": "已入库结果不含最后5分钟分差、失误和罚球序列。",
      "verdict": "unknown"
    },
    "pace_turnovers": {
      "finding": "正式结果未建立回合数与失误率。",
      "verdict": "unknown"
    },
    "perimeter": {
      "finding": "favorite GSW三分45.45%，未低于30%。",
      "verdict": "missed"
    },
    "rebounding": {
      "finding": "SAC进攻篮板率未建立，不能用总篮板率替代。",
      "verdict": "unknown"
    }
  },
  "source_references": [
    {
      "applies_to": "0022600062",
      "covers": [
        "assessment",
        "evidence_review",
        "role_transition_review"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:24:14.710089Z",
      "source_id": "BOX",
      "title": "NBA Final box archived observation cf390be0fc86ee7ebdb3920c; final_at_utc is verified upper bound, not buzzer time",
      "url": "https://www.nba.com/game/sac-vs-gsw-0022600062/box-score"
    },
    {
      "applies_to": "0022600062",
      "covers": [
        "assessment",
        "evidence_review"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:24:17.251263Z",
      "source_id": "PBP",
      "title": "NBA period-end cumulative score; terminal revision 36ffd35cb2a515c918325775",
      "url": "https://www.nba.com/game/sac-vs-gsw-0022600062/play-by-play"
    },
    {
      "applies_to": "0022600062",
      "covers": [
        "assessment",
        "evidence_review",
        "role_transition_review",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:29:23.494Z",
      "source_id": "FROZEN",
      "title": "Original immutable pregame prediction",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/9eab9b61536db3c3155eab6822bfe822cfd6d2a8/predictions/0022600062-initial/data.json"
    },
    {
      "applies_to": "0022600062",
      "covers": [
        "assessment",
        "evidence_review",
        "role_transition_review"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:29:23.494Z",
      "source_id": "RESULT",
      "title": "Admitted official result with exact opening jump and bounded Final time",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/9eab9b61536db3c3155eab6822bfe822cfd6d2a8/results/0022600062/data.json"
    },
    {
      "applies_to": "0022600062",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-26T07:29:23.494Z",
      "source_id": "GSW_COACH",
      "title": "Official Warriors postgame video: Steve Kerr",
      "url": "https://www.nba.com/warriors/videos/postgame-warriors-talk-steve-kerr-11-25-2026"
    },
    {
      "applies_to": "0022600062",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": "2026-11-26T00:00:00Z",
      "retrieved_at_utc": "2026-11-26T07:29:23.494Z",
      "source_id": "NBA_RECAP",
      "title": "NBA game recap: Warriors 129, Kings 110",
      "url": "https://www.nba.com/watch/video/game-recap-warriors-129-kings-110-nov-25?collection=2026-27-game-recaps&plsrc=nba"
    },
    {
      "applies_to": "0022600062",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": "2026-11-26T00:00:00Z",
      "retrieved_at_utc": "2026-11-26T07:29:23.494Z",
      "source_id": "AP_RECAP",
      "title": "Associated Press recap via CBS Sports",
      "url": "https://qa.img.cbssports.com/nba/gametracker/playbyplay/NBA_20261125_SAC%40GS/"
    }
  ],
  "synthetic": false
}
```
