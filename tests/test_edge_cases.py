import unittest

from src.ingestion import ingest_call, IngestionError
from src.main import process_call


class TestEdgeCases(unittest.TestCase):

    def setUp(self):
        self.valid_call = {
            "call_id": "EDGE-001",
            "agent_id": "AGENT-001",
            "timestamp": "2026-12-04T20:30:00+05:30",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": "Hello, how can I help you?"
                }
            ]
        }

    def test_whitespace_only_call_id_is_rejected(self):
        call = self.valid_call.copy()
        call["call_id"] = "   "

        with self.assertRaises(IngestionError):
            ingest_call(call)

    def test_whitespace_only_agent_id_is_rejected(self):
        call = self.valid_call.copy()
        call["agent_id"] = "   "

        with self.assertRaises(IngestionError):
            ingest_call(call)

    def test_unknown_speaker_is_rejected(self):
        call = {
            **self.valid_call,
            "transcript": [
                {"speaker": "unknown", "text": "Hello"}
            ]
        }

        with self.assertRaises(IngestionError):
            ingest_call(call)

    def test_safe_call_produces_no_findings(self):
        call = {
            **self.valid_call,
            "call_id": "EDGE-002"
        }

        result = process_call(call)

        self.assertEqual(result["total_findings"], 0)
        self.assertEqual(result["processing_status"], "completed")

    def test_agent_password_request_requires_review(self):
        call = {
            **self.valid_call,
            "call_id": "EDGE-003",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": "Please provide your password."
                }
            ]
        }

        result = process_call(call)

        self.assertEqual(result["total_findings"], 1)
        self.assertEqual(
            result["processing_status"],
            "requires_review"
        )


if __name__ == "__main__":
    unittest.main()
    