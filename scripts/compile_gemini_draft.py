"""Deterministically compile compact Gemini web drafts into canonical inbox requests.

Triggered through the existing serialized File import workflow (jobs/import-requests/draft-*.json
or jobs/gemini-drafts/*.json). Never fabricates basketball facts, sources, timestamps,
probabilities, scores, or player affiliations. Only expands already-frozen warehouse anchors,
populates exact packet team_form windows, links already-admitted repository H2H results when
omitted, computes deterministic blowout/numeric-test outputs, synchronizes null-path missing_data,
renders canonical analysis_markdown, and runs full formal validation before any file enters inbox/.
"""
import argparse
import copy
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from blowout import distribution as blowout_distribution
from blowout import gate as blowout_gate
from evidence_trace import gate as trace_gate
from evidence_trace import numeric_outcome
from execution_quality import receipt as audit_exec_receipt
from forecast_coherence import check_forecast
from ingest import ORDER
from matchup_scope import validate_affiliation
from media_intelligence import gate as media_gate
from player_roles import gate as role_gate
from player_roles import validate_prediction as validate_roles_prediction
from player_roles import validate_review as validate_roles_review
from preflight_inbox import existing_record
from records import KEYS, POLICY, PROJECT, Ledger, common, encode, leaves, now, read, require, utc
from research import narrative
from research_brief import (
    LIMITED_SHOT_LABEL,
    MODULES,
    audit_anchors,
    freshness,
    gate as data_gate,
    limited_shot_coverage,
    matchup_quality_issues,
)
from warehouse import ROOT_URL, digest, validate_packet_reference

FILENAME_RE = re.compile(r"[a-zA-Z0-9_-]+\.json")


def canonicalize_json_order(value):
    return json.loads(encode(value).decode("utf-8"))


def default_missing_reason(path):
    if path.startswith("/blowout_analysis/distribution/"):
        return "同规则历史合格完赛样本未达60/20/40切分门禁，按规则保留null，不输出未经验证的分布估计。"
    if path.endswith("/published_at_utc"):
        return "原始来源未提供精确发布UTC时点，仅记录实际检索UTC，不推定发布时间。"
    if path == "/research/candidate_rule_id":
        return "正式生产版本（variant=production），不绑定候选影子规则ID。"
    if path in ("/market_snapshot", "/research/two_way_odds") or path.startswith("/market_snapshot/"):
        return "截至数据截止时点未采集可核验同口径双边市场报价，正式预测独立于盘口。"
    return "截至数据截止时点缺少可核实的同口径公开资料或未达校准门禁，保留未知。"


def sync_missing_data(kind, d):
    if kind in ("study", "decision", "audit"):
        return
    null_paths = {path for path, val in leaves(d) if val is None}
    existing = dict(d.get("missing_data") or {})
    synced = {}
    for path in sorted(null_paths):
        reason = existing.get(path)
        synced[path] = reason if isinstance(reason, str) and reason.strip() else default_missing_reason(path)
    d["missing_data"] = synced


