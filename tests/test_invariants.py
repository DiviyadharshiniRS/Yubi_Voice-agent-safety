
import unittest

from src.validation.invariants import (
    InvariantViolationError,
    validate_findings,
)


class TestInvariantValidation(unittest.TestCase):

    def setUp(self):
        self.call = {
            "call_id": "CALL-001",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": "Please provide your password.",
                }
            ],
        }

        self.valid_finding = {
            "call_id": "CALL-001",
            "policy_id": "POL-001",
            "message_index": 0,
            "evidence": "Please provide your password.",
        }

    def test_valid_finding_is_accepted(self):
        result = validate_findings(
            self.call,
            [self.valid_finding],
        )

        self.assertTrue(result)

    def test_incorrect_call_id_is_rejected(self):
        finding = self.valid_finding.copy()
        finding["call_id"] = "CALL-999"

        with self.assertRaises(InvariantViolationError):
            validate_findings(self.call, [finding])

    def test_unknown_policy_id_is_rejected(self):
        finding = self.valid_finding.copy()
        finding["policy_id"] = "POL-999"

        with self.assertRaises(InvariantViolationError):
            validate_findings(self.call, [finding])

    def test_invalid_message_index_is_rejected(self):
        finding = self.valid_finding.copy()
        finding["message_index"] = 5

        with self.assertRaises(InvariantViolationError):
            validate_findings(self.call, [finding])

    def test_modified_evidence_is_rejected(self):
        finding = self.valid_finding.copy()
        finding["evidence"] = "Different evidence."

        with self.assertRaises(InvariantViolationError):
            validate_findings(self.call, [finding])

    def test_empty_findings_are_accepted(self):
        result = validate_findings(self.call, [])

        self.assertTrue(result)

    def test_non_list_findings_are_rejected(self):
        with self.assertRaises(InvariantViolationError):
            validate_findings(self.call, {})

    def test_boolean_message_index_is_rejected(self):
        finding = self.valid_finding.copy()
        finding["message_index"] = True

        with self.assertRaises(InvariantViolationError):
            validate_findings(self.call, [finding])


if __name__ == "__main__":
    unittest.main()
