import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from source_inventory import inventory,release_asset
class SourceInventoryTests(unittest.TestCase):
    def test_listed_is_not_imported_or_permission(self):
        cfg={"version":"1.5.1","season_end_year":2027,"mode":"metadata_only","freshness_warning_hours":48,"providers":{"p":{"repo":"a/b","status":"permission_pending"}},"assets":[{"id":"test","kind":"github_release","provider":"p","tag":"tag","name":"{season}.parquet","layer":"player","upstream":"NBA"}]}
        result=inventory(cfg,"2026-11-25T00:00:00Z",github=lambda u:{"assets":[{"name":"2027.parquet","size":123,"updated_at":"2026-11-24T00:00:00Z"}]})
        self.assertEqual(result["summary"]["listed_or_head_accessible"],1)
        self.assertEqual(result["summary"]["imported_assets"],0)
        self.assertEqual(result["summary"]["permission_approved_assets"],0)
        self.assertFalse(result["assets"][0]["payload_schema_verified"])
    def test_missing_exact_name(self):
        self.assertEqual(release_asset({"assets":[{"name":"2026.parquet"}]},"2027.parquet")["status"],"asset_missing_or_ambiguous")
    def test_duplicate_is_not_selected(self):
        self.assertEqual(release_asset({"assets":[{"name":"a"},{"name":"a"}]},"a")["status"],"asset_missing_or_ambiguous")
