
import json
from typing import Any

from src.config import SAMPLE_CALLS_FILE
from src.ingestion import ingest_call
from src.preprocessing import preprocess_call
from src.detection.rule_engine import detect_violations
from src.detection.safety_analyzer import analyze_findings
from src.validation.invariants import validate_findings
from src.audit.audit_logger import (
    log_audit_record,
    get_audit_records,
)
from src.reporting import generate_report


def process_call(
    call_record: dict[str, Any],
) -> dict[str, Any]:
    """Execute the complete safety verification pipeline for one call."""

    # 1. Validate incoming call data
    validated_call = ingest_call(call_record)

    # 2. Normalize transcript while preserving original text
    processed_call = preprocess_call(validated_call)

    # 3. Prepare a detection copy using normalized text
    detection_call = {
        **processed_call,
        "transcript": [
            {
                **message,
                "text": message["normalized_text"],
            }
            for message in processed_call["transcript"]
        ],
    }

    # 4. Detect configured policy phrases
    findings = detect_violations(detection_call)

    # 5. Restore original transcript evidence
    for finding in findings:
        message_index = finding["message_index"]
        finding["evidence"] = (
            validated_call["transcript"][message_index]["text"]
        )

    # 6. Analyze findings
    analyzed_findings = analyze_findings(findings)

    # 7. Verify invariants against original call data
    validate_findings(validated_call, analyzed_findings)

    # 8. Persist audit records
    if analyzed_findings:
        for finding in analyzed_findings:
            log_audit_record(
                call_id=validated_call["call_id"],
                agent_id=validated_call["agent_id"],
                finding=finding,
                processing_status="requires_review",
            )
    else:
        log_audit_record(
            call_id=validated_call["call_id"],
            agent_id=validated_call["agent_id"],
            finding=None,
            processing_status="completed",
        )

    return {
        "call_id": validated_call["call_id"],
        "total_findings": len(analyzed_findings),
        "findings": analyzed_findings,
        "processing_status": (
            "requires_review" if analyzed_findings else "completed"
        ),
    }


def generate_system_report() -> dict[str, Any]:
    """Generate a report using all persisted audit records."""

    audit_records = get_audit_records()
    return generate_report(audit_records)


def run_evaluation() -> None:
    """Load sample calls, execute the pipeline, and print a report."""

    with SAMPLE_CALLS_FILE.open("r", encoding="utf-8") as file:
        evaluation_data = json.load(file)

    if not isinstance(evaluation_data, dict):
        raise ValueError("Evaluation data must be a JSON object.")

    calls = evaluation_data.get("calls")

    if not isinstance(calls, list) or not calls:
        raise ValueError("'calls' must be a non-empty list.")

    results = []

    for call in calls:
        result = process_call(call)
        results.append(result)

    report = generate_system_report()

    output = {
        "evaluation_summary": {
            "calls_in_this_run": len(results),
            "findings_in_this_run": sum(
                result["total_findings"] for result in results
            ),
        },
        "call_results": results,
        "system_report": report,
    }

    print(json.dumps(output, indent=4))


if __name__ == "__main__":
    run_evaluation()
