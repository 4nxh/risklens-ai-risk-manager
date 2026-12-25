import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from risk_engine import generate_cases, evaluate, score_case


CLEAN = {
    "doc_mismatch": False, "doc_quality_low": False, "doc_verified": True,
    "account_age_days": 720, "velocity_1h": 2, "amount_ratio": 1.0,
    "chargebacks_90d": 0, "device_shared": 1, "geo_mismatch": False,
    "night_burst": False, "refund_rate": 0.01,
}

RISKY = {
    "doc_mismatch": True, "doc_quality_low": True, "doc_verified": False,
    "account_age_days": 3, "velocity_1h": 40, "amount_ratio": 12.0,
    "chargebacks_90d": 5, "device_shared": 6, "geo_mismatch": True,
    "night_burst": True, "refund_rate": 0.4,
}


class ScoreCaseTests(unittest.TestCase):
    def test_clean_case_is_approved(self):
        score, decision, _ = score_case(CLEAN)
        self.assertEqual(decision, "approve")
        self.assertLess(score, 35)

    def test_risky_case_is_rejected(self):
        score, decision, signals = score_case(RISKY)
        self.assertEqual(decision, "reject")
        self.assertGreaterEqual(score, 70)
        self.assertTrue(any(s.name == "Document mismatch" for s in signals))

    def test_score_stays_in_range(self):
        for features in (CLEAN, RISKY, {}):
            score, _, _ = score_case(features)
            self.assertGreaterEqual(score, 0)
            self.assertLessEqual(score, 100)

    def test_every_point_is_explained(self):
        score, _, signals = score_case(RISKY)
        explained = max(0, min(100, sum(s.points for s in signals)))
        self.assertEqual(score, explained)


class EvaluationTests(unittest.TestCase):
    def test_synthetic_evaluation_is_consistent(self):
        cases = generate_cases(count=600, seed=42)
        metrics = evaluate(cases)
        self.assertEqual(metrics["total"], 600)
        self.assertEqual(
            metrics["tp"] + metrics["fp"] + metrics["fn"] + metrics["tn"], 600)
        self.assertEqual(
            sum(metrics["decisions"].values()), 600)
        for key in ("precision", "recall", "f1", "accuracy"):
            self.assertGreaterEqual(metrics[key], 0)
            self.assertLessEqual(metrics[key], 1)

    def test_generation_is_deterministic(self):
        first = [(c.case_id, c.score, c.label) for c in generate_cases(50, seed=7)]
        second = [(c.case_id, c.score, c.label) for c in generate_cases(50, seed=7)]
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