def resolve_packet_and_brief(root, d):
    gid = d["game_id"]
    refs = {r["source_id"]: r for r in d.get("source_references", [])}
    require("PACKET" in refs and "BRIEF" in refs, "Prediction draft must cite PACKET and BRIEF in source_references")
    du = d.get("data_utilization")
    require(isinstance(du, dict), "Prediction draft requires data_utilization")

    sha = du.get("packet_sha256")
    if sha in (None, "", "auto"):
        p_url = refs["PACKET"].get("url", "")
        prefix = f"{ROOT_URL}match_packets/{gid}/"
        if p_url.startswith(prefix) and p_url.endswith(".json"):
            sha = p_url[len(prefix):-5]
        else:
            idx_path = root / "warehouse/research_index.json"
            require(idx_path.is_file(), "Cannot auto-resolve packet_sha256 without warehouse/research_index.json")
            games = read(idx_path).get("games", {})
            require(gid in games, f"Game {gid} not found in warehouse/research_index.json")
            sha = games[gid]["packet"]["sha256"]

    require(isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{64}", sha), f"Invalid packet_sha256: {sha}")
    packet_path = root / "match_packets" / gid / f"{sha}.json"
    brief_path = root / "research_briefs" / gid / f"{sha}.json"
    require(packet_path.is_file() and brief_path.is_file(), f"Missing immutable packet or brief for {gid} ({sha})")
    require(digest(packet_path.read_bytes()) == sha, "Packet checksum mismatch during draft compilation")

    if refs["PACKET"].get("url") == "auto":
        refs["PACKET"]["url"] = f"{ROOT_URL}match_packets/{gid}/{sha}.json"
    if refs["BRIEF"].get("url") == "auto":
        refs["BRIEF"]["url"] = f"{ROOT_URL}research_briefs/{gid}/{sha}.json"
    return sha, read(packet_path), read(brief_path)


def window_to_team_form(win_data):
    if not isinstance(win_data, dict):
        return None
    keys = ("off_rating_est", "def_rating_est", "net_rating_est", "pace_est")
    if any(win_data.get(k) is None for k in keys):
        return None
    return {
        "off_rating": win_data["off_rating_est"],
        "def_rating": win_data["def_rating_est"],
        "net_rating": win_data["net_rating_est"],
        "pace": win_data["pace_est"],
        "rebound_rate": None,
        "turnover_rate": win_data.get("tov_per_est_possession"),
        "three_pct": None,
        "paint_points": None,
        "free_throw_rate": win_data.get("fta_rate"),
    }


def normalize_team_form(d, packet):
    tf = d.get("team_form")
    if tf in (None, "auto"):
        tf = {"home": "auto", "away": "auto"}
        d["team_form"] = tf
    if not isinstance(tf, dict):
        return
    used_packet = False
    for side in ("home", "away"):
        side_val = tf.get(side)
        if side_val in (None, "auto"):
            side_val = {"season": "auto", "last10": "auto", "last5": "auto"}
            tf[side] = side_val
        if not isinstance(side_val, dict):
            continue
        pkt_windows = (packet.get(side) or {}).get("windows") or {}
        for win in ("season", "last10", "last5"):
            cur = side_val.get(win)
            if cur == "auto" or (win == "season" and cur is None):
                mapped = window_to_team_form(pkt_windows.get(win))
                side_val[win] = mapped
                if mapped is not None:
                    used_packet = True
    if used_packet:
        for ref in d.get("source_references", []):
            if ref.get("source_id") == "PACKET" and "team_form" not in ref.get("covers", []):
                ref.setdefault("covers", []).append("team_form")


def ensure_archived_direct_meetings_linked(ledger, d):
    if ledger.synthetic or "evidence_trace" not in d:
        return
    gid = d.get("game_id", "")
    teams = {d.get("home_team"), d.get("away_team")}
    cutoff = utc(d["data_cutoff_utc"])
    refs = {r["source_id"]: r for r in d.get("source_references", []) if isinstance(r, dict) and "source_id" in r}
    trace_items = d["evidence_trace"].setdefault("items", [])
    existing_item_ids = {x.get("id") for x in trace_items if isinstance(x, dict)}

    for prior_id, (prior, known) in sorted(ledger.rows["result"].items()):
        if prior_id == gid or prior_id[:5] != gid[:5] or prior.get("synthetic"):
            continue
        if {prior.get("home_team"), prior.get("away_team")} != teams:
            continue
        if utc(known) > cutoff or utc(prior["final_at_utc"]) > cutoff:
            continue
        linked = any(
            prior_id in str(refs.get(sid, {}).get("url", ""))
            and prior_id in str(item.get("finding", ""))
            for item in trace_items
            for sid in item.get("source_ids", [])
        )
        if linked:
            continue

        sid = next((k for k, r in refs.items() if prior_id in str(r.get("url", ""))), None)
        if sid is None:
            sid = f"H2H_{prior_id}"
            while sid in refs:
                sid += "_REF"
            new_ref = {
                "source_id": sid,
                "url": f"{ROOT_URL}results/{prior_id}/data.json",
                "title": f"本库已归档同赛季直接交锋结果记录 {prior_id}",
                "published_at_utc": None,
                "retrieved_at_utc": d["data_cutoff_utc"],
                "applies_to": gid,
                "grade": "single_source",
                "covers": ["evidence_trace", "research"],
            }
            d.setdefault("source_references", []).append(new_ref)
            refs[sid] = new_ref
        else:
            for cov in ("evidence_trace", "research"):
                if cov not in refs[sid].get("covers", []):
                    refs[sid].setdefault("covers", []).append(cov)

        item_id = f"H2H_{prior_id}"
        while item_id in existing_item_ids:
            item_id += "_CHK"
        existing_item_ids.add(item_id)
        ph, pa = prior["home_team"], prior["away_team"]
        sh, sa = prior["final_score"]["home"], prior["final_score"]["away"]
        trace_items.append({
            "id": item_id,
            "modules": [],
            "anchor_paths": [],
            "source_ids": [sid],
            "media_item_ids": [],
            "finding": f"同赛季已归档直接交锋 {prior_id}：{pa} {sa} @ {ph} {sh}（终场核验 {prior['final_at_utc']}）。",
            "interpretation": "该场同赛季直接交锋结果已反映在赛季统计窗口内，不重复追加分差修正，仅作对位与轮换连续性参考。",
            "target": "tactics",
            "impact": "no_change",
            "limitation": "单场历史交锋受当日投篮方差与当时出勤阵容约束，需结合本场最新伤病核验。",
            "verification": "赛后对照本场对位表现与前次直接交锋差异。",
        })
        sections = d.get("research", {}).get("sections", {})
        if isinstance(sections.get("tactics"), str) and prior_id not in sections["tactics"]:
            sections["tactics"] = (
                sections["tactics"].strip()
                + f" 同赛季已入库直接交锋核对：{prior_id}（{pa} {sa} @ {ph} {sh}）。"
            )


def normalize_data_utilization(d, packet, brief):
    du = d["data_utilization"]
    du["packet_sha256"] = brief["packet_sha256"]
    if du.get("source_freshness") in (None, "", "auto"):
        du["source_freshness"] = freshness(packet, d["data_cutoff_utc"])["status"]

    expected = audit_anchors(packet, brief)
    quarantined = limited_shot_coverage(packet)
    raw_modules = du.get("modules")
    if isinstance(raw_modules, dict):
        by_name = {k: dict(v) for k, v in raw_modules.items()}
    elif isinstance(raw_modules, list):
        require(len({m.get("module") for m in raw_modules if isinstance(m, dict)}) == len(raw_modules),
                "Duplicate module in data_utilization.modules")
        by_name = {m["module"]: dict(m) for m in raw_modules if isinstance(m, dict) and "module" in m}
    else:
        raise ValueError("data_utilization.modules must be a 9-module list or dict")

    require(set(by_name) == set(MODULES), f"data_utilization.modules must cover exactly {MODULES}")
    compiled_modules = []
    for mod in MODULES:
        entry = by_name[mod]
        interp = entry.get("interpretation")
        limit = entry.get("limitations")
        require(isinstance(interp, str) and interp.strip(), f"Missing interpretation for data module {mod}")
        require(isinstance(limit, str) and limit.strip(), f"Missing limitations for data module {mod}")
        if mod == "shot_zones" and quarantined and LIMITED_SHOT_LABEL not in limit:
            affected = ",".join(sorted(matchup_quality_issues(packet)))
            limit = f"{LIMITED_SHOT_LABEL} ({affected})；{limit.strip()}"
        vals = entry.get("values", "auto")
        if vals is None or vals == "auto":
            vals = copy.deepcopy(expected[mod])
            status = "used" if vals else "unavailable"
        else:
            require(isinstance(vals, dict), f"Invalid values object in data module {mod}")
            status = entry.get("status") or ("used" if vals else "unavailable")
        compiled_modules.append({
            "module": mod,
            "status": status,
            "values": vals,
            "interpretation": interp,
            "limitations": limit,
        })
    du["modules"] = compiled_modules


def normalize_matchup_scope_locators(d):
    scope = d.get("matchup_scope")
    if not isinstance(scope, dict) or not isinstance(scope.get("players"), list):
        return
    for row in scope["players"]:
        if not isinstance(row, dict):
            continue
        loc = row.get("locator")
        pid = row.get("player_id")
        if isinstance(loc, str) and loc.strip() and isinstance(pid, str) and pid.isdigit():
            if not re.search(r"(?<![0-9])" + re.escape(pid) + r"(?![0-9])", loc):
                row["locator"] = f"{loc.strip()} (player_id={pid})"


def compile_prediction(root, ledger, d):
    policy = read(root / "config/policy.json") if (root / "config/policy.json").is_file() else POLICY
    d.setdefault("synthetic", bool(ledger.synthetic))
    d.setdefault("schema_version", "1.1")
    d.setdefault("system_version", policy["system_version"])
    d.setdefault("rule_version", policy["rule_version"])
    d.setdefault("model_name", f"NBA-AI-production-v{policy['system_version']}")

    normalize_matchup_scope_locators(d)

    if not ledger.synthetic and (root / "config/research_pipeline.json").exists():
        sha, packet, brief = resolve_packet_and_brief(root, d)
        normalize_data_utilization(d, packet, brief)
        normalize_team_form(d, packet)
        sections = d.get("research", {}).get("sections", {})
        if isinstance(sections.get("team_strength"), str) and sha not in sections["team_strength"]:
            sections["team_strength"] = (
                f"PACKET SHA-256 {sha}（coverage_status={packet.get('coverage_status')}）。"
                + sections["team_strength"].strip()
            )

    if "evidence_trace" in d and "data_utilization" in d:
        mod_values = {m["module"]: m["values"] for m in d["data_utilization"].get("modules", [])}
        for item in d["evidence_trace"].get("items", []):
            if item.get("anchor_paths") == ["auto"]:
                anchors = sorted(k for m in item.get("modules", []) for k in mod_values.get(m, {}))
                item["anchor_paths"] = anchors
                if anchors and "PACKET" not in item.get("source_ids", []):
                    item.setdefault("source_ids", []).append("PACKET")

    ensure_archived_direct_meetings_linked(ledger, d)

    if "blowout_analysis" in d:
        ba = d["blowout_analysis"]
        if ba.get("favorite") in (None, "", "auto"):
            margin = d.get("projected_margin")
            ba["favorite"] = (
                d["home_team"] if isinstance(margin, (int, float)) and margin > 0
                else d["away_team"] if isinstance(margin, (int, float)) and margin < 0
                else "even_or_unknown"
            )
        if ba.get("distribution") in (None, "auto"):
            ba["distribution"] = blowout_distribution(ledger, d)

    auto_narrative = "research" in d and d.get("analysis_markdown") in (None, "", "auto")
    if auto_narrative:
        # Placeholder keeps /analysis_markdown non-null while missing_data is synchronized;
        # actual narrative is rendered after sort_keys canonicalization so dict iteration
        # order matches disk readback byte-for-byte.
        d["analysis_markdown"] = "auto"
    return auto_narrative


def compile_review(ledger, d):
    d.setdefault("synthetic", bool(ledger.synthetic))
    pred_pair = ledger.rows["prediction"].get(d.get("prediction_id"))
    res_pair = ledger.rows["result"].get(d.get("game_id"))
    if not (pred_pair and res_pair and "evidence_review" in d):
        return
    orig_items = {x["id"]: x for x in pred_pair[0].get("evidence_trace", {}).get("items", [])}
    result = res_pair[0]
    for chk in d["evidence_review"].get("checks", []):
        orig = orig_items.get(chk.get("item_id"), {})
        nt = orig.get("numeric_test")
        if nt:
            out = numeric_outcome(nt, result)
            if chk.get("numeric_result") in (None, "auto"):
                chk["numeric_result"] = out
            if out["status"] != "unavailable" and nt["result_path"] not in chk.get("actual_result_paths", []):
                chk.setdefault("actual_result_paths", []).append(nt["result_path"])
        elif chk.get("numeric_result") in (None, "auto") and "numeric_result" in chk:
            del chk["numeric_result"]


def validate_compiled(ledger, kind, d, stamp):
    state = existing_record({"kind": kind, "data": d}, ledger)
    require(state != "conflict", f"Frozen ID conflict: existing formal record differs for {d.get(KEYS[kind])}")
    if state == "already_archived":
        return "already_archived"

    common(kind, d, stamp, ledger.synthetic)
    policy = read(ledger.root / "config/policy.json") if (ledger.root / "config/policy.json").is_file() else POLICY

    if kind == "prediction":
        require(
            d["system_version"] == policy["system_version"] and d["rule_version"] == policy["rule_version"],
            f"Inactive version: expected {policy['system_version']} / {policy['rule_version']}",
        )
        require(d["game_id"] not in ledger.rows["result"], "Game already completed")
        coh = check_forecast(d)
        require(not coh["errors"], "Forecast coherence failed: " + "; ".join(coh["errors"]))
        if not ledger.synthetic:
            validate_packet_reference(ledger.root, d, stamp)
            blowout_gate(ledger, d)
            media_gate(ledger, kind, d)
            data_gate(ledger.root, d)
            if (ledger.root / "config/research_pipeline.json").exists():
                validate_affiliation(d)
            trace_gate(ledger, kind, d)
            role_gate(ledger, kind, d)
            validate_roles_prediction(d)
            obs_dir = ledger.root / "live/observations"
            if obs_dir.exists():
                from livegame import rows
                require(
                    not any(o["game_id"] == d["game_id"] and o["game_status"] in (2, 3) for o in rows(obs_dir)),
                    "Observed actual start",
                )
            sched_dir = ledger.root / "schedules"
            if sched_dir.exists():
                fixtures = [
                    v for file in sched_dir.glob("*.json")
                    if (v := read(file).get("games", {}).get(d["game_id"])) and not v.get("disposition")
                ]
                for g in fixtures:
                    require(
                        g.get("status_code") not in (2, 3)
                        and not any(x in g.get("status_text", "").lower() for x in ("postpon", "cancel", "suspend")),
                        "Game unavailable for pregame freeze",
                    )
                    require(
                        utc(g["scheduled_tipoff_utc"]) == utc(d["scheduled_tipoff_utc"])
                        and (g["home_team"], g["away_team"]) == (d["home_team"], d["away_team"]),
                        "Schedule mismatch",
                    )
        if d.get("research", {}).get("variant") == "challenger":
            require(d["research"]["candidate_rule_id"] in ledger.rows["candidate"], "Unregistered rule variant")

    if kind == "review" and not ledger.synthetic:
        media_gate(ledger, kind, d)
        trace_gate(ledger, kind, d)
        role_gate(ledger, kind, d)
        pred_pair = ledger.rows["prediction"].get(d["prediction_id"])
        if pred_pair:
            validate_roles_review(d, pred_pair[0])

    ledger.validate(kind, d, stamp)
    if kind == "prediction":
        require(utc(stamp) < utc(d["scheduled_tipoff_utc"]), "Missed tipoff while compiling draft")
    return "ready"


def prepare_execution_receipt(root, ledger, kind, d, raw_receipt, stamp):
    require(isinstance(raw_receipt, dict), "execution_receipt must be a JSON object")
    require(kind in ("prediction", "review"), "execution_receipt only applies to prediction or review drafts")
    rcpt = copy.deepcopy(raw_receipt)
    if kind == "prediction":
        phase = "pregame"
        gid, rid = d["game_id"], d["prediction_id"]
        teams = (d["home_team"], d["away_team"])
        docs = {"prediction": d}
        cutoff = min(utc(d["scheduled_tipoff_utc"]), utc(stamp))
    else:
        phase = "postgame"
        gid, rid = d["game_id"], d["prediction_id"]
        pred_doc = ledger.rows["prediction"][rid][0]
        res_doc = ledger.rows["result"][gid][0]
        teams = (pred_doc["home_team"], pred_doc["away_team"])
        docs = {"prediction": pred_doc, "review": d, "result": res_doc}
        cutoff = utc(stamp)

    rcpt.setdefault("version", "1.0")
    rcpt.setdefault("phase", phase)
    rcpt.setdefault("game_id", gid)
    rcpt.setdefault("record_id", rid)
    rcpt.setdefault("teams", list(teams))

    audit = audit_exec_receipt(root, rcpt, phase, gid, rid, docs, teams, stamp, cutoff, {})
    require(
        audit["status"] != "invalid_receipt" and audit["unsupported_completion_claims"] == 0 and not audit["issues"],
        "Execution receipt validation failed: " + "; ".join(audit["issues"] or [audit["status"]]),
    )
    ts_slug = re.sub(r"[:.]", "-", rcpt["checked_at_utc"])
    require(re.fullmatch(r"[A-Za-z0-9_-]+", ts_slug), "Invalid execution_receipt checked_at_utc")
    exec_path = root / "reports/automation/execution" / gid / phase / rid / f"{ts_slug}.json"
    if exec_path.exists():
        require(
            exec_path.read_bytes() == encode(rcpt),
            f"Immutable execution receipt conflict: {exec_path.relative_to(root).as_posix()}",
        )
    return exec_path, rcpt, audit


def compile_draft(draft, root=PROJECT, ledger=None, stamp=None):
    require(
        isinstance(draft, dict) and {"kind", "data"} <= set(draft) <= {"kind", "data", "execution_receipt"},
        "Invalid Gemini draft envelope: expected kind, data, and optional execution_receipt",
    )
    kind = draft["kind"]
    require(kind in KEYS and isinstance(draft["data"], dict), "Invalid draft kind or data payload")
    active_ledger = ledger if ledger is not None else Ledger(root).load()
    at = stamp or now()
    d = copy.deepcopy(draft["data"])

    auto_narrative = False
    if kind == "prediction":
        auto_narrative = compile_prediction(root, active_ledger, d)
    elif kind == "review":
        compile_review(active_ledger, d)
    else:
        d.setdefault("synthetic", bool(active_ledger.synthetic))

    sync_missing_data(kind, d)
    d = canonicalize_json_order(d)
    if auto_narrative:
        d["analysis_markdown"] = narrative(d)
        d = canonicalize_json_order(d)

    state = validate_compiled(active_ledger, kind, d, at)

    exec_bundle = None
    if draft.get("execution_receipt") is not None:
        exec_bundle = prepare_execution_receipt(root, active_ledger, kind, d, draft["execution_receipt"], at)

    return {"kind": kind, "data": d}, state, exec_bundle


def discover_draft_files(root, names=None):
    import_req_dir = root / "jobs/import-requests"
    legacy_dir = root / "jobs/gemini-drafts"
    env_draft = (os.environ.get("DRAFT_FILE") or "").strip()
    env_req = (os.environ.get("REQUEST_FILE") or "").strip()

    def find_one(name):
        require(FILENAME_RE.fullmatch(name), f"Invalid draft filename: {name}")
        matches = [d / name for d in (import_req_dir, legacy_dir) if (d / name).is_file()]
        require(len(matches) <= 1, f"Ambiguous draft filename across draft directories: {name}")
        return matches[0] if matches else None

    if names or env_draft:
        targets = list(names) if names else [env_draft]
        found = []
        for name in targets:
            p = find_one(name)
            require(p is not None, f"Missing draft file: {name}")
            found.append(p)
        return found, True

    if env_req:
        if env_req.startswith("draft-") or (legacy_dir / env_req).is_file():
            p = find_one(env_req)
            if p is not None:
                return [p], True
        return [], False

    by_name = {}
    if import_req_dir.is_dir():
        for p in sorted(import_req_dir.glob("draft-*.json")):
            by_name[p.name] = p
    if legacy_dir.is_dir():
        for p in sorted(legacy_dir.glob("*.json")):
            require(p.name not in by_name, f"Duplicate draft filename across draft directories: {p.name}")
            by_name[p.name] = p
    return [by_name[k] for k in sorted(by_name)], False


def run(root=PROJECT, names=None):
    root = Path(root)
    files, explicit = discover_draft_files(root, names)
    if not files:
        return []

    report_dir = root / "reports/imports/gemini-drafts"
    report_dir.mkdir(parents=True, exist_ok=True)
    inbox_dir = root / "inbox"
    inbox_dir.mkdir(parents=True, exist_ok=True)

    ledger = Ledger(root).load()
    pending = []
    errors = []

    for path in files:\n        require(FILENAME_RE.fullmatch(path.name), f"Invalid draft filename: {path.name}")
        require(path.is_file() and not path.is_symlink(), f"Missing draft file: {path.name}")
        draft_sha = hashlib.sha256(path.read_bytes()).hexdigest()
        report_path = report_dir / path.name
        old = read(report_path) if report_path.is_file() else {}
        if old.get("draft_digest") == draft_sha:
            if old.get("status") in ("compiled", "already_archived"):
                continue
            if not explicit:
                continue
        try:
            raw = read(path)
            require(isinstance(raw, dict) and raw.get("kind") in KEYS, "Invalid draft kind")
            pending.append((ORDER[raw["kind"]], path.name, path, raw, draft_sha, report_path))
        except (ValueError, KeyError, TypeError, OSError) as exc:
            row = {
                "draft": path.name,
                "source_path": path.relative_to(root).as_posix(),
                "draft_digest": draft_sha,
                "run_id": os.environ.get("GITHUB_RUN_ID"),
                "status": "failed",
                "error": str(exc),
            }
            report_path.write_bytes(encode(row))
            errors.append(path.name)

    for _, filename, path, raw, draft_sha, report_path in sorted(pending, key=lambda item: item[:2]):
        stamp = now()
        row = {
            "draft": filename,
            "source_path": path.relative_to(root).as_posix(),
            "draft_digest": draft_sha,
            "compiled_at_utc": stamp,
            "run_id": os.environ.get("GITHUB_RUN_ID"),
        }
        try:
            request, state, exec_bundle = compile_draft(raw, root=root, ledger=ledger, stamp=stamp)
            kind = request["kind"]
            rec_id = request["data"][KEYS[kind]]
            row.update(kind=kind, record_id=rec_id)
            if exec_bundle is not None:
                exec_path, rcpt, audit = exec_bundle
                if not exec_path.exists():
                    exec_path.parent.mkdir(parents=True, exist_ok=True)
                    exec_path.write_bytes(encode(rcpt))
                row["execution_receipt"] = exec_path.relative_to(root).as_posix()
                row["execution_stage_coverage"] = audit["attempt_coverage"]

            if state == "already_archived":
                row["status"] = "already_archived"
            else:
                inbox_path = inbox_dir / filename
                payload = encode(request)
                if inbox_path.exists():
                    require(
                        inbox_path.read_bytes() == payload,
                        f"Inbox filename collision with different content: inbox/{filename}",
                    )
                else:
                    inbox_path.write_bytes(payload)
                ledger.rows[kind][rec_id] = (request["data"], stamp)
                row.update(
                    status="compiled",
                    inbox_request=f"inbox/{filename}",
                    inbox_digest=hashlib.sha256(payload).hexdigest(),
                )
        except (ValueError, KeyError, TypeError, OSError) as exc:
            row.update(status="failed", error=str(exc))
            errors.append(filename)
        report_path.write_bytes(encode(row))
        print(filename, row["status"], row.get("error", ""))

    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filenames", nargs="*", help="Optional draft filenames")
    args = parser.parse_args()
    errors = run(PROJECT, args.filenames or None)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
