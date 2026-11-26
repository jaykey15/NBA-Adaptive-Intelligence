# review · 0022600052-v12-initial

- **winner** (supported) 预测DET胜率0.621，实际DET 104:86获胜；Brier=(1−0.621)^2=0.143641，仅是一场。
- **score** (missed) DET预计112实际104，误差8；ORL预计108实际86，误差22；两队均在冻结区间内但点估计总体高估。
- **margin** (mixed) 冻结主队分差−4，实际−18，方向正确但有符号误差14。
- **total** (missed) 预计220，实际190，高估30。
- **players** (mixed) Cunningham未出现在官方实际出场记录，赛报称膝伤缺席；Bane 21分、5助攻、33.97分钟在区间内，1篮板低于3–9。
- **quarters** (missed) 冻结半场DET 55:54，实际DET 48:36；首节DET落后6分，第二节32:14反超，末节也未进入一球决胜。
- **tactics** (mixed) ORL 34/83投篮、20失误，DET 39/79且三分15/36；官方球队赛报与独立报道支持失误和低效同时出现，但冻结分析未量化该路径，因果仍未知。
- **injuries** (missed) Cunningham冻结时为probable，实际未出场；最终伤病字段仍为空，赛报仅能核实缺席事实。缺少临场版本。
- **pressure** (mixed) ORL前场篮板率10/(10+34)=22.73%，未触发30%；双方三分均不低于30%；Cunningham未出场触发可用性风险。

- E01 伤病及阵容判断 · Cunningham由probable变为未出场且没有临场冻结；现有证据未锁定状态变化何时公开，不能倒推为赛前已知遗漏。
- E02 预计分钟及轮换 · 冻结时双方首发为空，实际也未在正式result中确认完整首发；轮换职责无法逐项比较。
- E06 比赛节奏 · 总分高估30，且未把ORL失误风险纳入基础总分；需在更多前瞻样本验证失误与低效修正。
- E13 数据获取或质量 · 缺少临场伤病、完整首发和统一回合口径，数据门禁允许了较宽区间但点估计仍过高。
- E14 概率校准 · 分差方向正确但低估14，总分高估30；不能因一场立即改权重，应进入前瞻配对验证。

## 球员战术角色验收

旧冻结预测没有role_transition，按规则不回填。现有Box和赛报不足以重建双方七类角色，因此不作事后角色评分。

## 结构化明细

