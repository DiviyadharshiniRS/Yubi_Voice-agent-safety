
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.audit.audit_logger import (
    initialize_audit_db,
    log_audit_record,
    get_audit_records,
)


class TestAuditLogger(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test_audit.db"

        self.patcher = patch(
            "src.audit.audit_logger.AUDIT_DB_PATH",
            self.db_path,
        )
        self.patcher.start()

        initialize_audit_db()

        self.finding = {
            "call_id": "CALL-TEST-001",
            "agent_id": "AGENT-001",
            "policy_id": "POL-001",
            "severity": "critical",
            "evidence": "Please provide your password.",
            "assessment": "requires_contextual_review",
            "confirmed_violation": None,
        }

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def test_audit_database_initializes(self):
        self.assertTrue(self.db_path.exists())

    def test_record_is_inserted_and_retrieved(self):
        log_audit_record(
            "CALL-TEST-001",
            "AGENT-001",
            self.finding,
        )

        records = get_audit_records("CALL-TEST-001")

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["policy_id"], "POL-001")
        self.assertEqual(
            records[0]["evidence"],
            "Please provide your password.",
        )

    def test_duplicate_finding_is_not_inserted(self):
        log_audit_record(
            "CALL-TEST-001",
            "AGENT-001",
            self.finding,
        )

        log_audit_record(
            "CALL-TEST-001",
            "AGENT-001",
            self.finding,
        )

        records = get_audit_records("CALL-TEST-001")

        self.assertEqual(len(records), 1)

    def test_call_without_findings_is_logged(self):
        log_audit_record(
            "CALL-TEST-002",
            "AGENT-001",
            None,
        )

        records = get_audit_records("CALL-TEST-002")

        self.assertEqual(len(records), 1)
        self.assertIsNone(records[0]["policy_id"])
        self.assertEqual(records[0]["processing_status"], "completed")

    def test_duplicate_call_without_findings_is_not_inserted(self):
        log_audit_record(
            "CALL-TEST-003",
            "AGENT-001",
            None,
        )

        log_audit_record(
            "CALL-TEST-003",
            "AGENT-001",
            None,
        )

        records = get_audit_records("CALL-TEST-003")

        self.assertEqual(len(records), 1)

    def test_mismatched_call_id_is_rejected(self):
        finding = self.finding.copy()
        finding["call_id"] = "CALL-WRONG"

        with self.assertRaises(ValueError):
            log_audit_record(
                "CALL-TEST-001",
                "AGENT-001",
                finding,
            )

    def test_invalid_processing_status_is_rejected(self):
        with self.assertRaises(ValueError):
            log_audit_record(
                "CALL-TEST-001",
                "AGENT-001",
                self.finding,
                processing_status="unknown",
            )


if __name__ == "__main__":
    unittest.main()
