# review · 0022600054-v12-initial

- **winner** (missed) 预测DEN胜率0.65，实际DAL胜120:101；Brier=0.4225，不代表长期校准。
- **score** (missed) DEN 118→101，高估17；DAL 113→120，低估7。主队得分区间未覆盖。
- **margin** (missed) 主队预计+5，实际−19，有符号误差+24。
- **total** (mixed) 231→221，高估10；仅是单场误差。
- **players** (mixed) 约基奇18分(22–35外)、11篮板(9–17内)、5助攻(6–13外)、32.5分钟(31–39内)；弗拉格24分(18–31内)、6篮板(4–11内)、12助攻(3–9外)、31.45分钟(30–39内)。名称Jokic/Jokić旧程序漏评，独立核对。
- **quarters** (missed) 主队Q1 17:24、半场39:58而非59:56；Q3赢12分追至77:84，Q4再输12分。半场主队分差误差22。
- **tactics** (mixed) 官方计数：DEN 34/85 FG、12/39三分、18失误、12 ORB、29 DRB；DAL 48/98 FG、11/37三分、12失误、14 ORB、34 DRB。两分22/46对37/61；DAL 31助攻/13抢断。报道快攻35:7、内线68:38；这些结果支持转换与内线差距，未证明具体防守轮换机制。
- **injuries** (mixed) Lively赛前out；Washington赛前questionable，实际24.617分钟14分6板；替代贡献存在。不能据此认定当时已能确定出战；临场版本缺失。
- **pressure** (mixed) 赛前识别二次进攻风险但未量化多数条件胜率；实际ORB阈值触发、非三分爆发路径。原常规领先路径失败，其他机制证据不全。

- E02 预计分钟及轮换 · 未确认双方首发或240分钟分配；预测明确承认缺失，临场未形成新版本。
- E03 内线及护筐 · 赛前根据客队内线减员倾向主队；DAL两分37/61、DEN22/46，内线差距提示需核验剩余中锋与侧翼替代。因果未知。
- E04 篮板保护与二次进攻 · 已提出篮板风险但未量化条件分差；14/43触发，须用二次机会数据区分贡献。
- E10 低估结构性克制 · DAL失误更少、两分效率及转换得分占优；弗拉格助攻超过区间。提议赛前检验失误—转换—替代组织交互，非已证实规律。
- E13 数据获取或质量 · 近5场高阶、完整轮换及旅行负荷缺失；未补临场冻结；不得以赛后数据填补。
- E14 概率校准 · 主客得失分交叉平均基础约DEN+0.95，主场和内线减员共主观净加约4分，标准差13未经校准；须以前瞻配对验证而不是因一场失利改变生产权重。
- E15 无法可靠归因 · 未确认具体挡拆、护筐、换防、体能机制和教练指令，不能把相关统计变成因果。

## 结构化明细