```json
{
  "assessment": {
    "injuries": {
      "finding": "Cunningham冻结时为probable，实际未出场；最终伤病字段仍为空，赛报仅能核实缺席事实。缺少临场版本。",
      "verdict": "missed"
    },
    "margin": {
      "finding": "冻结主队分差−4，实际−18，方向正确但有符号误差14。",
      "verdict": "mixed"
    },
    "players": {
      "finding": "Cunningham未出现在官方实际出场记录，赛报称膝伤缺席；Bane 21分、5助攻、33.97分钟在区间内，1篮板低于3–9。",
      "verdict": "mixed"
    },
    "pressure": {
      "finding": "ORL前场篮板率10/(10+34)=22.73%，未触发30%；双方三分均不低于30%；Cunningham未出场触发可用性风险。",
      "verdict": "mixed"
    },
    "quarters": {
      "finding": "冻结半场DET 55:54，实际DET 48:36；首节DET落后6分，第二节32:14反超，末节也未进入一球决胜。",
      "verdict": "missed"
    },
    "score": {
      "finding": "DET预计112实际104，误差8；ORL预计108实际86，误差22；两队均在冻结区间内但点估计总体高估。",
      "verdict": "missed"
    },
    "tactics": {
      "finding": "ORL 34/83投篮、20失误，DET 39/79且三分15/36；官方球队赛报与独立报道支持失误和低效同时出现，但冻结分析未量化该路径，因果仍未知。",
      "verdict": "mixed"
    },
    "total": {
      "finding": "预计220，实际190，高估30。",
      "verdict": "missed"
    },
    "winner": {
      "finding": "预测DET胜率0.621，实际DET 104:86获胜；Brier=(1−0.621)^2=0.143641，仅是一场。",
      "verdict": "supported"
    }
  },
  "errors": [
    {
      "code": "E01",
      "finding": "Cunningham由probable变为未出场且没有临场冻结；现有证据未锁定状态变化何时公开，不能倒推为赛前已知遗漏。",
      "kind": "unavailable_pregame",
      "source_ids": [
        "FROZEN",
        "BOX",
        "DET_AP"
      ]
    },
    {
      "code": "E02",
      "finding": "冻结时双方首发为空，实际也未在正式result中确认完整首发；轮换职责无法逐项比较。",
      "kind": "unavailable_pregame",
      "source_ids": [
        "FROZEN",
        "RESULT"
      ]
    },
    {
      "code": "E06",
      "finding": "总分高估30，且未把ORL失误风险纳入基础总分；需在更多前瞻样本验证失误与低效修正。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "BOX",
        "ORL_OFFICIAL"
      ]
    },
    {
      "code": "E13",
      "finding": "缺少临场伤病、完整首发和统一回合口径，数据门禁允许了较宽区间但点估计仍过高。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "RESULT"
      ]
    },
    {
      "code": "E14",
      "finding": "分差方向正确但低估14，总分高估30；不能因一场立即改权重，应进入前瞻配对验证。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "RESULT"
      ]
    }
  ],
  "game_id": "0022600052",
  "hypothesis_checks": {
    "H1": {
      "finding": "DET确实获胜且半场领先12分，但冻结测试只验证结果，未取得统一半场效率机制证据。",
      "verdict": "mixed"
    },
    "H2": {
      "finding": "ORL ORB率22.73%，低于30%阈值；最终分差反而扩大至18。",
      "verdict": "missed"
    }
  },
  "media_intelligence": {
    "impact_summary": "赛后材料确认Cunningham实际缺席及ORL 20次失误；前者暴露临场伤病更新缺口，后者解释比赛路径但未在赛前量化。",
    "pregame_checks": [],
    "teams": [
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "未确认本场赛后直接教练或球队材料。",
            "query_or_page": "site:nba.com/pistons J B Bickerstaff postgame Orlando November 24 2026",
            "status": "searched_no_relevant"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "未确认NBA联盟赛后材料。",
            "query_or_page": "site:nba.com Pistons recap Orlando November 24 2026",
            "status": "searched_no_relevant"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "美联社赛报核实Cunningham因膝伤缺席及Isaiah Joe得21分。",
            "query_or_page": "https://www.washingtonpost.com/sports/nba/2026/11/24/pistons-magic-score/79023418-e87a-11f1-8db0-6f1e3c389e7c_story.html",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "未确认本场球员直接赛后发言。",
            "query_or_page": "Pistons player postgame interview Orlando November 24 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "confirmed",
            "evidence_type": "attributed_reporting",
            "id": "DET_AP",
            "interpretation": "可用于核对实际缺阵和得分；无法确定该伤情在冻结截止时是否已正式发布。",
            "observed_at_utc": "2026-11-25T04:10:18Z",
            "role": "reporter",
            "source_ids": [
              "DET_AP"
            ],
            "speaker": "Associated Press",
            "statement_summary": "赛报核实Cade Cunningham因膝伤缺席，Isaiah Joe得到21分。",
            "test_indicator": "下一场赛前重新核验Cunningham状态及替代持球分钟。",
            "topic": "availability"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "未找到对应直接教练发言。",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com/pistons J B Bickerstaff postgame Orlando November 24 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "未找到对应直接球员发言。",
            "phase": "postgame_player",
            "query_or_page": "Pistons player postgame interview Orlando November 24 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "未找到对应球队材料。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com Pistons recap Orlando November 24 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "找到AP赛报；不把赛后描述当赛前已知事实。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.washingtonpost.com/sports/nba/2026/11/24/pistons-magic-score/79023418-e87a-11f1-8db0-6f1e3c389e7c_story.html",
            "source_ids": [
              "DET_AP"
            ],
            "status": "found"
          }
        ],
        "summary": "仅找到独立赛报，未找到本场DET直接赛后采访。",
        "team": "DET"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "魔术官方赛后报道含教练表态、20次失误和8次罚球。",
            "query_or_page": "https://www.nba.com/magic/news/turnovers-poor-shooting-trouble-orlando-magic-in-nba-cup-loss-to-detroit-pistons-20261124",
            "status": "found"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "未确认独立联盟赛后材料。",
            "query_or_page": "site:nba.com November 24 2026 Pistons 104 Magic 86",
            "status": "searched_no_relevant"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "独立赛报记录魔术第二节11次失误、单节14比32。",
            "query_or_page": "https://www.reuters.com/sports/basketball/big-second-quarter-boosts-pistons-past-magic--flm-2026-11-25/",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "未确认本场球员直接赛后发言。",
            "query_or_page": "Magic player postgame interview Detroit November 24 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "confirmed",
            "evidence_type": "direct_statement",
            "id": "ORL_COACH",
            "interpretation": "是赛后态度表述，不能量化失误成因或分差因果。",
            "observed_at_utc": "2026-11-25T04:10:18Z",
            "role": "coach",
            "source_ids": [
              "ORL_OFFICIAL"
            ],
            "speaker": "Sean Sweeney",
            "statement_summary": "教练表示球队需要改善主场表现。",
            "test_indicator": "后续主场比赛的失误率、进攻效率及轮换是否改变。",
            "topic": "effort"
          },
          {
            "application": "verified_fact",
            "event_time_status": "confirmed",
            "evidence_type": "official_action",
            "id": "ORL_NEWS",
            "interpretation": "与官方Box统计一致，可作为本场事实。",
            "observed_at_utc": "2026-11-25T04:10:18Z",
            "role": "team",
            "source_ids": [
              "ORL_OFFICIAL"
            ],
            "speaker": "Orlando Magic",
            "statement_summary": "球队官方赛报列出20次失误和8次罚球出手。",
            "test_indicator": "下一场在同类防守压力下的失误和罚球制造。",
            "topic": "tactics"
          },
          {
            "application": "context_only",
            "event_time_status": "confirmed",
            "evidence_type": "attributed_reporting",
            "id": "ORL_FLM",
            "interpretation": "支持第二节崩盘与失误同时出现，不单独证明因果。",
            "observed_at_utc": "2026-11-25T04:10:18Z",
            "role": "reporter",
            "source_ids": [
              "ORL_FLM"
            ],
            "speaker": "Field Level Media",
            "statement_summary": "报道指出魔术第二节出现11次失误并以14比32落后。",
            "test_indicator": "逐回合区分活球与死球失误以及对应转换得分。",
            "topic": "tactics"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "官方球队赛报收录教练赛后表态。",
            "phase": "postgame_coach",
            "query_or_page": "https://www.nba.com/magic/news/turnovers-poor-shooting-trouble-orlando-magic-in-nba-cup-loss-to-detroit-pistons-20261124",
            "source_ids": [
              "ORL_OFFICIAL"
            ],
            "status": "found"
          },
          {
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "未找到对应直接球员发言。",
            "phase": "postgame_player",
            "query_or_page": "Magic player postgame interview Detroit November 24 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "官方球队赛报已核验。",
            "phase": "postgame_team_news",
            "query_or_page": "https://www.nba.com/magic/news/turnovers-poor-shooting-trouble-orlando-magic-in-nba-cup-loss-to-detroit-pistons-20261124",
            "source_ids": [
              "ORL_OFFICIAL"
            ],
            "status": "found"
          },
          {
            "checked_at_utc": "2026-11-25T04:10:18Z",
            "detail": "独立赛报已核验。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.reuters.com/sports/basketball/big-second-quarter-boosts-pistons-past-magic--flm-2026-11-25/",
            "source_ids": [
              "ORL_FLM"
            ],
            "status": "found"
          }
        ],
        "summary": "官方球队赛报和独立赛报均支持失误与低效是本场关键观测；因果仍需逐回合分类。",
        "team": "ORL"
      }
    ]
  },
  "missing_data": {
    "/source_references/0/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/1/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/2/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/3/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/4/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/5/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/6/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。"
  },
  "original_scenario_checks": {
    "A_normal": {
      "finding": "核心Cunningham未出场，正常职责条件未成立；虽DET获胜，不能视为正常路径验证。",
      "verdict": "missed"
    },
    "B_favorite_cold": {
      "finding": "DET三分41.67%，未触发低于30%。",
      "verdict": "missed"
    },
    "C_favorite_paint": {
      "finding": "ORL ORB率22.73%，未触发30%。",
      "verdict": "missed"
    },
    "D_star_limited": {
      "finding": "Cunningham未出场，触发不足28分钟；冻结时没有条件胜率或分差，故只确认触发。",
      "verdict": "supported"
    },
    "E_role_breakout": {
      "finding": "ORL没有球员命中至少5记三分；Bane命中4记。",
      "verdict": "missed"
    },
    "F_pace": {
      "finding": "双方共享节奏无法由两个不同估算值硬判；平均约95.06，不满足<94或>106。",
      "verdict": "missed"
    }
  },
  "prediction_id": "0022600052-v12-initial",
  "reviewed_at_utc": "2026-11-25T08:40:54.275Z",
  "role_transition_review": {
    "checks": [],
    "summary": "旧冻结预测没有role_transition，按规则不回填。现有Box和赛报不足以重建双方七类角色，因此不作事后角色评分。"
  },
  "scenario_checks": {
    "availability": {
      "finding": "Cunningham实际未进入出场记录，低于28分钟触发条件；缺阵原因以赛后赛报核实，截止前可得性未知。",
      "verdict": "supported"
    },
    "fatigue_rotation": {
      "finding": "缺少速度、跑动和五人阵容时序，不能把下半场结果归因体能。",
      "verdict": "unknown"
    },
    "late_game": {
      "finding": "末节开始DET领先12分并最终赢18分，未见最后5分钟进入5分内的证据。",
      "verdict": "missed"
    },
    "pace_turnovers": {
      "finding": "估算回合DET 93.60、ORL 96.52，口径不形成双方共同低于94；ORL 20次失误成为更清晰的偏离路径。",
      "verdict": "mixed"
    },
    "perimeter": {
      "finding": "DET三分41.67%、ORL 33.33%，均未低于30%；ORL单人最多Bane 4记三分。",
      "verdict": "missed"
    },
    "rebounding": {
      "finding": "ORL ORB率22.73%，未达30%。",
      "verdict": "missed"
    }
  },
  "source_references": [
    {
      "applies_to": "0022600052",
      "covers": [
        "assessment"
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
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T02:51:19.063058Z",
      "source_id": "PBP",
      "title": "Archived NBA Final cumulative period scores and events",
      "url": "https://www.nba.com/game/det-vs-orl-0022600052/play-by-play"
    },
    {
      "applies_to": "0022600052",
      "covers": [
        "assessment"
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
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "RESULT",
      "title": "Admitted official result with exact tipoff and bounded final time",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/dd979479b928705ebaba45342a2f81a3075f0789/results/0022600052/data.json"
    },
    {
      "applies_to": "0022600052",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T04:10:18Z",
      "source_id": "DET_AP",
      "title": "AP recap via Washington Post",
      "url": "https://www.washingtonpost.com/sports/nba/2026/11/24/pistons-magic-score/79023418-e87a-11f1-8db0-6f1e3c389e7c_story.html"
    },
    {
      "applies_to": "0022600052",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T04:10:18Z",
      "source_id": "ORL_OFFICIAL",
      "title": "Orlando Magic official postgame report",
      "url": "https://www.nba.com/magic/news/turnovers-poor-shooting-trouble-orlando-magic-in-nba-cup-loss-to-detroit-pistons-20261124"
    },
    {
      "applies_to": "0022600052",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T04:10:18Z",
      "source_id": "ORL_FLM",
      "title": "Field Level Media recap via Reuters",
      "url": "https://www.reuters.com/sports/basketball/big-second-quarter-boosts-pistons-past-magic--flm-2026-11-25/"
    }
  ],
  "synthetic": false
}
```
