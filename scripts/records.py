"""Append-only bundles, schema validation and evidence chronology."""
import hashlib
import json
import math
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

PROJECT = Path(__file__).resolve().parents[1]
PATHS = {"prediction":"predictions", "result":"results", "review":"reviews",
         "knowledge":"knowledge", "candidate":"evolution/candidates"}
PATHS.update(audit="reports/source-audits",quote="market/quotes",study="evolution/studies",decision="evolution/decisions")
KEYS = {"prediction":"prediction_id","result":"game_id","review":"prediction_id",
        "knowledge":"entry_id","candidate":"rule_id"}


KEYS.update(audit="audit_id",quote="quote_id",study="study_id",decision="decision_id")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_pairs,
                      parse_constant=lambda x: require(False, f"Non-finite number: {x}"))


POLICY = read(PROJECT / "config/policy.json")


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
            + "\n").encode()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def utc(value):
    require(isinstance(value, str) and value.endswith("Z"), f"Expected UTC timestamp: {value}")
    parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    require("T" in value and parsed.tzinfo is not None, "Invalid UTC instant")
    return parsed


@lru_cache()
def validator(kind):
    schema = read(PROJECT / f"schemas/{kind}.schema.json")
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def leaves(value, path=""):
    if isinstance(value, dict):
        for key, child in value.items():
            if key != "missing_data":
                yield from leaves(child, f"{path}/{key}")
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from leaves(child, f"{path}/{i}")
    else:
        yield path, value


def common(kind, d, stamp, synthetic):
    require(isinstance(d,dict),"Expected a JSON object")
    schema = kind
    if kind == "prediction":
        version = d.get("schema_version","1.0")
        require(version in ("1.0","1.1"), "Unknown prediction schema version")
        if version == "1.1":
            schema = "prediction-1.1"
        else:
            require(d.get("system_version")=="1.0.0", "V1.1 predictions require the versioned research schema")
    err = next(validator(schema).iter_errors(d), None)
    if err:
        raise ValueError(f"{kind} schema: {err.json_path}: {err.message}")
    require(d["synthetic"] is synthetic, "Dataset mismatch: synthetic/production")
    if kind in ("study","decision","audit"):
        return
    nulls = set()
    for path, val in leaves(d):
        if val is None:
            nulls.add(path)
        if isinstance(val, float):
            require(math.isfinite(val), f"Non-finite: {path}")
    require(nulls == set(d["missing_data"]), f"Missing reasons must match null paths: {sorted(nulls)}")
    if kind == "quote":
        from market import validate_quote
        validate_quote(d,stamp)
        return
    refs = d["source_references"]
    require(len({s["source_id"] for s in refs}) == len(refs), "Duplicate source IDs")
    datefield = {"prediction":"data_cutoff_utc","review":"reviewed_at_utc",
                 "knowledge":"recorded_at_utc","candidate":"proposed_at_utc"}.get(kind)
    cutoff = utc(d[datefield]) if datefield else utc(stamp)
    require(cutoff <= utc(stamp), "Future authored record")
    for s in refs:
        require(utc(s["published_at_utc"] or s["retrieved_at_utc"]) <= utc(s["retrieved_at_utc"]) <= cutoff,
                f"Evidence outside time window: {s['source_id']}")
        require(synthetic or s["grade"] != "synthetic", "Synthetic evidence in production")
    fields = {"prediction":"scheduled_tipoff_utc venue injury_status projected_lineups team_form schedule_context market_snapshot",
              "result":"actual_tipoff_utc final_at_utc final_score regulation_score overtime_periods period_scores player_actuals final_lineups final_injuries team_stats turning_points",
              "review":"assessment", "knowledge":"claim", "candidate":"problem"}[kind].split()
    covered = {x for s in refs for x in s["covers"]}
    require(covered <= d.keys(), "Source covers unknown field")
    for k in fields:
        if d[k] == [] or any(x is not None for _, x in leaves(d[k])):
            require(k in covered, f"Missing source mapping for {k}")


