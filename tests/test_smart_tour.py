import json
from pathlib import Path
import unittest

from smart_tour import recommend

ROOT = Path(__file__).resolve().parents[1]


class RecommendationTests(unittest.TestCase):
    def test_reference_cases(self):
        cases = json.loads((ROOT / "docs/quality/golden-dataset/lab1.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases), 10)
        for case in cases:
            with self.subTest(case=case):
                result = recommend(case["departure"], case["deadline"], case["priority"])
                self.assertEqual(result.id if result else None, case["expected"])

    def test_reject_invalid_schedule_and_priority(self):
        for inputs in [("13:00", "12:00", "fast"), ("25:00", "13:00", "fast"),
                       ("12:00", "13:00", "unknown")]:
            with self.subTest(inputs=inputs), self.assertRaises(ValueError):
                recommend(*inputs)