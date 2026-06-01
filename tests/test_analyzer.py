import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from release_risk_copilot.analyzer import analyze_release, parse_diff, parse_requirements


class AnalyzerTest(unittest.TestCase):
    def test_parse_requirements(self):
        text = "REQ-001 [checkout] Payment retries must be idempotent."
        requirements = parse_requirements(text)
        self.assertEqual(requirements[0].id, "REQ-001")
        self.assertEqual(requirements[0].area, "checkout")

    def test_parse_diff_extracts_changed_file_and_terms(self):
        diff = """diff --git a/services/checkout.py b/services/checkout.py
+payment_retry(order)
-capture(order)
"""
        files = parse_diff(diff)
        self.assertEqual(files[0].path, "services/checkout.py")
        self.assertIn("payment_retry", files[0].terms)

    def test_analyze_release_prioritizes_failed_checkout(self):
        report = analyze_release(
            (ROOT / "data" / "sample_requirements.md").read_text(),
            (ROOT / "data" / "sample_diff.patch").read_text(),
            (ROOT / "data" / "test_inventory.json").read_text(),
            (ROOT / "data" / "failed_test_log.txt").read_text(),
        )
        self.assertEqual(report["risk_items"][0]["area"], "checkout")
        self.assertTrue(report["human_approval_queue"])
        self.assertIn("TC-CHECKOUT-002", json.dumps(report))


if __name__ == "__main__":
    unittest.main()