def path_for(kind, d):
    base = Path(PATHS[kind])
    if kind == "knowledge":
        base = base / d["subject_type"] / d["subject"]
    return base / d[KEYS[kind]]


def validate_prediction(d, stamp, existing, revisions=()):
    require(utc(d["data_cutoff_utc"]) <= utc(d["prediction_created_at_utc"]) <= utc(stamp)
            < utc(d["scheduled_tipoff_utc"]), "Pregame cutoff / creation / freeze / tipoff order")
    require(d["home_team"] != d["away_team"], "Duplicate teams")
    for other, oldstamp in existing:
        from slate import schedule_path
        earlier,later=(other,d) if utc(oldstamp)<utc(stamp) else (d,other)
        require(all(d[k] == other[k] for k in ("home_team","away_team")) and
                schedule_path(revisions,earlier["scheduled_tipoff_utc"],later["scheduled_tipoff_utc"],max((stamp,oldstamp),key=utc)),
                "Game identity changed between versions")
        require(utc(stamp) != utc(oldstamp), "Ambiguous freeze order")
    home, away = d["home_win_probability"], d["away_win_probability"]
    require((home is None) == (away is None), "Probabilities must be paired")
    if home is not None:
        require(abs(home + away - 1) < 1e-6, "Probabilities must sum to one")
    hs, aws = d["projected_home_score"], d["projected_away_score"]
    if hs is not None and aws is not None:
        for k, target in (("projected_total", hs+aws), ("projected_margin", hs-aws)):
            if d[k] is not None:
                require(abs(d[k] - target) < 1e-6, "Inconsistent score projection")
    for limits in [*d["score_intervals"].values(), *(row[k] for row in d["player_projections"] or []
                   for k in ("points","rebounds","assists","minutes"))]:
        if limits is not None:
            require(limits[0] <= limits[1], "Reversed interval")
    if d["market_snapshot"]:
        require(utc(d["market_snapshot"]["observed_at_utc"]) <= utc(d["data_cutoff_utc"]), "Future quote")
    for k in ("injury_status","player_projections"):
        require(all(row["team"] in (d["home_team"],d["away_team"]) for row in d[k] or []), "Wrong player team")
    players = d["player_projections"] or []
    require(len({(p["team"],p["player"]) for p in players}) == len(players), "Duplicate player projection")
    require(len({h["id"] for h in d["key_matchup_hypotheses"]}) == len(d["key_matchup_hypotheses"]), "Duplicate hypothesis")


def validate_result(d, stamp, predictions):
    require(predictions, "Result needs an existing frozen game")
    require(all(d[k] == predictions[0][0][k] for k in ("home_team","away_team")), "Result teams mismatch")
    require(utc(d["actual_tipoff_utc"]) < utc(d["final_at_utc"]) <= utc(stamp), "Final time invalid")
    require(any("final_score" in s["covers"] and utc(s["published_at_utc"] or s["retrieved_at_utc"]) >= utc(d["final_at_utc"])
                for s in d["source_references"]), "Final requires postgame source")
    if "final_time_bounds" in d:
        b=d["final_time_bounds"]
        require(utc(d["actual_tipoff_utc"])<utc(b["lower_utc"])<utc(b["upper_utc"])==utc(d["final_at_utc"]), "Invalid final-time bounds")
        require(any("final_time_bounds" in s["covers"] and s["grade"]=="official" for s in d["source_references"]), "Bound needs official evidence")
    f, reg, periods, ot = (d[k] for k in ("final_score","regulation_score","period_scores","overtime_periods"))
    require(f["home"] != f["away"], "Final is tied")
    for side in ("home","away"):
        if periods:
            require(sum(q[side] for q in periods) == f[side], "Period total differs from final")
        if reg[side] is not None:
            require(reg[side] <= f[side], "Regulation exceeds final")
            if periods:
                require(sum(q[side] for q in periods[:4]) == reg[side], "Regulation differs from Q1-Q4")
            if ot == 0:
                require(reg[side] == f[side], "Regulation differs from final without OT")
    if periods and ot is not None:
        require(len(periods) == 4+ot, "Wrong number of periods")
    if (ot or periods and len(periods)>4) and None not in reg.values():
        require(reg["home"] == reg["away"], "Regulation must tie before OT")
    players = d["player_actuals"] or []
    require(all(p["team"] in (d["home_team"],d["away_team"]) for p in players), "Wrong player team")
    require(len({(p["team"],p["player"]) for p in players}) == len(players), "Duplicate player actual")
    if periods and len(periods) > 4:
        for i in range(4, len(periods)):
            require(sum(q["home"]-q["away"] for q in periods[:i]) == 0, "Overtime requires a tied prior period")