```json
{
  "assessment": {
    "injuries": {
      "finding": "Lively赛前out；Washington赛前questionable，实际24.617分钟14分6板；替代贡献存在。不能据此认定当时已能确定出战；临场版本缺失。",
      "verdict": "mixed"
    },
    "margin": {
      "finding": "主队预计+5，实际−19，有符号误差+24。",
      "verdict": "missed"
    },
    "players": {
      "finding": "约基奇18分(22–35外)、11篮板(9–17内)、5助攻(6–13外)、32.5分钟(31–39内)；弗拉格24分(18–31内)、6篮板(4–11内)、12助攻(3–9外)、31.45分钟(30–39内)。名称Jokic/Jokić旧程序漏评，独立核对。",
      "verdict": "mixed"
    },
    "pressure": {
      "finding": "赛前识别二次进攻风险但未量化多数条件胜率；实际ORB阈值触发、非三分爆发路径。原常规领先路径失败，其他机制证据不全。",
      "verdict": "mixed"
    },
    "quarters": {
      "finding": "主队Q1 17:24、半场39:58而非59:56；Q3赢12分追至77:84，Q4再输12分。半场主队分差误差22。",
      "verdict": "missed"
    },
    "score": {
      "finding": "DEN 118→101，高估17；DAL 113→120，低估7。主队得分区间未覆盖。",
      "verdict": "missed"
    },
    "tactics": {
      "finding": "官方计数：DEN 34/85 FG、12/39三分、18失误、12 ORB、29 DRB；DAL 48/98 FG、11/37三分、12失误、14 ORB、34 DRB。两分22/46对37/61；DAL 31助攻/13抢断。报道快攻35:7、内线68:38；这些结果支持转换与内线差距，未证明具体防守轮换机制。",
      "verdict": "mixed"
    },
    "total": {
      "finding": "231→221，高估10；仅是单场误差。",
      "verdict": "mixed"
    },
    "winner": {
      "finding": "预测DEN胜率0.65，实际DAL胜120:101；Brier=0.4225，不代表长期校准。",
      "verdict": "missed"
    }
  },
  "errors": [
    {
      "code": "E02",
      "finding": "未确认双方首发或240分钟分配；预测明确承认缺失，临场未形成新版本。",
      "kind": "unavailable_pregame",
      "source_ids": [
        "FROZEN",
        "RESULT"
      ]
    },
    {
      "code": "E03",
      "finding": "赛前根据客队内线减员倾向主队；DAL两分37/61、DEN22/46，内线差距提示需核验剩余中锋与侧翼替代。因果未知。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "BOX",
        "DENMEDIA"
      ]
    },
    {
      "code": "E04",
      "finding": "已提出篮板风险但未量化条件分差；14/43触发，须用二次机会数据区分贡献。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "BOX"
      ]
    },
    {
      "code": "E10",
      "finding": "DAL失误更少、两分效率及转换得分占优；弗拉格助攻超过区间。提议赛前检验失误—转换—替代组织交互，非已证实规律。",
      "kind": "systematic_candidate",
      "source_ids": [
        "BOX",
        "WIRE",
        "DENMEDIA",
        "FROZEN"
      ]
    },
    {
      "code": "E13",
      "finding": "近5场高阶、完整轮换及旅行负荷缺失；未补临场冻结；不得以赛后数据填补。",
      "kind": "unavailable_pregame",
      "source_ids": [
        "FROZEN",
        "RESULT"
      ]
    },
    {
      "code": "E14",
      "finding": "主客得失分交叉平均基础约DEN+0.95，主场和内线减员共主观净加约4分，标准差13未经校准；须以前瞻配对验证而不是因一场失利改变生产权重。",
      "kind": "systematic_candidate",
      "source_ids": [
        "FROZEN",
        "RESULT"
      ]
    },
    {
      "code": "E15",
      "finding": "未确认具体挡拆、护筐、换防、体能机制和教练指令，不能把相关统计变成因果。",
      "kind": "uncertain",
      "source_ids": [
        "BOX",
        "PBP",
        "DENMEDIA"
      ]
    }
  ],
  "game_id": "0022600054",
  "hypothesis_checks": {
    "H1": {
      "finding": "半场39:58且最终101:120，预期主队优势未实现；不能由比分单独推断策应方式。",
      "verdict": "missed"
    },
    "H2": {
      "finding": "DAL ORB/(ORB+DEN DRB)=14/(14+29)=32.56%，达到30%阈值；分差不是收窄而是客队净胜19。二次机会因果贡献未确认。",
      "verdict": "mixed"
    }
  },
  "media_intelligence": {
    "impact_summary": "公开报道补充快攻和内线差距；没有核验到直接赛后采访，不归因私下心理、战术指令。",
    "pregame_checks": [],
    "teams": [
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "本次检索未确认本场赛后直接发言或球队公告；赛前文章不冒充赛后采访。",
            "query_or_page": "site:nba.com/nuggets/news Mavericks Nuggets November 24 2026 postgame Adelman",
            "status": "searched_no_relevant"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "赛后报道检索到；未作为直接采访证据。",
            "query_or_page": "https://www.reuters.com/sports/basketball/cooper-flagg-mavericks-strong-start-downing-nuggets--flm-2026-11-25/",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "赛后报道检索到；未作为直接采访证据。",
            "query_or_page": "https://denversports.com/nba/denver-nuggets/cupsetting-run-off-floor-mavs",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "本次检索未确认本场赛后直接发言或球队公告；赛前文章不冒充赛后采访。",
            "query_or_page": "Denver Nuggets Dallas Mavericks November 24 2026 postgame interview Flagg Adelman 120 101",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "DEN-recap",
            "interpretation": "独立赛后报道与正式比分及球员统计相符；具体战术因果须用录像和逐回合验证。时间为实际检索时刻，报道可能早于首个正式Final抓取上界。",
            "observed_at_utc": "2026-11-25T06:28:01Z",
            "role": "reporter",
            "source_ids": [
              "WIRE",
              "DENMEDIA"
            ],
            "speaker": "Field Level Media（Reuters刊载）",
            "statement_summary": "报道确认掘金18次失误、约基奇18分11篮板；Denver Sports报道快攻7比35、内线38比68。",
            "test_indicator": "下一场对手失误、转换机会、两分效率、球员助攻及真实角色。",
            "topic": "tactics"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "检索未确认本场赛后直接讲话/公告；保留缺口。",
            "phase": "postgame_coach",
            "query_or_page": "Denver Nuggets Dallas Mavericks November 24 2026 postgame interview Flagg Adelman 120 101",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "检索未确认本场赛后直接讲话/公告；保留缺口。",
            "phase": "postgame_player",
            "query_or_page": "Denver Nuggets Dallas Mavericks November 24 2026 postgame interview Flagg Adelman 120 101",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "检索未确认本场赛后直接讲话/公告；保留缺口。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/nuggets/news Mavericks Nuggets November 24 2026 postgame Adelman",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "确认独立赛后报道；未将记者描述当成因果证据。",
            "phase": "independent_reporting",
            "query_or_page": "https://denversports.com/nba/denver-nuggets/cupsetting-run-off-floor-mavs",
            "source_ids": [
              "WIRE",
              "DENMEDIA"
            ],
            "status": "found"
          }
        ],
        "summary": "以官方档案作事实基础，媒体只补充语境；未找到直接赛后采访。",
        "team": "DEN"
      },
      {
        "checks": [
          {
            "channel": "official_team",
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "本次检索未确认本场赛后直接发言或球队公告；赛前文章不冒充赛后采访。",
            "query_or_page": "site:nba.com/mavs/news Mavericks Nuggets November 24 2026 Flagg 120 101 postgame",
            "status": "searched_no_relevant"
          },
          {
            "channel": "league_media",
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "赛后报道检索到；未作为直接采访证据。",
            "query_or_page": "https://www.reuters.com/sports/basketball/cooper-flagg-mavericks-strong-start-downing-nuggets--flm-2026-11-25/",
            "status": "found"
          },
          {
            "channel": "beat_reporting",
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "赛后报道检索到；未作为直接采访证据。",
            "query_or_page": "https://www.mavsmoneyball.com/dallas-mavericks-game-coverage/64128/mavericks-vs-nuggets-recap-120-101-dallas-denver-final-score-cooper-flagg",
            "status": "found"
          },
          {
            "channel": "player_media",
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "本次检索未确认本场赛后直接发言或球队公告；赛前文章不冒充赛后采访。",
            "query_or_page": "Denver Nuggets Dallas Mavericks November 24 2026 postgame interview Flagg Adelman 120 101",
            "status": "searched_no_relevant"
          }
        ],
        "items": [
          {
            "application": "context_only",
            "event_time_status": "uncertain",
            "evidence_type": "attributed_reporting",
            "id": "DAL-recap",
            "interpretation": "独立赛后报道与正式比分及球员统计相符；具体战术因果须用录像和逐回合验证。时间为实际检索时刻，报道可能早于首个正式Final抓取上界。",
            "observed_at_utc": "2026-11-25T06:28:01Z",
            "role": "reporter",
            "source_ids": [
              "WIRE",
              "DALMEDIA"
            ],
            "speaker": "Field Level Media（Reuters刊载）",
            "statement_summary": "报道确认弗拉格24分12助攻、华盛顿与马绍尔各14分、达拉斯13次抢断。",
            "test_indicator": "下一场对手失误、转换机会、两分效率、球员助攻及真实角色。",
            "topic": "tactics"
          }
        ],
        "phase_checks": [
          {
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "检索未确认本场赛后直接讲话/公告；保留缺口。",
            "phase": "postgame_coach",
            "query_or_page": "Denver Nuggets Dallas Mavericks November 24 2026 postgame interview Flagg Adelman 120 101",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "检索未确认本场赛后直接讲话/公告；保留缺口。",
            "phase": "postgame_player",
            "query_or_page": "Denver Nuggets Dallas Mavericks November 24 2026 postgame interview Flagg Adelman 120 101",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "检索未确认本场赛后直接讲话/公告；保留缺口。",
            "phase": "postgame_team_news",
            "query_or_page": "site:nba.com/mavs/news Mavericks Nuggets November 24 2026 Flagg 120 101 postgame",
            "source_ids": [],
            "status": "searched_no_relevant"
          },
          {
            "checked_at_utc": "2026-11-25T06:28:01Z",
            "detail": "确认独立赛后报道；未将记者描述当成因果证据。",
            "phase": "independent_reporting",
            "query_or_page": "https://www.mavsmoneyball.com/dallas-mavericks-game-coverage/64128/mavericks-vs-nuggets-recap-120-101-dallas-denver-final-score-cooper-flagg",
            "source_ids": [
              "WIRE",
              "DALMEDIA"
            ],
            "status": "found"
          }
        ],
        "summary": "以官方档案作事实基础，媒体只补充语境；未找到直接赛后采访。",
        "team": "DAL"
      }
    ]
  },
  "missing_data": {
    "/source_references/0/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。",
    "/source_references/1/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。",
    "/source_references/2/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。",
    "/source_references/3/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。",
    "/source_references/5/published_at_utc": "来源未提供明确发布时间或该项尚无证据；不推定。"
  },
  "original_scenario_checks": {
    "A_normal": {
      "finding": "主队预测+5实际−19；不能确定预计阵容职责完全执行。",
      "verdict": "missed"
    },
    "B_favorite_cold": {
      "finding": "DEN三分12/39=30.77%，未低于30%；不是该阈值路径。",
      "verdict": "missed"
    },
    "C_favorite_paint": {
      "finding": "DAL前场板率32.56%，触发30%；内线得分差有独立报道，不能单独建立二次机会因果。",
      "verdict": "supported"
    },
    "D_star_limited": {
      "finding": "约基奇32.5分钟，未触发<28；低得分/助攻另为候选机制。",
      "verdict": "missed"
    },
    "E_role_breakout": {
      "finding": "Final Box所有DAL球员单人最多3记三分，未达5记；弗拉格12助攻属于不同组织路径，不事后修改阈值。",
      "verdict": "missed"
    },
    "F_pace": {
      "finding": "估算DEN 101.56、DAL 104.8回合/48分钟，未触发<94或>106。",
      "verdict": "missed"
    }
  },
  "prediction_id": "0022600054-v12-initial",
  "reviewed_at_utc": "2026-11-25T06:28:01Z",
  "scenario_checks": {
    "availability": {
      "finding": "约基奇32.5分钟，未触发不足28分钟；仍有得分和助攻低于区间的功能受限现象。",
      "verdict": "missed"
    },
    "fatigue_rotation": {
      "finding": "未获得可靠的负荷/速度及五人阵容时序；不能归因体能。",
      "verdict": "unknown"
    },
    "late_game": {
      "finding": "末节重新拉开，报道4:49 DAL领先18，未见最后5分钟进入5分内的已证据路径。",
      "verdict": "missed"
    },
    "pace_turnovers": {
      "finding": "双方估算回合DEN 101.56、DAL 104.8，均介于94–106；失误18对12，转换差距需要独立考察。",
      "verdict": "mixed"
    },
    "perimeter": {
      "finding": "DEN 12/39=30.77%，未达低于30%阈值；DAL 11/37=29.73%，仍赢19。",
      "verdict": "missed"
    },
    "rebounding": {
      "finding": "DAL ORB率14/43=32.56%，达到阈值；仅支持触发条件。",
      "verdict": "supported"
    }
  },
  "source_references": [
    {
      "applies_to": "0022600054",
      "covers": [
        "assessment"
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
        "assessment"
      ],
      "grade": "official",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T06:25:16.605369Z",
      "source_id": "PBP",
      "title": "Archived NBA Final cumulative period scores and events",
      "url": "https://www.nba.com/game/dal-vs-den-0022600054/play-by-play"
    },
    {
      "applies_to": "0022600054",
      "covers": [
        "assessment"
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
        "assessment"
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
        "assessment",
        "media_intelligence"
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
        "assessment",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": null,
      "retrieved_at_utc": "2026-11-25T06:28:01Z",
      "source_id": "DENMEDIA",
      "title": "Denver Sports recap",
      "url": "https://denversports.com/nba/denver-nuggets/cupsetting-run-off-floor-mavs"
    },
    {
      "applies_to": "0022600054",
      "covers": [
        "assessment",
        "media_intelligence"
      ],
      "grade": "single_source",
      "published_at_utc": "2026-11-25T06:01:00Z",
      "retrieved_at_utc": "2026-11-25T06:28:01Z",
      "source_id": "DALMEDIA",
      "title": "Mavs Moneyball recap",
      "url": "https://www.mavsmoneyball.com/dallas-mavericks-game-coverage/64128/mavericks-vs-nuggets-recap-120-101-dallas-denver-final-score-cooper-flagg"
    }
  ],
  "synthetic": false
}
```
