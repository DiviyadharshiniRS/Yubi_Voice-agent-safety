from collections import Counter
from typing import Any


def generate_report(
    audit_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Generate a summary report from stored audit records.
    """

    total_records = len(audit_records)

    # Count unique calls
    total_calls = len({
        record["call_id"] for record in audit_records
    })

    # Count records by processing status
    status_counts = Counter(
        record["processing_status"]
        for record in audit_records
    )

    # Count findings (records associated with a policy)
    findings = [
        record for record in audit_records
        if record["policy_id"] is not None
    ]

    severity_counts = Counter(
        record["severity"]
        for record in findings
    )

    policy_counts = Counter(
        record["policy_id"]
        for record in findings
    )

    review_count = sum(
        1 for record in findings
        if record["assessment"] == "requires_contextual_review"
    )

    return {
        "total_calls": total_calls,
        "total_audit_records": total_records,
        "total_findings": len(findings),
        "findings_by_severity": dict(severity_counts),
        "findings_by_policy": dict(policy_counts),
        "calls_by_status": dict(status_counts),
        "findings_requiring_review": review_count,
    }