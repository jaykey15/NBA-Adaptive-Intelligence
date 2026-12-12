"""Regression tests for Gemini web draft compilation, quarantine gates, and import hookup."""
import copy
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import compile_gemini_draft as compiler
from execution_quality import STAGES, build as build_execution_quality
from player_roles import ROLES
from records import Ledger, encode, read
from research import SECTIONS, narrative
from research_brief import CORE_SOURCES, LIMITED_SHOT_LABEL, MODULES, build_index
from warehouse import ROOT_URL, digest

AT = "2026-12-01T20:00:00Z"
CUTOFF = "2026-12-01T20:15:00Z"
CREATED = "2026-12-01T20:20:00Z"
FREEZE = "2026-12-01T20:25:00Z"
TIP = "2026-12-01T22:00:00Z"
GID = "0022600341"


def make_team_packet(team, tid, player_id, player_name, last_date="2026-11-29"):
    return {
        "team": team,
        "derived_season_advanced": {
            "off_rating": 115.2 if team == "MEM" else 109.8,
            "def_rating": 109.4 if team == "MEM" else 118.6,
            "net_rating": 5.8 if team == "MEM" else -8.8,
            "pace": 99.2,
            "gp": 25.0,
        },
        "windows": {
            "season": {
                "games": 25,
                "off_rating_est": 115.2 if team == "MEM" else 109.8,
                "def_rating_est": 109.4 if team == "MEM" else 118.6,
                "net_rating_est": 5.8 if team == "MEM" else -8.8,
                "pace_est": 99.2,
                "last_date": last_date,
                "efg_pct": 0.545,
                "orb_pct": 0.295,
                "opp_efg_pct": 0.515,
                "opp_orb_pct": 0.275,
                "tov_per_est_possession": 0.148,
                "opp_tov_per_est_possession": 0.141,
                "fta_rate": 0.248,
                "opp_fta_rate": 0.279,
            },
            "last15": {"games": 15, "net_rating_est": 4.5},
            "last10": {
                "games": 10,
                "off_rating_est": 114.1,
                "def_rating_est": 112.0,
                "net_rating_est": 2.1,
                "pace_est": 98.8,
                "tov_per_est_possession": 0.142,
                "fta_rate": 0.244,
            },
            "last5": {
                "games": 5,
                "off_rating_est": 111.5,
                "def_rating_est": 113.0,
                "net_rating_est": -1.5,
                "pace_est": 98.4,
                "tov_per_est_possession": 0.151,
                "fta_rate": 0.239,
            },
            "home": {"games": 11, "wins": 6, "net_rating_est": 4.2},
            "away": {"games": 11, "wins": 2, "net_rating_est": -9.1},
        },
        "schedule_features": {"current_streak": 1, "last_game_date": last_date},
        "players_from_logs": [
            {"player_id": player_id, "player_name": player_name, "last5": {"games": 5, "min": 31.2, "pts": 20.4}}
        ],
        "player_season_advanced": [{"player_id": player_id, "team_id": tid, "usg_pct": 0.252, "ts_pct": 0.579}],
        "top_five_player_lineups_by_reported_poss": [
            {"group_name": f"{player_name} Unit", "poss": 210.0, "net_rating": 8.4}
        ],
        "player_pair_evidence": {
            "pairs": [
                {
                    "player_ids": [player_id, "999999"],
                    "raw_interaction_contrast": 4.2,
                    "cells": {
                        "both": {"poss": 400.0},
                        "a_only": {"poss": 150.0},
                        "b_only": {"poss": 120.0},
                        "neither": {"poss": 200.0},
                    },
                }
            ]
        },
        "shot_zone_profile": {
            "data": {
                "offense": {
                    "coverage_ratio": 1.0,
                    "zones": {"noncorner_three": {"fga": 680, "fg_pct": 0.356, "frequency": 0.32}},
                },
                "defense": {
                    "coverage_ratio": 1.0,
                    "zones": {"noncorner_three": {"fga": 640, "fg_pct": 0.331, "frequency": 0.30}},
                },
            }
        },
    }


class GeminiDraftCompilerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for folder in (
            "config",
            "schedules",
            "live/observations",
            "jobs/import-requests",
            "jobs/gemini-drafts",
            "inbox",
        ):
            (self.root / folder).mkdir(parents=True, exist_ok=True)
        for cfg in (
            "policy.json",
            "blowout.json",
            "media_intelligence.json",
            "evidence_trace.json",
            "player_role_transition.json",
            "execution_quality.json",
            "research_pipeline.json",
        ):
            (self.root / "config" / cfg).write_bytes((ROOT / "config" / cfg).read_bytes())
        (self.root / "config/warehouse.json").write_bytes(encode({"max_packet_age_hours": 36}))
        (self.root / "schedules/2026-12-02.json").write_bytes(
            encode(
                {
                    "research_date": "2026-12-02",
                    "retrieved_at_utc": AT,
                    "source_url": "https://www.nba.com/schedule",
                    "games": {
                        GID: {
                            "game_id": GID,
                            "home_team": "MEM",
                            "away_team": "MIL",
                            "scheduled_tipoff_utc": TIP,
                            "status_code": 1,
                            "status_text": "Scheduled",
                        }
                    },
                }
            )
        )
        self.packet_sha = self.publish_packet()

    def publish_packet(self, shot_gap=False, gid=GID, tip=TIP, at=AT, last_date="2026-11-29"):
        pkt = {
            "game_id": gid,
            "home_team": "MEM",
            "away_team": "MIL",
            "scheduled_tipoff_utc": tip,
            "generated_at_utc": at,
            "coverage_status": "partial",
            "home": make_team_packet("MEM", 1610612763, "1642907", "Cameron Boozer", last_date=last_date),
            "away": make_team_packet("MIL", 1610612749, "1629639", "Tyler Herro", last_date=last_date),
            "fixture_context": {
                "MEM": {"log_based": {"date_gap_to_fixture": 3, "b2b_date_proxy": False}},
                "MIL": {"log_based": {"date_gap_to_fixture": 2, "b2b_date_proxy": False}},
            },
            "four_factor_matchup": {"MEM_offense": [], "MIL_offense": []},
            "injury_timeline": {"teams": {}},
            "recent_verified_results": [],
            "sources": {s: {"retrieved_at_utc": at} for s in CORE_SOURCES},
        }
        if shot_gap:
            pkt["dual_source_quality"] = {"team_issues": {"MIL": ["offense shot coverage"]}, "blockers": []}
        raw = encode(pkt)
        sha = digest(raw)
        p_file = self.root / "match_packets" / gid / f"{sha}.json"
        p_file.parent.mkdir(parents=True, exist_ok=True)
        p_file.write_bytes(raw)
        idx = self.root / "warehouse/index.json"
        idx.parent.mkdir(parents=True, exist_ok=True)
        packets = read(idx).get("packets", {}) if idx.is_file() else {}
        packets[gid] = {"path": p_file.relative_to(self.root).as_posix(), "sha256": sha}
        idx.write_bytes(encode({"generated_at_utc": at, "packets": packets}))
        build_index(self.root, at)
        return sha

    def sample_prediction_draft(self):
        channels = ("official_team", "league_media", "beat_reporting", "player_media")
        phases = ("previous_game_postgame", "practice_shootaround", "current_pregame", "latest_team_news")
        media_teams = [
            {
                "team": t,
                "checks": [
                    {
                        "channel": c,
                        "status": "searched_no_relevant",
                        "query_or_page": f"https://www.nba.com/{t.lower()}",
                        "checked_at_utc": "2026-12-01T20:12:00Z",
                        "detail": "已检索公开入口，暂无直接赛前访谈。",
                    }
                    for c in channels
                ],
                "phase_checks": [
                    {
                        "phase": p,
                        "status": "searched_no_relevant",
                        "query_or_page": f"https://www.nba.com/{t.lower()}/{p}",
                        "checked_at_utc": "2026-12-01T20:12:00Z",
                        "detail": "content_status=no_content; 时段检索未见直接引语。",
                        "source_ids": [],
                    }
                    for p in phases
                ],
                "items": [],
                "summary": f"{t} 公开渠道无新增战术访谈。",
            }
            for t in ("MEM", "MIL")
        ]
        scenario = {
            "team": "MEM",
            "trigger": "MEM前场板率维持29%以上",
            "mechanism": "二次进攻抵消半场阵地波动",
            "observable": "MEM进攻篮板与禁区得分",
            "home_probability": 0.72,
            "home_margin": 9,
            "source_ids": ["PACKET"],
        }
        roles = [
            {
                "team": t,
                "summary": f"{t} 七类角色无直接追踪变更证据，保留unknown。",
                "roles": [
                    {
                        "id": f"{t}-{r}",
                        "role": r,
                        "status": "unknown",
                        "baseline_players": [],
                        "expected_players": [],
                        "baseline_window": "season_25g",
                        "baseline_basis": "无公开tracking样本",
                        "change_basis": "insufficient",
                        "source_ids": [],
                        "media_item_ids": [],
                        "evidence_ids": ["E2"],
                        "measurements": [],
                        "mechanism": "缺少直接触球或对位追踪数据",
                        "matchup_effect": "不作角色量化加减分",
                        "alternative_explanation": "常规轮换波动",
                        "verification": "赛后核查首发与轮换实测表现",
                    }
                    for r in sorted(ROLES)
                ],
            }
            for t in ("MEM", "MIL")
        ]
        data = {
            "game_id": GID,
            "prediction_id": f"{GID}-v202-initial",
            "prediction_created_at_utc": CREATED,
            "scheduled_tipoff_utc": TIP,
            "data_cutoff_utc": CUTOFF,
            "home_team": "MEM",
            "away_team": "MIL",
            "venue": "FedExForum",
            "source_references": [
                {
                    "source_id": "PACKET",
                    "url": "auto",
                    "title": "Immutable warehouse match packet",
                    "published_at_utc": None,
                    "retrieved_at_utc": "2026-12-01T20:10:00Z",
                    "applies_to": GID,
                    "grade": "single_source",
                    "covers": ["research", "team_form", "schedule_context"],
                },
                {
                    "source_id": "BRIEF",
                    "url": "auto",
                    "title": "Immutable warehouse research brief",
                    "published_at_utc": None,
                    "retrieved_at_utc": "2026-12-01T20:10:00Z",
                    "applies_to": GID,
                    "grade": "single_source",
                    "covers": ["data_utilization"],
                },
                {
                    "source_id": "NBA_GAME",
                    "url": f"https://www.nba.com/game/mil-vs-mem-{GID}",
                    "title": "NBA official game page",
                    "published_at_utc": None,
                    "retrieved_at_utc": "2026-12-01T20:11:00Z",
                    "applies_to": GID,
                    "grade": "official",
                    "covers": ["scheduled_tipoff_utc", "venue", "matchup_scope"],
                },
                {
                    "source_id": "MEM_ROSTER",
                    "url": "https://www.nba.com/team/1610612763/roster",
                    "title": "MEM official team roster",
                    "published_at_utc": None,
                    "retrieved_at_utc": "2026-12-01T20:11:00Z",
                    "applies_to": "MEM",
                    "grade": "official",
                    "covers": ["matchup_scope", "player_projections"],
                },
                {
                    "source_id": "MIL_ROSTER",
                    "url": "https://www.nba.com/team/1610612749/roster",
                    "title": "MIL official team roster",
                    "published_at_utc": None,
                    "retrieved_at_utc": "2026-12-01T20:11:00Z",
                    "applies_to": "MIL",
                    "grade": "official",
                    "covers": ["matchup_scope", "player_projections"],
                },
                {
                    "source_id": "INJ",
                    "url": "https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-01_03_00PM.pdf",
                    "title": "NBA official injury report PDF",
                    "published_at_utc": "2026-12-01T20:00:00Z",
                    "retrieved_at_utc": "2026-12-01T20:12:00Z",
                    "applies_to": GID,
                    "grade": "official",
                    "covers": ["injury_status", "matchup_scope"],
                },
            ],
            "injury_status": [
                {
                    "team": "MIL",
                    "player": "Tyler Herro",
                    "status": "probable",
                    "functional_impact": "大概率出战维持外线持球与挡拆投射。",
                }
            ],
            "projected_lineups": {"home": None, "away": None},
            "team_form": {
                "home": {
                    "season": {
                        "off_rating": 115.2,
                        "def_rating": 109.4,
                        "net_rating": 5.8,
                        "pace": 99.2,
                        "rebound_rate": None,
                        "turnover_rate": 0.148,
                        "three_pct": None,
                        "paint_points": None,
                        "free_throw_rate": 0.248,
                    },
                    "last10": None,
                    "last5": None,
                },
                "away": {
                    "season": {
                        "off_rating": 109.8,
                        "def_rating": 118.6,
                        "net_rating": -8.8,
                        "pace": 99.2,
                        "rebound_rate": None,
                        "turnover_rate": 0.148,
                        "three_pct": None,
                        "paint_points": None,
                        "free_throw_rate": 0.248,
                    },
                    "last10": None,
                    "last5": None,
                },
            },
            "schedule_context": {"home": "MEM主场休息两日。", "away": "MIL客场非背靠背。"},
            "data_quality": "七项核心统计源在36小时时效门禁内，首发待赛前30分钟确认。",
            "home_win_probability": 0.68,
            "away_win_probability": 0.32,
            "probability_method": "主客派生攻防效率基线与赛前人员核验的未校准主观估计",
            "projected_home_score": 116,
            "projected_away_score": 109,
            "projected_total": 225,
            "projected_margin": 7,
            "score_intervals": {"home": [107, 125], "away": [100, 118]},
            "player_projections": [
                {
                    "team": "MEM",
                    "player": "Cameron Boozer",
                    "points": [16, 25],
                    "rebounds": [6, 11],
                    "assists": [2, 5],
                    "minutes": [27, 34],
                },
                {
                    "team": "MIL",
                    "player": "Tyler Herro",
                    "points": [17, 27],
                    "rebounds": [3, 7],
                    "assists": [4, 8],
                    "minutes": [30, 36],
                },
            ],
            "quarter_projections": {
                "Q1": "MEM 30-27 MIL",
                "Q2": "MEM 29-27 MIL",
                "Q3": "MEM 29-28 MIL",
                "Q4": "MEM 28-27 MIL",
            },
            "key_matchup_hypotheses": [
                {"id": "H1", "claim": "MEM主场攻防净效与篮板占优", "test": "MEM全场得分不低于112分"}
            ],
            "pressure_test_scenarios": {
                "availability": "若Herro临场受限则MIL外线自主创造下降",
                "rebounding": "MEM前场板若低于24%则二次得分优势消失",
                "perimeter": "MIL非底角三分命中率超40%将迫使MEM扩防",
                "pace_turnovers": "MEM失误超16次将放大MIL转换得分",
                "fatigue_rotation": "双方均非背靠背，衔接段取决于犯规控制",
                "late_game": "最后5分钟分差在5分内时考验半场阵地单打效率",
            },
            "market_snapshot": None,
            "primary_risk_factors": ["MIL高三分出手比重带来的单场投射方差"],
            "confidence_level": "moderate",
            "research": {
                "windows": {
                    side: {"season": None, "last10": None, "last5": None, "home": None, "away": None}
                    for side in ("home", "away")
                },
                "players": None,
                "original_scenarios": {
                    k: copy.deepcopy(scenario)
                    for k in (
                        "A_normal",
                        "B_favorite_cold",
                        "C_favorite_paint",
                        "D_star_limited",
                        "E_role_breakout",
                        "F_pace",
                    )
                },
                "sections": {k: f"{k} section analysis" for k in SECTIONS},
                "audit": {
                    "reviewer": "gemini-4-neon",
                    "reviewed_at_utc": "2026-12-01T20:18:00Z",
                    "checks": {
                        "game_identity": {
                            "classification": "official_fact",
                            "finding": "NBA官网赛事页核实game_id与开球时点",
                            "status": "confirmed",
                            "source_ids": ["NBA_GAME"],
                            "locator": f"nba.com/game/{GID}",
                        },
                        "player_affiliation": {
                            "classification": "official_fact",
                            "finding": "两队官网Roster与官方伤病PDF核实球员归属",
                            "status": "confirmed",
                            "source_ids": ["MEM_ROSTER", "MIL_ROSTER", "NBA_GAME", "INJ"],
                            "locator": "MEM/MIL official team roster pages",
                        },
                        "injury_time": {
                            "classification": "official_fact",
                            "finding": "核实当日官方伤病PDF发布时间早于截止",
                            "status": "confirmed",
                            "source_ids": ["INJ"],
                            "locator": "Injury-Report_2026-12-01_03_00PM.pdf",
                        },
                        "metric_definitions": {
                            "classification": "third_party",
                            "finding": "区分派生百回合效率与窗口估算净效口径",
                            "status": "confirmed",
                            "source_ids": ["PACKET", "BRIEF"],
                            "locator": "research_briefs required_anchors",
                        },
                        "source_mapping": {
                            "classification": "official_fact",
                            "finding": "全部结构化字段与source_references映射一致",
                            "status": "confirmed",
                            "source_ids": ["PACKET", "BRIEF", "NBA_GAME", "INJ"],
                            "locator": "source_references covers",
                        },
                        "narrative_consistency": {
                            "classification": "ai_estimate",
                            "finding": "比分116-109与总分225、分差+7对账一致",
                            "status": "confirmed",
                            "source_ids": ["PACKET"],
                            "locator": "forecast_coherence",
                        },
                    },
                },
                "context_flags": {
                    "favorite": "MEM",
                    "home_b2b": False,
                    "away_b2b": False,
                    "key_absence": False,
                    "pace_band": "medium",
                },
                "two_way_odds": None,
                "variant": "production",
                "candidate_rule_id": None,
            },
            "blowout_analysis": {
                "favorite": "auto",
                "scenarios": {
                    k: {
                        "conditions": f"{k} condition",
                        "mechanism": f"{k} mechanism",
                        "observable_indicators": ["MEM ORB%", "MIL 3P%"],
                        "source_ids": ["PACKET"],
                    }
                    for k in ("expanded", "normal", "upset")
                },
                "distribution": "auto",
            },
            "media_intelligence": {"teams": media_teams, "impact_summary": "未见直接采访改变基础轮换判断。"},
            "data_utilization": {
                "packet_sha256": "auto",
                "source_freshness": "auto",
                "modules": {
                    m: {
                        "interpretation": f"{m} anchors audited against matchup baseline",
                        "limitations": "派生快照窗口，不含实时光学追踪",
                    }
                    for m in MODULES
                },
                "current_injury_check": {
                    "status": "verified",
                    "source_ids": ["INJ"],
                    "detail": "已核对截止前6小时内NBA官方伤病PDF。",
                },
                "synthesis": "MEM整体攻防净效与主场窗口占优。",
                "adversarial_check": "已核查MEM近5场净效波动反证，不盲目放大分差。",
            },
            "matchup_scope": {
                "game_id": GID,
                "home_team": "MEM",
                "away_team": "MIL",
                "scheduled_tipoff_utc": TIP,
                "roster_status": {"MEM": "complete", "MIL": "complete"},
                "players": [
                    {
                        "team": "MEM",
                        "player": "Cameron Boozer",
                        "player_id": "1642907",
                        "source_id": "MEM_ROSTER",
                        "source_kind": "team_roster",
                        "locator": "MEM roster Cameron Boozer",
                    },
                    {
                        "team": "MIL",
                        "player": "Tyler Herro",
                        "player_id": "1629639",
                        "source_id": "MIL_ROSTER",
                        "source_kind": "team_roster",
                        "locator": "MIL roster Tyler Herro 1629639",
                    },
                ],
                "limitations": "仅列本场结构化引用球员，首发名单待临场确认。",
            },
            "evidence_trace": {
                "items": [
                    {
                        "id": "E1",
                        "modules": ["strength", "recent_form", "venue_rest", "four_factors"],
                        "anchor_paths": ["auto"],
                        "source_ids": ["PACKET", "BRIEF", "NBA_GAME"],
                        "media_item_ids": [],
                        "finding": "MEM赛季派生净效+5.8显著优于MIL的-8.8",
                        "interpretation": "主客攻防基线支持MEM占据约7分中枢优势",
                        "target": "margin",
                        "impact": "supports_home",
                        "limitation": "赛季均值受早期赛程样本影响",
                        "verification": "核对MEM终场得分与净胜分",
                        "numeric_test": {"result_path": "/final_score/home", "operator": "ge", "threshold": 112},
                    },
                    {
                        "id": "E2",
                        "modules": ["players", "lineups_pairs", "playtypes", "shot_zones", "injury_history"],
                        "anchor_paths": ["auto"],
                        "source_ids": ["PACKET", "MEM_ROSTER", "MIL_ROSTER", "INJ"],
                        "media_item_ids": [],
                        "finding": "双方核心得分手均在官方名单且无新增确切缺阵",
                        "interpretation": "维持基础轮换假设，不追加未经校准的伤停分差修正",
                        "target": "rotation",
                        "impact": "no_change",
                        "limitation": "首发尚未官宣，缺少直接追踪数据",
                        "verification": "赛后核查双方主力实际出场分钟",
                    },
                ],
                "margin_accounting": {
                    "mode": "quantified",
                    "baseline_margin": 7,
                    "final_margin": 7,
                    "baseline_method": "主客派生攻防效率与节奏等权合成",
                    "baseline_source_ids": ["PACKET"],
                    "explanation": "基线分差+7，无额外主观调整项（delta合计0）。",
                },
            },
            "role_transition": {"teams": roles, "summary": "双方七类角色无直接追踪变更证据，按unknown留痕。"},
        }
        exec_receipt = {
            "checked_at_utc": "2026-12-01T20:19:00Z",
            "stages": {
                stage: (
                    {
                        "status": "evidence_insufficient",
                        "finding": "双队四渠道四时段均已检索，暂无公开直接采访。",
                        "evidence": [],
                        "attempts": [
                            {
                                "team": "MEM",
                                "query_or_page": "https://www.nba.com/mem",
                                "checked_at_utc": "2026-12-01T20:12:00Z",
                                "outcome": "searched_no_relevant",
                                "detail": "未见直接采访",
                            },
                            {
                                "team": "MIL",
                                "query_or_page": "https://www.nba.com/mil",
                                "checked_at_utc": "2026-12-01T20:12:00Z",
                                "outcome": "searched_no_relevant",
                                "detail": "未见直接采访",
                            },
                        ],
                    }
                    if stage == "06_media_intelligence"
                    else {
                        "status": "completed",
                        "finding": f"{stage} completed with linked artifact pointer",
                        "evidence": [
                            {
                                "artifact": "prediction",
                                "pointer": {
                                    "01_data_audit": "/data_utilization/source_freshness",
                                    "02_team_strength": "/research/sections/team_strength",
                                    "03_player_lineup": "/research/sections/personnel",
                                    "04_tactical_matchup": "/research/sections/tactics",
                                    "05_schedule_context": "/research/sections/schedule",
                                    "07_probability_model": "/evidence_trace/margin_accounting/final_margin",
                                    "08_blowout_analysis": "/blowout_analysis/favorite",
                                    "09_adversarial_review": "/research/sections/counterargument",
                                    "10_final_synthesis": "/projected_home_score",
                                    "knowledge_reuse": "/evidence_trace/items/0/finding",
                                }[stage],
                                "source_ids": ["PACKET"],
                            }
                        ],
                        "attempts": [],
                    }
                )
                for stage in STAGES["pregame"]
            },
        }
        return {"kind": "prediction", "data": data, "execution_receipt": exec_receipt}

    def test_end_to_end_compile_via_import_requests_and_ignore_retries(self):
        # Retry trigger files under jobs/import-requests/ must be ignored by draft discovery.
        (self.root / "jobs/import-requests/retry-20261201-20.json").write_bytes(
            encode({"reason": "transient retry", "utc_hour": "2026-12-01T20"})
        )
        draft = self.sample_prediction_draft()
        draft_file = self.root / "jobs/import-requests/draft-0022600341-v202-initial.json"
        draft_file.write_bytes(encode(draft))

        with patch.dict(os.environ, {"REQUEST_FILE": "", "DRAFT_FILE": ""}), patch(
            "records.now", return_value=FREEZE
        ), patch("compile_gemini_draft.now", return_value=FREEZE), redirect_stdout(io.StringIO()):
            errors = compiler.run(self.root)
        self.assertEqual(errors, [])

        inbox_file = self.root / "inbox/draft-0022600341-v202-initial.json"
        self.assertTrue(inbox_file.is_file())
        compiled = read(inbox_file)["data"]
        self.assertEqual(compiled["analysis_markdown"], narrative(compiled))
        self.assertIn(self.packet_sha, compiled["research"]["sections"]["team_strength"])
        self.assertIn("1642907", compiled["matchup_scope"]["players"][0]["locator"])
        self.assertEqual(
            compiled["source_references"][0]["url"],
            f"{ROOT_URL}match_packets/{GID}/{self.packet_sha}.json",
        )

        # Verify formal non-synthetic Ledger.put accepts the compiled request unchanged.
        ledger = Ledger(self.root, synthetic=False)
        with patch("records.now", return_value=FREEZE):
            bundle = ledger.put("prediction", compiled)
        self.assertTrue((bundle / "receipt.json").is_file())

        # Re-running on identical draft is idempotent; ordinary inbox REQUEST_FILE skips draft compiler cleanly.
        with patch.dict(os.environ, {"REQUEST_FILE": "existing-inbox-only.json", "DRAFT_FILE": ""}), patch(
            "records.now", return_value=FREEZE
        ), patch("compile_gemini_draft.now", return_value=FREEZE):
            self.assertEqual(compiler.run(self.root), [])

        # Admit an official result and compile a postgame review draft with auto numeric_result.
        result_doc = {
            "game_id": GID,
            "synthetic": False,
            "home_team": "MEM",
            "away_team": "MIL",
            "actual_tipoff_utc": "2026-12-01T22:02:00Z",
            "final_at_utc": "2026-12-02T00:25:00Z",
            "final_score": {"home": 115, "away": 108},
            "regulation_score": {"home": 115, "away": 108},
            "overtime_periods": 0,
            "period_scores": [
                {"home": 29, "away": 26},
                {"home": 28, "away": 27},
                {"home": 30, "away": 28},
                {"home": 28, "away": 27},
            ],
            "player_actuals": [
                {"team": "MEM", "player": "Cameron Boozer", "points": 22, "rebounds": 9, "assists": 4, "minutes": 32.0}
            ],
            "final_lineups": {"home": None, "away": None},
            "final_injuries": None,
            "turning_points": None,
            "team_stats": {"home": None, "away": None},
            "source_references": [
                {
                    "source_id": "BOX",
                    "url": f"https://www.nba.com/game/mil-vs-mem-{GID}/box-score",
                    "title": "NBA official final box score",
                    "published_at_utc": None,
                    "retrieved_at_utc": "2026-12-02T00:30:00Z",
                    "applies_to": GID,
                    "grade": "official",
                    "covers": [
                        "actual_tipoff_utc",
                        "final_at_utc",
                        "final_score",
                        "regulation_score",
                        "overtime_periods",
                        "period_scores",
                        "player_actuals",
                    ],
                }
            ],
        }
        compiler.sync_missing_data("result", result_doc)
        with patch("records.now", return_value="2026-12-02T00:35:00Z"):
            ledger.put("result", result_doc)

        post_channels = ("official_team", "league_media", "beat_reporting", "player_media")
        post_phases = ("postgame_coach", "postgame_player", "postgame_team_news", "independent_reporting")
        review_draft = {
            "kind": "review",
            "data": {
                "game_id": GID,
                "prediction_id": f"{GID}-v202-initial",
                "reviewed_at_utc": "2026-12-02T02:40:00Z",
                "source_references": [
                    {
                        "source_id": "BOX",
                        "url": f"https://www.nba.com/game/mil-vs-mem-{GID}/box-score",
                        "title": "NBA official final box score",
                        "published_at_utc": None,
                        "retrieved_at_utc": "2026-12-02T02:35:00Z",
                        "applies_to": GID,
                        "grade": "official",
                        "covers": ["assessment", "evidence_review", "role_transition_review"],
                    }
                ],
                "assessment": {
                    k: {"verdict": "supported", "finding": f"{k} matched"}
                    for k in (
                        "winner",
                        "score",
                        "margin",
                        "total",
                        "players",
                        "quarters",
                        "tactics",
                        "injuries",
                        "pressure",
                    )
                },
                "hypothesis_checks": {"H1": {"verdict": "supported", "finding": "MEM得115分达标"}},
                "scenario_checks": {
                    k: {"verdict": "unknown", "finding": "无额外极端触发"}
                    for k in (
                        "availability",
                        "rebounding",
                        "perimeter",
                        "pace_turnovers",
                        "fatigue_rotation",
                        "late_game",
                    )
                },
                "original_scenario_checks": {
                    k: {"verdict": "supported" if k == "A_normal" else "missed", "finding": "常规路径兑现"}
                    for k in (
                        "A_normal",
                        "B_favorite_cold",
                        "C_favorite_paint",
                        "D_star_limited",
                        "E_role_breakout",
                        "F_pace",
                    )
                },
                "errors": [],
                "media_intelligence": {
                    "teams": [
                        {
                            "team": t,
                            "checks": [
                                {
                                    "channel": c,
                                    "status": "searched_no_relevant",
                                    "query_or_page": f"https://www.nba.com/{t.lower()}/postgame",
                                    "checked_at_utc": "2026-12-02T02:36:00Z",
                                    "detail": "未见直接赛后发布会实录。",
                                }
                                for c in post_channels
                            ],
                            "phase_checks": [
                                {
                                    "phase": p,
                                    "status": "searched_no_relevant",
                                    "query_or_page": f"https://www.nba.com/{t.lower()}/{p}",
                                    "checked_at_utc": "2026-12-02T02:36:00Z",
                                    "detail": "content_status=no_content; 检索未见直接讲话。",
                                    "source_ids": [],
                                }
                                for p in post_phases
                            ],
                            "items": [],
                            "summary": f"{t} 赛后暂无直接采访原文。",
                        }
                        for t in ("MEM", "MIL")
                    ],
                    "impact_summary": "以官方BoxScore核验为主。",
                    "pregame_checks": [],
                },
                "evidence_review": {
                    "summary": "逐条核验赛前冻结证据。",
                    "checks": [
                        {
                            "item_id": "E1",
                            "verdict": "supported",
                            "finding": "MEM终场115分，满足>=112阈值。",
                            "source_ids": ["BOX"],
                            "actual_result_paths": [],
                            "media_item_ids": [],
                            "numeric_result": "auto",
                            "lesson": "保留主客净效基线对照。",
                        },
                        {
                            "item_id": "E2",
                            "verdict": "supported",
                            "finding": "主力正常出战。",
                            "source_ids": ["BOX"],
                            "actual_result_paths": ["/player_actuals/0/minutes"],
                            "media_item_ids": [],
                            "lesson": "无追踪数据时保持不虚构角色加分。",
                        },
                    ],
                },
                "role_transition_review": {
                    "summary": "无直接追踪数据，角色执行标记unknown。",
                    "checks": [
                        {
                            "role_id": f"{t}-{r}",
                            "execution": "unknown",
                            "effect": "unknown",
                            "actual_players": [],
                            "basis": "insufficient",
                            "measurements": [],
                            "source_ids": [],
                            "media_item_ids": [],
                            "evidence_review_ids": ["E2"],
                            "finding": "缺少光学追踪，保留unknown。",
                            "alternative_explanation": "常规轮换",
                            "lesson": "不从BoxScore反推第一持球与对位。",
                        }
                        for t in ("MEM", "MIL")
                        for r in sorted(ROLES)
                    ],
                },
            },
        }
        with patch("records.now", return_value="2026-12-02T02:45:00Z"):
            rev_req, rev_state, _ = compiler.compile_draft(
                review_draft, root=self.root, ledger=ledger.load(), stamp="2026-12-02T02:45:00Z"
            )
            self.assertEqual(rev_state, "ready")
            e1_check = rev_req["data"]["evidence_review"]["checks"][0]
            self.assertEqual(e1_check["numeric_result"], {"status": "met", "actual": 115})
            self.assertIn("/final_score/home", e1_check["actual_result_paths"])
            rev_bundle = ledger.put("review", rev_req["data"])
        self.assertTrue((rev_bundle / "receipt.json").is_file())

    def test_auto_team_form_and_archived_h2h_direct_meeting_guard(self):
        # Freeze and complete an earlier same-season direct meeting (0022600100: MIL @ MEM) before cutoff.
        prior_gid = "0022600100"
        prior_at = "2026-11-29T00:00:00Z"
        prior_cutoff = "2026-11-29T00:15:00Z"
        prior_created = "2026-11-29T00:20:00Z"
        prior_freeze = "2026-11-29T00:25:00Z"
        prior_tip = "2026-11-29T01:00:00Z"
        self.publish_packet(gid=prior_gid, tip=prior_tip, at=prior_at, last_date="2026-11-27")

        prior_draft = self.sample_prediction_draft()
        prior_draft.pop("execution_receipt", None)
        pd = prior_draft["data"]
        pd["game_id"] = prior_gid
        pd["prediction_id"] = f"{prior_gid}-v202-initial"
        pd["scheduled_tipoff_utc"] = prior_tip
        pd["data_cutoff_utc"] = prior_cutoff
        pd["prediction_created_at_utc"] = prior_created
        pd["matchup_scope"]["game_id"] = prior_gid
        pd["matchup_scope"]["scheduled_tipoff_utc"] = prior_tip
        pd["research"]["audit"]["reviewed_at_utc"] = "2026-11-29T00:18:00Z"
        pd["research"]["audit"]["checks"]["game_identity"]["locator"] = f"nba.com/game/{prior_gid}"
        for ref in pd["source_references"]:
            ref["retrieved_at_utc"] = "2026-11-29T00:10:00Z"
            if ref["published_at_utc"] is not None:
                ref["published_at_utc"] = "2026-11-29T00:00:00Z"
            if ref["applies_to"] == GID:
                ref["applies_to"] = prior_gid
            if ref["source_id"] == "NBA_GAME":
                ref["url"] = f"https://www.nba.com/game/mil-vs-mem-{prior_gid}"
        for tm in pd["media_intelligence"]["teams"]:
            for chk in tm["checks"]:
                chk["checked_at_utc"] = "2026-11-29T00:12:00Z"
            for pchk in tm["phase_checks"]:
                pchk["checked_at_utc"] = "2026-11-29T00:12:00Z"

        ledger = Ledger(self.root, synthetic=False)
        with patch("records.now", return_value=prior_freeze):
            prior_req, prior_state, _ = compiler.compile_draft(
                prior_draft, root=self.root, ledger=ledger.load(), stamp=prior_freeze
            )
            self.assertEqual(prior_state, "ready")
            ledger.put("prediction", prior_req["data"])

        prior_result = {
            "game_id": prior_gid,
            "synthetic": False,
            "home_team": "MEM",
            "away_team": "MIL",
            "actual_tipoff_utc": "2026-11-29T01:02:00Z",
            "final_at_utc": "2026-11-29T03:20:00Z",
            "final_score": {"home": 112, "away": 104},
            "regulation_score": {"home": 112, "away": 104},
            "overtime_periods": 0,
            "period_scores": [
                {"home": 28, "away": 25},
                {"home": 29, "away": 26},
                {"home": 27, "away": 27},
                {"home": 28, "away": 26},
            ],
            "player_actuals": [],
            "final_lineups": {"home": None, "away": None},
            "final_injuries": None,
            "turning_points": None,
            "team_stats": {"home": None, "away": None},
            "source_references": [
                {
                    "source_id": "BOX0",
                    "url": f"https://www.nba.com/game/mil-vs-mem-{prior_gid}/box-score",
                    "title": "Prior H2H official box score",
                    "published_at_utc": None,
                    "retrieved_at_utc": "2026-11-29T03:25:00Z",
                    "applies_to": prior_gid,
                    "grade": "official",
                    "covers": [
                        "actual_tipoff_utc",
                        "final_at_utc",
                        "final_score",
                        "regulation_score",
                        "overtime_periods",
                        "period_scores",
                        "player_actuals",
                    ],
                }
            ],
        }
        compiler.sync_missing_data("result", prior_result)
        with patch("records.now", return_value="2026-11-29T03:30:00Z"):
            ledger.put("result", prior_result)

        # Re-index at current game AT so GID brief is active.
        self.packet_sha = self.publish_packet()

        draft = self.sample_prediction_draft()
        draft["data"]["team_form"] = "auto"
        draft_file = self.root / "jobs/import-requests/draft-0022600341-auto-h2h.json"
        draft_file.write_bytes(encode(draft))

        with patch.dict(os.environ, {"REQUEST_FILE": "", "DRAFT_FILE": ""}), patch(
            "records.now", return_value=FREEZE
        ), patch("compile_gemini_draft.now", return_value=FREEZE), redirect_stdout(io.StringIO()):
            self.assertEqual(compiler.run(self.root), [])

        compiled = read(self.root / "inbox/draft-0022600341-auto-h2h.json")["data"]
        self.assertAlmostEqual(compiled["team_form"]["home"]["season"]["off_rating"], 115.2)
        self.assertAlmostEqual(compiled["team_form"]["home"]["last10"]["net_rating"], 2.1)
        self.assertAlmostEqual(compiled["team_form"]["away"]["last5"]["pace"], 98.4)
        h2h_ref = next(r for r in compiled["source_references"] if r["source_id"] == f"H2H_{prior_gid}")
        self.assertEqual(h2h_ref["grade"], "single_source")
        self.assertTrue(any(x["id"] == f"H2H_{prior_gid}" for x in compiled["evidence_trace"]["items"]))

        with patch("records.now", return_value=FREEZE):
            ledger.put("prediction", compiled)

        # Verify execution_quality sees 0 missing direct meetings and full stage coverage.
        eq = build_execution_quality(self.root, ledger.load(), {}, {}, "2026-12-01T22:05:00Z")
        g_row = next(r for r in eq["games"] if r["game_id"] == GID)
        self.assertNotIn("known_direct_meetings_missing", g_row["pregame"][0])
        self.assertEqual(g_row["pregame"][0]["status"], "coverage_documented")
        self.assertEqual(g_row["pregame"][0]["attempt_coverage"], 1.0)

    def test_limited_shot_coverage_auto_quarantine(self):
        self.packet_sha = self.publish_packet(shot_gap=True)
        draft = self.sample_prediction_draft()
        with patch("records.now", return_value=FREEZE):\n            req, state, _ = compiler.compile_draft(draft, root=self.root, stamp=FREEZE)
        self.assertEqual(state, "ready")
        shot_mod = next(m for m in req["data"]["data_utilization"]["modules"] if m["module"] == "shot_zones")
        self.assertEqual(shot_mod["status"], "unavailable")
        self.assertEqual(shot_mod["values"], {})
        self.assertIn(LIMITED_SHOT_LABEL, shot_mod["limitations"])
        e2_paths = req["data"]["evidence_trace"]["items"][1]["anchor_paths"]
        self.assertTrue(all("shot_zone_profile" not in p for p in e2_paths))

    def test_incoherent_arithmetic_and_invalid_receipt_do_not_pollute_inbox(self):
        bad = self.sample_prediction_draft()
        bad["data"]["projected_total"] = 999
        bad_path = self.root / "jobs/import-requests/draft-bad-total.json"
        bad_path.write_bytes(encode(bad))
        with patch("records.now", return_value=FREEZE), patch(
            "compile_gemini_draft.now", return_value=FREEZE
        ), redirect_stdout(io.StringIO()):
            self.assertEqual(compiler.run(self.root, ["draft-bad-total.json"]), ["draft-bad-total.json"])
        self.assertFalse((self.root / "inbox/draft-bad-total.json").exists())
        self.assertEqual(read(self.root / "reports/imports/gemini-drafts/draft-bad-total.json")["status"], "failed")

        bad_rcpt = self.sample_prediction_draft()
        bad_rcpt["execution_receipt"]["stages"]["06_media_intelligence"]["status"] = "completed"
        rcpt_path = self.root / "jobs/import-requests/draft-bad-receipt.json"
        rcpt_path.write_bytes(encode(bad_rcpt))
        with patch("records.now", return_value=FREEZE), patch(
            "compile_gemini_draft.now", return_value=FREEZE
        ), redirect_stdout(io.StringIO()):
            self.assertEqual(compiler.run(self.root, ["draft-bad-receipt.json"]), ["draft-bad-receipt.json"])
        self.assertFalse((self.root / "inbox/draft-bad-receipt.json").exists())

    def test_existing_import_workflow_triggers_on_import_requests(self):
        import_wf = (ROOT / ".github/workflows/import.yml").read_text(encoding="utf-8")
        self.assertIn("jobs/import-requests/*.json", import_wf)
        cloud_sh = (ROOT / "scripts/cloud_import.sh").read_text(encoding="utf-8")
        self.assertIn("scripts/compile_gemini_draft.py", cloud_sh)


if __name__ == "__main__":
    unittest.main()
