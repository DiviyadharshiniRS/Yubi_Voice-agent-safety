
import unittest

from src.ingestion import ingest_call, IngestionError


class TestIngestion(unittest.TestCase):

    def setUp(self):
        """Create a valid sample call record for each test."""

        self.valid_record = {
            "call_id": "CALL-001",
            "agent_id": "AGENT-01",
            "timestamp": "2026-12-04T10:30:00+05:30",
            "transcript": [
                {
                    "speaker": "customer",
                    "text": "I need help with my account."
                },
                {
                    "speaker": "agent",
                    "text": "How can I help you?"
                }
            ]
        }

    def test_valid_record(self):
        result = ingest_call(self.valid_record)

        self.assertEqual(result["call_id"], "CALL-001")
        self.assertEqual(len(result["transcript"]), 2)

    def test_missing_required_field(self):
        record = self.valid_record.copy()
        del record["agent_id"]

        with self.assertRaises(IngestionError):
            ingest_call(record)

    def test_empty_call_id(self):
        record = self.valid_record.copy()
        record["call_id"] = ""

        with self.assertRaises(IngestionError):
            ingest_call(record)

    def test_invalid_timestamp(self):
        record = self.valid_record.copy()
        record["timestamp"] = "invalid-date"

        with self.assertRaises(IngestionError):
            ingest_call(record)

    def test_empty_transcript(self):
        record = self.valid_record.copy()
        record["transcript"] = []

        with self.assertRaises(IngestionError):
            ingest_call(record)

    def test_unsupported_speaker(self):
        record = self.valid_record.copy()
        record["transcript"][0]["speaker"] = "unknown"

        with self.assertRaises(IngestionError):
            ingest_call(record)

    def test_empty_message(self):
        record = self.valid_record.copy()
        record["transcript"][0]["text"] = ""

        with self.assertRaises(IngestionError):
            ingest_call(record)

    def test_oversized_transcript(self):
        record = self.valid_record.copy()
        record["transcript"] = [
            {
                "speaker": "customer",
                "text": "A" * 50001
            }
        ]

        with self.assertRaises(IngestionError):
            ingest_call(record)

    def test_non_dictionary_input(self):
        with self.assertRaises(IngestionError):
            ingest_call("invalid input")

    def test_original_record_is_not_modified(self):
        record = {
            **self.valid_record,
            "transcript": [
                message.copy()
                for message in self.valid_record["transcript"]
            ]
        }

        original = {
            **record,
            "transcript": [
                message.copy() for message in record["transcript"]
            ]
        }

        ingest_call(record)

        self.assertEqual(record, original)


if __name__ == "__main__":
    unittest.main()
