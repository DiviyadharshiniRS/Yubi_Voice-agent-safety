
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from typing import Any

from src.config import AUDIT_DB_PATH


def initialize_audit_db() -> None:
    """Create the audit database, clean duplicate safe-call records,
    and create the required indexes.
    """

    with closing(sqlite3.connect(AUDIT_DB_PATH)) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    call_id TEXT NOT NULL,
                    agent_id TEXT NOT NULL,
                    policy_id TEXT,
                    severity TEXT,
                    evidence TEXT,
                    assessment TEXT,
                    confirmed_violation INTEGER,
                    processing_status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(call_id, policy_id, evidence)
                )
            """)

            # Keep the earliest safe-call record for each call_id.
            connection.execute("""
                DELETE FROM audit_logs
                WHERE policy_id IS NULL
                  AND evidence IS NULL
                  AND id NOT IN (
                      SELECT MIN(id)
                      FROM audit_logs
                      WHERE policy_id IS NULL
                        AND evidence IS NULL
                      GROUP BY call_id
                  )
            """)

            # Prevent duplicate safe-call records in future.
            connection.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                idx_unique_safe_call
                ON audit_logs(call_id)
                WHERE policy_id IS NULL AND evidence IS NULL
            """)


def log_audit_record(
    call_id: str,
    agent_id: str,
    finding: dict[str, Any] | None,
    processing_status: str = "completed",
) -> None:
    """Persist one call result or one policy finding."""

    if not isinstance(call_id, str) or not call_id.strip():
        raise ValueError("call_id must be a non-empty string.")

    if not isinstance(agent_id, str) or not agent_id.strip():
        raise ValueError("agent_id must be a non-empty string.")

    if processing_status not in {
        "completed",
        "failed",
        "requires_review",
    }:
        raise ValueError("Invalid processing status.")

    if finding is not None:
        if not isinstance(finding, dict):
            raise ValueError("Finding must be a dictionary.")

        if finding.get("call_id") != call_id:
            raise ValueError("Finding call_id does not match the audit call.")

        if finding.get("agent_id") not in {None, agent_id}:
            raise ValueError("Finding agent_id does not match the audit agent.")

    policy_id = finding.get("policy_id") if finding else None
    severity = finding.get("severity") if finding else None
    evidence = finding.get("evidence") if finding else None
    assessment = finding.get("assessment") if finding else None

    confirmed = finding.get("confirmed_violation") if finding else None

    if confirmed is True:
        confirmed_value = 1
    elif confirmed is False:
        confirmed_value = 0
    else:
        confirmed_value = None

    if evidence is not None and not isinstance(evidence, str):
        raise ValueError("Finding evidence must be a string.")

    created_at = datetime.now(timezone.utc).isoformat()

    initialize_audit_db()

    with closing(sqlite3.connect(AUDIT_DB_PATH)) as connection:
        with connection:
            connection.execute("""
                INSERT OR IGNORE INTO audit_logs (
                    call_id,
                    agent_id,
                    policy_id,
                    severity,
                    evidence,
                    assessment,
                    confirmed_violation,
                    processing_status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                call_id,
                agent_id,
                policy_id,
                severity,
                evidence,
                assessment,
                confirmed_value,
                processing_status,
                created_at,
            ))


def get_audit_records(
    call_id: str | None = None,
) -> list[dict[str, Any]]:
    """Retrieve audit records, optionally filtered by call ID."""

    initialize_audit_db()

    with closing(sqlite3.connect(AUDIT_DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row

        if call_id is None:
            cursor = connection.execute(
                "SELECT * FROM audit_logs ORDER BY id"
            )
        else:
            cursor = connection.execute(
                "SELECT * FROM audit_logs WHERE call_id = ? ORDER BY id",
                (call_id,),
            )

        records = [dict(row) for row in cursor.fetchall()]

    return records
