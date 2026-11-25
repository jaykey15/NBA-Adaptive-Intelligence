"""Offline, explicitly approved advanced basketball research only.

No download, automated approval, market linkage, or production writes.
The approval is checked before either statistical input is opened.
"""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from records import PROJECT, read, require
from historical_quality import advanced_accept, canonical_digest, model_evaluation


def sha256_string(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def https_url(value):
    if not isinstance(value, str):
        return False
    url = urlsplit(value)
    return url.scheme == "https" and bool(url.hostname) and not url.username and not url.password


def load_approval(root, approval_id):
    cfg = read(root / "config/historical_quality_v1862.json")
    reg = read(root / cfg["advanced"]["registry"])
    require(cfg["production_active"] is False, "Research-only configuration required")
    matches = [a for a in reg["approved_assets"] if a.get("approval_id") == approval_id]
    require(len(matches) == 1, "No unique registry approval; no advanced input opened")
    a = matches[0]
    require(a.get("status") == "approved_private_noncommercial_ml", "No approved research scope")
    require(sha256_string(a.get("asset_sha256")) and sha256_string(a.get("reference_sha256")),
            "Canonical game and reference digests required")
    require(https_url(a.get("license_evidence_url")) and https_url(a.get("upstream_scope_evidence_url")),
            "Documented license and upstream scope required")
    sources = a.get("input_assets", [])
    require(isinstance(sources, list) and bool(sources), "Pinned underlying assets required")
    require(all(https_url(x.get("url")) and sha256_string(x.get("sha256"))
                for x in sources), "Invalid underlying asset provenance")
    require(len({x["url"] for x in sources}) == len(sources), "Duplicate source asset")
    return cfg, a


def run(games_path, references_path, approval_id, evaluate=False, root=PROJECT):
    cfg, approval = load_approval(root, approval_id)
    # Registry decision and exact digests are fixed before inspecting any input.
    games = read(games_path)
    references = read(references_path)
    require(isinstance(games, list) and isinstance(references, list), "Expected canonical JSON arrays")
    require(canonical_digest(games) == approval["asset_sha256"]
            and canonical_digest(references) == approval["reference_sha256"], "Canonical input digest mismatch")
    require(all(g.get("venue_type") in ("home_court", "neutral") for g in games),
            "Unresolved venue classification; no advanced acceptance")
    out = advanced_accept(games, references, cfg["advanced"], cfg["seed"], approval,
                          approval["asset_sha256"], approval["reference_sha256"])
    out.update(version="1.8.6.7", mode="isolated_noncommercial_basketball_science_only",
               approval_id=approval_id, production_active=False, evaluation_performed=False,
               input_digests={"games":approval["asset_sha256"],"references":approval["reference_sha256"]})
    if evaluate and out["training_allowed"]:
        protocol = read(root / "config/pace_efficiency_v186.json")["protocol"]
        # Neutral games are checked in the full data and sample, but excluded from
        # oriented fit and evaluation until a neutral-venue model is preregistered.
        ordinary = [g for g in games if g["venue_type"] == "home_court"]
        out["neutral_excluded"] = len(games) - len(ordinary)
        out["evaluation"] = model_evaluation(ordinary, protocol,
                                             cfg["advanced"]["minimum_evaluation_games"])
        out["evaluation_performed"] = True
        out["evaluation_note"] = "Fixed rolling fits; no independent fresh holdout or production promotion."
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approval-id", required=True)
    parser.add_argument("--games", type=Path, required=True)
    parser.add_argument("--references", type=Path, required=True)
    parser.add_argument("--evaluate", action="store_true",
                        help="Run fixed rolling evaluation only after full acceptance")
    args = parser.parse_args()
    out = run(args.games, args.references, args.approval_id, args.evaluate)
    print(json.dumps(out, indent=2, allow_nan=False))
    return 0 if out["training_allowed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
