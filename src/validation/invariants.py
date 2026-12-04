
from typing import Any

from src.detection.rule_engine import load_policies


class InvariantViolationError(ValueError):
    """Raised when a system invariant is violated."""


def validate_findings(
    call_record: dict[str, Any],
    findings: list[dict[str, Any]],
) -> bool:
    """
    Validate findings against the original call record and policy catalogue.

    Returns True if all invariants hold.
    Raises InvariantViolationError otherwise.
    """

    if not isinstance(call_record, dict):
        raise InvariantViolationError(
            "Call record must be a dictionary."
        )

    call_id = call_record.get("call_id")
    transcript = call_record.get("transcript")

    if not isinstance(call_id, str) or not call_id.strip():
        raise InvariantViolationError(
            "Call record must contain a valid call_id."
        )

    if not isinstance(transcript, list):
        raise InvariantViolationError(
            "Call record must contain a transcript list."
        )

    if not isinstance(findings, list):
        raise InvariantViolationError(
            "Findings must be a list."
        )

    policies = load_policies()
    valid_policy_ids = {
        policy["policy_id"] for policy in policies
    }

    for index, finding in enumerate(findings):

        if not isinstance(finding, dict):
            raise InvariantViolationError(
                f"Finding {index} must be a dictionary."
            )

        if finding.get("call_id") != call_id:
            raise InvariantViolationError(
                f"Finding {index} references an incorrect call_id."
            )

        policy_id = finding.get("policy_id")

        if policy_id not in valid_policy_ids:
            raise InvariantViolationError(
                f"Finding {index} references an unknown policy_id."
            )

        message_index = finding.get("message_index")

        if (
            not isinstance(message_index, int)
            or isinstance(message_index, bool)
            or not 0 <= message_index < len(transcript)
        ):
            raise InvariantViolationError(
                f"Finding {index} has an invalid message_index."
            )

        original_message = transcript[message_index]

        if not isinstance(original_message, dict):
            raise InvariantViolationError(
                f"Transcript message {message_index} is invalid."
            )

        if finding.get("evidence") != original_message.get("text"):
            raise InvariantViolationError(
                f"Finding {index} evidence does not match the original transcript."
            )

    return True