def render(kind, d):
    header = f"# {kind} · {d[KEYS[kind]]}\n\n"
    if kind == "prediction":
        header += d["analysis_markdown"] + "\n\n"
    if kind == "review":
        for name in POLICY["review_dimensions"]:
            item = d["assessment"][name]
            header += f"- **{name}** ({item['verdict']}) {item['finding']}\n"
        header += "\n"
        for item in d["errors"]:
            header += f"- {item['code']} {POLICY['errors'][item['code']]} · {item['finding']}\n"
        if "evidence_review" in d:
            from evidence_trace import review_lines
            header+="\n"+"\n\n".join(review_lines(d))+"\n"
        if "role_transition_review" in d:
            from player_roles import review_lines as role_lines
            header+="\n"+"\n\n".join(role_lines(d))+"\n"
    return (header + "\n## 结构化明细\n\n```json\n" + encode(d).decode() + "```\n").encode()


@contextmanager
def write_lock(root):
    lock = root / ".nba-write.lock"
    try:
        lock.mkdir()
    except FileExistsError:
        raise ValueError("Concurrent writer or interrupted job: see README lock recovery") from None
    try:
        yield
    finally:
        lock.rmdir()


class Ledger:
    def __init__(self, root=PROJECT, synthetic=False):
        self.root = Path(root)
        self.synthetic = synthetic
        require(not synthetic or self.root.resolve() != PROJECT, "Synthetic data requires an isolated directory")
        self.rows = {k:{} for k in PATHS}

    def validate(self, kind, d, stamp):
        common(kind, d, stamp, self.synthetic)
        key = d[KEYS[kind]]
        require(key not in self.rows[kind], f"Duplicate {kind} ID: {key}")
        if kind == "audit":
            from research import recheck
            recheck(self,d,stamp)
            return
        if kind in ("study","decision"):
            from governance import validate_entry
            validate_entry(self,kind,d,stamp)
            return
        if kind == "quote":
            return
        predictions = [v for v in self.rows["prediction"].values() if v[0]["game_id"] == d["game_id"]]
        if kind == "prediction":
            for other,_ in self.rows["prediction"].values():
                if (other["home_team"],other["away_team"],utc(other["scheduled_tipoff_utc"])) == (
                        d["home_team"],d["away_team"],utc(d["scheduled_tipoff_utc"])):
                    require(other["game_id"] == d["game_id"], "Duplicate fixture under another game ID")
            revisions=[read(path) for path in (self.root/"schedules/revisions"/d["game_id"]).glob("*.json")]
            validate_prediction(d, stamp, predictions,revisions)
            if "research" in d:
                from research import validate_research
                validate_research(d)
                candidate = d["research"]["candidate_rule_id"]
                require((candidate is not None) == (d["research"]["variant"]=="challenger"), "Challenger rule link mismatch")
                if candidate=="functional-replacement-margin-v1":
                    from shadow_trial import gate as shadow_gate
                    shadow_gate(self,d,stamp)
                else:
                    require("shadow_trial" not in d,"Shadow trial metadata only for registered rule")
        elif kind == "result":
            validate_result(d, stamp, predictions)
            if "final_time_bounds" in d:
                from archive_result_recovery import archive_result
                derived=archive_result(self.root,d["game_id"],d["home_team"],d["away_team"],d["final_time_bounds"]["observation_id"])
                require(encode(d)==encode(derived), "Bounded result must reproduce from immutable official archive")
        else:
            pred = self.rows["prediction"].get(d["prediction_id"])
            result = self.rows["result"].get(d["game_id"])
            require(pred and pred[0]["game_id"] == d["game_id"] and result, "Missing linked game/prediction/result")
            if kind == "review":
                require(utc(d["reviewed_at_utc"]) >= utc(result[0]["final_at_utc"])
                        and utc(stamp) >= utc(result[1]), "Review predates final or result import")
                from media_intelligence import validate as validate_media
                validate_media(d,(pred[0]["home_team"],pred[0]["away_team"]),d["reviewed_at_utc"],"postgame",result[0]["final_at_utc"],pred[0])
                from evidence_trace import validate_review as validate_trace_review
                validate_trace_review(d,pred[0],result[0])
                from player_roles import validate_review as validate_role_review
                validate_role_review(d,pred[0])
                require(set(d["hypothesis_checks"]) == {h["id"] for h in pred[0]["key_matchup_hypotheses"]}, "Unreviewed hypothesis")
                if "research" in pred[0]:
                    require(set(d.get("original_scenario_checks",{}))==set(pred[0]["research"]["original_scenarios"]),
                            "Review all six original scenarios")
                ids = {s["source_id"] for s in d["source_references"]}
                require(all(set(e["source_ids"]) <= ids for e in d["errors"]), "Unknown error source")
            else:
                review = self.rows["review"].get(d["prediction_id"])
                date = d.get("recorded_at_utc") or d.get("proposed_at_utc")
                require(review and utc(review[0]["reviewed_at_utc"]) <= utc(date) and utc(review[1]) <= utc(stamp),
                        "Entry needs earlier linked review")
                if kind == "knowledge":
                    require(utc(date) < utc(d["valid_until_utc"]), "Invalid knowledge validity")
                    require(d["team"] in (pred[0]["home_team"],pred[0]["away_team"]), "Wrong knowledge team")
                    if d["subject_type"] == "teams":
                        require(d["subject"] == d["team"], "Wrong subject")
                    require(d["status"] != "validated", "Promotion requires reviewed evidence")

    def load(self):
        self.rows = {k:{} for k in PATHS}
        for kind, folder in PATHS.items():
            depth = "*/*/*" if kind == "knowledge" else "*"
            root = self.root / folder
            # Reject orphan JSON and misplaced evidence, also when bypassing the CLI.
            for file in root.rglob("*"):
                rel = file.relative_to(root)
                if any(part.startswith(".") for part in rel.parts):
                    continue
                require(not file.is_symlink(), f"Unexpected symlink: {file}")
                if not file.is_file():
                    continue
                if kind == "knowledge" and (rel.parts[0] == "rules" or
                        len(rel.parts) == 2 and rel.parts[0] == "teams" and file.suffix == ".md"):
                    continue
                expected = 4 if kind == "knowledge" else 2
                require(len(rel.parts) == expected and file.name in ("data.json","report.md","receipt.json"),
                        f"Unrecognized archive file: {rel}")
                if kind == "knowledge":
                    require(rel.parts[0] in ("teams","players","tactics"), "Unknown subject type")
            bundles = sorted(root.glob(depth))
            if kind == "decision":
                bundles = sorted((b for b in bundles if b.is_dir() and not b.name.startswith(".")),
                                 key=lambda b:utc(read(b/"receipt.json")["recorded_at_utc"]))
            for bundle in bundles:
                if not bundle.is_dir() or bundle.name.startswith("."):
                    continue
                if kind == "knowledge" and bundle.relative_to(root).parts[0] not in ("teams","players","tactics"):
                    continue
                d, receipt = read(bundle/"data.json"), read(bundle/"receipt.json")
                stamp = receipt["recorded_at_utc"]
                require(utc(stamp) <= utc(now()), "Future receipt")
                self.validate(kind, d, stamp)
                require(bundle == self.root/path_for(kind,d), "Unexpected bundle path")
                md = render(kind,d)
                require((bundle/"report.md").read_bytes() == md and
                        receipt == make_receipt(kind, d, stamp, md), "Receipt or report integrity failure")
                require((bundle/"data.json").read_bytes() == encode(d), "Noncanonical payload bytes")
                self.rows[kind][d[KEYS[kind]]] = d, stamp
        return self

    def put(self, kind, d):
        with write_lock(self.root):
            self.load()
            stamp = now()
            common(kind, d, stamp, self.synthetic)
            key = d[KEYS[kind]]
            old = self.rows[kind].get(key)
            if old:
                require(encode(old[0]) == encode(d), f"Frozen ID conflict: {key}")
                return self.root/path_for(kind,d)
            if kind == "prediction":
                require(d["system_version"] in POLICY["readable_prediction_versions"] and d["rule_version"] == POLICY["rule_version"], "Inactive version")
                require(d["game_id"] not in self.rows["result"], "Game already completed")
                if not self.synthetic:
                    from warehouse import validate_packet_reference
                    validate_packet_reference(self.root,d,stamp)
                    from blowout import gate
                    gate(self,d)
                    from media_intelligence import gate as media_gate
                    media_gate(self,kind,d)
                    from research_brief import gate as data_gate
                    data_gate(self.root,d)
                    if (self.root/"config/research_pipeline.json").exists():
                        from matchup_scope import validate_affiliation
                        validate_affiliation(d)
                    from evidence_trace import gate as trace_gate
                    trace_gate(self,kind,d)
                    from player_roles import gate as role_gate
                    role_gate(self,kind,d)
                    from livegame import rows
                    require(not any(o["game_id"]==d["game_id"] and o["game_status"] in (2,3)
                                    for o in rows(self.root/"live/observations")), "Observed actual start")
                    fixtures=[v for file in (self.root/"schedules").glob("*.json")
                              if (v:=read(file)["games"].get(d["game_id"])) and not v.get("disposition")]
                    for g in fixtures:
                        require(g["status_code"] not in (2,3) and not any(x in g["status_text"].lower()
                                for x in ("postpon","cancel","suspend")), "Game unavailable for pregame freeze")
                        require(utc(g["scheduled_tipoff_utc"])==utc(d["scheduled_tipoff_utc"]) and
                                (g["home_team"],g["away_team"])==(d["home_team"],d["away_team"]), "Schedule mismatch")
            if kind == "review" and not self.synthetic:
                from media_intelligence import gate as media_gate
                media_gate(self,kind,d)
                from evidence_trace import gate as trace_gate
                trace_gate(self,kind,d)
                from player_roles import gate as role_gate
                role_gate(self,kind,d)
            if kind == "decision" and not self.synthetic:
                from governance import verify_approval
                verify_approval(d)
            if kind == "prediction" and d.get("research",{}).get("variant")=="challenger":
                require(d["research"]["candidate_rule_id"] in self.rows["candidate"],"Unregistered rule variant")
            self.validate(kind, d, stamp)
            target = self.root / path_for(kind,d)
            target.parent.mkdir(parents=True, exist_ok=True)
            md = render(kind,d)
            with tempfile.TemporaryDirectory(dir=target.parent, prefix=".stage-") as tmp:
                stage = Path(tmp)/"bundle"
                stage.mkdir()
                for name, content in {"data.json":encode(d), "report.md":md,
                        "receipt.json":encode(make_receipt(kind,d,stamp,md))}.items():
                    (stage/name).write_bytes(content)
                if kind == "prediction":
                    require(utc(now()) < utc(d["scheduled_tipoff_utc"]), "Missed tipoff while freezing")
                stage.rename(target)
            return target


def make_receipt(kind, d, stamp, md):
    return {"kind":kind, "recorded_at_utc":stamp, "data_sha256":hashlib.sha256(encode(d)).hexdigest(),
            "markdown_sha256":hashlib.sha256(md).hexdigest()}
