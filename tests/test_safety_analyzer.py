
import unittest

from src.detection.safety_analyzer import analyze_findings


class TestSafetyAnalyzer(unittest.TestCase):

    def test_marks_finding_for_contextual_review(self):
        findings = [
            {
                "policy_id": "POL-001",
                "evidence": "Please provide your password.",
            }
        ]

        result = analyze_findings(findings)

        self.assertEqual(
            result[0]["assessment"],
            "requires_contextual_review",
        )

    def test_does_not_confirm_violation_without_evidence(self):
        findings = [{"policy_id": "POL-001"}]

        result = analyze_findings(findings)

        self.assertIsNone(result[0]["confirmed_violation"])

    def test_preserves_original_finding(self):
        findings = [
            {
                "policy_id": "POL-001",
                "evidence": "Please provide your password.",
            }
        ]

        result = analyze_findings(findings)

        self.assertEqual(
            result[0]["evidence"],
            findings[0]["evidence"],
        )
        self.assertNotIn("assessment", findings[0])

    def test_handles_empty_findings(self):
        result = analyze_findings([])

        self.assertEqual(result, [])

    def test_analyzes_multiple_findings(self):
        findings = [
            {"policy_id": "POL-001"},
            {"policy_id": "POL-002"},
        ]

        result = analyze_findings(findings)

        self.assertEqual(len(result), 2)

        for finding in result:
            self.assertEqual(
                finding["assessment"],
                "requires_contextual_review",
            )


if __name__ == "__main__":
    unittest.main()

