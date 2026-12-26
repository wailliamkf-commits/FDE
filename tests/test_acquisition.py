"""Synthetic scenarios for the standalone brand-growth skill."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/fde-brand-growth"
SCRIPT = SKILL / "scripts/review_acquisition.py"
spec = importlib.util.spec_from_file_location("acquisition", SCRIPT)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


def sample(mode="rfq"):
    return json.loads((SKILL / "assets" / (mode + ".synthetic.json")).read_text())


def review(row):
    return tool.review(json.dumps(row).encode())


class AcquisitionReview(unittest.TestCase):
    def test_pending_can_reverse_cost_ranking(self):
        row = sample()
        first = review(row)
        self.assertEqual(first["cost_per_lead"], "10.0000")
        self.assertEqual(first["cost_if_all_qualify"], "20.0000")
        self.assertEqual(first["cost_if_none_qualify"], "60.0000")
        second = review(dict(row, leads=12, qualified=8, pending=0))
        self.assertEqual(second["cost_if_all_qualify"], "30.0000")
        self.assertEqual(second["cost_if_none_qualify"], "30.0000")
        self.assertEqual(first["additional_qualified_needed"], 4)
        self.assertEqual(first["scenario_room_if_none"], "-132.0000")
        self.assertEqual(first["scenario_room_if_all"], "132.0000")
        self.assertTrue(first["enough_pending"])

    def test_sensitivity_not_actual_revenue(self):
        row = sample()
        row["benchmark"]["won"] = 5
        result = review(row)
        self.assertEqual(result["scenario_room_if_all"], "-84.0000")
        self.assertEqual(result["additional_qualified_needed"], 14)
        self.assertFalse(result["enough_pending"])
        self.assertFalse(result["source_verified"])
        self.assertEqual(result["business_verdict"], "NOT_ASSESSED")
        self.assertEqual(result["evidence"], "synthetic")

    def test_break_even_uses_unrounded_values(self):
        row = dict(sample(), leads=2, qualified=1, pending=1, spend=0.6667)
        row["benchmark"].update(qualified=3, won=1, screen_per_lead=0,
                                allowance_per_win=1, followup_per_qualified=0)
        result = review(row)
        self.assertEqual(result["sign_if_all"], "shortfall")
        self.assertEqual(result["additional_qualified_needed"], 2)
        self.assertFalse(result["enough_pending"])
        row["benchmark"]["qualified"] = 4
        result = review(dict(row, spend=0.5))
        self.assertEqual(result["sign_if_all"], "break_even")
        self.assertEqual(result["additional_qualified_needed"], 1)
        self.assertEqual(review(dict(row, spend=0.1))["additional_qualified_needed"], 0)

    def test_zero_qualified_is_not_free(self):
        row = dict(sample(), qualified=0, pending=4)
        result = review(row)
        self.assertIsNone(result["cost_if_none_qualify"])
        self.assertEqual(result["cost_if_all_qualify"], "60.0000")
        self.assertIn("NO_CONFIRMED_QUALIFIED", result["warnings"])
        result = review(dict(row, leads=0, pending=0))
        self.assertIsNone(result["cost_per_lead"])
        self.assertIsNone(result["cost_if_all_qualify"])
        self.assertEqual(result["spend"], "240.0000")

    def test_nonpositive_unit_allowance(self):
        for amount in (0, -1, 15):
            row = sample()
            row["benchmark"]["allowance_per_win"] = amount
            result = review(row)
            self.assertIn("NONPOSITIVE_UNIT_ALLOWANCE", result["warnings"])
            self.assertNotIn("additional_qualified_needed", result)

    def test_descriptive_bounds_survive_unusable_benchmark(self):
        base = sample()["benchmark"]
        for b in (None, dict(base, mature_and_comparable=False), dict(base, qualified=0, won=0),
                  dict(base, won=None), dict(base, screen_per_lead=None)):
            result = review(dict(sample(), benchmark=b))
            self.assertIn("NEED_COMPARABLE_BENCHMARK", result["blocks"])
            self.assertEqual(result["cost_if_all_qualify"], "20.0000")
            self.assertNotIn("scenario_room_if_all", result)

    def test_incomplete_or_overlapping_records(self):
        for key in ("deduplicated", "complete", "same_cohort", "pending", "spend"):
            row = sample()
            row[key] = False if row[key] is True else None
            result = review(row)
            self.assertIn(key, result["blocks"])
            self.assertNotIn("cost_if_all_qualify", result)

    def test_retail_after_fulfillment_and_returns(self):
        row = sample("retail")
        result = review(row)
        self.assertEqual(result["ad_cost_per_customer"], "20.0000")
        self.assertEqual(result["contribution_before_ads"], "180.0000")
        self.assertEqual(result["contribution_after_ads"], "-20.0000")
        self.assertEqual(result["room_after_reserve"], "-60.0000")
        self.assertEqual(review(dict(row, spend=139.99))["room_after_reserve"], "0.0100")
        self.assertIsNone(review(dict(row, customers=0, net_revenue=0))["ad_cost_per_customer"])

    def test_unknown_target_vs_unsettled_returns(self):
        row = sample("retail")
        result = review(dict(row, reserve=None))
        self.assertIn("reserve", result["blocks"])
        self.assertNotIn("room_after_reserve", result)
        self.assertEqual(result["contribution_after_ads"], "-20.0000")
        for change in ({"settled": False}, {"return_costs": None}, {"deduplicated": False}):
            result = review(dict(row, **change))
            self.assertTrue(result["blocks"])
            self.assertNotIn("contribution_after_ads", result)

    def test_invalid_inputs_are_rejected(self):
        for change in ({"spend": True}, {"spend": -1}, {"spend": float("nan")},
                       {"spend": 0.00001}, {"spend": 10**13}, {"market": "all"},
                       {"qualified": 1.5}, {"qualified": 17}, {"deduplicated": 1},
                       {"pending": -1}, {"as_of": "2026-10-01"}, {"start": "2026-02-30"},
                       {"leads": 10**9 + 1}, {"evidence": "assumed"}, {"email": "private"},
                       {"benchmark": dict(sample()["benchmark"], won=51)}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                review(dict(sample(), **change))
        with self.assertRaises(ValueError):
            review(dict(sample("retail"), customers=0))
        for raw in (b"[]", b" " * (tool.LIMIT + 1), b"\xff",
                    json.dumps(sample()).replace('"won": 10', '"won": 2, "won": 10').encode()):
            with self.assertRaises(ValueError):
                tool.review(raw)

    def test_cli_does_not_echo_malformed_data(self):
        row = sample()
        for change, code in (({}, 0), ({"benchmark": None}, 3), ({"start": "PRIVATE"}, 2)):
            result = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT)],
                                    input=json.dumps(dict(row, **change)).encode(),
                                    capture_output=True, timeout=10)
            self.assertEqual(result.returncode, code)
            self.assertNotIn(b"PRIVATE", result.stderr + result.stdout)
            if code == 2:
                self.assertFalse(result.stdout)
                self.assertIn("error", json.loads(result.stderr))
            else:
                self.assertEqual(bool(json.loads(result.stdout)["blocks"]), code == 3)
