# review · 0022600053-pre02

- **winner** (supported) 预测BOS胜率0.70，实际BOS 131:116获胜；Brier=0.09，仅是一场。
- **score** (mixed) BOS预计113实际131，低估18且超出100–126区间；WAS预计106实际116，误差10且在93–119区间内。
- **margin** (mixed) 冻结主队分差−7，实际−15，方向正确但有符号误差8。
- **total** (missed) 预计219，实际247，低估28。
- **players** (mixed) Tatum 41分超22–34、6篮板低于7–12、8助攻及37.13分钟在区间；Davis 33分略超18–30、13篮板及36.63分钟在区间；Trae 17分、12助攻、34.75分钟在区间，0篮板低于1–5。
- **quarters** (mixed) 首节BOS领先6接近五分内；半场80:49远超小幅领先；WAS第三节40:24追分符合方向，末节27平且一度追到5分。
- **tactics** (mixed) BOS三分22/51=43.14%、估算进攻效率121.3；WAS得116，冻结的半场限制机制失败。WAS ORB率14/(14+33)=29.79%触发风险，但不证明Robinson缺阵的因果。
- **injuries** (mixed) 独立赛报确认Robinson缺席并记录Hauser首发；正式result仍未确认完整首发/最终伤病，旧预测没有临场版本。
- **pressure** (mixed) 篮板阈值触发；BOS并未外线低迷，反而投进22记三分；Queta四犯与末段被追近被报道，但犯规时序不足以量化整场因果。

- E02 预计分钟及轮换 · 冻结时完整首发为空；赛后报道显示Hauser首发，正式result仍缺完整阵容，无法逐分钟核验轮换。
- E05 外线对位及三分效率 · BOS三分22/51且Tatum、Paul George各6记，模型低估高端外线得分路径；需在同类出手结构前瞻样本验证。
- E06 比赛节奏 · 总分低估28；共享节奏缺统一计算，单场更像效率与投射偏离，不能只调整pace。
- E13 数据获取或质量 · 旧版本缺临场完整伤病、首发和角色数据，且无evidence_trace；按规则不回填旧截止。
- E15 无法可靠归因 · 赛后查到Dybantsa初始挡拆发起与Trae更多无球的教练意图线索，但原始发布时间/截止前可得性和本场实际触球证据未独立锁定，不能事后计为已知遗漏或因果。

## 球员战术角色验收

旧冻结预测没有role_transition，未回填14项。赛后Box显示Trae 12助攻、Dybantsa 7助攻，但助攻是代理指标；转录索引只提供角色意图线索，缺少原始时点、tracking或标注录像，故实际第一发起、挡拆持球和无球职责均保持unknown，不事后计分。

## 结构化明细

