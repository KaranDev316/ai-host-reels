"""Tests for scripts/cost_estimate.py and the shipped example configs.

Run from the repo root:
    python3 -m unittest discover -s tests -v
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import cost_estimate  # noqa: E402
import plan_batch  # noqa: E402

CONFIGS = [
    "configs/example-batch.json",
    "configs/fitness-coach-15s.json",
    "configs/local-restaurant-30s.json",
    "configs/picture-card-language-15s.json",
]


def load(relpath):
    return json.loads((ROOT / relpath).read_text())


class ClipCostTests(unittest.TestCase):
    def test_ten_second_clip_matches_published_rates(self):
        cost = cost_estimate.clip_cost(10)
        self.assertAlmostEqual(cost["api_usd"], 0.80)
        self.assertAlmostEqual(cost["web_credits"], 25.0)
        self.assertAlmostEqual(cost["web_usd_plus_plan"], 25 * 59 / 1200)

    def test_thirty_second_clip(self):
        cost = cost_estimate.clip_cost(30)
        self.assertAlmostEqual(cost["api_usd"], 2.40)
        self.assertAlmostEqual(cost["web_credits"], 75.0)


class EstimateTests(unittest.TestCase):
    def test_example_batch_total(self):
        result = cost_estimate.estimate(load(CONFIGS[0]))
        self.assertEqual(len(result["clips"]), 8)
        self.assertAlmostEqual(result["batch"]["seconds"], 80)
        self.assertAlmostEqual(result["batch"]["api_usd"], 6.40)
        self.assertAlmostEqual(result["batch"]["web_credits"], 200.0)

    def test_mixed_durations_priced_per_clip(self):
        config = {
            "defaults": {"duration_seconds": 10},
            "hooks": [
                {"reel": 1, "duration_seconds": 4},
                {"reel": 2},  # falls back to the 10s default
                {"reel": 3, "duration_seconds": 30},
            ],
        }
        result = cost_estimate.estimate(config)
        self.assertAlmostEqual(result["batch"]["seconds"], 44)
        self.assertAlmostEqual(result["batch"]["api_usd"], 44 * 0.08)

    def test_rerun_buffer_and_weekly_scale(self):
        result = cost_estimate.estimate(
            load(CONFIGS[0]), batches_per_week=7, rerun_buffer=0.25)
        self.assertAlmostEqual(
            result["batch_with_rerun_buffer"]["api_usd"], 6.40 * 1.25)
        self.assertAlmostEqual(
            result["weekly_with_rerun_buffer"]["api_usd"], 6.40 * 1.25 * 7)

    def test_duration_override(self):
        result = cost_estimate.estimate(load(CONFIGS[0]), duration_override=15)
        self.assertAlmostEqual(result["batch"]["seconds"], 120)
        self.assertAlmostEqual(result["batch"]["api_usd"], 9.60)

    def test_out_of_range_duration_rejected(self):
        config = {"defaults": {"duration_seconds": 10},
                  "hooks": [{"reel": 1, "duration_seconds": 45}]}
        with self.assertRaises(ValueError):
            cost_estimate.estimate(config)


class ShippedConfigTests(unittest.TestCase):
    def test_every_shipped_config_passes_planner_validation(self):
        for relpath in CONFIGS:
            with self.subTest(config=relpath):
                config = load(relpath)
                briefs = plan_batch.build_briefs(config, None)
                self.assertEqual(plan_batch.validate_briefs(briefs, config), [])

    def test_empty_hook_line_fails_planner_validation(self):
        config = load(CONFIGS[0])
        config["hooks"][0]["hook_line"] = "   "
        briefs = plan_batch.build_briefs(config, None)
        errors = plan_batch.validate_briefs(briefs, config)
        self.assertTrue(any("hook line is empty" in e for e in errors), errors)

    def test_rates_agree_with_planner(self):
        self.assertEqual(cost_estimate.API_RATE_USD_PER_SEC,
                         plan_batch.API_RATE_USD_PER_SEC)
        self.assertEqual(cost_estimate.WEB_CREDITS_PER_SEC,
                         plan_batch.WEB_CREDITS_PER_SEC)
        self.assertEqual(cost_estimate.PLUS_CREDIT_USD,
                         plan_batch.PLUS_CREDIT_USD)


class SpeechWarningTests(unittest.TestCase):
    def test_shipped_configs_have_no_speech_warnings(self):
        for relpath in CONFIGS:
            with self.subTest(config=relpath):
                config = load(relpath)
                briefs = plan_batch.build_briefs(config, None)
                self.assertEqual(plan_batch.speech_warnings(briefs), [])

    def test_overlong_host_line_is_flagged(self):
        config = load(CONFIGS[0])
        # 40 words in a 10s clip is 4 words/sec, well over the
        # 2.5 words/sec assumption, so it must be flagged.
        config["hooks"][0]["host_line"] = " ".join(["word"] * 40)
        briefs = plan_batch.build_briefs(config, None)
        warnings = plan_batch.speech_warnings(briefs)
        self.assertEqual(len(warnings), 1)
        self.assertIn("Reel 1", warnings[0])
        self.assertIn("40 words", warnings[0])
        # A warning is not a validation error.
        self.assertEqual(plan_batch.validate_briefs(briefs, config), [])

    def test_line_at_the_limit_is_not_flagged(self):
        config = load(CONFIGS[0])
        # 25 words in 10s is exactly 2.5 words/sec.
        config["hooks"][0]["host_line"] = " ".join(["word"] * 25)
        briefs = plan_batch.build_briefs(config, None)
        self.assertEqual(plan_batch.speech_warnings(briefs), [])

    def test_shorter_duration_override_can_trigger_warning(self):
        config = load(CONFIGS[0])
        briefs = plan_batch.build_briefs(config, 4)
        self.assertTrue(plan_batch.speech_warnings(briefs))


if __name__ == "__main__":
    unittest.main()
