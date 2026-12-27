"""Regression tests for the study budget and post-study retrieval window."""

from dataclasses import replace
import unittest

from budget import FIELD_PLAN, FIELD_RECOVERY, Plan, Recovery


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.two = Plan(delay=0, slots=2, seconds=50)
        self.three = replace(self.two, slots=3)
        self.policy = Recovery()

    def test_original_study_totals(self):
        for plan, expected in [(Plan(), 111.264), (self.three, 147.264),
                               (Plan(delay=0), 165.264)]:
            self.assertAlmostEqual(plan.estimate()["total"], expected)
            self.assertAlmostEqual(self.policy.estimate(plan)["scheduled"],
                                   plan.estimate()["margin"])

    def test_reserve_and_90_day_target(self):
        result = self.policy.estimate(self.two)
        self.assertAlmostEqual(result["daily"], 0.192 + 0.1344)
        self.assertAlmostEqual(result["required"], 38.376)
        self.assertEqual(result["floor"], 40)
        self.assertEqual(result["switch"], 120)
        self.assertAlmostEqual(result["protected"], 42.736)
        self.assertAlmostEqual(result["protected_days"], 39.736 / (0.3264 + 2/30))

    def test_start_delay_with_same_gps_seconds(self):
        delayed = Plan(delay=60, slots=4, seconds=50)
        self.assertEqual(self.policy.estimate(delayed), self.policy.estimate(self.two))

    def test_low_charge_preserves_days_from_study_end(self):
        result = self.policy.estimate(self.three)
        self.assertAlmostEqual(result["scheduled_days"], 9.736 / (0.3264 + 2/30))
        self.assertEqual(result["switch"], 87)
        self.assertGreaterEqual(result["protected_days"], 90)
        self.assertAlmostEqual(result["protected"], 160-6-87*(0.4272+0.75)-33*0.3264)
        self.assertLess(160-6-88*(0.4272+0.75)-32*0.3264, result["floor"])

    def test_early_date_charges_intervening_beacons_once(self):
        result = Recovery(end_day=90).estimate(self.two)
        self.assertEqual(result["switch"], 90)
        self.assertAlmostEqual(result["scheduled"], 160-6-90*(0.4272+0.5)-30*0.3264)
        self.assertGreater(result["protected_days"], self.policy.estimate(self.two)["protected_days"])

    def test_on_demand_search_throughout_deployment(self):
        result = FIELD_RECOVERY.estimate(FIELD_PLAN)
        self.assertEqual(FIELD_RECOVERY.end_day - FIELD_PLAN.delay, 42)
        self.assertEqual(FIELD_PLAN.fast_hours, 0)
        # Count individual checks, beacons and GPS attempts independently.
        checks = (210 * 86400 / 15) * 8 * 5 / 3_600_000
        beacons = (210 * 86400 / 300) * FIELD_PLAN.event_mah
        gps = 42 * 4 * 18 * 50 / 3600
        expected = gps + 6 + 10 + 6 + 210 * 0.192 + checks + beacons
        self.assertAlmostEqual(checks, 13.44)
        self.assertAlmostEqual(result["target_use"], expected)
        self.assertAlmostEqual(result["target_use"], 145.984)
        self.assertAlmostEqual(result["required"], 51.136)
        self.assertEqual(result["switch"], 72)
        self.assertEqual(result["floor"], 52)
        self.assertAlmostEqual(result["scheduled"], 65.152)
        self.assertGreater(result["protected_days"], 120)

    def test_checks_survive_gps_shutdown(self):
        stopped = replace(FIELD_RECOVERY, end_day=0)
        tag = replace(FIELD_PLAN, delay=0)
        result = stopped.estimate(tag)
        passive = stopped.estimate(replace(tag, check_interval=0))
        self.assertAlmostEqual(result["target_use"] - passive["target_use"], 13.44)
        self.assertAlmostEqual(result["required"] - passive["required"], 5.76)
        self.assertAlmostEqual(tag.estimate()["checks"], 7.68)
        for key in ("check_interval", "check_ma", "check_ms"):
            with self.assertRaises(ValueError):
                replace(tag, **{key: -1}).estimate()

    def test_repeated_searches_and_expensive_checks(self):
        many = replace(FIELD_RECOVERY, extra_visits=20).estimate(FIELD_PLAN)
        self.assertAlmostEqual(many["target_use"], 155.984)
        self.assertAlmostEqual(many["floor"], 61.136)
        expensive = FIELD_RECOVERY.estimate(replace(FIELD_PLAN, check_ms=12))
        self.assertGreater(expensive["target_use"], 160)
        self.assertEqual(expensive["switch"], 67)
        self.assertGreaterEqual(expensive["protected_days"], 90)
        self.assertAlmostEqual(Plan(days=42, delay=0, fast_hours=24,
                                    fast_interval=3).estimate()["radio"], 564.48)

    def test_additional_session_uses_charge_once(self):
        extra = Recovery(extra_visits=4).estimate(self.two)
        result = self.policy.estimate(self.two)
        self.assertEqual(result["scheduled"], extra["scheduled"])
        self.assertAlmostEqual(result["scheduled_days"] - extra["scheduled_days"],
                               1/result["later_daily"])

    def test_calendar_loss_and_interval(self):
        self.assertAlmostEqual(Recovery(loss_pct=0).estimate(self.two)["scheduled_days"],
                               39.736/0.3264)
        slower = Recovery(recovery_interval=600).estimate(self.two)
        self.assertAlmostEqual(slower["daily"], 0.192 + 0.0672)
        leaky = Recovery(recovery_ua=15).estimate(self.two)
        self.assertGreater(leaky["floor"], 40)
        self.assertLess(leaky["switch"], 120)

    def test_guard_handles_shortfall_and_infeasible_plan(self):
        result = self.policy.estimate(Plan(delay=0))
        self.assertLess(result["scheduled"], 0)
        self.assertEqual(result["scheduled_days"], 0)
        self.assertGreaterEqual(result["protected_days"], 90)
        impossible = Recovery(reserve_mah=170).estimate(self.two)
        self.assertIsNone(impossible["switch"])
        self.assertIsNone(impossible["protected_days"])

    def test_empty_gps_window_and_invalid_input(self):
        disabled = Recovery(end_day=0).estimate(self.two)
        self.assertEqual(disabled["switch"], 0)
        self.assertAlmostEqual(disabled["protected"], 160 - 6 - 120*0.3264)
        for bad in [Recovery(end_day=121), Recovery(end_day=59), Recovery(extra_days=-1),
                    Recovery(recovery_interval=0), Recovery(loss_pct=float("nan"))]:
            with self.assertRaises(ValueError):
                bad.estimate(Plan())


if __name__ == "__main__":
    unittest.main()
