
from typing import Any


def analyze_findings(
    findings: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Add an initial assessment to each deterministic finding.

    This baseline analyzer does not claim to prove a violation.
    It marks phrase matches for further contextual verification.
    """

    analyzed_findings = []

    for finding in findings:

        analyzed_finding = finding.copy()

        analyzed_finding["assessment"] = "requires_contextual_review"
        analyzed_finding["confirmed_violation"] = None
        analyzed_finding["assessment_reason"] = (
            "A configured phrase was detected. Additional conversation "
            "context and supporting evidence are required to confirm "
            "whether a policy violation occurred."
        )

        analyzed_findings.append(analyzed_finding)

    return analyzed_findings

