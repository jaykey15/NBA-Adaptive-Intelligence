import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from advanced_training import run
from historical_quality import canonical_digest


class AdvancedAdmissionTests(unittest.TestCase):
    def config(self):
        return {"production_active": False, "seed": 1862,
                "advanced": {"registry": "config/source_registry.json",
                             "minimum_evaluation_games": 1000}}

    def approval(self, games, refs):
        return {"approval_id": "test-only", "status": "approved_private_noncommercial_ml",
                "asset_sha256": canonical_digest(games), "reference_sha256": canonical_digest(refs),
                "license_evidence_url": "https://example.invalid/license",
                "upstream_scope_evidence_url": "https://example.invalid/scope",
                "input_assets": [{"url": "https://example.invalid/data", "sha256": "a"*64}]}

    def test_block_before_opening_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            with patch("advanced_training.read", side_effect=[self.config(), {"approved_assets": []}]) as reader:
                with self.assertRaisesRegex(ValueError, "No unique registry approval"):
                    run(Path("unreadable-games"), Path("unreadable-refs"), "absent", root=Path(d))
                self.assertEqual(reader.call_count, 2)

    def test_exact_digest_mismatch(self):
        a = self.approval([], [])
        with patch("advanced_training.read", side_effect=[self.config(), {"approved_assets":[a]}, [{}], []]):
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                run(Path("games"), Path("refs"), "test-only")

    def test_missing_venue_rejected(self):
        g = [{}]
        a = self.approval(g, [])
        with patch("advanced_training.read", side_effect=[self.config(), {"approved_assets":[a]}, g, []]):
            with self.assertRaisesRegex(ValueError, "venue classification"):
                run(Path("games"), Path("refs"), "test-only")

    def test_acceptance_failure_does_not_fit(self):
        g = [{"venue_type": "home_court"}]
        a = self.approval(g, [])
        with patch("advanced_training.read", side_effect=[self.config(), {"approved_assets":[a]}, g, []]), \
             patch("advanced_training.advanced_accept", return_value={"training_allowed": False}) as gate, \
             patch("advanced_training.model_evaluation") as fit:
            out = run(Path("games"), Path("refs"), "test-only", evaluate=True)
            gate.assert_called_once()
            fit.assert_not_called()
            self.assertFalse(out["evaluation_performed"])

    def test_neutral_excluded_only_after_gate(self):
        g = [{"venue_type": "home_court"}, {"venue_type": "neutral"}]
        a = self.approval(g, [])
        with patch("advanced_training.read", side_effect=[self.config(), {"approved_assets":[a]}, g, [], {"protocol": {}}]), \
             patch("advanced_training.advanced_accept", return_value={"training_allowed": True}) as gate, \
             patch("advanced_training.model_evaluation", return_value={"n": 1}) as fit:
            out = run(Path("games"), Path("refs"), "test-only", evaluate=True)
            self.assertEqual(gate.call_args.args[0], g)
            self.assertEqual(fit.call_args.args[0], [g[0]])
            self.assertEqual(out["neutral_excluded"], 1)
            self.assertTrue(out["evaluation_performed"])


if __name__ == "__main__":
    unittest.main()
