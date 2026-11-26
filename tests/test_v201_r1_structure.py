"""Synthetic structure-only tests; no real data or network."""
import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from v201_event_quality_r1 import order_profile,align_lineups
def event(i,action=1,clock=720.0,aid=None):
    return dict(game_id="0022500001",period=1,action_number=action,action_id=i if aid is None else aid,order_index=i,seconds_remaining=clock,team_id=1,person_id=1,event_type="other",score_home="0",score_away="0",is_substitution=False)
def lineup(action=1,shift=0):
    return dict(game_id="0022500001",period=1,action_number=action,**{f"{side}_player_{i}":shift+i+(0 if side=="home" else 10) for side in ("home","away") for i in range(1,6)})
class Structure(unittest.TestCase):
    def test_repeated_action_numbers_not_row_loss(self):
        e=[event(0),event(1,clock=710.0)]
        p=order_profile(e)
        self.assertTrue(p["order_index_contiguous_zero_based"])
        self.assertTrue(p["producer_sort_order_matches"])
        self.assertEqual(p["extra_rows_under_old_key"],1)
        self.assertEqual(p["repeated_groups_distinct_clocks"],1)
        self.assertEqual(p["repeated_groups_distinct_action_ids"],1)
        self.assertEqual(p["rows"],2)
    def test_duplicate_or_missing_order_stays_invalid(self):
        self.assertFalse(order_profile([event(0),event(0)])["order_index_unique"])
        self.assertFalse(order_profile([event(0),event(2)])["order_index_contiguous_zero_based"])
    def test_lineups_bind_distinct_rows_without_many_to_many(self):
        e=[event(0),event(1)]
        rows=[lineup(),lineup(shift=20)]
        mapping,receipt=align_lineups(rows,e)
        self.assertEqual(list(mapping),[0,1])
        self.assertNotEqual(mapping[0],mapping[1])
        self.assertEqual(receipt["repeated_action_groups_different_snapshots"],1)
        self.assertFalse(receipt["independent_row_identity_verified"])
    def test_sequence_mismatch_fails_closed(self):
        e=[event(0,1),event(1,2)]
        with self.assertRaises(Exception):align_lineups([lineup(2),lineup(1)],e)
        with self.assertRaises(Exception):align_lineups([lineup(1)],e)
    def test_bad_clock_order_not_passed(self):
        self.assertFalse(order_profile([event(0,1,710),event(1,2,720)])["producer_sort_order_matches"])
