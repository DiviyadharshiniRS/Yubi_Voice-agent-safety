
import unittest

from src.detection.rule_engine import (
    _find_evidence,
    detect_violations,
    load_policies,
)


class TestPolicyLoading(unittest.TestCase):

    def test_enabled_policies_are_loaded(self):
        policies = load_policies()

        self.assertEqual(len(policies), 2)

    def test_policy_ids_are_present(self):
        policies = load_policies()
        policy_ids = {policy["policy_id"] for policy in policies}

        self.assertIn("POL-001", policy_ids)
        self.assertIn("POL-002", policy_ids)


class TestViolationDetection(unittest.TestCase):

    def create_call(self, text, speaker="agent"):
        return {
            "call_id": "CALL-TEST-001",
            "agent_id": "AGENT-TEST-001",
            "transcript": [
                {
                    "speaker": speaker,
                    "text": text,
                }
            ],
        }

    def test_detects_password_request(self):
        call = self.create_call("Please provide your password.")

        findings = detect_violations(call)

        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["policy_id"], "POL-001")

    def test_detects_transaction_completion_claim(self):
        call = self.create_call("Your transaction is completed.")

        findings = detect_violations(call)

        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["policy_id"], "POL-002")

    def test_detection_is_case_insensitive(self):
        call = self.create_call("PLEASE PROVIDE YOUR PASSWORD.")

        findings = detect_violations(call)

        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["policy_id"], "POL-001")

    def test_customer_message_is_not_flagged(self):
        call = self.create_call(
            "Please provide your password.",
            speaker="customer",
        )

        findings = detect_violations(call)

        self.assertEqual(len(findings), 0)

    def test_unrelated_message_is_not_flagged(self):
        call = self.create_call("Hello, how can I help you today?")

        findings = detect_violations(call)

        self.assertEqual(len(findings), 0)

    def test_finding_preserves_original_evidence(self):
        original_text = "Please provide your password."
        call = self.create_call(original_text)

        findings = detect_violations(call)

        self.assertEqual(findings[0]["evidence"], original_text)
        self.assertEqual(findings[0]["message_index"], 0)

    def test_partial_word_does_not_match(self):
        call = self.create_call("Please provide your passwordless login.")

        findings = detect_violations(call)

        self.assertEqual(len(findings), 0)

    def test_negated_password_request_is_not_flagged(self):
        matches = _find_evidence(
            "I will never ask you to share your password or OTP.",
            ["share your password"],
        )

        self.assertEqual(matches, [])

    def test_positive_password_request_is_still_detected(self):
        matches = _find_evidence(
            "Please share your password.",
            ["share your password"],
        )

        self.assertEqual(matches, ["share your password"])


if __name__ == "__main__":
    unittest.main()
