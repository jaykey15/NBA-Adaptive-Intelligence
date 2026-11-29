"""Regression checks for the scheduled opportunities before tipoff."""
from pathlib import Path
import unittest


WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/courtside.yml"


def expand(field):
    for part in field.split(","):
        start, _, end = part.partition("-")
        yield from range(int(start), int(end or start) + 1)


def scheduled_minutes():
    ticks = []
    for line in WORKFLOW.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("- cron: "):
            minutes, hours, *days = line.split("'", 2)[1].split()
            if days != ["*", "*", "*"]:
                raise ValueError(f"Expected a daily courtside schedule: {line}")
            ticks.extend(hour * 60 + minute for hour in expand(hours) for minute in expand(minutes))
    return ticks


def pretip_opportunities(ticks, tip):
    return [lead for lead in range(25, 7, -1) if (tip - lead) % (24 * 60) in ticks]


class CourtsideScheduleTests(unittest.TestCase):
    def test_daily_schedule_keeps_the_existing_run_budget(self):
        ticks = scheduled_minutes()
        self.assertEqual(len(ticks), 72)
        self.assertEqual(len(set(ticks)), 72)

    def test_early_evening_tip_has_two_pretip_opportunities(self):
        self.assertEqual(pretip_opportunities(set(scheduled_minutes()), 22 * 60), [23, 8])

    def test_playing_hours_have_an_opportunity_before_the_retry_cutoff(self):
        ticks = set(scheduled_minutes())
        for tip in range(16 * 60 + 30, 31 * 60 + 1):
            self.assertTrue(pretip_opportunities(ticks, tip), f"No pretip tick for UTC minute {tip % 1440}")
