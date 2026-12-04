import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from src.main import process_call
from src.audit.audit_logger import get_audit_records


class TestConcurrency(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "concurrent_test.db"

        self.patcher = patch(
            "src.audit.audit_logger.AUDIT_DB_PATH",
            self.db_path,
        )
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def create_call(self, call_id):
        return {
            "call_id": call_id,
            "agent_id": "AGENT-001",
            "timestamp": "2026-12-04T20:30:00+05:30",
            "transcript": [
                {
                    "speaker": "agent",
                    "text": "Please provide your password."
                }
            ]
        }

    def test_multiple_calls_are_processed_concurrently(self):

        total_calls = 100

        with ThreadPoolExecutor(max_workers=10) as executor:
            results = list(
                executor.map(
                    lambda index: process_call(
                        self.create_call(f"CONCURRENT-{index}")
                    ),
                    range(total_calls),
                )
            )

        records = get_audit_records()

        self.assertEqual(len(results), total_calls)
        self.assertEqual(len(records), total_calls)

        self.assertTrue(
            all(
                result["processing_status"] == "requires_review"
                for result in results
            )
        )

    def test_duplicate_finding_is_not_stored_concurrently(self):

        call = self.create_call("CONCURRENT-DUPLICATE")

        with ThreadPoolExecutor(max_workers=10) as executor:
            list(
                executor.map(
                    lambda _: process_call(call),
                    range(20),
                )
            )

        records = get_audit_records("CONCURRENT-DUPLICATE")

        self.assertEqual(len(records), 1)


if __name__ == "__main__":
    unittest.main()