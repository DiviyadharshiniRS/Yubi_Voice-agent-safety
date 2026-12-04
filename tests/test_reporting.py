import unittest

from src.reporting import generate_report


class TestReporting(unittest.TestCase):

    def setUp(self):
        self.records = [
            {
                "call_id": "CALL-001",
                "policy_id": "POL-001",
                "severity": "critical",
                "assessment": "requires_contextual_review",
                "processing_status": "completed",
            },
            {
                "call_id": "CALL-001",
                "policy_id": "POL-002",
                "severity": "high",
                "assessment": "requires_contextual_review",
                "processing_status": "completed",
            },
            {
                "call_id": "CALL-002",
                "policy_id": "POL-001",
                "severity": "critical",
                "assessment": "requires_contextual_review",
                "processing_status": "completed",
            },
            {
                "call_id": "CALL-003",
                "policy_id": None,
                "severity": None,
                "assessment": None,
                "processing_status": "failed",
            },
        ]

    def test_total_calls(self):
        report = generate_report(self.records)
        self.assertEqual(report["total_calls"], 3)

    def test_total_findings(self):
        report = generate_report(self.records)
        self.assertEqual(report["total_findings"], 3)

    def test_findings_by_severity(self):
        report = generate_report(self.records)

        self.assertEqual(
            report["findings_by_severity"],
            {"critical": 2, "high": 1},
        )

    def test_findings_by_policy(self):
        report = generate_report(self.records)

        self.assertEqual(
            report["findings_by_policy"],
            {"POL-001": 2, "POL-002": 1},
        )

    def test_processing_status_counts(self):
        report = generate_report(self.records)

        self.assertEqual(
            report["calls_by_status"],
            {"completed": 3, "failed": 1},
        )

    def test_findings_requiring_review(self):
        report = generate_report(self.records)
        self.assertEqual(report["findings_requiring_review"], 3)

    def test_empty_records(self):
        report = generate_report([])

        self.assertEqual(report["total_calls"], 0)
        self.assertEqual(report["total_findings"], 0)
        self.assertEqual(report["findings_by_severity"], {})


if __name__ == "__main__":
    unittest.main()
    