```json
{
  "assessment": {
    "injuries": {
      "finding": "独立赛报确认Robinson缺席并记录Hauser首发；正式result仍未确认完整首发/最终伤病，旧预测没有临场版本。",
      "verdict": "mixed"
    },
    "margin": {
      "finding": "冻结主队分差−7，实际−15，方向正确但有符号误差8。",
      "verdict": "mixed"
    },
    "players": {
      "finding": "Tatum 41分超22–34、6篮板低于7–12、8助攻及37.13分钟在区间；Davis 33分略超18–30、13篮板及36.63分钟在区间；Trae 17分、12助攻、34.75分钟在区间，0篮板低于1–5。",
      "verdict": "mixed"
    },
    "pressure": {
      "finding": "篮板阈值触发；BOS并未外线低迷，反而投进22记三分；Queta四犯与末段被追近被报道，但犯规时序不足以量化整场因果。",
      "verdict": "mixed"
    },
    "quarters": {
      "finding": "首节BOS领先6接近五分内；半场80:49远超小幅领先；WAS第三节40:24追分符合方向，末节27平且一度追到5分。",
      "verdict": "mixed"
    },
    "score": {
      "finding": "BOS预计113实际131，低估18且超出100–126区间；WAS预计106实际116，误差10且在93–119区间内。",
      "verdict": "mixed"
    },
    "tactics": {
      "finding": "BOS三分22/51=43.14%、估算进攻效率121.3；WAS得116，冻结的半场限制机制失败。WAS ORB率14/(14+33)=29.79%触发风险，但不证明Robinson缺阵的因果。",
      "verdict": "mixed"
    },
    "total": {
      "finding": "预计219，实际247，低估28。",
      "verdict": "missed"
    },
    "winner": {
      "finding": "预测BOS胜率0.70，实际BOS 131:116获胜；Brier=0.09，仅是一场。",
      "verdict": "supported"
    }
  },
  "errors": [
    {
      "code": "E02",
      "finding": "冻结时完整首发为空；赛后报道显示Hauser首发，正式result仍缺完整阵容，无法逐分钟核验轮换。",
      "kind": "unavailable_pregame",
      "source_ids": [
        "FROZEN",
        "RESULT",
        "BOS_REPORT"
      ]
    },
    {
      "code": "E05",
      "finding": "BOS三分22/51且Tatum、Paul George各6记，模型低估高端外线得分路径；需在同类出手结构前瞻样本验证。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "BOX",
        "BOS_OFFICIAL"
      ]
    },
    {
      "code": "E06",
      "finding": "总分低估28；共享节奏缺统一计算，单场更像效率与投射偏离，不能只调整pace。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "BOX"
      ]
    },
    {
      "code": "E13",
      "finding": "旧版本缺临场完整伤病、首发和角色数据，且无evidence_trace；按规则不回填旧截止。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "RESULT"
      ]
    },
    {
      "code": "E15",
      "finding": "赛后查到Dybantsa初始挡拆发起与Trae更多无球的教练意图线索，但原始发布时间/截止前可得性和本场实际触球证据未独立锁定，不能事后计为已知遗漏或因果。",
      "kind": "uncertain",
      "source_ids": [
        "WAS_FCP",
        "BOX"
      ]
    }
  ],
  "game_id": "0022600053",
  "hypothesis_checks": {
    "H1": {
      "finding": "WAS最终116分，不满足<110；不能把单一得分阈值直接等同于防守机制。",
      "verdict": "missed"
    },
    "H2": {
      "finding": "WAS ORB率14/(14+33)=29.79%，达到28%预设阈值；仅确认风险触发，不确认由Robinson缺阵造成。",
      "verdict": "supported"
    }
  },
  "media_intelligence": {
    "impact_summary": "胜负方向正确，但比赛总分与半场路径明显偏离。WAS前场篮板率阈值触发；角色意图线索未被旧预测记录，但因截止前可得性和执行证据不足，不作事后量化评分。",
    "pregame_checks": [],
    "teams": [
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "凯尔特人官方复盘确认131比116及22/51三分。",
            "query_or_page": "https://www.nba.com/celtics/news/gamerecap-keys-20261124-boswas",
            "status": "found"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "AP赛报确认Tatum 41分、半场80比49。",
            "query_or_page": "https://www.cbsnews.com/boston/news/tatum-scores-41-to-help-celtics-snap-4-game-skid-with-a-131-116-win-over-wizards/",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "报道记录Hauser首发、Robinson缺席以及末节被追近。",
            "query_or_page": "https://www.celticsblog.com/celtics-scores-results/150959/celtics-survive-late-scare-in-nba-cup-beat-wizards-131-116",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "本次复查未确认直接球员赛后发言。",
            "query_or_page": "Celtics player postgame interview Wizards November 24 2026",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "verified_fact",
            "event_time_status": "confirmed",
            "evidence_type": "official_action",
            "id": "BOS_OFFICIAL_RECAP",
            "interpretation": "可核对投射结果与走势，不能单独证明战术因果。",
            "observed_at_utc": "2026-11-25T08:40:54.275Z",
            "role": "team",
            "source_ids": [
              "BOS_OFFICIAL"
            ],
            "speaker": "Boston Celtics",
            "statement_summary": "官方复盘记录球队22投51中的三分表现及末段重新稳住优势。",
            "test_indicator": "后续比赛三分出手质量与末节进攻结构。",
            "topic": "tactics"
          },
          {
            "application": "context_only",
            "event_time_status": "confirmed",
            "evidence_type": "attributed_reporting",
            "id": "BOS_REPORT",
            "interpretation": "补充轮换和犯规事实；首发因果及卡位影响仍需官方阵容或录像。",
            "observed_at_utc": "2026-11-25T08:40:54.275Z",
            "role": "reporter",
            "source_ids": [
              "BOS_REPORT"
            ],
            "speaker": "CelticsBlog",
            "statement_summary": "报道记录Sam Hauser首发、Mitchell Robinson缺席及Queta第三节累计四犯。",
            "test_indicator": "内线犯规时点、五人阵容和对手二次进攻。",
            "topic": "rotation"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "未确认对应直接教练发言。",
            "phase": "postgame_coach",
            "query_or_page": "Joe Mazzulla postgame Wizards November 24 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "未确认对应直接球员发言。",
            "phase": "postgame_player",
            "query_or_page": "Celtics player postgame interview Wizards November 24 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "官方球队赛后复盘已核验。",
            "phase": "postgame_team_news",
            "query_or_page": "https://www.nba.com/celtics/news/gamerecap-keys-20261124-boswas",
            "source_ids": [
              "BOS_OFFICIAL"
            ],
            "status": "found"
          },
          {
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "独立比赛报道已核验。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.celticsblog.com/celtics-scores-results/150959/celtics-survive-late-scare-in-nba-cup-beat-wizards-131-116",
            "source_ids": [
              "BOS_REPORT"
            ],
            "status": "found"
          }
        ],
        "summary": "官方与独立赛报确认投射和轮换结果；未找到直接赛后球员采访。",
        "team": "BOS"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "本次复查未确认球队官方赛后材料。",
            "query_or_page": "site:nba.com/wizards Brian Keefe postgame Celtics November 24 2026",
            "status": "searched_no_relevant"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "AP赛报确认华盛顿从31分半场劣势追近至5分。",
            "query_or_page": "https://www.cbsnews.com/boston/news/tatum-scores-41-to-help-celtics-snap-4-game-skid-with-a-131-116-win-over-wizards/",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "华盛顿侧报道记录半场落后及反扑。",
            "query_or_page": "https://www.bulletsforever.com/washington-wizards-recaps/74340/wizards-vs-celtics-recap-washington-comes-up-short-against-celtics-131-116",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "赛前教练/球员角色引语的转录索引被找到；原始发言时间和旧截止前可得性未在本次独立确认。",
            "query_or_page": "https://fcp.news/teams/WAS?cat=gameplan",
            "status": "found"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "confirmed",
            "evidence_type": "attributed_reporting",
            "id": "WAS_REPORT",
            "interpretation": "可核对比赛走势；不能单独证明角色或体能原因。",
            "observed_at_utc": "2026-11-25T08:40:54.275Z",
            "role": "reporter",
            "source_ids": [
              "WAS_REPORT"
            ],
            "speaker": "Bullets Forever",
            "statement_summary": "报道记录华盛顿半场落后31分并在下半场追近。",
            "test_indicator": "逐节进攻效率、阵容组合和对手投射回归。",
            "topic": "tactics"
          },
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "WAS_ROLE_INTENT",
            "interpretation": "这是角色意图线索，不等于本场实际执行；当前页面未独立锁定原始发言时间与旧预测截止前可见性，因此不作事后计分。",
            "observed_at_utc": "2026-11-25T08:40:54.275Z",
            "role": "coach",
            "source_ids": [
              "WAS_FCP"
            ],
            "speaker": "Brian Keefe（转录索引）",
            "statement_summary": "转录索引称教练计划让AJ Dybantsa更多作为挡拆初始攻击者，并让Trae Young更多无球移动以制造两人防守。",
            "test_indicator": "需用原始发布时刻、触球/持球/挡拆回合或标注录像核验。",
            "topic": "rotation"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "未确认本场直接赛后教练发言；FCP条目属于赛前角色线索。",
            "phase": "postgame_coach",
            "query_or_page": "site:nba.com/wizards Brian Keefe postgame Celtics November 24 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "未确认本场直接赛后球员发言。",
            "phase": "postgame_player",
            "query_or_page": "Wizards player postgame interview Celtics November 24 2026",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "未确认对应球队官方赛后材料。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/wizards Celtics 131 116 November 24 2026 recap",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T08:40:54.275Z",
            "detail": "独立比赛报道已核验。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.bulletsforever.com/washington-wizards-recaps/74340/wizards-vs-celtics-recap-washington-comes-up-short-against-celtics-131-116",
            "source_ids": [
              "WAS_REPORT"
            ],
            "status": "found"
          }
        ],
        "summary": "比赛走势有多源报道；找到角色意图转录线索，但截止时点和实际执行均未充分核验。",
        "team": "WAS"
      }
    ]
  },
  "missing_data": {
    "/source_references/0/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/1/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/2/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/3/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/5/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/6/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。",
    "/source_references/7/published_at_utc": "来源未提供可核验的精确UTC发布时间；不推定。"
  },
  "original_scenario_checks": {
    "A_normal": {
      "finding": "BOS获胜，但WAS得116而非<110；正常结果成立，预设机制阈值失败。",
      "verdict": "mixed"
    },
    "B_favorite_cold": {
      "finding": "BOS三分43.14%，未触发<30%。",
      "verdict": "missed"
    },
    "C_favorite_paint": {
      "finding": "WAS ORB率29.79%达到28%；实际主队分差−15而非情景−2，风险触发未使比赛更接近。",
      "verdict": "supported"
    },
    "D_star_limited": {
      "finding": "Tatum 41分、37.13分钟，未触发得分<22或分钟<30。",
      "verdict": "missed"
    },
    "E_role_breakout": {
      "finding": "Kyshawn George命中4记三分，未达5记。",
      "verdict": "missed"
    },
    "F_pace": {
      "finding": "BOS估算108、WAS 102.44，单方超过106但两队公式估值不一致；不把它当稳定共享pace阈值。",
      "verdict": "mixed"
    }
  },
  "prediction_id": "0022600053-pre02",
  "reviewed_at_utc": "2026-11-25T08:40:54.275Z",
  "role_transition_review": {
    "checks": [],
    "summary": "旧冻结预测没有role_transition，未回填14项。赛后Box显示Trae 12助攻、Dybantsa 7助攻，但助攻是代理指标；转录索引只提供角色意图线索，缺少原始时点、tracking或标注录像，故实际第一发起、挡拆持球和无球职责均保持unknown，不事后计分。"
  },
  "scenario_checks": {
    "availability": {
      "finding": "Queta 24.97分钟、4次犯规，报道第三节累计四犯；WAS ORB阈值触发，但没有早期每次犯规与二次进攻的完整因果链。",
      "verdict": "mixed"
    },
    "fatigue_rotation": {
      "finding": "WAS第三节追16分、末节打平；缺少跑动和阵容时序，不能把BOS波动归因旅行体能。",
      "verdict": "unknown"
    },
    "late_game": {
      "finding": "公开赛报称WAS末节一度追到5分，达到边界但未证实严格低于或等于5的全部时间窗；最终仍输15。",
      "verdict": "mixed"
    },
    "pace_turnovers": {
      "finding": "BOS单方估算108回合、WAS 102.44，公式不一致不能当共享节奏；总分247明显超过219，主要伴随BOS高效投射。",
      "verdict": "mixed"
    },
    "perimeter": {
      "finding": "BOS三分43.14%，未低于30%；Kyshawn George命中4记，未达5记。",
      "verdict": "missed"
    },
    "rebounding": {
      "finding": "WAS ORB率29.79%，达到28%阈值。",
      "verdict": "supported"
    }
  },
  "source_references": [
    {
      "applies_to": "0022600053",
      "covers": [
        "assessment"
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
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T04:07:44.345527Z",
      "source_id": "PBP",
      "title": "Archived NBA Final cumulative period scores and events",
      "url": "https://www.nba.com/game/bos-vs-was-0022600053/play-by-play"
    },
    {
      "applies_to": "0022600053",
      "covers": [
        "assessment"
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
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "RESULT",
      "title": "Admitted official result with exact tipoff and bounded final time",
      "url": "https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/dd979479b928705ebaba45342a2f81a3075f0789/results/0022600053/data.json"
    },
    {
      "applies_to": "0022600053",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "official",
      "published_at_utc": "2026-11-25T04:55:00Z",
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "BOS_OFFICIAL",
      "title": "Boston Celtics official game recap",
      "url": "https://www.nba.com/celtics/news/gamerecap-keys-20261124-boswas"
    },
    {
      "applies_to": "0022600053",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "BOS_REPORT",
      "title": "CelticsBlog game report",
      "url": "https://www.celticsblog.com/celtics-scores-results/150959/celtics-survive-late-scare-in-nba-cup-beat-wizards-131-116"
    },
    {
      "applies_to": "0022600053",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "WAS_REPORT",
      "title": "Bullets Forever game report",
      "url": "https://www.bulletsforever.com/washington-wizards-recaps/74340/wizards-vs-celtics-recap-washington-comes-up-short-against-celtics-131-116"
    },
    {
      "applies_to": "0022600053",
      "covers": [
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T08:40:54.275Z",
      "source_id": "WAS_FCP",
      "title": "Wizards role and gameplan quote index",
      "url": "https://fcp.news/teams/WAS?cat=gameplan"
    }
  ],
  "synthetic": false
}
```
